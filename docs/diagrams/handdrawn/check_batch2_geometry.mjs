#!/usr/bin/env node
// check_batch2_geometry.mjs — geometric validation for batch-2 doodle figures.
//
// For each figure HTML it replays render.mjs's layout selection (LR
// transposition + compact retry) via FlowLayout.layoutFlow, then checks:
//   1. no two node rects overlap;
//   2. no edge segment passes through a node rect interior (segments may
//      touch their own source/target box only at the endpoint);
//   3. every node rect and edge point lies inside the 900-wide canvas;
//   4. final height <= 1300.
// Sequence diagrams have no layoutFlow: they are checked only for a
// successful renderFigure + height <= 1300.
//
// Usage (from docs/diagrams/handdrawn/):
//   node check_batch2_geometry.mjs --all
//   node check_batch2_geometry.mjs figures-batch2/mermaid/capstone-2.html ...
// Exit code 0 = clean, 1 = violations found (JSON report on stdout).
import { readdirSync, writeFileSync } from 'node:fs';
import { join, dirname, basename, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const puppeteer = require('puppeteer-core');

const HAND = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HAND, '..', '..', '..');
const CHROME_PATH =
  process.env.CHROME_PATH ||
  '/home/hatch/.cache/puppeteer/chrome/linux-158.0.8127.88/chrome-linux64/chrome';

const args = process.argv.slice(2);
let files;
if (args.includes('--all')) {
  files = [];
  for (const sub of ['figures-batch2/mermaid', 'figures-batch2/localized']) {
    for (const f of readdirSync(join(HAND, sub)).filter((x) => x.endsWith('.html'))) {
      files.push(join(HAND, sub, f));
    }
  }
} else {
  files = args.map((a) => resolve(a));
}
if (!files.length) {
  console.error('usage: node check_batch2_geometry.mjs --all | <figure.html> ...');
  process.exit(2);
}

