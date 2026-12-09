#!/usr/bin/env node
// Opens a draft workflow in the real ComfyUI frontend (headless Chrome, no dependencies, Node 22+),
// sets every widget by name, sizes + lays out the nodes, fits the groups, and saves the result.
//   node finalize-workflow.mjs <draft.json> <spec.json> <out.json> <chrome> <comfy-url>
// Called by build-workflow.py; you normally do not run it directly.
import fs from 'node:fs';
import { openComfy } from './cdp.mjs';

const [draftPath, specPath, outPath, chrome, comfy] = process.argv.slice(2);
const draft = JSON.parse(fs.readFileSync(draftPath, 'utf8'));
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const page = await openComfy({ chrome, comfy, width: 1920, height: 1080 });
const evaluate = page.ev;

// Runs inside the ComfyUI page.
const result = await evaluate(`(async () => {
  const draft = ${JSON.stringify(draft)}, spec = ${JSON.stringify(spec)};
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  await app.loadGraphData(draft); await sleep(2000);
  const report = { missingNodeTypes: [], unsetWidgets: [] };
  const byId = i => app.graph.getNodeById(+i);

  // 1. widgets by name (the custom nodes add their own widgets, so positions cannot be trusted)
  for (const [nid, s] of Object.entries(spec.nodes)) {
    const node = byId(nid);
    if (!node) { report.missingNodeTypes.push(nid); continue; }
    for (const [k, v] of Object.entries(s.widgets)) {
      const w = (node.widgets || []).find(w => w.name === k);
      if (w) w.value = v; else report.unsetWidgets.push(node.type + '.' + k);
    }
    for (const w of node.widgets || []) if (w.name === 'control_after_generate') w.value = 'randomize';
  }

  // 2. sizes and layout: columns inside groups, groups placed from the real node sizes
  const GAP = 34, PAD = 32, TOP = 72, GGAP = 90;
  const boxes = {};
  for (const key of spec.groups) {
    const members = Object.entries(spec.nodes).filter(([, s]) => s.grp === key);
    const cols = {};
    for (const [nid, s] of members) {
      const node = byId(nid), cs = node.computeSize();
      node.size = [Math.max(s.size[0], cs[0]), Math.max(s.size[1], cs[1])];
      (cols[s.col] = cols[s.col] || []).push(node);
    }
    boxes[key] = { cols, w: 0, h: 0, colW: {} };
    let w = PAD * 2, h = 0;
    const keys = Object.keys(cols).sort((a, b) => a - b);
    keys.forEach((c, i) => {
      const cw = Math.max(...cols[c].map(n => n.size[0]));
      boxes[key].colW[c] = cw; w += cw + (i ? GAP : 0);
      h = Math.max(h, cols[c].reduce((a, n) => a + n.size[1] + 30 + GAP, 0) - GAP);
    });
    boxes[key].w = w; boxes[key].h = TOP + h + PAD;
  }
  const place = (key, x, y) => {
    const b = boxes[key]; b.x = x; b.y = y;
    let cx = x + PAD;
    for (const c of Object.keys(b.cols).sort((a, b) => a - b)) {
      let cy = y + TOP;
      for (const node of b.cols[c]) { node.pos = [cx, cy + 30]; cy += node.size[1] + 30 + GAP; }
      cx += b.colW[c] + GAP;
    }
  };
  place('prompts', 0, 0);
  place('voice', 0, boxes.prompts.h + GGAP);
  const leftW = Math.max(boxes.prompts.w, boxes.voice.w);
  place('portrait', leftW + GGAP, 0);
  place('video', leftW + GGAP + boxes.portrait.w + GGAP, 0);
  // equal width for the two stacked groups on the left
  boxes.prompts.w = boxes.voice.w = leftW;

  // read-me note fills the free space under the portrait + video groups (graph ends up roughly 16:9)
  const note = byId(spec.note);
  const rowH = Math.max(boxes.portrait.h, boxes.video.h), colH = boxes.prompts.h + GGAP + boxes.voice.h;
  note.pos = [boxes.portrait.x, rowH + GGAP + 30];
  note.size = [boxes.portrait.w + GGAP + boxes.video.w, Math.min(Math.max(colH - rowH - GGAP - 30, 300), 430)];

  // groups follow the boxes (same order as the draft)
  spec.groups.forEach((key, i) => {
    const g = app.graph._groups[i], b = boxes[key];
    g.pos = [b.x, b.y]; g.size = [b.w, b.h];
  });

  // 3. fit the view and export
  let minx = 1e9, miny = 1e9, maxx = -1e9, maxy = -1e9;
  const grow = (x, y, w, h) => { minx = Math.min(minx, x); miny = Math.min(miny, y); maxx = Math.max(maxx, x + w); maxy = Math.max(maxy, y + h); };
  for (const n of app.graph._nodes) grow(n.pos[0], n.pos[1] - 30, n.size[0], n.size[1] + 30);
  for (const key of spec.groups) grow(boxes[key].x, boxes[key].y, boxes[key].w, boxes[key].h);
  // saved view: whole graph visible even with ComfyUI's left bar (70 px) and right panel (480 px) open on a 1920x1080 screen
  const sc = Math.min((1920 - 70 - 480) / (maxx - minx), (1080 - 60 - 40) / (maxy - miny));
  app.canvas.ds.scale = sc;
  app.canvas.ds.offset = [70 / sc - minx, 60 / sc - miny];
  app.canvas.setDirty(true, true);
  await sleep(800);
  const { workflow } = await app.graphToPrompt();
  if (!/^[0-9a-f-]{36}$/.test(workflow.id || '')) workflow.id = crypto.randomUUID();
  workflow.extra = Object.assign(workflow.extra || {}, { ds: { scale: sc, offset: [...app.canvas.ds.offset] } });
  return JSON.stringify({ workflow, report, bbox: [minx, miny, maxx, maxy], scale: sc });
})()`);

