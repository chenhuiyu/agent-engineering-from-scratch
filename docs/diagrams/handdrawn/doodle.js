// doodle.js — hand-drawn figure helpers for Agent Engineering (HTML pipeline).
//
// Style: badbotAI / Xiaohongshu hand-drawn explainer, as in the two reference
// images the user sent (RSI "three parts"; auto vs recursive optimization).
// Ported 1:1 from ~/workspace/your_files/handdrawn-samples/build_handdrawn.py
// (the approved samples) so HTML-authored figures match the approved look:
// white background, thick black wobbly strokes (7-10px), round caps/joins,
// large bold type, one restrained semantic accent per role, everything else
// black and white. No bright blue anywhere (#0A84FF / #007AFF forbidden).
//
// Each figure is an HTML file that loads this script and defines
//   draw(locale) -> { svg, width, height }   (locale: 'en' | 'zh-CN')
// render.mjs loads the HTML in headless Chromium, extracts the SVG for both
// locales, unifies the height, writes the .svg files and PNG proofs.
//
// The emitted SVG uses only: path, circle, ellipse, rect, line, text
// (all inside one <g>), title + desc, viewBox 900 x H. This is what the
// updated scripts/check_visuals.py enforces.

const INK = '#111111';
const PAPER = '#FFFFFF';
const PANEL = '#DCE9FF'; // light-blue contrast panels, as in ref 2
const MODEL = '#7043B8';
const TOOL = '#245FBB'; // deep blue, NOT bright blue
const STATE = '#087C78';
const SUCCESS = '#177245';
const FAILURE = '#B4233A';
const BUDGET = '#9A5707';
const STEEL = '#6E8FB8';
const MUTED = '#536579';
const FAINT = '#8A94A6';

const FONT = 'Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif';

