#!/usr/bin/env node
/**
 * Zero-dependency 2x HD PNG renderer for HTML editorial cards.
 * Uses Node.js 22+ built-in WebSocket over Chrome DevTools Protocol (no npm install required).
 *
 * Usage:
 *   node scripts/render_png.mjs <input.html> [output.png] [options]
 *
 * Options:
 *   --selector=<css>   Target card element (default: auto-detect .canvas or visible .archive-card)
 *   --width=<px>       Initial CSS viewport width (default: 744)
 *   --scale=<num>      Device scale factor / DPR (default: 2)
 *   --query=<qs>       Query string appended to file:// URL (default: export=1)
 *
 * Environment:
 *   CHROME_PATH        Optional override path to Chrome/Chromium executable
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

function parseArgs(argv) {
  const positional = [];
  const opts = {
    selector: null,
    width: 744,
    scale: 2,
    query: 'export=1',
  };
  for (const arg of argv) {
    if (arg === '--help' || arg === '-h') {
      console.log(`Usage: node render_png.mjs <input.html> [output.png] [--selector=CSS] [--width=744] [--scale=2] [--query=export=1]`);
      process.exit(0);
    } else if (arg.startsWith('--selector=')) {
      opts.selector = arg.slice('--selector='.length);
    } else if (arg.startsWith('--width=')) {
      opts.width = Number(arg.slice('--width='.length));
    } else if (arg.startsWith('--scale=')) {
      opts.scale = Number(arg.slice('--scale='.length));
    } else if (arg.startsWith('--query=')) {
      opts.query = arg.slice('--query='.length).replace(/^\?/, '');
    } else {
      positional.push(arg);
    }
  }
  if (positional.length === 0) {
    console.error('Error: missing <input.html> path. Use --help for usage.');
    process.exit(1);
  }
  const inputPath = path.resolve(positional[0]);
  const outputPath = path.resolve(positional[1] || inputPath.replace(/\.html?$/i, '.png'));
  return { inputPath, outputPath, ...opts };
}

function findChrome() {
  const envPath = process.env.CHROME_PATH;
  if (envPath && fs.existsSync(envPath)) return envPath;

  const candidates = {
    darwin: [
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
      '/Applications/Chromium.app/Contents/MacOS/Chromium',
      '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
      '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    ],
    linux: [
      '/usr/bin/google-chrome',
      '/usr/bin/google-chrome-stable',
      '/usr/bin/chromium',
      '/usr/bin/chromium-browser',
      '/snap/bin/chromium',
    ],
    win32: [
      'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
      'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
      'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    ],
  }[process.platform] || [];

  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  throw new Error('Chrome/Chromium binary not found. Set CHROME_PATH=/path/to/chrome.');
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new globalThis.WebSocket(wsUrl);
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();
    this.openPromise = new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve, { once: true });
      this.ws.addEventListener('error', (err) => reject(err?.error || new Error('WebSocket error')), { once: true });
    });
    this.ws.addEventListener('message', (event) => {
      const msg = JSON.parse(String(event.data));
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(`${msg.error.message} (${msg.error.code})`));
        else resolve(msg.result);
      } else if (msg.method && this.listeners.has(msg.method)) {
        for (const fn of this.listeners.get(msg.method)) fn(msg.params);
      }
    });
  }

  async ready() {
    await this.openPromise;
  }

  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }

  once(method, timeoutMs = 15000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        remove();
        reject(new Error(`Timed out waiting for CDP event ${method}`));
      }, timeoutMs);
      const handler = (params) => {
        clearTimeout(timer);
        remove();
        resolve(params);
      };
      const remove = () => {
        const arr = this.listeners.get(method) || [];
        this.listeners.set(method, arr.filter((fn) => fn !== handler));
      };
      const arr = this.listeners.get(method) || [];
      arr.push(handler);
      this.listeners.set(method, arr);
    });
  }

  close() {
    try {
      this.ws.close();
    } catch {}
  }
}

async function launchChrome(chromePath, userDataDir) {
  const proc = spawn(
    chromePath,
    [
      '--headless=new',
      '--remote-debugging-port=0',
      `--user-data-dir=${userDataDir}`,
      '--no-first-run',
      '--no-default-browser-check',
      '--disable-gpu',
      '--disable-dev-shm-usage',
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--hide-scrollbars',
      '--allow-file-access-from-files',
      'about:blank',
    ],
    { stdio: ['ignore', 'ignore', 'pipe'] }
  );

  const wsEndpoint = await new Promise((resolve, reject) => {
    let stderr = '';
    const timer = setTimeout(() => reject(new Error(`Chrome failed to start in time. stderr:\n${stderr}`)), 15000);
    proc.stderr.setEncoding('utf8');
    proc.stderr.on('data', (chunk) => {
      stderr += chunk;
      const m = stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (m) {
        clearTimeout(timer);
        resolve(m[1]);
      }
    });
    proc.once('exit', (code) => {
      clearTimeout(timer);
      reject(new Error(`Chrome exited prematurely with code ${code}. stderr:\n${stderr}`));
    });
  });

  return { proc, wsEndpoint };
}

async function run() {
  if (typeof globalThis.WebSocket !== 'function') {
    throw new Error('Node.js 22+ is required (for built-in WebSocket). Current version: ' + process.version);
  }

  const opts = parseArgs(process.argv.slice(2));
  if (!fs.existsSync(opts.inputPath)) {
    throw new Error(`Input HTML not found: ${opts.inputPath}`);
  }

  const chromePath = findChrome();
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'editorial-cdp-'));
  const { proc, wsEndpoint } = await launchChrome(chromePath, userDataDir);
  const port = new URL(wsEndpoint).port;

  let client;
  try {
    // Open a clean page target
    const targetRes = await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' });
    if (!targetRes.ok) throw new Error(`Failed to open CDP page target: HTTP ${targetRes.status}`);
    const target = await targetRes.json();

    client = new CDPClient(target.webSocketDebuggerUrl);
    await client.ready();
    await client.send('Page.enable');
    await client.send('Runtime.enable');

    await client.send('Emulation.setDeviceMetricsOverride', {
      width: opts.width,
      height: 1200,
      deviceScaleFactor: opts.scale,
      mobile: false,
    });

    const fileUrl = pathToFileURL(opts.inputPath).href + (opts.query ? `?${opts.query}` : '');
    const loadPromise = client.once('Page.loadEventFired', 20000);
    await client.send('Page.navigate', { url: fileUrl });
    await loadPromise;

    // Wait for fonts and all visible images
    const waitRes = await client.send('Runtime.evaluate', {
      awaitPromise: true,
      returnByValue: true,
      expression: `(async () => {
        if (document.fonts && document.fonts.ready) await document.fonts.ready;
        const imgs = Array.from(document.querySelectorAll('img')).filter((img) => {
          const st = getComputedStyle(img);
          const hiddenParent = img.closest('.hidden-export');
          return !hiddenParent && st.display !== 'none' && st.visibility !== 'hidden';
        });
        await Promise.all(imgs.map((img) => {
          if (img.complete && img.naturalWidth > 0) return Promise.resolve();
          return new Promise((resolve, reject) => {
            img.addEventListener('load', resolve, { once: true });
            img.addEventListener('error', () => reject(new Error('Image failed: ' + img.src)), { once: true });
          });
        }));
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        return { imgCount: imgs.length };
      })()`,
    });
    if (waitRes.exceptionDetails) {
      throw new Error(`Asset wait error: ${waitRes.exceptionDetails.exception?.description || waitRes.exceptionDetails.text}`);
    }

    // Measure target element rect
    const selJson = JSON.stringify(opts.selector);
    const rectRes = await client.send('Runtime.evaluate', {
      returnByValue: true,
      expression: `(() => {
        const requested = ${selJson};
        let el = requested ? document.querySelector(requested) : document.querySelector('.canvas');
        if (!el && !requested) {
          el = Array.from(document.querySelectorAll('.archive-card')).find((c) => !c.closest('.hidden-export'));
        }
        if (!el) throw new Error('Target card element not found: ' + (requested || '.canvas or visible .archive-card'));
        const r = el.getBoundingClientRect();
        return { x: r.x, y: r.y, width: r.width, height: r.height };
      })()`,
    });
    if (rectRes.exceptionDetails) {
      throw new Error(`Element measure error: ${rectRes.exceptionDetails.exception?.description || rectRes.exceptionDetails.text}`);
    }
    const rect = rectRes.result.value;
    const cssW = Math.ceil(rect.width);
    const cssH = Math.ceil(rect.height);

    // Resize viewport cleanly around target element and settle layout
    await client.send('Emulation.setDeviceMetricsOverride', {
      width: Math.max(opts.width, Math.ceil(rect.x + rect.width)),
      height: Math.ceil(rect.y + rect.height),
      deviceScaleFactor: opts.scale,
      mobile: false,
    });
    await client.send('Runtime.evaluate', {
      awaitPromise: true,
      expression: `new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))`,
    });

    // Re-measure after resize for pixel-accurate clip
    const rect2Res = await client.send('Runtime.evaluate', {
      returnByValue: true,
      expression: `(() => {
        const requested = ${selJson};
        let el = requested ? document.querySelector(requested) : document.querySelector('.canvas');
        if (!el && !requested) {
          el = Array.from(document.querySelectorAll('.archive-card')).find((c) => !c.closest('.hidden-export'));
        }
        const r = el.getBoundingClientRect();
        return { x: Math.max(0, r.x), y: Math.max(0, r.y), width: r.width, height: r.height };
      })()`,
    });
    const finalRect = rect2Res.result.value;

    const shot = await client.send('Page.captureScreenshot', {
      format: 'png',
      fromSurface: true,
      clip: {
        x: finalRect.x,
        y: finalRect.y,
        width: finalRect.width,
        height: finalRect.height,
        scale: 1,
      },
    });

    fs.mkdirSync(path.dirname(opts.outputPath), { recursive: true });
    fs.writeFileSync(opts.outputPath, Buffer.from(shot.data, 'base64'));
    console.log(`Rendered: ${opts.outputPath}`);
    console.log(`CSS size: ${cssW}x${cssH} (ratio 1:${(cssH / cssW).toFixed(2)})`);
    console.log(`PNG size: ${Math.round(finalRect.width * opts.scale)}x${Math.round(finalRect.height * opts.scale)} (${opts.scale}x)`);
  } finally {
    if (client) client.close();
    proc.kill('SIGTERM');
    await new Promise((r) => {
      proc.once('exit', r);
      setTimeout(r, 1500);
    });
    fs.rmSync(userDataDir, { recursive: true, force: true });
  }
}

run().catch((err) => {
  console.error(err.message || err);
  process.exit(1);
});
