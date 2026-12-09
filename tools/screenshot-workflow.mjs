#!/usr/bin/env node
// Real screenshot of a workflow in the ComfyUI editor (headless Chrome, Node 22+, no dependencies):
// text boxes, widgets and links included, ComfyUI's own panels hidden.
//   node screenshot-workflow.mjs <workflow.json> <out.png> [chrome] [comfy-url] [width] [height]
import fs from 'node:fs';
import { openComfy } from './cdp.mjs';

const [wfPath, outPath, chrome = 'google-chrome', comfy = 'http://127.0.0.1:8188', W = 2400, H = 1300] = process.argv.slice(2);
const workflow = JSON.parse(fs.readFileSync(wfPath, 'utf8'));
const { send, ev, close } = await openComfy({ chrome, comfy, width: W, height: H });
await ev(`(async () => {
  await app.loadGraphData(${JSON.stringify(workflow)}); await new Promise(r => setTimeout(r, 2500));
  // fit every node and group into the view
  let a = 1e9, b = 1e9, c = -1e9, d = -1e9;
  for (const n of app.graph._nodes) { a = Math.min(a, n.pos[0]); b = Math.min(b, n.pos[1] - 30); c = Math.max(c, n.pos[0] + n.size[0]); d = Math.max(d, n.pos[1] + n.size[1]); }
  for (const g of app.graph._groups) { a = Math.min(a, g.pos[0]); b = Math.min(b, g.pos[1]); c = Math.max(c, g.pos[0] + g.size[0]); d = Math.max(d, g.pos[1] + g.size[1]); }
  app.canvas.show_info = false;
  // fit into the area we keep: 30 px sides, 40 px top (below the 16 px progress bar), 90 px bottom (cropped, holds the zoom controls)
  const cv = app.canvas.canvas, W0 = cv.width - 60, H0 = cv.height - 16 - 40 - 90, sc = Math.min(W0 / (c - a), H0 / (d - b));
  app.canvas.ds.scale = sc;
  app.canvas.ds.offset = [30 / sc - a + (W0 / sc - (c - a)) / 2, 56 / sc - b + (H0 / sc - (d - b)) / 2];
  app.canvas.setDirty(true, true);
  // ComfyUI's own focus mode hides the side bars, tabs, top bar and panels
  await app.extensionManager.command.execute('Workspace.ToggleFocusMode');
  for (const el of document.querySelectorAll('.p-toast-message, [class*="z-toast"] li')) el.style.display = 'none';
  await new Promise(r => setTimeout(r, 1500));
})()`);
const shot = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 16, width: +W, height: +H - 16 - 70, scale: 1 } });
fs.writeFileSync(outPath, Buffer.from(shot.result.data, 'base64'));
console.log('screenshot:', outPath);
await close();