// Seeded RNG (mulberry32). One RNG per figure: new Rng(seedString).
function Rng(seedStr) {
  let h = 2166136261;
  for (let i = 0; i < seedStr.length; i++) {
    h ^= seedStr.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  let s = h >>> 0;
  const next = () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return { uniform: (a, b) => a + (b - a) * next() };
}

const fmt = (n) => (Math.round(n * 10) / 10).toFixed(1);
const esc = (s) =>
  String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function linePts(x1, y1, x2, y2, n) {
  const pts = [];
  for (let i = 0; i <= n; i++) pts.push([x1 + ((x2 - x1) * i) / n, y1 + ((y2 - y1) * i) / n]);
  return pts;
}

// Wobbly straight line as path data. Endpoints stay fixed.
function wline(R, x1, y1, x2, y2, amp = 2.5, n = 6) {
  const pts = linePts(x1, y1, x2, y2, n);
  const dx = x2 - x1, dy = y2 - y1;
  const L = Math.hypot(dx, dy) || 1;
  const nx = -dy / L, ny = dx / L;
  const out = pts.map(([x, y], i) => {
    if (i === 0 || i === pts.length - 1) return [x, y];
    const j = R.uniform(-amp, amp);
    return [x + nx * j, y + ny * j];
  });
  return 'M' + out.map(([x, y]) => `${fmt(x)} ${fmt(y)}`).join(' L');
}

function wrect(R, x, y, w, h, r = 16, amp = 2.0) {
  const j = () => R.uniform(-amp, amp);
  return (
    `M ${fmt(x + r)} ${fmt(y + j())} ` +
    `L ${fmt(x + w - r)} ${fmt(y + j())} ` +
    `Q ${fmt(x + w)} ${fmt(y)} ${fmt(x + w)} ${fmt(y + r)} ` +
    `L ${fmt(x + w + j())} ${fmt(y + h - r)} ` +
    `Q ${fmt(x + w)} ${fmt(y + h)} ${fmt(x + w - r)} ${fmt(y + h)} ` +
    `L ${fmt(x + r)} ${fmt(y + h + j())} ` +
    `Q ${fmt(x)} ${fmt(y + h)} ${fmt(x)} ${fmt(y + h - r)} ` +
    `L ${fmt(x + j())} ${fmt(y + r)} ` +
    `Q ${fmt(x)} ${fmt(y)} ${fmt(x + r)} ${fmt(y)} Z`
  );
}

function wcircle(R, cx, cy, r, amp = 3.0, n = 12) {
  const pts = [];
  for (let i = 0; i < n; i++) {
    const a = (2 * Math.PI * i) / n;
    const rr = r + R.uniform(-amp, amp);
    pts.push([cx + rr * Math.cos(a), cy + rr * Math.sin(a)]);
  }
  return 'M' + pts.map(([x, y]) => `${fmt(x)} ${fmt(y)}`).join(' L') + ' Z';
}

function path(d, { fill = 'none', stroke = INK, sw = 7 } = {}) {
  const s = stroke ? ` stroke="${stroke}" stroke-width="${sw}"` : '';
  return `<path d="${d}" fill="${fill}"${s}/>`;
}

// Wobbly shaft + filled arrowhead.
function arrow(R, x1, y1, x2, y2, { color = INK, sw = 7, head = 26, amp = 2.0 } = {}) {
  const shaft = wline(R, x1, y1, x2, y2, amp);
  const ang = Math.atan2(y2 - y1, x2 - x1);
  const bx = x2 - head * Math.cos(ang), by = y2 - head * Math.sin(ang);
  const px = -Math.sin(ang), py = Math.cos(ang);
  const hw = head * 0.42;
  const p1 = [bx + px * hw, by + py * hw];
  const p2 = [bx - px * hw, by - py * hw];
  const headPath = `M ${fmt(x2)} ${fmt(y2)} L ${fmt(p1[0])} ${fmt(p1[1])} L ${fmt(p2[0])} ${fmt(p2[1])} Z`;
  return path(shaft, { stroke: color, sw }) + `<path d="${headPath}" fill="${color}"/>`;
}

// Chunky small arrow pointing right, like the blue arrows in ref 1.
function miniArrow(R, x, y, color, scale = 1.0) {
  const pts = [[0, -10], [24, -10], [24, -18], [46, 0], [24, 18], [24, 10], [0, 10]].map(
    ([px, py]) => [x + px * scale + R.uniform(-1.5, 1.5), y + py * scale + R.uniform(-1.5, 1.5)],
  );
  const d = 'M' + pts.map(([px, py]) => `${fmt(px)} ${fmt(py)}`).join(' L') + ' Z';
  return `<path d="${d}" fill="${color}"/>`;
}

// Archimedean spiral with an arrowhead at the outer end.
function spiral(R, cx, cy, rMax, { turns = 2.0, color = SUCCESS, sw = 9 } = {}) {
  const steps = 70;
  const pts = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const a = (-90 * Math.PI) / 180 + turns * 2 * Math.PI * t;
    const r = rMax * (0.15 + 0.85 * t);
    pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
  }
  const d = 'M' + pts.map(([x, y]) => `${fmt(x)} ${fmt(y)}`).join(' L');
  const [x1, y1] = pts[pts.length - 3];
  const [x2, y2] = pts[pts.length - 1];
  const ang = Math.atan2(y2 - y1, x2 - x1);
  const head = 30;
  const bx = x2 - head * Math.cos(ang), by = y2 - head * Math.sin(ang);
  const px = -Math.sin(ang), py = Math.cos(ang);
  const hw = head * 0.42;
  const p1 = [bx + px * hw, by + py * hw];
  const p2 = [bx - px * hw, by - py * hw];
  const headPath = `M ${fmt(x2)} ${fmt(y2)} L ${fmt(p1[0])} ${fmt(p1[1])} L ${fmt(p2[0])} ${fmt(p2[1])} Z`;
  return path(d, { stroke: color, sw }) + `<path d="${headPath}" fill="${color}"/>`;
}

// Hand-drawn isometric cube, thick outline.
function cube(R, cx, cy, s, color, sw = 8) {
  const T = [cx, cy - 0.62 * s];
  const L = [cx - 0.55 * s, cy - 0.28 * s];
  const Rr = [cx + 0.55 * s, cy - 0.28 * s];
  const C = [cx, cy + 0.05 * s];
  const BL = [cx - 0.55 * s, cy + 0.38 * s];
  const BR = [cx + 0.55 * s, cy + 0.38 * s];
  const B = [cx, cy + 0.72 * s];
  const outline = [T, Rr, BR, B, BL, L];
  const dOut = 'M' + outline.map(([x, y]) => `${fmt(x)} ${fmt(y)}`).join(' L') + ' Z';
  const inner = [[L, C], [Rr, C], [C, B]]
    .map(([a, b]) => path(wline(R, a[0], a[1], b[0], b[1], 2.0), { stroke: color, sw }))
    .join('');
  return path(dOut, { stroke: color, sw }) + inner;
}