// Geometry checks run inside the page (they need layoutFlow + fonts).
const CHECK_FN = `(() => {
  function xy(L, a, b) { return L.horizontal ? [a, b] : [b, a]; }
  function wh(L, aw, bw) { return L.horizontal ? [aw, bw] : [bw, aw]; }
  function checkFlow(graph) {
    const v = [];
    const { L, H } = FlowLayout.pickLayout(graph, graph.locales || ['en']);
    if (H > 1300) v.push({ type: 'height', detail: 'height ' + H + ' > 1300' });
    // Node rects in (x, y).
    const rects = {};
    for (const [id, r] of Object.entries(L.placed)) {
      const [x, y] = xy(L, r.a, r.b);
      const [w, h] = wh(L, r.aw, r.bw);
      rects[id] = { x, y, w, h, x1: x + w, y1: y + h };
      if (x < -0.5 || y < -0.5 || x + w > 900.5 || y + h > H + 0.5) {
        v.push({ type: 'bounds', detail: id + ' rect outside canvas' });
      }
    }
    const ids = Object.keys(rects);
    for (let i = 0; i < ids.length; i++) {
      for (let j = i + 1; j < ids.length; j++) {
        const A = rects[ids[i]], B = rects[ids[j]];
        if (A.x < B.x1 - 1 && B.x < A.x1 - 1 && A.y < B.y1 - 1 && B.y < A.y1 - 1) {
          v.push({ type: 'node-overlap', detail: ids[i] + ' overlaps ' + ids[j] });
        }
      }
    }
    // Edge segments vs node rects (rects shrunk by 1px: touching an edge
    // is fine, passing through the interior is not). A segment may touch
    // its own source rect (first segment) or target rect (last segment)
    // at the shared endpoint.
    const segHits = (x1, y1, x2, y2, R) => {
      const sx = R.x + 1, sy = R.y + 1, ex = R.x1 - 1, ey = R.y1 - 1;
      if (y1 === y2) { // horizontal
        if (y1 <= sy || y1 >= ey) return false;
        return Math.max(x1, x2) > sx && Math.min(x1, x2) < ex;
      }
      if (x1 <= sx || x1 >= ex) return false;
      return Math.max(y1, y2) > sy && Math.min(y1, y2) < ey;
    };
    const edges = graph.edges || [];
    L.routed.forEach((r, ei) => {
      const e = edges[ei] || {};
      const pts = r.pts.map(([a, b]) => xy(L, a, b));
      for (let s = 0; s + 1 < pts.length; s++) {
        const [x1, y1] = pts[s], [x2, y2] = pts[s + 1];
        if (x1 < -0.5 || x1 > 900.5 || y1 < -0.5 || y1 > H + 0.5) {
          v.push({ type: 'bounds', detail: 'edge ' + ei + ' point outside canvas' });
          break;
        }
        for (const id of ids) {
          if (s === 0 && id === e.a) continue;
          if (s === pts.length - 2 && id === e.b) continue;
          if (segHits(x1, y1, x2, y2, rects[id])) {
            v.push({ type: 'edge-through-node', detail: 'edge ' + ei + ' (' + (e.a || '?') + '->' + (e.b || '?') + ') segment ' + s + ' crosses ' + id });
            break;
          }
        }
      }
    });
    // Edge-label boxes (placed exactly as drawFlow places them): inside the
    // canvas, and not on top of a node box.
    const locales = graph.locales || ['en'];
    for (const loc of locales) {
      const labels = FlowLayout.placeEdgeLabels(L, loc);
      for (const lb of labels) {
        const x0 = lb.anchor === 'middle' ? lb.x - lb.w / 2 : lb.anchor === 'start' ? lb.x : lb.x - lb.w;
        const x1 = lb.anchor === 'middle' ? lb.x + lb.w / 2 : lb.anchor === 'start' ? lb.x + lb.w : lb.x;
        const y0 = lb.y - 18, y1 = lb.y + (lb.lines.length - 1) * 22 + 4;
        if (x0 < -0.5 || x1 > 900.5 || y0 < -0.5 || y1 > H + 0.5) {
          v.push({ type: 'label-bounds', detail: loc + ' label "' + lb.lines.join(' / ') + '" box [' + Math.round(x0) + ',' + Math.round(y0) + ']-[' + Math.round(x1) + ',' + Math.round(y1) + '] outside canvas' });
        }
        for (const id of ids) {
          const R = rects[id];
          if (x0 < R.x1 - 1 && R.x < x1 - 1 && y0 < R.y1 - 1 && R.y < y1 - 1) {
            v.push({ type: 'label-on-node', detail: loc + ' label "' + lb.lines.join(' / ') + '" overlaps node ' + id });
            break;
          }
        }
      }
    }
    return { height: H, violations: v };
  }
  return (graph) => {
    if (graph.kind === 'sequence') {
      try {
        const out = FlowLayout.drawSequence(window.Doodle, window.Doodle.Rng(graph.id), graph, 'en');
        const v = out.height > 1300 ? [{ type: 'height', detail: 'height ' + out.height + ' > 1300' }] : [];
        for (const lb of out.labels || []) {
          if (lb.x0 < -0.5 || lb.x1 > 900.5 || lb.y0 < -0.5 || lb.y1 > out.height + 0.5) {
            v.push({ type: 'label-bounds', detail: 'sequence label "' + lb.text + '" box [' + Math.round(lb.x0) + ',' + Math.round(lb.y0) + ']-[' + Math.round(lb.x1) + ',' + Math.round(lb.y1) + '] outside canvas' });
          }
        }
        return { height: out.height, violations: v };
      } catch (err) {
        return { height: null, violations: [{ type: 'sequence', detail: String(err && err.message || err) }] };
      }
    }
    return checkFlow(graph);
  };
})()`;

const browser = await puppeteer.launch({
  executablePath: CHROME_PATH,
  headless: 'new',
  timeout: 120000,
  protocolTimeout: 120000,
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
});
const report = {};
try {
  for (const f of files) {
    const id = basename(f, '.html');
    const page = await browser.newPage();
    await page.setViewport({ width: 1000, height: 900 });
    try {
      await page.goto('file://' + resolve(f), { waitUntil: 'load' });
      const r = await page.evaluate((fnSrc) => {
        const fn = eval(fnSrc); // eslint-disable-line no-eval
        return fn(GRAPH);
      }, CHECK_FN);
      report[id] = r;
      if (r.violations.length) {
        console.log(`${id}: ${r.violations.length} violation(s) (h=${r.height})`);
        for (const viol of r.violations) console.log(`   - [${viol.type}] ${viol.detail}`);
      }
    } catch (err) {
      report[id] = { height: null, violations: [{ type: 'error', detail: String(err && err.message || err) }] };
      console.log(`${id}: ERROR ${report[id].violations[0].detail}`);
    } finally {
      await page.close();
    }
  }
} finally {
  await browser.close();
}
const bad = Object.entries(report).filter(([, r]) => r.violations.length);
console.log(`\nchecked ${Object.keys(report).length} figures, ${bad.length} with violations`);
writeFileSync(join(HAND, 'batch2-geometry-report.json'), JSON.stringify(report, null, 1));
process.exit(bad.length ? 1 : 0);
