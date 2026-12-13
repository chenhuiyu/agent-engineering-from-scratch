# Figure ownership / 图表生成与验收

**Current authority:** [Visual style v4](VISUAL_STYLE-v4.md). The hand-authored textbook SVGs are the canonical published assets. The two old Node textbook generators are retired and fail before writing files. Historical algorithms remain under `scripts/legacy/` for inspection, not regeneration against the current asset directory.

- `python scripts/check_visuals.py`: validates textbook captions, paired locales, geometry, palette and existing reproducible research fixture data. It does not prove plotted data or aesthetic correctness on every individual image.
- `python scripts/build_localized_diagrams.py --check`: validates localized diagram text and matching dimensions. It does not regenerate SVGs from Graphviz.
- `python scripts/migrate_legacy_visuals.py --check`: validates legacy Mermaid SVG styling only.

A new figure must retain the localized pair, numbered caption, correct data and readable labels. Render and inspect both versions before publishing. Numerical plots should use axes, units and explicit assumptions; mascots should not replace numerical evidence. The historical [V1 visual design](VISUAL_STYLE.md) is superseded wherever it conflicts with V4.

旧版 Node 生成器已退役，不能覆盖 Muse 的现有 SVG。CI 继续检查图片结构、配对、图注与研究数据；手工审图和逐图数值核验仍必不可少。

## Mobile teaching examples / 手机端开篇图

The 98 chapter-specific example pairs are generated from
[`editorial/mobile-examples.json`](../editorial/mobile-examples.json) by
`python scripts/render_book_examples.py`. The pagination and backpressure examples
keep their bespoke layouts in `scripts/render_textbook_samples.py`. Both generators
have non-writing `--check` modes that CI runs alongside the full-book figure checks.

Each new example should let a reader predict an outcome, compare choices, or
spot an edge case. Keep the three panels about one mechanism. Use the figure
caption for the takeaway rather than packing a second article into the art,
and include the full comparison in the image's accessible text. Test at a
343 px content width, not just at the SVG's native resolution.
