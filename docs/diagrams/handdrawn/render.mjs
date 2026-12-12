#!/usr/bin/env node
// render.mjs — render hand-drawn figure HTML files to SVG + PNG proofs.
//
// Usage:
//   node render.mjs figures/06-loop-trace.html [figures/...]
//   node render.mjs --all            (every figures/*.html)
//
//   Batch-2 options (defaults preserve the batch-1 textbook flow):
//   --figures-dir <dir>   HTML sources (default: docs/diagrams/handdrawn/figures)
//   --out <dir>           SVG output dir (default: docs/diagrams/textbook)
//   --locales <list>      comma list, subset of en,zh-CN (default: en,zh-CN)
//   --proofs <dir>        PNG proof dir (default: docs/diagrams/handdrawn/proofs)
//
// For each figure topic <id>.html it produces, per requested locale:
//   <out>/<id>.svg        (EN)
//   <out>/<id>.zh-CN.svg  (Chinese twin, same geometry)
//   <proofs>/<id>.en.png / <id>.zh.png
//
// Rules enforced here (mirrors the updated scripts/check_visuals.py):
//   - viewBox width exactly 900; height unified to max(EN, zh) so the
//     twins have identical geometry; height <= 1300.
//   - title + desc present; all fill/stroke colours in the v2.0 palette;
//   - every text font-size >= 15; every primitive inside the canvas.
// Run from docs/diagrams/handdrawn/ (or pass --root).
import { writeFileSync, mkdirSync, readdirSync, existsSync } from 'node:fs';
import { join, dirname, basename, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const puppeteer = require('puppeteer-core');

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
const HAND = join(ROOT, 'docs', 'diagrams', 'handdrawn');

const rawArgs = process.argv.slice(2);
const OPTS = { '--figures-dir': 1, '--out': 1, '--locales': 1, '--proofs': 1 };
const optVals = {};
const positionals = [];
for (let i = 0; i < rawArgs.length; i++) {
  const a = rawArgs[i];
  if (OPTS[a]) { optVals[a] = rawArgs[++i]; }
  else if (a === '--all') { optVals['--all'] = true; }
  else if (a.startsWith('--')) { throw new Error(`unknown option ${a}`); }
  else { positionals.push(a); }
}
const FIGURES_DIR = resolve(optVals['--figures-dir'] || join(HAND, 'figures'));
const OUT = resolve(optVals['--out'] || join(ROOT, 'docs', 'diagrams', 'textbook'));
const PROOFS = resolve(optVals['--proofs'] || join(HAND, 'proofs'));
const LOCALES = (optVals['--locales'] || 'en,zh-CN')
  .split(',')
  .map((s) => s.trim())
  .filter(Boolean);
for (const l of LOCALES) {
  if (!['en', 'zh-CN'].includes(l)) throw new Error(`unknown locale ${l}`);
}
// CHROME_PATH lets another machine / CI point at its own Chrome build;
// the default is this VM's puppeteer-managed Chrome for Testing.
const CHROME_PATH =
  process.env.CHROME_PATH ||
  '/home/hatch/.cache/puppeteer/chrome/linux-158.0.8127.88/chrome-linux64/chrome';

const PALETTE = new Set([
  '#F2EAFE', '#7043B8', '#E5F0FE', '#245FBB', '#DDF5F1', '#087C78',
  '#E1F4E6', '#177245', '#FCE9EB', '#B4233A', '#FFF0D6', '#9A5707',
  '#18283D', '#536579', '#8292A6', '#DDE4EC', '#FFFFFF', 'none',
  '#111111', '#DCE9FF', '#6E8FB8', '#8A94A6', // v2.0 doodle: ink, panel, steel, faint
]);

function fail(msg) { throw new Error(msg); }

function validateSvg(id, locale, svg) {
  if (!/<title id="title">[^<]+<\/title>/.test(svg)) fail(`${id} ${locale}: missing title`);
  if (!/<desc id="desc">[^<]+<\/desc>/.test(svg)) fail(`${id} ${locale}: missing desc`);
  const vb = svg.match(/viewBox="0 0 (\d+) (\d+)"/);
  if (!vb) fail(`${id} ${locale}: no viewBox`);
  const w = +vb[1], h = +vb[2];
  if (w !== 900) fail(`${id} ${locale}: width ${w} != 900`);
  if (h <= 0 || h > 1300) fail(`${id} ${locale}: height ${h} out of range`);
  for (const m of svg.matchAll(/(?:fill|stroke)="([^"]+)"/g)) {
    if (!PALETTE.has(m[1])) fail(`${id} ${locale}: colour ${m[1]} not in palette`);
  }
  for (const m of svg.matchAll(/<text [^>]*font-size="([\d.]+)"/g)) {
    if (+m[1] < 15) fail(`${id} ${locale}: text smaller than 15px`);
  }
  // Primitives: only path/circle/ellipse/rect/line/text inside <g>.
  const body = svg.split('<g ')[1] || '';
  for (const m of body.matchAll(/<([a-zA-Z]+)[ >]/g)) {
    if (!['path', 'circle', 'ellipse', 'rect', 'line', 'text'].includes(m[1])) {
      fail(`${id} ${locale}: unexpected element <${m[1]}>`);
    }
  }
  return { w, h };
}

