# Visual standard / 图表视觉规范

Version 1.0 · Scope: all new diagrams and migrated figures. Existing legacy diagrams are not yet certified. The 05/06 textbook samples are the detailed reference set. All twelve current textbook chapters now have localized figures; the expanded set requires render review.

## Semantic palette

| Role / 角色 | Fill | Stroke / text |
|---|---|---|
| Model / 模型、策略 | `#F2EAFE` | `#7043B8` |
| Tool / 工具、运行时校验 | `#E5F0FE` | `#245FBB` |
| State / 状态、数据、观察 | `#DDF5F1` | `#087C78` |
| Success / 成功、允许 | `#E1F4E6` | `#177245` |
| Failure / 失败、拒绝 | `#FCE9EB` | `#B4233A` |
| Budget / 预算、权限门槛 | `#FFF0D6` | `#9A5707` |

Canvas white; text #18283D, secondary #536579, arrows #8292A6, grid #DDE4EC. Do not encode meaning by color alone: use a role label, number, outcome or axis. Chart series colors may identify quantities with direct labels; never imply success from a mathematical curve's color alone.

## Layout and typography

- SVG, viewBox width 900; choose height for content, not a fixed card. No decorative title bands, banners, footer slogans, shadows or gradients. Figure title and explanation belong in the Markdown caption, not in the drawing. Accessibility title and desc remain in SVG metadata.
- Diagram nodes use 22 px main labels, 17 px secondary labels; axes and data labels at least 16 px where practical, 15 px minimum for compact chart annotations. Use a CJK-aware fallback. Keep labels short, high contrast, and physically separate.
- Number steps in a flow in execution order; arrows should be short, preferably straight; align failure exits directly below their gate. Use a parallel timeline or matrix when that conveys the idea better than a branching diagram.
- Outer whitespace budget: aim at no more than 20% of canvas area outside the content bounding rectangle. Interior whitespace, overlaps, arrow/label collisions and visual balance must also be reviewed in rendered previews; a geometric bound alone cannot guarantee aesthetics.
- Every textbook chapter must contain at least three distinct pedagogical figures (concept or flow, worked example or failure, and quantitative/experimental visualization where applicable). Extra figures only when each teaches a distinct idea. Keep labels readable at 375 px phone width (zoom permitted for dense quantitative figures); split rather than shrink.
- Separate localized SVG files with the same geometry and data: name.svg and name.zh-CN.svg. Translate labels and axes; code identifiers and common mathematical symbols can stay unchanged.
- Place caption directly below image: `**Figure 6.1.** ...` or `**图 6.1.** ...` including a short interpretation and, for quantitative plots, source and assumptions. Number by chapter and sequence, not by global asset ID. Role legends may be in captions. Figures must appear in textbook prose next to the explained concept, not just in the README.
- Analytical plots must label axes and assumptions. Measured plots must be produced from executable results, not fabricated. Toy/synthetic data must be explicitly identified. Preserve raw results, generator and reproduction instructions.

## Enforcement and migration

Run `node scripts/build_textbook_figures.mjs --check`, `node scripts/build_expanded_figures.mjs --check` and `python scripts/check_visuals.py`. These checks cover generated samples, bilingual figure coverage/captions, file existence, SVG metadata and outer bounding extent. They do not replace human render review or certify legacy assets. For existing diagrams, migrate the most visible 30 first (home, core runtime, interviews), then the rest. Do not claim migration complete until each chapter passes coverage and visual review. The manifest declares migrated chapters explicitly; expand it with each batch.

For Mermaid, use a shared theme (see mermaid-theme.json) rather than default theme. Preserve semantic role classes and translate the labels in separate source files. Mermaid layout output still requires inspection; do not simply recolor a broken layout.


## Individually redesigned legacy diagrams / 旧图逐张重绘

The first 30 legacy topics have individually authored bilingual graph specifications in [localized-spec.json](diagrams/localized-spec.json), with [generated SVG and editable DOT sources](diagrams/localized/). Graphviz chooses content-sized layouts independently for each language; topology, numbering and role palette remain equivalent. This graph layout is distinct from the 900-unit textbook chart renderer. Legacy embedded Mermaid code may describe the historical figure rather than the corrected redesign. Check both labels and topology using `python scripts/build_localized_diagrams.py --check`. Regenerate with Graphviz and Noto Sans CJK fonts installed. Manual render review remains required; the 231 remaining legacy topics are not certified as redesigned.
