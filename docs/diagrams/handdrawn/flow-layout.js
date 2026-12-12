// flow-layout.js — auto-layout for redrawn legacy diagrams (batch 2).
//
// The batch-1 figures are hand-placed. The 261 legacy topics are too many
// to place by hand, so each figure HTML embeds its parsed graph (nodes,
// edges, bilingual labels) and this module lays it out at render time in
// headless Chromium, where canvas measureText gives exact font metrics.
//
// Layout model (flowcharts):
//   - layered: depth = longest path over non-back edges (DFS back edges
//     become margin-routed feedback arrows, never inflated depths);
//   - one band per depth; nodes inside a band are grid-wrapped into rows
//     so the band fits the 900-wide canvas;
//   - adjacent-band edges route orthogonally through per-gap lanes;
//     skip-layer and feedback edges route via a free margin channel;
//   - LR figures transpose to TD when the horizontal extent would not fit.
// Sequence diagrams get their own simple participant/lifeline layout.
//
// Geometry is identical for both locales: node widths are measured in both
// languages and the max is used, and the RNG is seeded by figure id only.
// Everything is drawn with the Doodle primitives (wobbly strokes, v2.0
// palette); the emitted SVG obeys the same rules as render.mjs enforces.
(function () {
  const FONT = 'Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif';
  const ROLE = {
    m: ['#F2EAFE', '#7043B8'], t: ['#E5F0FE', '#245FBB'], s: ['#DDF5F1', '#087C78'],
    g: ['#E1F4E6', '#177245'], r: ['#FCE9EB', '#B4233A'], b: ['#FFF0D6', '#9A5707'],
  };
  const FAIL_RE = /fail|error|reject|invalid|timeout|forbidden|denied|wrong|bad|missing|empty|skip|violat|exceed|abort|crash|leak/i;
  const OK_RE = /success|valid|ok\b|correct|trusted|clean|pass|allow|accept|done|ready|fresh/i;

  let _ctx = null;
  function measure(text, size, weight) {
    if (!_ctx) _ctx = document.createElement('canvas').getContext('2d');
    _ctx.font = `${weight} ${size}px ${FONT}`;
    return _ctx.measureText(text).width;
  }

  // Greedy word wrap; CJK characters are single-char words. Overlong single
  // tokens (code identifiers) are split mid-token so nothing overflows.
  function wrapLines(text, maxW, size, weight) {
    const out = [];
    for (const seg of String(text).split(/<br\s*\/?>/i)) {
      const tokens = [];
      let buf = '';
      for (const ch of seg) {
        if (/[\u3400-\u9fff\uf900-\ufaff]/.test(ch)) {
          if (buf) { tokens.push(buf); buf = ''; }
          tokens.push(ch);
        } else if (ch === ' ') {
          if (buf) { tokens.push(buf); buf = ''; }
          tokens.push(' ');
        } else buf += ch;
      }
      if (buf) tokens.push(buf);
      let line = '';
      const push = () => { if (line.trim()) out.push(line.trim()); line = ''; };
      for (const tok of tokens) {
        if (tok === ' ') {
          if (line && measure(line + ' ', size, weight) <= maxW) line += ' ';
          continue;
        }
        if (measure(line + tok, size, weight) <= maxW) { line += tok; continue; }
        if (!line.trim()) {
          // Single token wider than maxW: split it by characters.
          let chunk = '';
          for (const ch of tok) {
            if (measure(chunk + ch, size, weight) > maxW && chunk) { out.push(chunk); chunk = ch; }
            else chunk += ch;
          }
          line = chunk;
        } else { push(); line = tok; }
      }
      push();
    }
    return out.length ? out : [''];
  }

  function nodeColor(n) {
    if (n.role && ROLE[n.role]) return { fill: ROLE[n.role][0], stroke: ROLE[n.role][1] };
    if (n.shape === 'diamond') return { fill: '#E5F0FE', stroke: '#245FBB' };
    if (FAIL_RE.test(n.label_en || n.label || '')) return { fill: '#FCE9EB', stroke: '#B4233A' };
    if (OK_RE.test(n.label_en || n.label || '')) return { fill: '#E1F4E6', stroke: '#177245' };
    return { fill: '#FFFFFF', stroke: '#111111' };
  }

  // Node label in the requested locale; label_zh falls back to label_en.
  function nodeLabel(n, locale) {
    if (locale === 'zh-CN' && n.label_zh) return n.label_zh;
    return n.label_en || n.label || n.id;
  }

  function nodeMetrics(n, locales, maxW) {
    // Width from the widest locale; keep each locale's own wrapped lines so
    // the twins share geometry but draw their own text.
    const linesByLocale = {};
    let w = 0;
    let maxLines = 0;
    for (const loc of locales) {
      const ls = wrapLines(nodeLabel(n, loc), maxW, 22, 700);
      linesByLocale[loc] = ls;
      maxLines = Math.max(maxLines, ls.length);
      for (const l of ls) w = Math.max(w, measure(l, 22, 700));
    }
    return { linesByLocale, textW: w, maxLines };
  }

  // ---- layered layout ---------------------------------------------------
  function layered(graph, locales) {
    const nodes = graph.nodes;
    const byId = {};
    nodes.forEach((n, i) => { byId[n.id] = n; n._i = i; });
    const edges = graph.edges.filter((e) => !e.aSub && !e.bSub);
    const adj = {};
    nodes.forEach((n) => { adj[n.id] = []; });
    edges.forEach((e) => { if (byId[e.a] && byId[e.b]) adj[e.a].push(e.b); });

    // DFS: back edges (to an ancestor) are feedback; the rest defines depth.
    const state = {};
    const back = new Set();
    const order = [];
    const dfs = (u) => {
      state[u] = 1;
      for (const v of adj[u]) {
        if (state[v] === 1) { back.add(u + '>' + v); continue; }
        if (!state[v]) dfs(v);
      }
      state[u] = 2;
      order.push(u);
    };
    nodes.forEach((n) => { if (!state[n.id]) dfs(n.id); });
    const topo = order.reverse();
    const depth = {};
    nodes.forEach((n) => { depth[n.id] = 0; });
    for (const u of topo) {
      for (const v of adj[u]) {
        if (back.has(u + '>' + v)) continue;
        depth[v] = Math.max(depth[v], depth[u] + 1);
      }
    }
    // Undirected components, ordered by first-seen node.
    const und = {};
    nodes.forEach((n) => { und[n.id] = new Set(); });
    edges.forEach((e) => { und[e.a].add(e.b); und[e.b].add(e.a); });
    const comp = {};
    let ncomp = 0;
    nodes.forEach((n) => {
      if (comp[n.id] !== undefined) return;
      const stack = [n.id];
      comp[n.id] = ncomp;
      while (stack.length) {
        const u = stack.pop();
        for (const v of und[u]) if (comp[v] === undefined) { comp[v] = ncomp; stack.push(v); }
      }
      ncomp++;
    });
    const bands = {};
    nodes.forEach((n) => {
      const d = depth[n.id];
      (bands[d] = bands[d] || []).push(n);
    });
    const bandList = Object.keys(bands).map(Number).sort((a, b) => a - b).map((d) => {
      const ns = bands[d].slice().sort((a, b) => (comp[a.id] - comp[b.id]) || (a._i - b._i));
      return { depth: d, nodes: ns };
    });
    return { nodes, byId, edges, back, depth, comp, bandList };
  }

  // Wobbly polyline + filled head, from (a,b) points mapped to SVG (x,y).
  function polyArrow(D, R, pts, color, sw, dashed) {
    const parts = [];
    for (let i = 0; i + 1 < pts.length; i++) {
      parts.push(D.path(D.wline(R, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 1.8), { stroke: color, sw }));
    }
    const [x1, y1] = pts[pts.length - 2];
    const [x2, y2] = pts[pts.length - 1];
    const ang = Math.atan2(y2 - y1, x2 - x1);
    const head = 24;
    const bx = x2 - head * Math.cos(ang), by = y2 - head * Math.sin(ang);
    const px = -Math.sin(ang), py = Math.cos(ang);
    const hw = head * 0.42;
    const p1 = [bx + px * hw, by + py * hw];
    const p2 = [bx - px * hw, by - py * hw];
    const f = (v) => (Math.round(v * 10) / 10).toFixed(1);
    parts.push(`<path d="M ${f(x2)} ${f(y2)} L ${f(p1[0])} ${f(p1[1])} L ${f(p2[0])} ${f(p2[1])} Z" fill="${color}"/>`);
    let s = parts.join('');
    if (dashed) s = s.replace(/stroke-width="[\d.]+"/g, (m) => m + ' stroke-dasharray="1 12"');
    return s;
  }

  function nodeShape(D, R, shape, x, y, w, h, color) {
    const f = (v) => (Math.round(v * 10) / 10).toFixed(1);
    const cx = x + w / 2, cy = y + h / 2;
    const fill = color.fill === '#FFFFFF' ? ' fill="#FFFFFF"' : ` fill="${color.fill}"`;
    switch (shape) {
      case 'diamond': {
        const d = `M ${f(cx)} ${f(y)} L ${f(x + w)} ${f(cy)} L ${f(cx)} ${f(y + h)} L ${f(x)} ${f(cy)} Z`;
        return `<path d="${d}"${fill} stroke="${color.stroke}" stroke-width="7"/>`;
      }
      case 'circle':
        return D.path(D.wcircle(R, cx, cy, w / 2, 2.5), { fill: color.fill, stroke: color.stroke, sw: 7 });
      case 'round':
        return D.path(D.wrect(R, x, y, w, h, Math.min(40, h / 2), 2.0), { fill: color.fill, stroke: color.stroke, sw: 7 });
      case 'subroutine': {
        const outer = D.path(D.wrect(R, x, y, w, h, 14, 2.0), { fill: color.fill, stroke: color.stroke, sw: 7 });
        const inner = D.path(D.wrect(R, x + 9, y + 7, w - 18, h - 14, 10, 1.5), { stroke: color.stroke, sw: 4 });
        return outer + inner;
      }
      case 'hexagon': {
        const p = [[x + 26, y], [x + w - 26, y], [x + w, cy], [x + w - 26, y + h], [x + 26, y + h], [x, cy]];
        const d = 'M' + p.map(([px, py]) => `${f(px)} ${f(py)}`).join(' L') + ' Z';
        return `<path d="${d}"${fill} stroke="${color.stroke}" stroke-width="7"/>`;
      }
      case 'cylinder': {
        const top = `<ellipse cx="${f(cx)}" cy="${f(y + 16)}" rx="${f(w / 2)}" ry="16"${fill} stroke="${color.stroke}" stroke-width="7"/>`;
        const body = D.path(D.wrect(R, x, y + 16, w, h - 16, 10, 2.0), { fill: color.fill, stroke: color.stroke, sw: 7 });
        return top + body;
      }
      case 'parallelogram': {
        const s = 22;
        const d = `M ${f(x + s)} ${f(y)} L ${f(x + w)} ${f(y)} L ${f(x + w - s)} ${f(y + h)} L ${f(x)} ${f(y + h)} Z`;
        return `<path d="${d}"${fill} stroke="${color.stroke}" stroke-width="7"/>`;
      }
      default:
        return D.path(D.wrect(R, x, y, w, h, 16, 2.0), { fill: color.fill, stroke: color.stroke, sw: 7 });
    }
  }

  // ---- flowchart layout in (a, b) coords ---------------------------------
  // a = main axis (down for TD, right for LR), b = cross axis.
  // A "unit" is one standalone node or one subgraph (members stacked).
  function layoutFlow(graph, locales, opts) {
    const horizontal = !!opts.horizontal;
    const gapMain = opts.gapMain || 84;
    const gapB = 24;
    const maxW = opts.maxW || 260;
    // Compact style (retry when the standard layout exceeds the height cap):
    // tighter line height, padding, lanes and margins.
    const S = opts.compact
      ? { lineH: 27, padY: 20, diaPad: 48, laneBase: 26, laneStep: 9, margin: 56, rowGap: 20 }
      : { lineH: 30, padY: 32, diaPad: 58, laneBase: 32, laneStep: 11, margin: 70, rowGap: 26 };
    const L = layered(graph, locales);
    const { byId } = L;

    // Super-node graph: subgraphs collapse to one unit for depth purposes.
    const superId = (nid) => (byId[nid] && byId[nid].sub) || nid;
    const sAdj = {};
    const sNodes = [];
    const seenS = {};
    L.nodes.forEach((n) => {
      const s = superId(n.id);
      if (!seenS[s]) { seenS[s] = true; sNodes.push(s); sAdj[s] = []; }
    });
    const pushEdge = (a, b) => { if (a !== b && !sAdj[a].includes(b)) sAdj[a].push(b); };
    L.edges.forEach((e) => pushEdge(superId(e.a), superId(e.b)));
    graph.edges.forEach((e) => { if (e.aSub || e.bSub) pushEdge(e.a, e.b); });
    // DFS back edges on the super-graph.
    const st = {};
    const backS = new Set();
    const orderS = [];
    const dfsS = (u) => {
      st[u] = 1;
      for (const v of sAdj[u]) {
        if (st[v] === 1) { backS.add(u + '>' + v); continue; }
        if (!st[v]) dfsS(v);
      }
      st[u] = 2;
      orderS.push(u);
    };
    sNodes.forEach((s) => { if (!st[s]) dfsS(s); });
    const topoS = orderS.reverse();
    const sDepth = {};
    sNodes.forEach((s) => { sDepth[s] = 0; });
    for (const u of topoS) {
      for (const v of sAdj[u]) {
        if (backS.has(u + '>' + v)) continue;
        sDepth[v] = Math.max(sDepth[v], sDepth[u] + 1);
      }
    }
    // Snake: a pure linear chain is re-rooted at its midpoint, so the two
    // halves lay out as side-by-side columns; the split edge becomes a
    // margin-routed return (its endpoints land in bands k-1 and 0).
    if (opts.snake) {
      const order = chainOrder(graph);
      if (order && order.length > 2) {
        const k = Math.ceil(order.length / 2);
        const base = sDepth[order[k]];
        for (let i = k; i < order.length; i++) sDepth[order[i]] -= base;
      }
    }
    const depthOf = (nid) => sDepth[superId(nid)];

    // Units per band.
    const subMembers = {};
    graph.subgraphs.forEach((sg) => { subMembers[sg.id] = sg.nodes.map((id) => byId[id]).filter(Boolean); });
    const unitOf = {};
    const units = [];
    L.nodes.forEach((n) => {
      if (n.sub) {
        if (!unitOf[n.sub]) {
          const u = { kind: 'sub', id: n.sub, members: subMembers[n.sub] || [n],
                      label: (graph.subgraphs.find((s) => s.id === n.sub) || {}).label || n.sub };
          unitOf[n.sub] = u;
          units.push(u);
        }
      } else {
        const u = { kind: 'node', id: n.id, members: [n] };
        unitOf[n.id] = u;
        units.push(u);
      }
    });
    // Unit sizes (shared geometry across locales).
    units.forEach((u) => {
      if (u.kind === 'node') {
        const n = u.members[0];
        const m = nodeMetrics(n, locales, n.shape === 'diamond' ? Math.min(maxW, 210) : maxW);
        u.linesByLocale = m.linesByLocale;
        let w = m.textW + 52;
        let h = m.maxLines * S.lineH + S.padY;
        if (n.shape === 'diamond') { w = m.textW + 96; h = m.maxLines * S.lineH + S.diaPad; }
        if (n.shape === 'circle') { const d = Math.max(m.textW + 74, m.maxLines * S.lineH + 74, 110); w = d; h = d; }
        if (n.shape === 'round') w = m.textW + 64;
        u.aw = horizontal ? Math.min(w, 340) : h;
        u.bw = horizontal ? h : Math.min(w, 340);
        u.w = Math.min(w, 340);
        u.h = h;
      } else {
        // Members stack along the main axis; 48 units of label space at the
        // a-start side, 20 at the far side, 16 between members.
        let maxBw = 0, stackA = 48 + 20;
        u.memberBoxes = u.members.map((n) => {
          const m = nodeMetrics(n, locales, maxW);
          const mw = Math.min(m.textW + 52, 300);
          const mh = m.maxLines * S.lineH + S.padY;
          const maw = horizontal ? mw : mh;
          const mbw = horizontal ? mh : mw;
          maxBw = Math.max(maxBw, mbw);
          stackA += maw + 16;
          return { n, linesByLocale: m.linesByLocale, w: mw, h: mh, maw, mbw };
        });
        stackA -= 16;
        u.aw = stackA;
        u.bw = maxBw + 52;
        u.w = horizontal ? u.aw : u.bw;
        u.h = horizontal ? u.bw : u.aw;
      }
    });
    // Bands of units, ordered by (component, first-seen).
    const compOfUnit = (u) => L.comp[u.members[0].id];
    const firstOfUnit = (u) => u.members[0]._i;
    const bandMap = {};
    units.forEach((u) => {
      const d = depthOf(u.members[0].id);
      (bandMap[d] = bandMap[d] || []).push(u);
    });
    const bandDepths = Object.keys(bandMap).map(Number).sort((a, b) => a - b);
    const bands = bandDepths.map((d) => {
      const us = bandMap[d].slice().sort((a, b) => (compOfUnit(a) - compOfUnit(b)) || (firstOfUnit(a) - firstOfUnit(b)));
      // Grid-wrap units into rows along b.
      const rows = [];
      let row = [];
      let rowW = 0;
      for (const u of us) {
        const add = row.length ? gapB : 0;
        if (row.length && rowW + add + u.bw > 840) { rows.push(row); row = []; rowW = 0; }
        row.push(u);
        rowW += (row.length > 1 ? gapB : 0) + u.bw;
      }
      if (row.length) rows.push(row);
      const rowWidths = rows.map((r) => r.reduce((s, u) => s + u.bw, 0) + gapB * (r.length - 1));
      const mainSize = rows.reduce((s, r) => s + Math.max(...r.map((u) => u.aw)), 0) + S.rowGap * (rows.length - 1);
      return { depth: d, rows, rowWidths, mainSize, crossSize: Math.max(...rowWidths, 0) };
    });

    // Row index per unit (grid rows inside a band). Edges touching a
    // non-first row (target) or a non-last row (source) cannot use the plain
    // inter-band lane: their vertical would cross the band's other rows.
    // They route via the band's free side channel instead (see below).
    const rowOfUnit = new Map();
    bands.forEach((band, bi) => {
      band.rows.forEach((row, ri) => {
        row.forEach((u) => rowOfUnit.set(u, { bi, ri }));
      });
    });
    const rowOf = (id) => {
      const n = byId[id];
      const u = n && n.sub ? unitOf[n.sub] : unitOf[id];
      return u ? rowOfUnit.get(u) : null;
    };
    // Edge label in a locale: 'zh-CN' reads the label_zh key (nodes do
    // the same mapping); reading label_zh-CN would always miss and drop
    // every Chinese edge label.
    const edgeLabel = (e, loc) => {
      const key = 'label_' + (loc === 'zh-CN' ? 'zh' : loc);
      return e[key] !== undefined ? e[key] : (e.label || '');
    };
    const hasLabel = (e) => locales.some((loc) => String(edgeLabel(e, loc)).trim() !== '');
    const bandIndexOf = (id) => bandDepths.indexOf(depthOf(id));
    const isAdj = (e) => !e.aSub && !e.bSub &&
      Math.abs(bandIndexOf(e.b) - bandIndexOf(e.a)) === 1;

    // Lane keys: unlabeled edges from one parent share a lane (their
    // horizontals overdraw into one fan); labeled edges keep their own lane
    // so the labels do not collide.
    const laneKey = (scope, e, i) => scope + ':' + e.a + (hasLabel(e) ? ':' + i : '');
    const gapKeys = {};
    const rowGapKeys = {};
    graph.edges.forEach((e, i) => {
      if (!isAdj(e)) return;
      const gk = Math.min(bandIndexOf(e.a), bandIndexOf(e.b));
      (gapKeys[gk] = gapKeys[gk] || new Set()).add(laneKey('g' + gk, e, i));
      const ru = rowOf(e.a), rv = rowOf(e.b);
      const uBand = bands[ru.bi];
      if (ru.ri < uBand.rows.length - 1) {
        const k = ru.bi + ':' + (ru.ri + 1);
        (rowGapKeys[k] = rowGapKeys[k] || new Set()).add(laneKey('r' + k, e, i));
      }
      if (rv.ri > 0) {
        const k = rv.bi + ':' + rv.ri;
        (rowGapKeys[k] = rowGapKeys[k] || new Set()).add(laneKey('r' + k, e, i));
      }
    });
    const gapAfter = bands.map((_, i) => {
      const n = (gapKeys[i] || new Set()).size;
      return i < bands.length - 1 ? Math.max(gapMain, S.laneBase + 12 + (n - 1) * S.laneStep) : 0;
    });
    // Per-row gap above row r (r >= 1): tall enough for its lane keys.
    bands.forEach((band, bi) => {
      band.rowGapBefore = band.rows.map((_, ri) => {
        if (ri === 0) return 0;
        const n = (rowGapKeys[bi + ':' + ri] || new Set()).size;
        return Math.max(S.rowGap, 26 + S.laneStep * (n - 1));
      });
      band.mainSize = band.rows.reduce((sum, r) => sum + Math.max(...r.map((u) => u.aw)), 0) +
        band.rowGapBefore.reduce((a, b) => a + b, 0);
    });

    // Cross-axis budget: TD centres rows in the 900-wide canvas; LR centres
    // them in the measured cross total (the canvas height is crossTotal +
    // margins, so centring in 900 would push nodes off-canvas).
    const crossTotal = Math.max(...bands.map((b) => b.crossSize), 0);
    const crossOrigin = horizontal ? S.margin : 0;
    const crossSpan = horizontal ? crossTotal : 900;

    // Place bands along a; rows inside a band stack along a, units along b.
    let cursor = S.margin;
    const placed = {};
    const bandBoxes = [];
    for (let bi = 0; bi < bands.length; bi++) {
      const band = bands[bi];
      let aRow = cursor;
      band.rowTops = [];
      band.rowBottoms = [];
      band.rows.forEach((row, ri) => {
        const rowMain = Math.max(...row.map((u) => u.aw));
        const rowW = band.rowWidths[ri];
        let b = crossOrigin + (crossSpan - rowW) / 2;
        band.rowTops.push(aRow);
        for (const u of row) {
          u.a0 = aRow + (rowMain - u.aw) / 2;
          u.b0 = b;
          u.a1 = u.a0 + u.aw;
          u.b1 = u.b0 + u.bw;
          if (u.kind === 'node') {
            const n = u.members[0];
            placed[n.id] = { a: u.a0, b: u.b0, aw: u.aw, bw: u.bw,
                             linesByLocale: u.linesByLocale, shape: n.shape, color: nodeColor(n), unit: u,
                             band: bi, row: ri };
          } else {
            let ma = u.a0 + 48;
            for (const mb of u.memberBoxes) {
              placed[mb.n.id] = { a: ma, b: u.b0 + (u.bw - mb.mbw) / 2, aw: mb.maw, bw: mb.mbw,
                                  linesByLocale: mb.linesByLocale, shape: mb.n.shape,
                                  color: nodeColor(mb.n), unit: u, band: bi, row: ri };
              ma += mb.maw + 16;
            }
          }
          b += u.bw + gapB;
        }
        band.rowBottoms.push(aRow + rowMain);
        aRow += rowMain + (ri + 1 < band.rows.length ? band.rowGapBefore[ri + 1] : 0);
      });
      band.leftEdge = Math.min(
        ...band.rows.flatMap((row) => row.map((u) => u.b0 - (u.kind === 'sub' ? 26 : 0))));
      band.rightEdge = Math.max(
        ...band.rows.flatMap((row) => row.map((u) => u.b0 + u.bw + (u.kind === 'sub' ? 26 : 0))));
      bandBoxes.push({ a0: cursor, a1: cursor + band.mainSize, depth: band.depth });
      cursor += band.mainSize + gapAfter[bi];
    }
    const mainExtent = cursor + S.margin;
    const crossExtent = Math.max(...bands.map((b) => b.crossSize), 0) + 2 * S.margin;

    // Edge routing in (a, b). Node rect centre along b: bc = b + bw/2.
    const rectOf = (id) => placed[id];
    // Margin channels for skip/feedback edges: free b-space on either side of
    // the placed nodes (left/top first, then right/bottom).
    const allB0 = Object.values(placed).map((r) => r.b);
    const allB1 = Object.values(placed).map((r) => r.b + r.bw);
    // Subgraph boxes extend 26 beyond their members along b; clear them too.
    for (const u of units) {
      if (u.kind === 'sub') { allB0.push(u.b0 - 26); allB1.push(u.b0 + u.bw + 26); }
    }
    const minB0 = Math.min(...allB0);
    const maxB1 = Math.max(...allB1);
    const crossLimit = horizontal ? crossTotal + 2 * S.margin : 900;
    const marginChannels = [];
    for (let k = 0; k < 4; k++) {
      const left = minB0 - 14 - k * 12;
      if (left >= 10) marginChannels.push(left);
      const right = maxB1 + 14 + k * 12;
      if (right <= crossLimit - 10) marginChannels.push(right);
    }
    if (!marginChannels.length) marginChannels.push(16);
    // Skip/back edges from one parent share one margin channel, so a fan
    // (e.g. Runtime -> 6 projects) draws as one trunk, not N parallel ones.
    const marginByParent = {};
    let marginIdx = 0;
    const chFor = (parentId) => {
      if (marginByParent[parentId] === undefined) {
        marginByParent[parentId] = marginChannels[marginIdx++ % marginChannels.length];
      }
      return marginByParent[parentId];
    };
    const routed = [];
    // Lane indices are per KEY, not per call: edges sharing a lane key
    // (unlabeled, same parent) must get the SAME index, matching the
    // distinct-key counts used to size the gaps. A fresh index per call
    // overflowed the gaps and drove horizontals through node boxes.
    const laneIdxOf = {};
    const laneCountOf = {};
    const nextLane = (key) => {
      if (laneIdxOf[key] !== undefined) return laneIdxOf[key];
      const parts = key.split(':');
      const scope = key[0] === 'g' ? parts[0] : parts[0] + ':' + parts[1];
      const idx = laneCountOf[scope] || 0;
      laneCountOf[scope] = idx + 1;
      laneIdxOf[key] = idx;
      return idx;
    };
    for (let ei = 0; ei < graph.edges.length; ei++) {
      const e = graph.edges[ei];
      const aSub = e.aSub, bSub = e.bSub;
      const aRect = aSub ? unitOf[e.a] : rectOf(e.a);
      const bRect = bSub ? unitOf[e.b] : rectOf(e.b);
      if (!aRect || !bRect) continue;
      const au = aSub ? { a0: aRect.a0, a1: aRect.a1, bc: aRect.b0 + aRect.bw / 2 } : { a0: aRect.a, a1: aRect.a + aRect.aw, bc: aRect.b + aRect.bw / 2 };
      const bv = bSub ? { a0: bRect.a0, a1: bRect.a1, bc: bRect.b0 + bRect.bw / 2 } : { a0: bRect.a, a1: bRect.a + bRect.aw, bc: bRect.b + bRect.bw / 2 };
      const isBack = !aSub && !bSub && backS.has(superId(e.a) + '>' + superId(e.b));
      const skip = !aSub && !bSub && Math.abs(bandIndexOf(e.b) - bandIndexOf(e.a)) > 1;
      const labelLinesByLocale = {};
      for (const loc of locales) {
        const lab = edgeLabel(e, loc);
        labelLinesByLocale[loc] = lab ? String(lab).split(/<br\s*\/?>/i) : [];
      }
      // Intra-subgraph edge between adjacent members: connect directly.
      // Members stack along a in order, so a straight segment joins them;
      // the inter-band lane would run past the whole box and back, crossing
      // the members in between.
      const subA = !aSub && !bSub && byId[e.a] ? byId[e.a].sub : null;
      const subB = !aSub && !bSub && byId[e.b] ? byId[e.b].sub : null;
      if (subA && subA === subB) {
        const u = unitOf[subA];
        const ia = u.members.findIndex((n) => n.id === e.a);
        const ib = u.members.findIndex((n) => n.id === e.b);
        if (Math.abs(ia - ib) === 1) {
          const pts = ib > ia
            ? [[au.a1, au.bc], [bv.a0, bv.bc]]
            : [[au.a0, au.bc], [bv.a1, bv.bc]];
          routed.push({ pts, labelLinesByLocale, style: e.style, dashed: e.style === 'dotted', margin: false });
          continue;
        }
      }
      if (isBack || skip || aSub || bSub) {
        const ch = chFor(e.a);
        const pts = [
          [au.a1, au.bc], [au.a1 + 16, au.bc], [au.a1 + 16, ch],
          [bv.a0 - 16, ch], [bv.a0 - 16, bv.bc], [bv.a0, bv.bc],
        ];
        routed.push({ pts, labelLinesByLocale, style: e.style, dashed: e.style === 'dotted', margin: true });
        continue;
      }
      // Adjacent-band edge. Side channels carry it past any rows it must
      // not cross: the source band's rows below the source row, and the
      // target band's rows above the target row.
      const ru = rowOf(e.a), rv = rowOf(e.b);
      const uBand = bands[ru.bi], vBand = bands[rv.bi];
      const gk = Math.min(ru.bi, rv.bi);
      const laneA = bandBoxes[ru.bi].a1 + S.laneBase +
        nextLane(laneKey('g' + gk, e, ei)) * S.laneStep;
      const pts = [];
      let curA = au.a1, curB = au.bc;
      pts.push([curA, curB]);
      if (ru.ri < uBand.rows.length - 1) {
        const gapTop = uBand.rowTops[ru.ri + 1] - uBand.rowGapBefore[ru.ri + 1];
        const a = gapTop + 12 + nextLane(laneKey('r' + ru.bi + ':' + (ru.ri + 1), e, ei)) * S.laneStep;
        const chS = uBand.leftEdge - 14;
        pts.push([a, curB], [a, chS]);
        curA = a; curB = chS;
      }
      if (curB !== bv.bc || rv.ri > 0) {
        // Horizontal in the inter-band gap (at laneA) towards the target.
        pts.push([laneA, curB]);
        curA = laneA;
        if (rv.ri > 0) {
          const chT = vBand.leftEdge - 14;
          const gapTop = vBand.rowTops[rv.ri] - vBand.rowGapBefore[rv.ri];
          const a = gapTop + 12 + nextLane(laneKey('r' + rv.bi + ':' + rv.ri, e, ei)) * S.laneStep;
          pts.push([laneA, chT], [a, chT], [a, bv.bc]);
          curA = a; curB = bv.bc;
        } else {
          pts.push([laneA, bv.bc]);
          curB = bv.bc;
        }
      } else {
        pts.push([laneA, curB]);
        curA = laneA;
      }
      pts.push([bv.a0, bv.bc]);
      routed.push({ pts, labelLinesByLocale, style: e.style, dashed: e.style === 'dotted', margin: false });
    }
    return { placed, bands, bandBoxes, routed, mainExtent, crossExtent,
             horizontal, units, unitOf, style: S };
  }

  // Map (a, b) -> SVG (x, y).
  function ab2xy(horizontal, a, b) { return horizontal ? [a, b] : [b, a]; }

  // Edge-label placement: label at the longest segment's midpoint,
  // offset perpendicular; clamped inside the 900-wide canvas (a long label
  // centred on a margin-channel segment used to run off the left edge).
  // Returns placed boxes {x, cx, y, w, lines, anchor}; x is the anchor
  // point (centre for 'middle', left for 'start', right for 'end'), y the
  // first line's baseline, w the widest line across locales.
  // Edge-label placement. For each label, try the edge's segments longest
  // first and use the first whose box clears every node rect and the canvas
  // (a label on a short segment beside its edge beats one centred on a long
  // segment that runs through a box). Then a unified vertical search shifts
  // each label (smallest move first, both directions) until it also clears
  // already-placed labels. Labels are drawn after the nodes, so text on a
  // box would be unreadable.
  // Returns placed boxes {x, cx, y, w, lines, anchor}; x is the anchor point
  // (centre for 'middle', left for 'start', right for 'end'), y the first
  // line's baseline, w the widest line across locales.
  function placeEdgeLabels(L, locale) {
    const { horizontal } = L;
    const P = (a, bb) => ab2xy(horizontal, a, bb);
    const H = Math.ceil(horizontal ? L.crossExtent : L.mainExtent);
    const nodeRects = Object.values(L.placed).map((p) => {
      const [x, y] = P(p.a, p.b);
      const w = horizontal ? p.aw : p.bw;
      const h = horizontal ? p.bw : p.aw;
      return { x, y, x1: x + w, y1: y + h };
    });
    const boxOf = (lb, y) => {
      const x0 = lb.anchor === 'middle' ? lb.x - lb.w / 2 : lb.anchor === 'start' ? lb.x : lb.x - lb.w;
      const x1 = lb.anchor === 'middle' ? lb.x + lb.w / 2 : lb.anchor === 'start' ? lb.x + lb.w : lb.x;
      return { x0, x1, y0: y - 18, y1: y + (lb.lines.length - 1) * 22 + 4 };
    };
    const boxHitsNode = (bb) => nodeRects.some((R) =>
      bb.x0 < R.x1 - 1 && R.x < bb.x1 - 1 && bb.y0 < R.y1 - 1 && R.y < bb.y1 - 1);
    const labelBoxes = [];
    for (const e of L.routed) {
      const pts = e.pts.map(([a, bb]) => P(a, bb));
      const labelLines = (e.labelLinesByLocale && (e.labelLinesByLocale[locale] || e.labelLinesByLocale.en)) || [];
      if (!labelLines.length) continue;
      const allLines = Object.values(e.labelLinesByLocale || {}).flat();
      const lw = allLines.length ? Math.max(...allLines.map((l) => measure(l, 18, 400))) : 0;
      const makeLabel = (i) => {
        const [x1, y1] = pts[i];
        const [x2, y2] = pts[i + 1];
        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
        const horiz = Math.abs(x2 - x1) >= Math.abs(y2 - y1);
        let lb;
        if (horiz) {
          lb = { x: mx, cx: mx, y: my - 12, w: lw, lines: labelLines, anchor: 'middle' };
        } else if (e.margin) {
          lb = { x: mx + 14, cx: mx + 14 + lw / 2, y: my + 6, w: lw, lines: labelLines, anchor: 'start' };
        } else {
          lb = { x: mx - 12, cx: mx - 12 - lw / 2, y: my + 6, w: lw, lines: labelLines, anchor: 'end' };
        }
        // Clamp the label box into [4, 896]; flip side-anchored labels to
        // the other side when that fits better.
        const box = (o) => o.anchor === 'middle' ? [o.x - o.w / 2, o.x + o.w / 2]
          : o.anchor === 'start' ? [o.x, o.x + o.w] : [o.x - o.w, o.x];
        const [bx0, bx1] = box(lb);
        if (bx0 < 4 || bx1 > 896) {
          if (lb.anchor === 'start' && mx - 14 - lw >= 4) {
            lb.anchor = 'end'; lb.x = mx - 14; lb.cx = lb.x - lw / 2;
          } else if (lb.anchor === 'end' && mx + 12 + lw <= 896) {
            lb.anchor = 'start'; lb.x = mx + 12; lb.cx = lb.x + lw / 2;
          } else if (lb.anchor === 'middle') {
            lb.x = Math.min(Math.max(lb.x, lw / 2 + 4), 896 - lw / 2);
            lb.cx = lb.x;
          } else if (bx0 < 4) {
            lb.x += 4 - bx0; lb.cx += 4 - bx0;
          } else {
            lb.x -= bx1 - 896; lb.cx -= bx1 - 896;
          }
        }
        return lb;
      };
      const segLen = (i) => Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      const order = pts.map((_, i) => i).filter((i) => i + 1 < pts.length)
        .sort((a, b) => segLen(b) - segLen(a));
      let lb = null;
      for (const i of order) {
        const cand = makeLabel(i);
        const bb = boxOf(cand, cand.y);
        if (bb.y0 >= 2 && bb.y1 <= H - 2 && !boxHitsNode(bb)) { lb = cand; break; }
      }
      if (!lb) lb = makeLabel(order[0]);
      labelBoxes.push(lb);
    }
    // Unified vertical search: smallest move first, both directions, until
    // the label clears nodes, the canvas, and already-placed labels.
    labelBoxes.sort((p, q) => p.y - q.y);
    const placedLabels = [];
    for (const lb of labelBoxes) {
      for (const dy of [0, 24, -24, 48, -48, 72, -72, 96, -96, 120, -120, 144, -144, 168, -168]) {
        const bb = boxOf(lb, lb.y + dy);
        if (bb.y0 < 2 || bb.y1 > H - 2) continue;
        if (boxHitsNode(bb)) continue;
        const clash = placedLabels.some((o) => Math.abs(o.y - (lb.y + dy)) < 22 &&
          !(lb.cx + lb.w / 2 < o.cx - o.w / 2 || lb.cx - lb.w / 2 > o.cx + o.w / 2));
        if (clash) continue;
        lb.y += dy;
        break;
      }
      placedLabels.push(lb);
    }
    return placedLabels;
  }

  function drawFlow(D, R, L, locale) {
    const b = [];
    const { horizontal } = L;
    const P = (a, bb) => ab2xy(horizontal, a, bb);
    // Subgraph boxes (behind everything).
    for (const u of L.units) {
      if (u.kind !== 'sub') continue;
      const [x, y] = P(u.a0, u.b0);
      const w = horizontal ? u.aw : u.bw;
      const h = horizontal ? u.bw : u.aw;
      b.push(D.path(D.wrect(R, x, y, w, h, 18, 2.0), { fill: '#FFFFFF', stroke: '#8A94A6', sw: 5 }));
      b.push(D.T(x + 28, y + 36, u.label, 20, { weight: 700, fill: '#536579' }));
    }
    // Edges.
    for (const e of L.routed) {
      const pts = e.pts.map(([a, bb]) => P(a, bb));
      const color = e.dashed ? '#6E8FB8' : '#111111';
      b.push(polyArrow(D, R, pts, color, 7, e.dashed));
    }
    // Edge labels (placed by placeEdgeLabels, drawn after the nodes so text
    // centred on a short arrow stays visible).
    const placedLabels = placeEdgeLabels(L, locale);
    // Nodes.
    for (const id of Object.keys(L.placed)) {
      const p = L.placed[id];
      const [x, y] = P(p.a, p.b);
      const w = horizontal ? p.aw : p.bw;
      const h = horizontal ? p.bw : p.aw;
      b.push(nodeShape(D, R, p.shape, x, y, w, h, p.color));
      const lines = p.linesByLocale[locale] || p.linesByLocale.en;
      const lh = L.style.lineH;
      const cx = x + w / 2;
      const firstBaseline = y + (h - lines.length * lh) / 2 + 22;
      lines.forEach((line, i) => {
        b.push(D.T(cx, firstBaseline + i * lh, line, 22, { weight: 700, anchor: 'middle' }));
      });
    }
    // Edge labels last (on top of node boxes).
    for (const lb of placedLabels) {
      lb.lines.forEach((line, i) => {
        b.push(D.T(lb.x, lb.y + i * 22, line, 18, { fill: '#536579', anchor: lb.anchor }));
      });
    }
    return b.join('');
  }

  // ---- sequence diagrams -------------------------------------------------
  function drawSequence(D, R, graph, locale) {
    void locale;
    const parts = graph.participants;
    const boxW = parts.map((p) => {
      const lines = wrapLines(p.label, 190, 20, 700);
      return { p, lines, w: Math.min(Math.max(...lines.map((l) => measure(l, 20, 700))) + 36, 210) };
    });
    let gap = 90;
    let totalW = boxW.reduce((s, b) => s + b.w, 0);
    if (parts.length > 1) gap = Math.max(80, (900 - 140 - totalW) / (parts.length - 1));
    if (70 + totalW + gap * (parts.length - 1) > 830) {
      // Too wide: re-wrap participant labels narrower and shrink the gap.
      boxW.forEach((b) => {
        b.lines = wrapLines(b.p.label, 140, 20, 700);
        b.w = Math.min(Math.max(...b.lines.map((l) => measure(l, 20, 700))) + 36, 176);
      });
      totalW = boxW.reduce((s, b) => s + b.w, 0);
      gap = parts.length > 1 ? Math.max(50, (830 - 70 - totalW) / (parts.length - 1)) : 90;
    }
    let x = 70;
    const pos = {};
    boxW.forEach((b) => {
      const h = b.lines.length * 26 + 24;
      pos[b.p.id] = { x, y: 70, w: b.w, h, lines: b.lines, cx: x + b.w / 2 };
      x += b.w + gap;
    });
    // Rows in source order: the generator embeds ordered rows.
    const rows = graph.rows;
    let y = 166;
    const rowGeom = [];
    for (const row of rows) {
      if (row.t === 'msg') {
        const m = row.m;
        const a = pos[m.a], c = pos[m.b];
        const span = Math.max(Math.abs(c.cx - a.cx) - 16, 100);
        let lines = wrapLines(m.label, m.self ? 220 : span, 18, 400);
        let labelLeft = false;
        if (m.self) {
          // The label sits right of the self-loop: keep it inside the
          // canvas and clear of the next participant's box, wrapping
          // narrower when the space is tight (a long label on the
          // rightmost participant used to run off the right edge).
          const byCx = parts.map((pp) => pos[pp.id]).sort((p, q) => p.cx - q.cx);
          const nextRight = byCx.find((pp) => pp.cx > a.cx + 1);
          const limit = (nextRight ? nextRight.x : 900) - 8;
          let wrapW = Math.min(220, Math.max(60, limit - (a.cx + 56)));
          lines = wrapLines(m.label, wrapW, 18, 400);
          const widest = Math.max(...lines.map((l) => measure(l, 18, 400)), 0);
          if (a.cx + 56 + widest > limit) {
            // One unbreakable word is still too wide: put the label on
            // the left of the loop instead (free gap, no box at this height).
            const prevLeft = [...byCx].reverse().find((pp) => pp.cx < a.cx - 1);
            const leftEdge = (prevLeft ? prevLeft.x + prevLeft.w : 0) + 8;
            wrapW = Math.min(220, Math.max(60, (a.cx - 10) - leftEdge));
            lines = wrapLines(m.label, wrapW, 18, 400);
            labelLeft = true;
          }
        }
        const h = m.self ? Math.max(96, 16 + (lines.length - 1) * 22 + 16) : 58 + (lines.length - 1) * 22;
        rowGeom.push({ row, y, h, lines, labelLeft });
        y += h + 22;
      } else {
        const n = row.n;
        const xs = n.over.map((id) => pos[id]).filter(Boolean);
        const x0 = Math.min(...xs.map((p) => p.x)) - 24;
        const x1 = Math.max(...xs.map((p) => p.x + p.w)) + 24;
        const lines = wrapLines(n.text, x1 - x0 - 32, 18, 400);
        const h = lines.length * 24 + 30;
        rowGeom.push({ row, y, h, lines, x0, x1 });
        y += h + 22;
      }
    }
    const H = y + 30;
    const b = [];
    const seqLabels = [];
    const bottom = H - 24;
    // Lifelines.
    for (const p of parts) {
      const pp = pos[p.id];
      b.push(D.path(D.wline(R, pp.cx, pp.y + pp.h, pp.cx, bottom, 1.0),
        { stroke: '#8A94A6', sw: 3 }).replace(/stroke-width="3"/, 'stroke-width="3" stroke-dasharray="2 10"'));
    }
    // Participant boxes.
    for (const p of parts) {
      const pp = pos[p.id];
      b.push(D.path(D.wrect(R, pp.x, pp.y, pp.w, pp.h, 14, 2.0), { fill: '#FFFFFF', stroke: '#111111', sw: 7 }));
      const firstBaseline = pp.y + (pp.h - pp.lines.length * 26) / 2 + 20;
      pp.lines.forEach((line, i) => {
        b.push(D.T(pp.cx, firstBaseline + i * 26, line, 20, { weight: 700, anchor: 'middle' }));
      });
    }
    // Rows.
    for (const g of rowGeom) {
      if (g.row.t === 'msg') {
        const m = g.row.m;
        const a = pos[m.a], c = pos[m.b];
        const color = m.reply ? '#536579' : '#111111';
        if (m.self) {
          const pts = [[a.cx, g.y + 8], [a.cx + 46, g.y + 8], [a.cx + 46, g.y + 40], [a.cx + 6, g.y + 40]];
          b.push(polyArrow(D, R, pts, color, 7, m.reply));
          const w0 = Math.max(...g.lines.map((l) => measure(l, 18, 400)), 0);
          if (g.labelLeft) {
            seqLabels.push({ x0: a.cx - 10 - w0, x1: a.cx - 10, y0: g.y - 2, y1: g.y + 16 + (g.lines.length - 1) * 22 + 4, text: g.lines.join(' / ') });
            g.lines.forEach((line, i) => {
              b.push(D.T(a.cx - 10, g.y + 16 + i * 22, line, 18, { fill: '#536579', anchor: 'end' }));
            });
          } else {
            seqLabels.push({ x0: a.cx + 56, x1: a.cx + 56 + w0, y0: g.y - 2, y1: g.y + 16 + (g.lines.length - 1) * 22 + 4, text: g.lines.join(' / ') });
            g.lines.forEach((line, i) => {
              b.push(D.T(a.cx + 56, g.y + 16 + i * 22, line, 18, { fill: '#536579' }));
            });
          }
        } else {
          const dir = c.cx >= a.cx ? 1 : -1;
          const x1 = a.cx + (dir > 0 ? 4 : -4);
          const x2 = c.cx - (dir > 0 ? 8 : -8);
          b.push(polyArrow(D, R, [[x1, g.y + 30], [x2, g.y + 30]], color, 7, m.reply));
          const mx = (x1 + x2) / 2;
          const w0 = Math.max(...g.lines.map((l) => measure(l, 18, 400)), 0);
          seqLabels.push({ x0: mx - w0 / 2, x1: mx + w0 / 2, y0: g.y - 6, y1: g.y + 12 + (g.lines.length - 1) * 22 + 4, text: g.lines.join(' / ') });
          g.lines.forEach((line, i) => {
            b.push(D.T(mx, g.y + 12 + i * 22 - (g.lines.length - 1) * 11, line, 18, { fill: '#536579', anchor: 'middle' }));
          });
        }
      } else {
        b.push(D.path(D.wrect(R, g.x0, g.y, g.x1 - g.x0, g.h, 12, 2.0), { fill: '#DCE9FF', stroke: '#111111', sw: 5 }));
        const firstBaseline = g.y + (g.h - g.lines.length * 24) / 2 + 19;
        g.lines.forEach((line, i) => {
          b.push(D.T((g.x0 + g.x1) / 2, firstBaseline + i * 24, line, 18, { anchor: 'middle' }));
        });
      }
    }
    return { body: b.join(''), height: H, labels: seqLabels };
  }

  // A pure linear chain (one component, every node in/out-degree <= 1,
  // no subgraphs, edges == nodes - 1), in chain order. Null otherwise.
  function chainOrder(graph) {
    if (!graph.nodes || graph.nodes.some((n) => n.sub)) return null;
    if (graph.edges.length !== graph.nodes.length - 1) return null;
    const succ = {}, indeg = {};
    for (const n of graph.nodes) { succ[n.id] = []; indeg[n.id] = 0; }
    for (const e of graph.edges) {
      if (e.aSub || e.bSub || !succ[e.a] || !succ[e.b]) return null;
      succ[e.a].push(e.b);
      indeg[e.b]++;
    }
    if (Object.values(succ).some((v) => v.length > 1)) return null;
    if (Object.values(indeg).some((d) => d > 1)) return null;
    const starts = graph.nodes.filter((n) => indeg[n.id] === 0);
    if (starts.length !== 1) return null;
    const order = [];
    const seen = new Set();
    let cur = starts[0].id;
    while (cur !== undefined && !seen.has(cur)) {
      seen.add(cur);
      order.push(cur);
      cur = succ[cur][0];
    }
    return order.length === graph.nodes.length ? order : null;
  }

  // ---- layout selection (shared by renderFigure and the geometry checker) --
  function pickLayout(graph, locales) {
    const horizontal0 = graph.direction === 'LR' || graph.direction === 'RL';
    let L = layoutFlow(graph, locales, { horizontal: horizontal0 });
    let transposed = false;
    if (horizontal0 && L.mainExtent > 880) {
      L = layoutFlow(graph, locales, { horizontal: false });
      transposed = true;
    }
    let H = horizontal0 && !transposed ? Math.ceil(L.crossExtent) : Math.ceil(L.mainExtent);
    if (H > 1300) {
      // Compact retry: tighter line height, padding, lanes and margins.
      const Lc = layoutFlow(graph, locales, { horizontal: horizontal0 && !transposed, gapMain: 40, compact: true });
      const Hc = horizontal0 && !transposed ? Math.ceil(Lc.crossExtent) : Math.ceil(Lc.mainExtent);
      if (Hc < H) { L = Lc; H = Hc; }
    }
    if (H > 1300 && graph.kind === 'flowchart' && chainOrder(graph)) {
      // Snake retry: split a pure linear chain into two side-by-side columns.
      const Ls = layoutFlow(graph, locales, { horizontal: horizontal0 && !transposed, gapMain: 40, compact: true, snake: true });
      const Hs = horizontal0 && !transposed ? Math.ceil(Ls.crossExtent) : Math.ceil(Ls.mainExtent);
      if (Hs < H) { L = Ls; H = Hs; }
    }
    return { L, H, transposed };
  }

  // ---- entry point -------------------------------------------------------
  function renderFigure(D, R, graph, locale) {
    const locales = graph.locales || ['en'];
    const loc = locales.includes(locale) ? locale : 'en';
    const title = (graph.title && (graph.title[loc] || graph.title.en)) || graph.id;
    const desc = (graph.desc && (graph.desc[loc] || graph.desc.en)) || title;
    if (graph.kind === 'sequence') {
      const { body, height } = drawSequence(D, R, graph, loc);
      if (height > 1300) throw new Error(`${graph.id}: sequence height ${height} > 1300`);
      return { svg: D.svgDoc(900, height, title, desc, body), width: 900, height };
    }
    const { L, H, transposed } = pickLayout(graph, locales);
    if (H > 1300) throw new Error(`${graph.id}: height ${H} > 1300 (transposed=${transposed})`);
    const body = drawFlow(D, R, L, loc);
    return { svg: D.svgDoc(900, H, title, desc, body), width: 900, height: H, transposed };
  }

  if (typeof window !== 'undefined') {
    window.FlowLayout = { renderFigure, layoutFlow, pickLayout, chainOrder, placeEdgeLabels, drawFlow, drawSequence, wrapLines, measure };
  }
})();
