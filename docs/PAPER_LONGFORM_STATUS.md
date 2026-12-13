# Paper study guides / 论文精读

All **50/50 papers**, in English and Chinese, have published expanded study guides. Open the [English index](../papers/README.md) or [中文目录](../papers/README.zh-CN.md).

## Scope / 范围

The earlier four individually written long guides (Transformer, ReAct, RAG and PPO) are preserved. The other 46 papers now have eight sections covering motivation, mechanisms, mathematical models, worked examples, executable teaching checks, companion reference code, experimental design, failure modes and exercises with folded answers.

- 92 newly expanded Markdown pages; 276 localized companion-figure placements (existing course illustrations, not new original-paper plots).
- New guide length in Markdown characters: Chinese 4,903–6,069 (median 5,370); English 10,567–11,885 (median 11,267). Counts include code, links and formatting.
- The publication workflow executed 92 teaching checks and the eight earlier Transformer/PPO snippets, validated local links, preserved earlier editorial blocks and checked both homepages.
- These are expanded introductory-to-intermediate study guides with advanced reading and experiment pointers, not exhaustive line-by-line exegeses. Original-paper result tables and full training/benchmark replications have not been systematically reproduced.

[Verified publication](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/49051982959) · [Publication commit](https://github.com/chenhuiyu/agent-engineering-from-scratch/commit/62a31f9a56d4315a2ee2076cc757a5c76566c0b3)

## Maintenance

Edit the individually authored records under `editorial/paper-longform-*.json`, then run `python scripts/publish_paper_longform.py`. The check mode validates content synchronization and executes deterministic teaching checks. Existing course lab code is provided as a companion and is not an exact reproduction of each paper. Read the primary source for original experimental configurations and claims. No paper-reported performance is represented as our own measured result.

50 篇论文全部已有双语扩展教程；新增 46 篇采用统一八节结构。复用了课程教学插图，新增的是图文讲解和算术/逻辑检查，而非 46 套真实模型训练或 benchmark 实验。逐篇人工深度审稿、原文实验数据逐项核对、完整复现及专属新图仍未全部完成。
