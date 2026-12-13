# Editorial status / 教材编辑进度

## Published and verified / 已发布并通过检查

- 100 main lessons in English and Chinese: topic-specific concepts, worked questions and answers, complete original coding reference implementations and advanced research designs.
- 100 bilingual deep-dive companions: worked answers and research acceptance criteria.
- 50 bilingual paper guides: 48 expanded in this pass and two existing long-form guides (ReAct and RAG) preserved.
- 12 bilingual illustrated textbooks: 38 distinct figures in 76 localized SVG files.
- 261 legacy Mermaid source/SVG pairs retained with base-style normalization.
- 30 high-visibility diagrams individually redesigned, numbered and localized: 60 SVG files and 60 editable DOT sources, with both language versions linked from the reading pages. [Publication run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48994307768).

The publication changed 496 reading pages (200 main lesson pages, 200 deep-dive pages, 96 paper pages). The publication workflow verifies generated sections, navigation, deep-dive links, visual assets and original labs before publishing.

[Editorial verification run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48993830889) · [Visual migration verification run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48990232660)

## Reproduce / 本地复查

```bash
python scripts/publish_editorial.py --check
python scripts/check_deep_dives.py
python scripts/check_homepage.py
python scripts/check_visuals.py
python scripts/migrate_legacy_visuals.py --check
python scripts/build_localized_diagrams.py --check
python scripts/check.py
```

The hand-authored editorial source uses explicit English/Chinese pairs so mathematical notation is not interpreted as a language separator. The publisher changes only marked sections and preserves existing prose outside them.

## Remaining quality work / 尚未完成的质量工作

This is complete first-pass editorial coverage, **not** certification that every page is a full-length textbook chapter. Open research assignments have reference designs, not necessarily executed extensions. No full-paper replication is claimed. 30 of the 261 legacy diagram topics have new bilingual redesigns; the remaining 231 have not been individually redesigned or localized. Base CSS alone is not a reliable restyling of hand-authored SVG geometry. New figures have automated checks, not a claim of individual manual aesthetic acceptance. Full-length writing, additional figures, individual visual review and complete research implementations remain separately tracked.

100 门课的原始代码练习有完整参考实现，主讲义与进阶研读均附逐主题参考答案，50 篇论文均有机制讲解及复现指导。开放研究题有参考方案，不代表所有扩展已经运行。旧图统一基础样式但保留原始布局和标签，不代表全部中文化或逐张重新设计。第一轮编辑覆盖与完整长篇教材质量验收是不同标准。


**视觉迁移范围：30/261。** 首批高频图已重排并生成独立中英文 SVG 和 DOT 源文件，其余 231 幅尚未完成逐图重绘。嵌入的旧 Mermaid 源仅作历史机制参考，重绘版本以 localized-spec.json 和对应 DOT 为准。


## Long-form tutorial migration / 长篇教程版式改造

The main lessons 01–04 have been individually rewritten as full navigable tutorials (eight Markdown pages), replacing the duplicate editorial appendix with integrated examples, three or more localized figures per page, detailed implementation commentary, and worked exercises. The new [tutorial writing standard](TUTORIAL_STYLE.md) and manifest record the exact scope. The other 96 main lessons have not yet been migrated to this layout standard; previously expanded pages still retain their work.

第 01–04 课已按新标准重写为长篇双语教程，不再追加重复补充教材。其余 96 课尚未纳入此次版式迁移；此前已完成的长文继续保留。开放扩展代码与真实模型实验未全部实测，自动检查不是人工排版验收。


## Book layout V2 (verified)

All 100 chapters and 200 bilingual textbook pages have been structurally edited without deleting their technical content. The [publication run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/49042630811) verified all 1,000 localized question/solution blocks, 710 localized textbook figures, reference-code AST equivalence, local links and both homepages. Six chapters' missing research links were repaired to the actual shared benchmark or explicitly labeled research protocols. The V4 visual assets remain unchanged. See [paper long-form scope](PAPER_LONGFORM_STATUS.md) for the four full paper guides and 46 remaining reading cards. Manual render and technical-content review remain separate from CI.


## Paper guide publication (verified)

All 50 bilingual paper guides are published. The 46 newly expanded pairs were validated and published by [run 49051982959](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/49051982959). The first 4 longer guides were preserved. New content includes 92 executable teaching checks and 276 references to existing localized teaching figures, not new original-paper experimental figures. Read [the exact scope and limitations](PAPER_LONGFORM_STATUS.md).
