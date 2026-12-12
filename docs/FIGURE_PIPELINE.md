# Figure ownership / 图表生成与验收

**Current authority:** [Visual style v4](VISUAL_STYLE-v4.md). The hand-authored textbook SVGs are the canonical published assets. The two old Node textbook generators are retired and fail before writing files. Historical algorithms remain under `scripts/legacy/` for inspection, not regeneration against the current asset directory.

- `python scripts/check_visuals.py`: validates textbook captions, paired locales, geometry, palette and existing reproducible research fixture data. It does not prove plotted data or aesthetic correctness on every individual image.
- `python scripts/build_localized_diagrams.py --check`: validates localized diagram text and matching dimensions. It does not regenerate SVGs from Graphviz.
- `python scripts/migrate_legacy_visuals.py --check`: validates legacy Mermaid SVG styling only.

A new figure must retain the localized pair, numbered caption, correct data and readable labels. Render and inspect both versions before publishing. Numerical plots should use axes, units and explicit assumptions; mascots should not replace numerical evidence. The historical [V1 visual design](VISUAL_STYLE.md) is superseded wherever it conflicts with V4.

旧版 Node 生成器已退役，不能覆盖 Muse 的现有 SVG。CI 继续检查图片结构、配对、图注与研究数据；手工审图和逐图数值核验仍必不可少。