function unifyHeight(svg, targetH) {
  return svg
    .replace(/viewBox="0 0 900 \d+"/, `viewBox="0 0 900 ${targetH}"`)
    .replace(/<rect width="900" height="\d+"/, `<rect width="900" height="${targetH}"`);
}

async function renderOne(browser, htmlPath) {
  const id = basename(htmlPath, '.html');
  const page = await browser.newPage();
  await page.setViewport({ width: 1000, height: 900 });
  await page.goto('file://' + resolve(htmlPath), { waitUntil: 'load' });
  const res = {};
  for (const locale of LOCALES) {
    const r = await page.evaluate((loc) => {
      const out = window.__draw(loc);
      document.getElementById('fig').innerHTML = out.svg;
      return out;
    }, locale);
    res[locale] = r;
  }
  const H = Math.max(...Object.values(res).map((r) => r.height));
  const outputs = {};
  for (const locale of LOCALES) {
    let svg = unifyHeight(res[locale].svg, H);
    validateSvg(id, locale, svg);
    const suffix = locale === 'zh-CN' ? '.zh-CN' : '';
    const outPath = join(OUT, `${id}${suffix}.svg`);
    mkdirSync(OUT, { recursive: true });
    writeFileSync(outPath, svg);
    outputs[locale] = outPath;
    // PNG proof of the final file (re-render from the written SVG).
    await page.evaluate((s) => {
      document.getElementById('fig').innerHTML = s;
    }, svg);
    const el = await page.$('#fig svg');
    mkdirSync(PROOFS, { recursive: true });
    await el.screenshot({ path: join(PROOFS, `${id}.${locale === 'zh-CN' ? 'zh' : 'en'}.png`) });
  }
  await page.close();
  console.log(`${id}: ${res[LOCALES[0]].width}x${H} -> ${Object.values(outputs).join(' + ')}`);
}

let files;
if (optVals['--all']) {
  files = readdirSync(FIGURES_DIR).filter((f) => f.endsWith('.html')).map((f) => join(FIGURES_DIR, f));
} else {
  files = positionals.map((a) => resolve(a));
}
if (!files.length) {
  console.error('usage: node render.mjs [--all | figures/<id>.html ...] [--figures-dir D --out D --locales en,zh-CN --proofs D]');
  process.exit(1);
}
for (const f of files) if (!existsSync(f)) fail(`missing file: ${f}`);

const browser = await puppeteer.launch({
  executablePath: CHROME_PATH,
  // headless:'new' (not the default shell) — the default hangs on this VM's
  // Chrome for Testing build; generous timeouts for a slow shared CPU.
  headless: 'new',
  timeout: 120000,
  protocolTimeout: 120000,
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
});
try {
  for (const f of files) await renderOne(browser, f);
} finally {
  await browser.close();
}
console.log('done.');