// Stick figure, ref-2 grammar: round head, dot eyes, small body, tie.
function stick(R, cx, headCy, r, { expr = 'surprised', tie = INK } = {}) {
  const parts = [path(wcircle(R, cx, headCy, r, 2.5), { stroke: INK, sw: 9 })];
  if (expr === 'surprised') {
    for (const dx of [-28, 0, 28]) {
      parts.push(path(wline(R, cx + dx - 8, headCy - r - 2, cx + dx + 8, headCy - r - 22, 1.5), { stroke: INK, sw: 8 }));
    }
    for (const dx of [-26, 26]) {
      parts.push(`<circle cx="${cx + dx}" cy="${headCy - 8}" r="7" fill="${INK}"/>`);
    }
    parts.push(`<ellipse cx="${cx}" cy="${headCy + 34}" rx="13" ry="17" fill="none" stroke="${INK}" stroke-width="7"/>`);
  } else {
    parts.push(path(wline(R, cx + 8, headCy - r - 4, cx + 34, headCy - r - 26, 1.5), { stroke: INK, sw: 8 }));
    for (const dx of [-26, 26]) {
      parts.push(`<circle cx="${cx + dx}" cy="${headCy - 2}" r="8" fill="${INK}"/>`);
      parts.push(path(wline(R, cx + dx - 16, headCy - 22, cx + dx + 16, headCy - 26, 1.0), { stroke: INK, sw: 6 }));
    }
    parts.push(path(wline(R, cx - 16, headCy + 34, cx + 16, headCy + 34, 1.0), { stroke: INK, sw: 7 }));
  }
  const by0 = headCy + r, by1 = headCy + r + 62;
  parts.push(path(wline(R, cx, by0, cx, by1, 2.0), { stroke: INK, sw: 9 }));
  for (const sgn of [-1, 1]) {
    parts.push(path(wline(R, cx, by0 + 18, cx + sgn * 62, by0 + 40, 2.0), { stroke: INK, sw: 8 }));
    parts.push(`<circle cx="${cx + sgn * 66}" cy="${by0 + 42}" r="9" fill="${INK}"/>`);
  }
  parts.push(
    `<path d="M ${cx - 11} ${by0 + 8} L ${cx + 11} ${by0 + 8} L ${cx + 5} ${by0 + 46} L ${cx} ${by0 + 56} L ${cx - 5} ${by0 + 46} Z" fill="${tie}"/>`,
  );
  return parts.join('');
}

// Rounded-square face, ref-1 brain: closed-eye arcs + small mouth.
function brainFace(R, cx, cy, s, mood = 'calm') {
  const half = s / 2;
  const parts = [path(wrect(R, cx - half, cy - half, s, s, 18, 2.5), { stroke: INK, sw: 10 })];
  if (mood === 'calm') {
    for (const dx of [-22, 22]) {
      parts.push(`<path d="M ${cx + dx - 14} ${cy - 12} Q ${cx + dx} ${cy + 2} ${cx + dx + 14} ${cy - 12}" fill="none" stroke="${INK}" stroke-width="7"/>`);
    }
    parts.push(`<path d="M ${cx - 14} ${cy + 24} Q ${cx} ${cy + 34} ${cx + 14} ${cy + 24}" fill="none" stroke="${INK}" stroke-width="7"/>`);
  } else {
    for (const dx of [-22, 22]) {
      parts.push(`<circle cx="${cx + dx}" cy="${cy - 10}" r="7" fill="${INK}"/>`);
    }
    parts.push(`<path d="M ${cx - 18} ${cy + 16} Q ${cx} ${cy + 38} ${cx + 18} ${cy + 16}" fill="none" stroke="${INK}" stroke-width="7"/>`);
  }
  return parts.join('');
}

function notepad(R, cx, cy, s) {
  const parts = [path(wrect(R, cx - s / 2, cy - s / 2, s, s * 1.05, 10, 2.0), { stroke: INK, sw: 8 })];
  for (const dy of [-22, 2, 26]) {
    parts.push(path(wline(R, cx - s / 2 + 16, cy + dy, cx + s / 2 - 16, cy + dy, 1.5), { stroke: INK, sw: 6 }));
  }
  return parts.join('');
}

