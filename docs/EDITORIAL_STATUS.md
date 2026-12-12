# Editorial status / 教材编辑进度

The 100 lessons each have an individualized bilingual concept explanation, a worked question/answer, an original runnable coding reference, and an advanced experiment design. The 48 previously short paper cards have individualized bilingual mechanisms, questions/answers, and reproduction designs; ReAct and RAG retain their existing long-form guides.

`python scripts/publish_editorial.py` publishes these additions into the existing reading pages. `--check` checks the exact generated sections against the source notes and reference code. The publication workflow verifies generated pages before committing them to main.

This is a **complete first editorial pass**, not certification that every page is a full-length textbook chapter. Open-ended research assignments have reference designs; only tests actually executed by CI are verified. No author-reported benchmark score is presented as a local result. Existing 12 illustrated textbooks have 38 bilingual figure pairs; all legacy figure localization and manual aesthetic review remain separate work.

100 门课程均有逐课双语概念、手算题与答案、原始可运行代码答案和进阶实验方案。原有 48 篇较短论文均有独立机制、手算及复现方案，另两篇 ReAct/RAG 保留长文。运行发布脚本将内容合入阅读页；这是完整第一轮编辑覆盖，不代表每篇都达到长篇教材质量、全部研究题已有可运行扩展或完整复现。旧图中文化及人工逐图审美验收仍独立追踪。
