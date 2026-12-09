// Tiny shared helper for the dev tools: drives headless Chrome over the DevTools protocol (Node 22+, no dependencies)
// and opens ComfyUI's real editor. Usage: const page = await openComfy({ chrome, comfy, width, height });
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const sleep = ms => new Promise(r => setTimeout(r, ms));

export async function openComfy({ chrome = 'google-chrome', comfy = 'http://127.0.0.1:8188', width = 1920, height = 1080 } = {}) {
  const port = 9333 + Math.floor(Math.random() * 500);
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'santa-chrome-'));
  const proc = spawn(chrome, ['--headless=new', `--remote-debugging-port=${port}`, '--no-sandbox', '--disable-gpu',
    `--user-data-dir=${profile}`, `--window-size=${width},${height}`, 'about:blank'], { stdio: 'ignore' });

  let tabs;
  for (let i = 0; i < 40 && !tabs; i++) {
    await sleep(500);
    try { tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); } catch {}
  }
  if (!tabs) throw new Error('Chrome did not start');
  const ws = new WebSocket(tabs.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise(r => (ws.onopen = r));
  let id = 0; const pending = {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending[m.id]) { pending[m.id](m); delete pending[m.id]; } };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pending[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async expression => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || 'page error');
    return r.result.result.value;
  };
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: +width, height: +height, deviceScaleFactor: 1, mobile: false });

  /** (Re)load the ComfyUI editor and wait until its app object is ready. */
  const load = async () => {
    await send('Page.navigate', { url: comfy });
    for (let i = 0; i < 90; i++) {
      if (await ev('!!(window.app && app.graph && app.canvas && window.LiteGraph)').catch(() => false)) break;
      await sleep(1000);
    }
    await sleep(2500);
  };
  const close = async () => {
    ws.close();
    try { proc.kill(); } catch {}
    await new Promise(r => (proc.exitCode !== null ? r() : proc.once('exit', r)));
    try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }); } catch {}
  };
  await load();
  return { send, ev, load, close };
}
