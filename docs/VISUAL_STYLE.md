# Visual standard / 图表视觉规范

Version 2.0 · Hand-drawn doodle style. Supersedes v1.0 (top-conference paper
style, parked on branch `redraw-samples`, not merged). Scope: all textbook
figures (12 chapters) first, then the 30 localized + 231 legacy diagrams.
Style reference: the two Xiaohongshu images the user sent (badbotAI) — RSI
"three parts" (ref 1) and auto vs recursive optimization (ref 2). Only the
STYLE is borrowed; no content is copied from them.

## The look / 风格

- White background. Thick black hand-drawn strokes (7–10 px), round caps
  and joins, slightly wobbly paths (seeded jitter, reproducible — same seed
  gives the same drawing). No perfect geometry, no shadows, no gradients,
  no decorative title bands, banners or footer slogans.
- Large bold type, short lines, generous whitespace, one idea per figure:
  headline 44–46 px bold (fattened with a 1.1 px same-colour stroke —
  only Noto Sans CJK Regular + Bold exist on this machine), labels
  33–34 px bold, body 27–30 px. Minimum text size 15 px (enforced).
- Hand-drawn pictograms: brain face, cube, notepad, check / cross marks,
  stick figures with round heads, spiral vs straight arrows. A metaphor is
  drawn literally (judging direction = a brain, scoring = a ruler,
  running experiments = hands).
- Numbered items and short dialogue openers; a bold takeaway line closes
  the figure. Contrast panels use light blue `#DCE9FF` (as in ref 2).
- Accent colour is NOT fixed bright blue (user correction). Pick per
  content from the semantic palette below, used only on numbers, small
  icons and key words — everything else black and white. `#0A84FF` /
  `#007AFF` must not appear anywhere.

## Semantic palette

| Role / 角色 | Fill | Stroke / text |
|---|---|---|
| Model / 模型、策略 | `#F2EAFE` | `#7043B8` |
| Tool / 工具、运行时校验 | `#E5F0FE` | `#245FBB` (deep blue, not bright) |
| State / 状态、数据、观察 | `#DDF5F1` | `#087C78` |
| Success / 成功、允许 | `#E1F4E6` | `#177245` |
| Failure / 失败、拒绝 | `#FCE9EB` | `#B4233A` |
| Budget / 预算、权限门槛 | `#FFF0D6` | `#9A5707` |

Doodle extras: ink `#111111` (strokes and text), contrast panel `#DCE9FF`,
steel arrow `#6E8FB8`, secondary text `#536579`, faint text `#8A94A6`.
Canvas white. Do not encode meaning by color alone: use a role label,
number, outcome or axis. Chart series colors may identify quantities with
direct labels; never imply success from a mathematical curve's color alone.

## Layout and typography

- SVG, viewBox width 900; height follows content, up to 1300 (portrait
  figures are the style — numbered lists and comparisons run tall). Figure
  title and explanation belong in the Markdown caption, not in the drawing.
  Accessibility title and desc remain in SVG metadata.
- Number steps in a flow in execution order; arrows short, preferably
  straight; align failure exits directly below their gate. Use a parallel
  comparison (two panels) or a numbered list when that conveys the idea
  better than a branching diagram.
- Outer whitespace budget: no more than 30% of canvas area outside the
  content bounding rectangle (enforced; v2.0 raised from 20% because the
  doodle style is whitespace-heavy by design — left-aligned lists and
  portrait layouts). Interior whitespace, overlaps,
  arrow/label collisions and visual balance must be reviewed in rendered
  previews; a geometric bound alone cannot guarantee aesthetics.
- Every textbook chapter must contain at least three distinct pedagogical
  figures (concept or flow, worked example or failure, and
  quantitative/experimental visualization where applicable). Extra figures
  only when each teaches a distinct idea. Keep labels readable at 375 px
  phone width (zoom permitted for dense quantitative figures); split rather
  than shrink.