function checkMark(R, cx, cy, s, color = SUCCESS, sw = 10) {
  const d = `M ${fmt(cx - s * 0.45)} ${fmt(cy)} L ${fmt(cx - s * 0.08)} ${fmt(cy + s * 0.35)} L ${fmt(cx + s * 0.5)} ${fmt(cy - s * 0.4)}`;
  return path(d, { stroke: color, sw }) + path(wcircle(R, cx, cy, s * 0.62, 2.5), { stroke: INK, sw: 8 });
}

function crossMark(R, cx, cy, s, color = FAILURE, sw = 10) {
  const a = s * 0.4;
  return (
    path(wline(R, cx - a, cy - a, cx + a, cy + a, 1.5), { stroke: color, sw }) +
    path(wline(R, cx + a, cy - a, cx - a, cy + a, 1.5), { stroke: color, sw })
  );
}

function clock(R, cx, cy, r, color = BUDGET, sw = 8) {
  return (
    path(wcircle(R, cx, cy, r, 2.5), { stroke: color, sw }) +
    path(wline(R, cx, cy, cx, cy - r * 0.55, 1.0), { stroke: color, sw }) +
    path(wline(R, cx, cy, cx + r * 0.45, cy + r * 0.2, 1.0), { stroke: color, sw })
  );
}

// Text element. fatten=true adds a same-colour stroke to fake extra-bold
// (only Noto Sans CJK Regular + Bold exist on this machine).
function T(x, y, s, size, { weight = 400, fill = INK, anchor = 'start', fatten = false } = {}) {
  let a = `x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${fill}"`;
  if (anchor !== 'start') a += ` text-anchor="${anchor}"`;
  if (fatten) a += ` paint-order="stroke" stroke="${fill}" stroke-width="1.1" stroke-linejoin="round"`;
  return `<text ${a}>${esc(s)}</text>`;
}

// --- Chart helpers -------------------------------------------------------
// Data curves stay EXACT (no jitter on data points — only the axes wobble).
// values: array of [x, y] pixel points already scaled by the caller.
// endLabel: {x, y, text, color, size} drawn next to the last point.
function curveLine(pts, { color = INK, sw = 7 } = {}) {
  const d = 'M' + pts.map(([x, y]) => `${fmt(x)} ${fmt(y)}`).join(' L');
  return path(d, { stroke: color, sw });
}

// Wobbly axes: x-axis from (x0,y0) to (x1,y0), y-axis from (x0,y0) to (x0,y1).
// ticks: [{x, label}] on x, [{y, label}] on y; labels drawn in MUTED 20px.
function axes(R, x0, y0, x1, y1, { xticks = [], yticks = [], color = INK, sw = 6 } = {}) {
  const parts = [
    path(wline(R, x0, y0, x1, y0, 2.0), { stroke: color, sw }),
    path(wline(R, x0, y0, x0, y1, 2.0), { stroke: color, sw }),
  ];
  for (const t of xticks) {
    parts.push(path(wline(R, t.x, y0, t.x, y0 + 10, 1.0), { stroke: color, sw: 5 }));
    parts.push(T(t.x, y0 + 34, t.label, 20, { fill: MUTED, anchor: 'middle' }));
  }
  for (const t of yticks) {
    parts.push(path(wline(R, x0 - 10, t.y, x0, t.y, 1.0), { stroke: color, sw: 5 }));
    parts.push(T(x0 - 16, t.y + 7, t.label, 20, { fill: MUTED, anchor: 'end' }));
  }
  return parts.join('');
}

function svgDoc(w, h, title, desc, body) {
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" role="img" aria-labelledby="title desc">` +
    `<title id="title">${esc(title)}</title><desc id="desc">${esc(desc)}</desc>` +
    `<rect width="${w}" height="${h}" fill="${PAPER}"/>` +
    `<g font-family="${FONT}" stroke-linecap="round" stroke-linejoin="round">${body}</g></svg>`
  );
}

// Classic-script namespace (figures load this via <script src>, not modules).
if (typeof window !== 'undefined') {
  window.Doodle = {
    INK, PAPER, PANEL, MODEL, TOOL, STATE, SUCCESS, FAILURE, BUDGET,
    STEEL, MUTED, FAINT, FONT, Rng, wline, wrect, wcircle, path, arrow,
    miniArrow, spiral, cube, stick, brainFace, notepad, checkMark,
    crossMark, clock, T, curveLine, axes, svgDoc,
  };
}