const { workflow, report, bbox, scale } = JSON.parse(result);
fs.writeFileSync(outPath, JSON.stringify(workflow, null, 1), 'utf8');
console.log('finalized:', workflow.nodes.length, 'nodes,', workflow.links.length, 'links,', workflow.groups.length, 'groups; view scale', scale.toFixed(2));
if (report.unsetWidgets.length) console.log('WARNING widgets not found:', report.unsetWidgets.join(', '));
if (report.missingNodeTypes.length) console.log('WARNING nodes missing:', report.missingNodeTypes.join(', '));
// Verify: reload the saved file in a fresh page load and check widgets + error toasts.
await page.load();
const check = JSON.parse(await evaluate(`(async () => {
  const wf = ${JSON.stringify(workflow)}, spec = ${JSON.stringify(spec)};
  await app.loadGraphData(wf); await new Promise(r => setTimeout(r, 2500));
  const bad = [];
  for (const [nid, s] of Object.entries(spec.nodes)) {
    const node = app.graph.getNodeById(+nid);
    for (const [k, v] of Object.entries(s.widgets)) {
      const w = (node.widgets || []).find(w => w.name === k);
      if (!w || (w.value !== v && !(typeof v === 'number' && Math.abs(w.value - v) < 1e-6))) bad.push(node.type + '.' + k + '=' + (w ? w.value : 'missing') + ' (want ' + v + ')');
    }
  }
  const toasts = [...document.querySelectorAll('.p-toast-message')].map(t => t.innerText.replace(/\s+/g, ' ')).filter(t => !/Legacy ComfyUI-Manager/.test(t));
  return JSON.stringify({ bad, toasts });
})()`));
if (check.bad.length || check.toasts.length) { console.log('VERIFY FAILED:', JSON.stringify(check)); process.exitCode = 1; }
else console.log('verified: every widget value and no error toasts after reloading the saved file');

await page.close();