- Separate localized SVG files with the same geometry and data: name.svg
  and name.zh-CN.svg. Translate labels and axes; code identifiers and
  common mathematical symbols stay unchanged. The two twins share one
  height (the taller of the two). Figure symbols must use the same letters
  with the same meanings as the prose definitions (no half-LaTeX in SVG;
  formulas in prose use `$...$`).
- Place caption directly below image: `**Figure 6.1.** ...` or
  `**图 6.1.** ...` including a short interpretation and, for quantitative
  plots, source and assumptions. Number by chapter and sequence, not by
  global asset ID. Role legends may be in captions. Figures must appear in
  textbook prose next to the explained concept, not just in the README.
- Analytical plots must label axes and assumptions. Measured plots must be
  produced from executable results, not fabricated. Toy/synthetic data must
  be explicitly identified. Data points on a curve stay exact — only the
  axes wobble. Preserve raw results, generator and reproduction
  instructions.

## Authoring: HTML templates (v2.0 workflow)

- Authoring format is HTML: one file per figure topic in
  `docs/diagrams/handdrawn/figures/<id>.html`. It loads `../doodle.js`
  (seeded wobble helpers: wline, wrect, wcircle, arrow, miniArrow, spiral,
  cube, stick, brainFace, notepad, checkMark, crossMark, clock, T,
  curveLine, axes, svgDoc) and defines `draw(locale)` returning
  `{ svg, width, height }` for `'en'` and `'zh-CN'`.
- Render with `node render.mjs figures/<id>.html` (or `--all`). It runs
  headless Chromium, extracts both locales, unifies the height, validates
  (palette, viewBox, title/desc, text size, allowed elements) and writes
  `docs/diagrams/textbook/<id>.svg`, `<id>.zh-CN.svg` plus PNG proofs in
  `docs/diagrams/handdrawn/proofs/`. Never hand-edit a generated SVG;
  change the HTML and re-render.
- Emitted SVG uses only `path, circle, ellipse, rect, line, text` inside a
  single `<g>`, plus `title` + `desc` and a white background rect.
- The old Node generator `scripts/build_textbook_figures.mjs` produced the
  v1.0 figures; it is superseded for the doodle batch (kept for its chart
  data specs in `expanded-spec.json` / `sample-results.json` — chart values
  must still match `research.py` output exactly).

## Enforcement and migration

The shipped textbook SVGs use the flat-color v4 checks. The v1 Node
generators are historical: do not run them against the migrated assets.
CI validates the current manifest, bilingual SVGs and research data with
`scripts/check_visuals.py`. The mobile-size example diagrams for chapters
02 and 38 also have a reproducible source: regenerate with
`python scripts/render_textbook_samples.py` and verify with `--check`.
Keep essential labels large enough to read in a ~340 px content column.


Run `python3 scripts/check.py` and `python3 scripts/check_visuals.py`.
These checks cover bilingual figure coverage/captions, file existence, SVG
metadata, palette, allowed elements, viewBox bounds and outer bounding
extent, plus the chart-data verification against `research.py`. They do not
replace human render review: every figure's PNG proof must be looked at
before the batch is committed. The manifest declares migrated chapters
explicitly; expand it with each batch. Do not claim migration complete
until each chapter passes coverage and visual review.

For Mermaid, use a shared theme (see mermaid-theme.json) rather than
default theme. Preserve semantic role classes and translate the labels in
separate source files. Mermaid layout output still requires inspection; do
not simply recolor a broken layout.

## Individually redesigned legacy diagrams / 旧图逐张重绘

The first 30 legacy topics have individually authored bilingual graph
specifications in [localized-spec.json](diagrams/localized-spec.json), with
[generated SVG and editable DOT sources](diagrams/localized/). Those were
done in v1.0 Graphviz style and will be redrawn in doodle style in batch 2,
along with the 231 remaining legacy topics (261 topics total, single-locale
for the legacy set except the 30 localized twins). Legacy embedded Mermaid
code may describe the historical figure rather than the corrected redesign.
Check both labels and topology. Manual render review remains required; the
231 remaining legacy topics are not certified as redesigned.
