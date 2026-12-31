# Agent Engineering from Scratch

[English](README.md) · **简体中文**

**工具已经执行成功，Agent 却在保存结果前崩溃。重试会不会执行两次？**

带着这个问题读三课。先看 [01 的循环](lessons/06-agent-loop/TEXTBOOK.zh-CN.md)，找出工具结果回到模型的位置。再看 [32 的重试保护](lessons/13-harness/README.zh-CN.md) 和 [33 的检查点](lessons/27-checkpoint/README.zh-CN.md)。画两条时间线，分别记录外部工具已经做了什么、Agent 已经保存了什么。两条线之间的空白就是需要处理的故障窗口。

![Agent 工程实战：从工具调用到故障恢复和回归评估](docs/diagrams/home/agent-field-guide.zh-CN.svg)

**不用框架，从 Agent Loop 开始，做出能调用工具、能恢复、能评估的 Agent。**

[**从 01 开始 →**](lessons/06-agent-loop/TEXTBOOK.zh-CN.md)　·　[跑离线 Demo](#quickstart)　·　[课程主线](#contents)　·　[补充知识](#supplement)

`100 章双语教材`　`12 个离线项目`　`50 篇论文精读`

## 如何读这门课

- **读教材：** 完整教材共 100 章双语内容，每课一篇 `TEXTBOOK.zh-CN.md`。[从 01 开始 →](lessons/06-agent-loop/TEXTBOOK.zh-CN.md)，按编号顺序读；每课页面都链接了自己的教材章节。
- **先走主线：** 按顺序学完[主线](#contents)（01–61），再按需看[补充知识](#supplement)（S01–S13），[进阶专题](#进阶专题)（A01–A26）当选修。
- **会了就跳过：** 每个部分都写了学什么、什么情况下可以跳过、学完应能做到。
- **视频：** 100 课全部有视频版，见下面课表里的 🎥 视频链接。

<a name="quickstart"></a>

## 动手跑一次

已有仓库的话，从仓库根目录执行最后一行。Python 3.11+，**不需要 API Key 或 GPU**。

```bash
git clone --depth 1 https://github.com/chenhuiyu/agent-engineering-from-scratch.git
cd agent-engineering-from-scratch
python -m projects.demo durable
```

看到 `"status": "finished"`，再看 `trace`：Agent 先检查已完成步骤，再执行提取和校验。[跑故障恢复测试](projects/durable/README.zh-CN.md)可以验证重启后跳过已完成的本地步骤。这个离线实验不调用真实模型，也不承诺外部 API 的 exactly-once。

<a name="contents"></a>

## 主线 · 从 01 开始

**[01 Agent Loop 与终止条件](lessons/06-agent-loop/TEXTBOOK.zh-CN.md)** → **[02 工具调用与工具契约](lessons/05-tool-calling/TEXTBOOK.zh-CN.md)** → **[03 工作流、规划与 DAG](lessons/07-workflows-planning/TEXTBOOK.zh-CN.md)**

61 课主线按学习顺序编号；仓库路径仍用原课号，旧链接不变。

<a name="part-3"></a>

<details>
<summary><strong>01 · Agent 核心机制</strong></summary>

### 01 · Agent 核心机制

**学什么：** 从零构建 Agent Loop、工具调用、工作流、路由及有界搜索。

**什么情况下可以跳过：** 已有 Agent 开发经验且能实现状态、权限、终止和交接不变量，可跳过熟悉课；确定性工作流可先不学高级搜索。

**学完应能做到：** 构建有界、类型化、只读 Agent，同任务比较规划或搜索策略。

![Agent 核心机制、工具与推理规划](docs/diagrams/agent-loop.svg)

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [01. Agent Loop 与终止条件](lessons/06-agent-loop/README.zh-CN.md) | Agent 卡在同一件事上怎么办？给它明确的结束条件和最大步数。 | [练习](lessons/06-agent-loop/exercise.py) · [答案](lessons/06-agent-loop/solution.py) · [测试](lessons/06-agent-loop/test_lab.py) · [进阶](lessons/06-agent-loop/DEEP_DIVE.zh-CN.md) · [教材](lessons/06-agent-loop/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb) · [实验代码](lessons/06-agent-loop/research.py) · [🎥 视频](https://youtu.be/65fmHKoK0rQ) |
| [02. Tool Calling 与工具契约](lessons/05-tool-calling/README.zh-CN.md) | 让模型提出要查哪笔订单，但由代码确认工具和参数都合法才执行。 | [练习](lessons/05-tool-calling/exercise.py) · [答案](lessons/05-tool-calling/solution.py) · [测试](lessons/05-tool-calling/test_lab.py) · [进阶](lessons/05-tool-calling/DEEP_DIVE.zh-CN.md) · [教材](lessons/05-tool-calling/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb) · [实验代码](lessons/05-tool-calling/research.py) · [🎥 视频](https://youtu.be/Op2r7pjmtGQ) |
| [03. Workflow、规划与 DAG](lessons/07-workflows-planning/README.zh-CN.md) | 把复杂任务拆成几步：哪些可以并行，哪些必须等前一步完成？ | [练习](lessons/07-workflows-planning/exercise.py) · [答案](lessons/07-workflows-planning/solution.py) · [测试](lessons/07-workflows-planning/test_lab.py) · [进阶](lessons/07-workflows-planning/DEEP_DIVE.zh-CN.md) · [教材](lessons/07-workflows-planning/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/sFsxA7Yyjt0) |
| [04. MCP 与 JSON-RPC 基础](lessons/11-mcp/README.zh-CN.md) | 看懂 Agent 和 MCP 工具服务怎么握手、发现工具，再发起一次调用。 | [练习](lessons/11-mcp/exercise.py) · [答案](lessons/11-mcp/solution.py) · [测试](lessons/11-mcp/test_lab.py) · [进阶](lessons/11-mcp/DEEP_DIVE.zh-CN.md) · [教材](lessons/11-mcp/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/pRnZz-cpvqo) |
| [05. Multi-Agent 路由与交接](lessons/12-multi-agent/README.zh-CN.md) | 把请求交给合适的 Agent，同时明确谁负责真正执行会改变数据的操作。 | [练习](lessons/12-multi-agent/exercise.py) · [答案](lessons/12-multi-agent/solution.py) · [测试](lessons/12-multi-agent/test_lab.py) · [进阶](lessons/12-multi-agent/DEEP_DIVE.zh-CN.md) · [教材](lessons/12-multi-agent/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/0ij8IPyfYz4) |
| [06. 有界 Beam Search 与规划](lessons/53-beam-search/README.zh-CN.md) | 别看到眼前最好的选项就拍板。多保留几条候选路线，再比较后面的结果。 | [练习](lessons/53-beam-search/exercise.py) · [答案](lessons/53-beam-search/solution.py) · [测试](lessons/53-beam-search/test_lab.py) · [进阶](lessons/53-beam-search/DEEP_DIVE.zh-CN.md) · [教材](lessons/53-beam-search/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/c9asbJSOJTQ) |
| [07. UCB 上置信界探索](lessons/74-ucb/README.zh-CN.md) | 不知道哪个方案更好时，用 UCB 决定继续用熟悉的方案，还是试试证据还不够的那个。 | [练习](lessons/74-ucb/exercise.py) · [答案](lessons/74-ucb/solution.py) · [测试](lessons/74-ucb/test_lab.py) · [进阶](lessons/74-ucb/DEEP_DIVE.zh-CN.md) · [教材](lessons/74-ucb/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/_2U2Kf9i31I) |
| [08. Self-Consistency 与答案聚合](lessons/75-self-consistency/README.zh-CN.md) | 让模型独立回答几次，把写法不同但意思相同的答案归到一起再投票。 | [练习](lessons/75-self-consistency/exercise.py) · [答案](lessons/75-self-consistency/solution.py) · [测试](lessons/75-self-consistency/test_lab.py) · [进阶](lessons/75-self-consistency/DEEP_DIVE.zh-CN.md) · [教材](lessons/75-self-consistency/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/R35omiO5PpE) |
| [09. 独立验证器驱动 Best-of-N](lessons/76-best-of-n/README.zh-CN.md) | 让模型给出多个答案，再用独立的检查器选一个，而不是相信模型自评。 | [练习](lessons/76-best-of-n/exercise.py) · [答案](lessons/76-best-of-n/solution.py) · [测试](lessons/76-best-of-n/test_lab.py) · [进阶](lessons/76-best-of-n/DEEP_DIVE.zh-CN.md) · [教材](lessons/76-best-of-n/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/oW-vde6vxO4) |
| [10. A* 图搜索与可采纳启发式](lessons/77-a-star/README.zh-CN.md) | 给路径搜索一个到终点的距离估计，让它少走弯路，同时保住找最短路的保证。 | [练习](lessons/77-a-star/exercise.py) · [答案](lessons/77-a-star/solution.py) · [测试](lessons/77-a-star/test_lab.py) · [进阶](lessons/77-a-star/DEEP_DIVE.zh-CN.md) · [教材](lessons/77-a-star/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/SL5nxUOMU2U) |
| [11. 蒙特卡洛树搜索 UCT](lessons/78-mcts/README.zh-CN.md) | 计划的结果一时看不出来？用模拟试走几条路线，把更多次数留给更有希望的分支。 | [练习](lessons/78-mcts/exercise.py) · [答案](lessons/78-mcts/solution.py) · [测试](lessons/78-mcts/test_lab.py) · [进阶](lessons/78-mcts/DEEP_DIVE.zh-CN.md) · [教材](lessons/78-mcts/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/vqdIjVkaiUI) |
| [12. 依赖任务的关键路径规划](lessons/79-critical-path/README.zh-CN.md) | 找出拖住整个项目的那串任务，判断哪一步缩短后真的能让项目更早完成。 | [练习](lessons/79-critical-path/exercise.py) · [答案](lessons/79-critical-path/solution.py) · [测试](lessons/79-critical-path/test_lab.py) · [进阶](lessons/79-critical-path/DEEP_DIVE.zh-CN.md) · [教材](lessons/79-critical-path/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/xHaD5duhO-A) |

[↑ 返回总目录](#contents)

</details>

<a name="part-4"></a>

<details>
<summary><strong>02 · 上下文、检索与记忆</strong></summary>

### 02 · 上下文、检索与记忆

**学什么：** 在 Token 预算下选证据，构建检索与记忆，保留溯源并处理更正、删除和引用。

**什么情况下可以跳过：** IR/RecSys 工程师通过熟悉检索课验收即可跳过；检索经验不等于掌握压缩、记忆作用域和删除。

**学完应能做到：** 构建基于证据的助手，独立评价检索和回答，演示记忆更正测试。

![上下文工程、RAG 与记忆系统](docs/diagrams/rag-pipeline.svg)

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [13. Context Engineering 与预算分配](lessons/08-context-engineering/README.zh-CN.md) | 提示词塞不下所有资料时，先保住任务、约束和关键证据，再决定什么可以删。 | [练习](lessons/08-context-engineering/exercise.py) · [答案](lessons/08-context-engineering/solution.py) · [测试](lessons/08-context-engineering/test_lab.py) · [进阶](lessons/08-context-engineering/DEEP_DIVE.zh-CN.md) · [教材](lessons/08-context-engineering/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb) · [实验代码](lessons/08-context-engineering/research.py) · [🎥 视频](https://youtu.be/NVH81PeNrSM) |
| [14. 余弦几何与向量归一化](lessons/68-cosine-geometry/README.zh-CN.md) | 两个向量大小不同但方向相同，为什么仍然可能是同一个搜索意图？ | [练习](lessons/68-cosine-geometry/exercise.py) · [答案](lessons/68-cosine-geometry/solution.py) · [测试](lessons/68-cosine-geometry/test_lab.py) · [进阶](lessons/68-cosine-geometry/DEEP_DIVE.zh-CN.md) · [教材](lessons/68-cosine-geometry/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/dGTqovVe7Go) |
| [15. Embedding、向量检索与 RAG](lessons/09-rag-retrieval/README.zh-CN.md) | 给 Agent 接上自己的资料库，让它先找相关证据，再根据证据回答。 | [练习](lessons/09-rag-retrieval/exercise.py) · [答案](lessons/09-rag-retrieval/solution.py) · [测试](lessons/09-rag-retrieval/test_lab.py) · [进阶](lessons/09-rag-retrieval/DEEP_DIVE.zh-CN.md) · [教材](lessons/09-rag-retrieval/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb) · [实验代码](lessons/09-rag-retrieval/research.py) · [🎥 视频](https://youtu.be/oH2OL51Ltfs) |
| [16. 文档切分、索引与溯源](lessons/21-chunking/README.zh-CN.md) | 把长文切成能检索的小段，同时保留出处，让读者还能回到原文。 | [练习](lessons/21-chunking/exercise.py) · [答案](lessons/21-chunking/solution.py) · [测试](lessons/21-chunking/test_lab.py) · [进阶](lessons/21-chunking/DEEP_DIVE.zh-CN.md) · [教材](lessons/21-chunking/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/dHaKt2p96-I) |
| [17. BM25 关键词检索](lessons/22-bm25/README.zh-CN.md) | 搜索产品型号时，稀有词往往比重复出现的常用词有用。用 BM25 给它们打分。 | [练习](lessons/22-bm25/exercise.py) · [答案](lessons/22-bm25/solution.py) · [测试](lessons/22-bm25/test_lab.py) · [进阶](lessons/22-bm25/DEEP_DIVE.zh-CN.md) · [教材](lessons/22-bm25/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/Y1oHZ6GF5k8) |
| [18. 混合检索与 RRF](lessons/23-hybrid/README.zh-CN.md) | 把擅长找精确词的搜索和擅长找近义表达的搜索合起来，不必硬凑两套分数。 | [练习](lessons/23-hybrid/exercise.py) · [答案](lessons/23-hybrid/solution.py) · [测试](lessons/23-hybrid/test_lab.py) · [进阶](lessons/23-hybrid/DEEP_DIVE.zh-CN.md) · [教材](lessons/23-hybrid/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/kMKGiUTn-hg) |
| [19. 召回、MRR 与 nDCG](lessons/24-retrieval-metrics/README.zh-CN.md) | 拆开看搜索的两个问题：有没有找到对的资料，和对的资料排得够不够靠前。 | [练习](lessons/24-retrieval-metrics/exercise.py) · [答案](lessons/24-retrieval-metrics/solution.py) · [测试](lessons/24-retrieval-metrics/test_lab.py) · [进阶](lessons/24-retrieval-metrics/DEEP_DIVE.zh-CN.md) · [教材](lessons/24-retrieval-metrics/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/knadBE-ApNs) |
| [20. 后交互 Token 检索 MaxSim](lessons/63-maxsim/README.zh-CN.md) | 别把整篇文档压成一个分数：让查询里的每个 token 各自找文档中最匹配的 token。 | [练习](lessons/63-maxsim/exercise.py) · [答案](lessons/63-maxsim/solution.py) · [测试](lessons/63-maxsim/test_lab.py) · [进阶](lessons/63-maxsim/DEEP_DIVE.zh-CN.md) · [教材](lessons/63-maxsim/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/dHNnsfCXig4) |
| [21. 短期、长期记忆与 SQLite](lessons/10-memory/README.zh-CN.md) | 让 Agent 记住该记的事，用 SQLite 存下来，还能查到信息从哪来、怎么删。 | [练习](lessons/10-memory/exercise.py) · [答案](lessons/10-memory/solution.py) · [测试](lessons/10-memory/test_lab.py) · [进阶](lessons/10-memory/DEEP_DIVE.zh-CN.md) · [教材](lessons/10-memory/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb) · [实验代码](lessons/10-memory/research.py) · [🎥 视频](https://youtu.be/39zLCCpFnxg) |
| [22. 版本化记忆与冲突处理](lessons/25-memory-versioning/README.zh-CN.md) | 两个进程同时改同一条记忆时，发现冲突，别让后写的人悄悄覆盖前一个版本。 | [练习](lessons/25-memory-versioning/exercise.py) · [答案](lessons/25-memory-versioning/solution.py) · [测试](lessons/25-memory-versioning/test_lab.py) · [进阶](lessons/25-memory-versioning/DEEP_DIVE.zh-CN.md) · [教材](lessons/25-memory-versioning/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/Mx6AsSoge_8) |
| [23. 上下文压缩与证据保留](lessons/26-compaction/README.zh-CN.md) | 把长对话压成短记录，但留下用户目标、已做决定和能查回原文的引用。 | [练习](lessons/26-compaction/exercise.py) · [答案](lessons/26-compaction/solution.py) · [测试](lessons/26-compaction/test_lab.py) · [进阶](lessons/26-compaction/DEEP_DIVE.zh-CN.md) · [教材](lessons/26-compaction/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/8cQ5aAhU14k) |
| [24. 证据溯源与引用验证](lessons/37-grounding/README.zh-CN.md) | 引用的页面真能打开吗？打开后，它真的支持答案里的那句话吗？ | [练习](lessons/37-grounding/exercise.py) · [答案](lessons/37-grounding/solution.py) · [测试](lessons/37-grounding/test_lab.py) · [进阶](lessons/37-grounding/DEEP_DIVE.zh-CN.md) · [教材](lessons/37-grounding/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/ssiE3_4w__o) |
| [25. 记忆血缘、删除传播与派生产物](lessons/43-memory-lineage/README.zh-CN.md) | 删掉一条原始记忆时，找到由它生成的摘要等派生内容，避免旧信息继续被读到。 | [练习](lessons/43-memory-lineage/exercise.py) · [答案](lessons/43-memory-lineage/solution.py) · [测试](lessons/43-memory-lineage/test_lab.py) · [进阶](lessons/43-memory-lineage/DEEP_DIVE.zh-CN.md) · [教材](lessons/43-memory-lineage/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/OELXBMbn_EQ) |
| [26. 字节预算 LRU Cache](lessons/80-weighted-lru/README.zh-CN.md) | 缓存装不下时，按实际占用的字节腾空间，先移走最久没用的内容。 | [练习](lessons/80-weighted-lru/exercise.py) · [答案](lessons/80-weighted-lru/solution.py) · [测试](lessons/80-weighted-lru/test_lab.py) · [进阶](lessons/80-weighted-lru/DEEP_DIVE.zh-CN.md) · [教材](lessons/80-weighted-lru/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/D_ZHyQ1Ih2c) |
| [27. TTL 与时间感知记忆检索](lessons/81-memory-ttl/README.zh-CN.md) | 给会过时的记忆设有效期，例如营业时间到期后，Agent 就不应继续引用旧记录。 | [练习](lessons/81-memory-ttl/exercise.py) · [答案](lessons/81-memory-ttl/solution.py) · [测试](lessons/81-memory-ttl/test_lab.py) · [进阶](lessons/81-memory-ttl/DEEP_DIVE.zh-CN.md) · [教材](lessons/81-memory-ttl/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/MAP-IT2ljI4) |
| [28. 新鲜度、相关性与重要性记忆排序](lessons/82-memory-ranking/README.zh-CN.md) | 在新消息和老记录之间取舍：结合跟问题的相关性、信息的重要性和它有多新。 | [练习](lessons/82-memory-ranking/exercise.py) · [答案](lessons/82-memory-ranking/solution.py) · [测试](lessons/82-memory-ranking/test_lab.py) · [进阶](lessons/82-memory-ranking/DEEP_DIVE.zh-CN.md) · [教材](lessons/82-memory-ranking/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/pTFSG0URZg4) |
| [29. MMR 最大边际相关性与上下文多样性](lessons/83-mmr/README.zh-CN.md) | 找到第一条好资料后，下一条优先补充新信息，别选内容几乎一样的结果。 | [练习](lessons/83-mmr/exercise.py) · [答案](lessons/83-mmr/solution.py) · [测试](lessons/83-mmr/test_lab.py) · [进阶](lessons/83-mmr/DEEP_DIVE.zh-CN.md) · [教材](lessons/83-mmr/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/ULbLmQS2Cy8) |
| [30. 预算约束证据覆盖](lessons/84-evidence-cover/README.zh-CN.md) | 资料放不下时，优先选能覆盖更多问题的几份，不是单纯挑分数最高的。 | [练习](lessons/84-evidence-cover/exercise.py) · [答案](lessons/84-evidence-cover/solution.py) · [测试](lessons/84-evidence-cover/test_lab.py) · [进阶](lessons/84-evidence-cover/DEEP_DIVE.zh-CN.md) · [教材](lessons/84-evidence-cover/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/knvNY7qhF3w) |
| [31. 依赖感知的上下文打包](lessons/94-context-dependencies/README.zh-CN.md) | 挑选上下文时，别把代码片段和它依赖的定义拆开；装不下就别只塞半套。 | [练习](lessons/94-context-dependencies/exercise.py) · [答案](lessons/94-context-dependencies/solution.py) · [测试](lessons/94-context-dependencies/test_lab.py) · [进阶](lessons/94-context-dependencies/DEEP_DIVE.zh-CN.md) · [教材](lessons/94-context-dependencies/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/dWA39V9Phy4) |

[↑ 返回总目录](#contents)

</details>

<a name="part-5"></a>

<details>
<summary><strong>03 · 可靠性、安全与可观测性</strong></summary>

### 03 · 可靠性、安全与可观测性

**学什么：** 处理崩溃、权限、过载、成本、Deadline 和可观测性。

**什么情况下可以跳过：** 后端/SRE 可通过熟悉队列、事务、SLO 验收跳过；Agent 特有审批、不可信内容、租户隔离及不确定副作用不熟仍需学。

**学完应能做到：** 演示无重复模拟副作用的恢复、租户隔离、有界过载和失败 Trace。

![Harness、分布式系统与生产安全](docs/diagrams/production-topology.svg)

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [32. Harness、事务与幂等](lessons/13-harness/README.zh-CN.md) | 把状态、重试和防重复执行放在模型之外，让 Agent 失败后还能安全接着做。 | [练习](lessons/13-harness/exercise.py) · [答案](lessons/13-harness/solution.py) · [测试](lessons/13-harness/test_lab.py) · [进阶](lessons/13-harness/DEEP_DIVE.zh-CN.md) · [教材](lessons/13-harness/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb) · [实验代码](lessons/13-harness/research.py) · [🎥 视频](https://youtu.be/2mIN56hHjEA) |
| [33. 持久化任务检查点](lessons/27-checkpoint/README.zh-CN.md) | 每做完一步就记下来，让进程重启后知道哪些工作已经做过。 | [练习](lessons/27-checkpoint/exercise.py) · [答案](lessons/27-checkpoint/solution.py) · [测试](lessons/27-checkpoint/test_lab.py) · [进阶](lessons/27-checkpoint/DEEP_DIVE.zh-CN.md) · [教材](lessons/27-checkpoint/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/LgxQWJnpKLA) |
| [34. 事务 Outbox 与去重](lessons/28-outbox/README.zh-CN.md) | 业务写成功却忘了发事件？把它们记在同一笔事务里，接收端再防重复处理。 | [练习](lessons/28-outbox/exercise.py) · [答案](lessons/28-outbox/solution.py) · [测试](lessons/28-outbox/test_lab.py) · [进阶](lessons/28-outbox/DEEP_DIVE.zh-CN.md) · [教材](lessons/28-outbox/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/ucZc9vFxhU8) |
| [35. 确定性重放与事件溯源执行](lessons/40-deterministic-replay/README.zh-CN.md) | 用记录下来的事件重建当时的状态，不再调用一次模型或重做原来的操作。 | [练习](lessons/40-deterministic-replay/exercise.py) · [答案](lessons/40-deterministic-replay/solution.py) · [测试](lessons/40-deterministic-replay/test_lab.py) · [进阶](lessons/40-deterministic-replay/DEEP_DIVE.zh-CN.md) · [教材](lessons/40-deterministic-replay/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/LIPYCTmVEXQ) |
| [36. 分布式 Worker 租约与 Fencing Token](lessons/41-fencing-tokens/README.zh-CN.md) | 旧 worker 恢复后还想写数据？用递增编号，让存储只接受现任 worker 的写入。 | [练习](lessons/41-fencing-tokens/exercise.py) · [答案](lessons/41-fencing-tokens/solution.py) · [测试](lessons/41-fencing-tokens/test_lab.py) · [进阶](lessons/41-fencing-tokens/DEEP_DIVE.zh-CN.md) · [教材](lessons/41-fencing-tokens/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/mKPcTtydtmE) |
| [37. 部分工作流的 Saga 补偿](lessons/96-saga/README.zh-CN.md) | 配送失败时，先撤回付款预留，再释放库存，别把系统留在半完成状态。 | [练习](lessons/96-saga/exercise.py) · [答案](lessons/96-saga/solution.py) · [测试](lessons/96-saga/test_lab.py) · [进阶](lessons/96-saga/DEEP_DIVE.zh-CN.md) · [教材](lessons/96-saga/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/Ud2kXGATxXU) |
| [38. 安全、权限与人工审批](lessons/16-security/README.zh-CN.md) | 需要审批的操作由程序卡住，不能因为模型说「已经同意」就放行。 | [练习](lessons/16-security/exercise.py) · [答案](lessons/16-security/solution.py) · [测试](lessons/16-security/test_lab.py) · [进阶](lessons/16-security/DEEP_DIVE.zh-CN.md) · [教材](lessons/16-security/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/zzeIZBqgdVc) |
| [39. 审批绑定与防重放](lessons/29-approval/README.zh-CN.md) | 批准的是这笔操作和这组参数，换了内容或过了有效期就得重新确认。 | [练习](lessons/29-approval/exercise.py) · [答案](lessons/29-approval/solution.py) · [测试](lessons/29-approval/test_lab.py) · [进阶](lessons/29-approval/DEEP_DIVE.zh-CN.md) · [教材](lessons/29-approval/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/yh0YG0VoU3I) |
| [40. 多租户隔离与检索 ACL](lessons/30-tenant-isolation/README.zh-CN.md) | 在搜索排序前就排除用户无权看的资料，别等模型读完再遮住答案。 | [练习](lessons/30-tenant-isolation/exercise.py) · [答案](lessons/30-tenant-isolation/solution.py) · [测试](lessons/30-tenant-isolation/test_lab.py) · [进阶](lessons/30-tenant-isolation/DEEP_DIVE.zh-CN.md) · [教材](lessons/30-tenant-isolation/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/SIHwuGd0XwE) |
| [41. Prompt Injection 与权限信任边界](lessons/42-authority-boundaries/README.zh-CN.md) | 网页或工具返回的文字只能提供信息，不能替用户授权下一步操作。 | [练习](lessons/42-authority-boundaries/exercise.py) · [答案](lessons/42-authority-boundaries/solution.py) · [测试](lessons/42-authority-boundaries/test_lab.py) · [进阶](lessons/42-authority-boundaries/DEEP_DIVE.zh-CN.md) · [教材](lessons/42-authority-boundaries/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/TyKutq5zXII) |
| [42. 工具网络出口白名单策略](lessons/95-egress-policy/README.zh-CN.md) | 让工具只能连接明确允许的服务，避免请求意外发往其他地址。 | [练习](lessons/95-egress-policy/exercise.py) · [答案](lessons/95-egress-policy/solution.py) · [测试](lessons/95-egress-policy/test_lab.py) · [进阶](lessons/95-egress-policy/DEEP_DIVE.zh-CN.md) · [教材](lessons/95-egress-policy/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/iM_nWH_X0O8) |
| [43. 生产可靠性与 Circuit Breaker](lessons/17-production/README.zh-CN.md) | 下游服务反复失败时先暂停调用，等它恢复再少量试探，别一直把请求堆过去。 | [练习](lessons/17-production/exercise.py) · [答案](lessons/17-production/solution.py) · [测试](lessons/17-production/test_lab.py) · [进阶](lessons/17-production/DEEP_DIVE.zh-CN.md) · [教材](lessons/17-production/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/Aww3b7xw1Ow) |
| [44. Token Bucket 限流与准入](lessons/31-rate-limit/README.zh-CN.md) | 平时控制请求速度，偶尔来的小高峰可以放过去，但不能一直超量。 | [练习](lessons/31-rate-limit/exercise.py) · [答案](lessons/31-rate-limit/solution.py) · [测试](lessons/31-rate-limit/test_lab.py) · [进阶](lessons/31-rate-limit/DEEP_DIVE.zh-CN.md) · [教材](lessons/31-rate-limit/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/vedL9a-lYmA) |
| [45. 成本预算与预留](lessons/32-budget/README.zh-CN.md) | 几个工具同时花钱时，先为每次调用预留预算，返回后再按实际花费结算。 | [练习](lessons/32-budget/exercise.py) · [答案](lessons/32-budget/solution.py) · [测试](lessons/32-budget/test_lab.py) · [进阶](lessons/32-budget/DEEP_DIVE.zh-CN.md) · [教材](lessons/32-budget/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/YBE_H4DJ7OU) |
| [46. 有界队列与背压](lessons/38-backpressure/README.zh-CN.md) | 任务排得比处理得快时，队列满了就明确等待或拒绝，别让等待继续涨。 | [练习](lessons/38-backpressure/exercise.py) · [答案](lessons/38-backpressure/solution.py) · [测试](lessons/38-backpressure/test_lab.py) · [进阶](lessons/38-backpressure/DEEP_DIVE.zh-CN.md) · [教材](lessons/38-backpressure/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/QMQ5OBUwg7c) |
| [47. 变成本工具的亏损轮询调度](lessons/88-fair-queue/README.zh-CN.md) | 让耗时长短不一的任务公平轮转，小任务不用被拖住，大任务也能排到。 | [练习](lessons/88-fair-queue/exercise.py) · [答案](lessons/88-fair-queue/solution.py) · [测试](lessons/88-fair-queue/test_lab.py) · [进阶](lessons/88-fair-queue/DEEP_DIVE.zh-CN.md) · [教材](lessons/88-fair-queue/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/pMvvXAzA2sc) |
| [48. 端到端 Deadline 传播](lessons/97-deadline-propagation/README.zh-CN.md) | 用户只愿等五秒，就让每个下游步骤共享这五秒，别让它们各自再等五秒。 | [练习](lessons/97-deadline-propagation/exercise.py) · [答案](lessons/97-deadline-propagation/solution.py) · [测试](lessons/97-deadline-propagation/test_lab.py) · [进阶](lessons/97-deadline-propagation/DEEP_DIVE.zh-CN.md) · [教材](lessons/97-deadline-propagation/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/eMudfrr1I8I) |
| [49. Tracing、Metrics 与 Debugging](lessons/15-observability/README.zh-CN.md) | 一次请求慢在哪？把检索、模型和工具的耗时串在同一条轨迹里看。 | [练习](lessons/15-observability/exercise.py) · [答案](lessons/15-observability/solution.py) · [测试](lessons/15-observability/test_lab.py) · [进阶](lessons/15-observability/DEEP_DIVE.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb) · [教材](lessons/15-observability/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/B5R93VqEKvk) |
| [50. Trace 采样与无偏指标估计](lessons/44-trace-sampling/README.zh-CN.md) | 不必保存所有请求的完整轨迹；只留一部分时，也要知道怎样估计整体表现。 | [练习](lessons/44-trace-sampling/exercise.py) · [答案](lessons/44-trace-sampling/solution.py) · [测试](lessons/44-trace-sampling/test_lab.py) · [进阶](lessons/44-trace-sampling/DEEP_DIVE.zh-CN.md) · [教材](lessons/44-trace-sampling/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/_xSESc5MLzk) |
| [51. SLO 错误预算与燃烧率](lessons/87-error-budget/README.zh-CN.md) | 服务允许失败多少？看看错误预算消耗得有多快，再决定是观察还是报警。 | [练习](lessons/87-error-budget/exercise.py) · [答案](lessons/87-error-budget/solution.py) · [测试](lessons/87-error-budget/test_lab.py) · [进阶](lessons/87-error-budget/DEEP_DIVE.zh-CN.md) · [教材](lessons/87-error-budget/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/Ev15Ge3z7sk) |

[↑ 返回总目录](#contents)

</details>

<a name="part-6"></a>

<details>
<summary><strong>04 · 评估、路由与发布</strong></summary>

### 04 · 评估、路由与发布

**学什么：** 评价结果、轨迹及统计不确定性，分析质量成本取舍和发布门槛。

**什么情况下可以跳过：** 有实验统计经验者通过配对/分组评估验收后可跳过熟悉统计；终态评估、Agent 发布护栏不熟仍需学。

**学完应能做到：** 冻结留出集，配对比较两策略效果与成本，定义回滚准则。

![评估科学、模型选择与发布](docs/diagrams/mermaid/14-evaluation.svg)

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [52. Evaluation 与回归测试](lessons/14-evaluation/README.zh-CN.md) | 用一组固定任务对比改动前后，检查 Agent 是真的更会做事，还是只是说得更顺。 | [练习](lessons/14-evaluation/exercise.py) · [答案](lessons/14-evaluation/solution.py) · [测试](lessons/14-evaluation/test_lab.py) · [进阶](lessons/14-evaluation/DEEP_DIVE.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb) · [教材](lessons/14-evaluation/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/oISabgjk1uA) |
| [53. 轨迹评估与状态验证](lessons/34-trace-evals/README.zh-CN.md) | 别只看 Agent 说「搞定了」；核对它调用了什么，以及系统最后真的变成什么样。 | [练习](lessons/34-trace-evals/exercise.py) · [答案](lessons/34-trace-evals/solution.py) · [测试](lessons/34-trace-evals/test_lab.py) · [进阶](lessons/34-trace-evals/DEEP_DIVE.zh-CN.md) · [教材](lessons/34-trace-evals/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/zykSyq7wtgw) |
| [54. 配对评估与 Bootstrap 置信区间](lessons/33-paired-evals/README.zh-CN.md) | 让新旧方案做同一批题，再估计这次提升有多大、波动有多少。 | [练习](lessons/33-paired-evals/exercise.py) · [答案](lessons/33-paired-evals/solution.py) · [测试](lessons/33-paired-evals/test_lab.py) · [进阶](lessons/33-paired-evals/DEEP_DIVE.zh-CN.md) · [教材](lessons/33-paired-evals/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb) · [实验代码](lessons/33-paired-evals/research.py) · [🎥 视频](https://youtu.be/6M2XN5f8Jqk) |
| [55. 评估数据泄漏与分组留出](lessons/46-grouped-eval-splits/README.zh-CN.md) | 把同一来源的相似样本放在同一侧，避免测试集里出现模型见过的近重复题。 | [练习](lessons/46-grouped-eval-splits/exercise.py) · [答案](lessons/46-grouped-eval-splits/solution.py) · [测试](lessons/46-grouped-eval-splits/test_lab.py) · [进阶](lessons/46-grouped-eval-splits/DEEP_DIVE.zh-CN.md) · [教材](lessons/46-grouped-eval-splits/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/dPBFLkvSJqQ) |
| [56. 置信度校准与选择性预测](lessons/45-calibration-abstention/README.zh-CN.md) | 模型说有九成把握时，它真的大约十次对九次吗？再决定置信度低到多少就该拒答。 | [练习](lessons/45-calibration-abstention/exercise.py) · [答案](lessons/45-calibration-abstention/solution.py) · [测试](lessons/45-calibration-abstention/test_lab.py) · [进阶](lessons/45-calibration-abstention/DEEP_DIVE.zh-CN.md) · [教材](lessons/45-calibration-abstention/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/rpsZkzxYAsA) |
| [57. ECE 与可靠性分箱](lessons/85-ece/README.zh-CN.md) | 把预测按置信度分组，看看自称很有把握的那些，实际错得有多频繁。 | [练习](lessons/85-ece/exercise.py) · [答案](lessons/85-ece/solution.py) · [测试](lessons/85-ece/test_lab.py) · [进阶](lessons/85-ece/DEEP_DIVE.zh-CN.md) · [教材](lessons/85-ece/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/6g1RIHHPbZE) |
| [58. 配对二元检验：精确 McNemar](lessons/86-mcnemar/README.zh-CN.md) | 新旧方案都对的题没法分胜负。只统计一个答对、另一个答错的题，判断哪边真的占优。 | [练习](lessons/86-mcnemar/exercise.py) · [答案](lessons/86-mcnemar/solution.py) · [测试](lessons/86-mcnemar/test_lab.py) · [进阶](lessons/86-mcnemar/DEEP_DIVE.zh-CN.md) · [教材](lessons/86-mcnemar/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/6O-Aj5T2dQM) |
| [59. 模型级联与质量成本前沿](lessons/36-model-routing/README.zh-CN.md) | 简单请求先用便宜模型，难题再升级；用实验看能省多少、会漏掉什么。 | [练习](lessons/36-model-routing/exercise.py) · [答案](lessons/36-model-routing/solution.py) · [测试](lessons/36-model-routing/test_lab.py) · [进阶](lessons/36-model-routing/DEEP_DIVE.zh-CN.md) · [教材](lessons/36-model-routing/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/jV8QWY3ESWw) |
| [60. 灰度发布与门槛](lessons/35-release-gates/README.zh-CN.md) | 先放一小部分流量给新版，预先说好看哪些指标、坏到什么程度就回滚。 | [练习](lessons/35-release-gates/exercise.py) · [答案](lessons/35-release-gates/solution.py) · [测试](lessons/35-release-gates/test_lab.py) · [进阶](lessons/35-release-gates/DEEP_DIVE.zh-CN.md) · [教材](lessons/35-release-gates/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/uRaLZeOvsO0) |
| [61. 有限样本无偏 pass@k](lessons/62-pass-at-k/README.zh-CN.md) | 如果一道题允许生成多份答案，估计前 k 次里至少有一次答对的概率。 | [练习](lessons/62-pass-at-k/exercise.py) · [答案](lessons/62-pass-at-k/solution.py) · [测试](lessons/62-pass-at-k/test_lab.py) · [进阶](lessons/62-pass-at-k/DEEP_DIVE.zh-CN.md) · [教材](lessons/62-pass-at-k/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/BQTGWsZJRlQ) |

[↑ 返回总目录](#contents)

</details>

<a name="supplement"></a>

## 补充知识 · 缺什么补什么

[Python 与系统基础](docs/foundations/README.zh-CN.md) · [游标分页](lessons/02-http-pagination/TEXTBOOK.zh-CN.md) · [LLM 与结构化输出](lessons/04-llm-foundations/TEXTBOOK.zh-CN.md)。这些内容不占主线课号。

<a name="part-0"></a>

<details>
<summary><strong>零基础预科</strong></summary>

### 零基础预科

**学什么：** 安装 Python、写第一段程序、读失败测试，再按需学习数学与系统知识。

**什么情况下可以跳过：** 能运行 Python，熟悉函数、列表、字典、循环、异常处理及 HTTP 请求/响应即可跳过相应基础；不熟的概念按需补。

**学完应能做到：** 写函数统计消息角色并读懂失败断言。

**从这里开始：** [零基础入门](textbook/START.zh-CN.md) · [第一段 Python 代码](textbook/zero.py) · [单元测试](textbook/test_zero.py)

### 14 篇基础知识长讲义

配合对应实验使用的长篇讲义：概念、实例、边界情况与附加练习，每篇按 150 行以内拆成多部分，从第 1 部分开始读，第 1 部分列出全部篇目。

![LLM 基础：预测就是全部诀窍，其余都是脚手架](docs/diagrams/mermaid/foundations-03-llm.svg)

| 讲义 | 内容要点 |
|---|---|
| [Python 工程基础，第 1 部分](docs/foundations/01-python.zh-CN.md) | 从一次请求到一个可靠函数：入门实验中的数据结构、类型、校验与授权。 |
| [Python 工程基础，第 2 部分](docs/foundations/01-python-part-2.zh-CN.md) | 别名陷阱：可变默认参数与被共享的历史列表。 |
| [Python 工程基础，第 3 部分](docs/foundations/01-python-part-3.zh-CN.md) | 确定性测试即契约：注入依赖，而非每次都调真实 API。 |
| [HTTP、API、数据库与异步基础，第 1 部分](docs/foundations/02-http.zh-CN.md) | HTTP 与异步实验里的方法、状态码与分页；幂等与租户隔离在后续章节回归。 |
| [HTTP、API、数据库与异步基础，第 2 部分](docs/foundations/02-http-part-2.zh-CN.md) | 只重试瞬时故障；超时不证明写入失败；带抖动的退避。 |
| [HTTP、API、数据库与异步基础，第 3 部分](docs/foundations/02-http-part-3.zh-CN.md) | 行、主键、索引与事务；参数化查询，绝不拼接字符串。 |
| [LLM、概率与推理基础，第 1 部分](docs/foundations/03-llm.zh-CN.md) | LLM 预测下一段文本：其余一切都是围绕预测的脚手架。 |
| [LLM、概率与推理基础，第 2 部分](docs/foundations/03-llm-part-2.zh-CN.md) | 缩放点积注意力、KV cache 与上下文窗口——它不是数据库。 |
| [LLM、概率与推理基础，第 3 部分](docs/foundations/03-llm-part-3.zh-CN.md) | Prompting 加上下文工程：每次只改一个变量，对照固定评估用例。 |
| [Embedding、检索与记忆基础，第 1 部分](docs/foundations/04-retrieval.zh-CN.md) | 先检索、再根据证据生成：RAG，记忆是时间维度上的检索。 |
| [Embedding、检索与记忆基础，第 2 部分](docs/foundations/04-retrieval-part-2.zh-CN.md) | 从摄取到有据回答：BM25、稠密、混合、RRF、重排与 ANN 取舍。 |
| [Embedding、检索与记忆基础，第 3 部分](docs/foundations/04-retrieval-part-3.zh-CN.md) | Recall/MRR/nDCG、groundedness、无证据可拒答、排序前执行检索 ACL。 |
| [生产系统、评估与可靠性，第 1 部分](docs/foundations/05-production.zh-CN.md) | “生产”意味着出问题时仍为真实用户持续运行——且你能证明。 |
| [生产系统、评估与可靠性，第 2 部分](docs/foundations/05-production-part-2.zh-CN.md) | SLI、SLO 与时延百分位：先建基线，合成演示证明不了可用性。 |

### 5 篇基础速览

为每篇长讲义所假设的前置知识准备的 plain-language 入口：一次一个概念，配一个小例子。如果某个概念已经很熟悉，直接跳过——长讲义才是课程真正开始的地方。

![一个程序的构成单元：变量、函数、列表与字典、JSON、错误与测试](docs/diagrams/mermaid/basics-python-basics-1.svg)

| 页面 | 内容要点 |
|---|---|
| [Python 基础](docs/basics/python-basics.zh-CN.md) | 通往 Python 长讲义的入口：一次一个概念，配可运行小例子。 |
| [HTTP 基础](docs/basics/http-basics.zh-CN.md) | 通往 HTTP 长讲义的入口：请求、响应与状态码。 |
| [LLM 基础：token、概率与采样](docs/basics/llm-basics.zh-CN.md) | token、概率分布与采样，零背景假设。 |
| [检索基础：向量、embedding 与相似度](docs/basics/retrieval-basics.zh-CN.md) | 向量、embedding 与相似度，零背景假设。 |
| [生产基础：时延、百分位、SLO 与评估](docs/basics/production-basics.zh-CN.md) | 时延、吞吐、百分位与 SLO，plain-language 讲解。 |

[↑ 返回总目录](#contents)

</details>

<a name="part-1"></a>

<details>
<summary><strong>Python、HTTP、异步与 SQL</strong></summary>

### Python、HTTP、异步与 SQL

**学什么：** 写可靠的 Python API 客户端，理解 HTTP、异步并发与原子状态更新。

**什么情况下可以跳过：** 能独立实现游标分页、有界异步 Worker、SQL 条件更新及失败测试即可跳过熟悉章节。

**学完应能做到：** 实现识别游标环、处理瞬态故障并有界终止的客户端。

![编程与计算机系统基础](docs/diagrams/localized/01-python-data.zh-CN.svg)

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [S01. Python 数据与消息协议](lessons/01-python-data/README.zh-CN.md) | 把聊天消息和工具结果整理成结构清楚的 Python 数据，方便校验和保存。 | [练习](lessons/01-python-data/exercise.py) · [答案](lessons/01-python-data/solution.py) · [测试](lessons/01-python-data/test_lab.py) · [进阶](lessons/01-python-data/DEEP_DIVE.zh-CN.md) · [教材](lessons/01-python-data/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/P1ys5O4Ucok) |
| [S02. HTTP、REST API 与游标分页](lessons/02-http-pagination/README.zh-CN.md) | 接口一次只给一页时，用游标接着取；看懂为什么按行数翻页可能漏掉或重复订单。 | [练习](lessons/02-http-pagination/exercise.py) · [答案](lessons/02-http-pagination/solution.py) · [测试](lessons/02-http-pagination/test_lab.py) · [进阶](lessons/02-http-pagination/DEEP_DIVE.zh-CN.md) · [教材](lessons/02-http-pagination/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb) · [实验代码](lessons/02-http-pagination/research.py) · [🎥 视频](https://youtu.be/cg_er-0fbJI) |
| [S03. 异步 I/O、超时与并发](lessons/03-async-resilience/README.zh-CN.md) | 同时调用多个接口时，限制一起跑的任务数，并让超时的请求及时退出。 | [练习](lessons/03-async-resilience/exercise.py) · [答案](lessons/03-async-resilience/solution.py) · [测试](lessons/03-async-resilience/test_lab.py) · [进阶](lessons/03-async-resilience/DEEP_DIVE.zh-CN.md) · [教材](lessons/03-async-resilience/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb) · [🎥 视频](https://youtu.be/HRXeOrx6duc) |
| [S04. SQL 事务与原子状态更新](lessons/39-sql-transactions/README.zh-CN.md) | 扣预算和记操作必须一起成功；任何一步失败，都不留下只改了一半的数据。 | [练习](lessons/39-sql-transactions/exercise.py) · [答案](lessons/39-sql-transactions/solution.py) · [测试](lessons/39-sql-transactions/test_lab.py) · [进阶](lessons/39-sql-transactions/DEEP_DIVE.zh-CN.md) · [教材](lessons/39-sql-transactions/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/yI8ANXbx8ik) |

[↑ 返回总目录](#contents)

</details>

<a name="part-2"></a>

<details>
<summary><strong>LLM、概率与解码基础</strong></summary>

### LLM、概率与解码基础

**学什么：** 理解 Token、概率、自回归生成，实现稳定采样、结构化输出与流式处理。

**什么情况下可以跳过：** MLE/NLP 工程师通过 Tokenization、NLL、采样实验后可跳过熟悉课；流式、重试和校验不熟仍需补。

**学完应能做到：** 解释合法 JSON 不保证正确；安全组装分裂事件，不执行半截参数。

![大模型原理与应用工程](docs/diagrams/localized/04-llm-foundations.zh-CN.svg)

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [S05. LLM 基础与结构化输出](lessons/04-llm-foundations/README.zh-CN.md) | 弄懂模型为何逐个生成 token，并让输出符合程序能检查的结构。 | [练习](lessons/04-llm-foundations/exercise.py) · [答案](lessons/04-llm-foundations/solution.py) · [测试](lessons/04-llm-foundations/test_lab.py) · [进阶](lessons/04-llm-foundations/DEEP_DIVE.zh-CN.md) · [教材](lessons/04-llm-foundations/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb) · [🎥 视频](https://youtu.be/FOeOODcWH-A) |
| [S06. BPE 分词：单步合并](lessons/65-bpe/README.zh-CN.md) | 亲手做一次 BPE：找出最常见的相邻符号，把它们合成一个新 token。 | [练习](lessons/65-bpe/exercise.py) · [答案](lessons/65-bpe/solution.py) · [测试](lessons/65-bpe/test_lab.py) · [进阶](lessons/65-bpe/DEEP_DIVE.zh-CN.md) · [教材](lessons/65-bpe/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/jMEtfmGY9QM) |
| [S07. 带 Mask 的序列负对数似然](lessons/66-masked-nll/README.zh-CN.md) | 计算语言模型的预测损失，只给该评分的位置算分，忽略填充或遮罩位置。 | [练习](lessons/66-masked-nll/exercise.py) · [答案](lessons/66-masked-nll/solution.py) · [测试](lessons/66-masked-nll/test_lab.py) · [进阶](lessons/66-masked-nll/DEEP_DIVE.zh-CN.md) · [教材](lessons/66-masked-nll/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/xP0wGj85CmY) |
| [S08. 熵、交叉熵与 KL 散度](lessons/67-information-theory/README.zh-CN.md) | 区分「有多不确定」和「两个概率分布差多少」，用小例子算清三个常用指标。 | [练习](lessons/67-information-theory/exercise.py) · [答案](lessons/67-information-theory/solution.py) · [测试](lessons/67-information-theory/test_lab.py) · [进阶](lessons/67-information-theory/DEEP_DIVE.zh-CN.md) · [教材](lessons/67-information-theory/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/3ByoMWQhOC0) |
| [S09. 数值稳定性与采样](lessons/18-sampling/README.zh-CN.md) | 把模型分数稳稳地转成概率，再试试温度和 top-p 怎么改变生成结果。 | [练习](lessons/18-sampling/exercise.py) · [答案](lessons/18-sampling/solution.py) · [测试](lessons/18-sampling/test_lab.py) · [进阶](lessons/18-sampling/DEEP_DIVE.zh-CN.md) · [教材](lessons/18-sampling/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/yzEhUDKcxPE) |
| [S10. 有限语言约束解码](lessons/64-constrained-decoding/README.zh-CN.md) | 已知输出只能是几种格式时，每一步都只让模型生成还能通往合法结果的 token。 | [练习](lessons/64-constrained-decoding/exercise.py) · [答案](lessons/64-constrained-decoding/solution.py) · [测试](lessons/64-constrained-decoding/test_lab.py) · [进阶](lessons/64-constrained-decoding/DEEP_DIVE.zh-CN.md) · [教材](lessons/64-constrained-decoding/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/heqJK3OfKk8) |
| [S11. 流式响应与事件组装](lessons/19-streaming/README.zh-CN.md) | 流式接口把数据切成几块发过来，学会拼成完整事件，并确认什么时候真的结束。 | [练习](lessons/19-streaming/exercise.py) · [答案](lessons/19-streaming/solution.py) · [测试](lessons/19-streaming/test_lab.py) · [进阶](lessons/19-streaming/DEEP_DIVE.zh-CN.md) · [教材](lessons/19-streaming/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/LZmQjIipU0E) |
| [S12. 流式停止序列检测](lessons/69-stop-sequences/README.zh-CN.md) | 停止标记被切在两段输出里也要找得到，还不能把已经确认的正常文字吞掉。 | [练习](lessons/69-stop-sequences/exercise.py) · [答案](lessons/69-stop-sequences/solution.py) · [测试](lessons/69-stop-sequences/test_lab.py) · [进阶](lessons/69-stop-sequences/DEEP_DIVE.zh-CN.md) · [教材](lessons/69-stop-sequences/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/tGZqyQ5h9mM) |
| [S13. Deadline、重试与抖动](lessons/20-retry/README.zh-CN.md) | 只重试可能恢复的错误，给重试间隔加一点随机性，并遵守整次请求的截止时间。 | [练习](lessons/20-retry/exercise.py) · [答案](lessons/20-retry/solution.py) · [测试](lessons/20-retry/test_lab.py) · [进阶](lessons/20-retry/DEEP_DIVE.zh-CN.md) · [教材](lessons/20-retry/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/KVP0hUn-wXo) |

[↑ 返回总目录](#contents)

</details>

## 进阶专题

主线之外，按方向选修：后训练、推理系统、Coding Agent 和语音。

<a name="part-7"></a>

<details>
<summary><strong>A · 强化学习与后训练</strong></summary>

### A · 强化学习与后训练

**学什么：** 推导价值更新、策略梯度、GAE、PPO、DPO、GRPO、RLOO 及奖励审计。

**什么情况下可以跳过：** 仅做应用/FDE 且不训练策略可选学；RL 研究者可通过推导和实验跳过熟悉目标函数。

**学完应能做到：** 复现小型策略梯度实验，区分教学组件与完整 LLM 训练。

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [A01. MDP 价值迭代与 Bellman 最优性](lessons/70-value-iteration/README.zh-CN.md) | 知道每个动作会把你带到哪里时，反复更新估值，找出长期回报更好的策略。 | [练习](lessons/70-value-iteration/exercise.py) · [答案](lessons/70-value-iteration/solution.py) · [测试](lessons/70-value-iteration/test_lab.py) · [进阶](lessons/70-value-iteration/DEEP_DIVE.zh-CN.md) · [教材](lessons/70-value-iteration/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/PwSbwYjdNJI) |
| [A02. 折扣回报与终止掩码](lessons/47-discounted-returns/README.zh-CN.md) | 把未来奖励折算到现在，到了本轮结束就截断，别把下一轮奖励算进来。 | [练习](lessons/47-discounted-returns/exercise.py) · [答案](lessons/47-discounted-returns/solution.py) · [测试](lessons/47-discounted-returns/test_lab.py) · [进阶](lessons/47-discounted-returns/DEEP_DIVE.zh-CN.md) · [教材](lessons/47-discounted-returns/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/ttKY4jgwcIo) |
| [A03. 表格 Q-learning 更新](lessons/71-q-learning/README.zh-CN.md) | 不用事先知道环境规则，也能靠每次试出来的奖励，更新「这个状态下该做什么」。 | [练习](lessons/71-q-learning/exercise.py) · [答案](lessons/71-q-learning/solution.py) · [测试](lessons/71-q-learning/test_lab.py) · [进阶](lessons/71-q-learning/DEEP_DIVE.zh-CN.md) · [教材](lessons/71-q-learning/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/I-E_qw1XCVk) |
| [A04. 可验证 Bandit 上的 REINFORCE](lessons/52-reinforce-bandit/README.zh-CN.md) | 在一个能算出正确梯度的小任务里，看 REINFORCE 怎么让高奖励动作更常出现。 | [练习](lessons/52-reinforce-bandit/exercise.py) · [答案](lessons/52-reinforce-bandit/solution.py) · [测试](lessons/52-reinforce-bandit/test_lab.py) · [进阶](lessons/52-reinforce-bandit/DEEP_DIVE.zh-CN.md) · [教材](lessons/52-reinforce-bandit/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/_TpidYoqvU0) |
| [A05. 广义优势估计 GAE](lessons/48-gae/README.zh-CN.md) | 把几步奖励和价值估计合起来，衡量一次动作到底比原先预期好多少。 | [练习](lessons/48-gae/exercise.py) · [答案](lessons/48-gae/solution.py) · [测试](lessons/48-gae/test_lab.py) · [进阶](lessons/48-gae/DEEP_DIVE.zh-CN.md) · [教材](lessons/48-gae/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/D_3cGNGWx30) |
| [A06. PPO 裁剪代理目标](lessons/49-ppo-objective/README.zh-CN.md) | 看懂 PPO 为什么限制策略单次更新的收益，再动手算正、负优势会怎样。 | [练习](lessons/49-ppo-objective/exercise.py) · [答案](lessons/49-ppo-objective/solution.py) · [测试](lessons/49-ppo-objective/test_lab.py) · [进阶](lessons/49-ppo-objective/DEEP_DIVE.zh-CN.md) · [教材](lessons/49-ppo-objective/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb) · [实验代码](lessons/49-ppo-objective/research.py) · [🎥 视频](https://youtu.be/aCA0ci-gY_Q) |
| [A07. DPO 成对偏好损失](lessons/50-dpo-loss/README.zh-CN.md) | 拿同一问题的一好一坏两个答案，训练模型更偏向好答案，同时以参考模型为基准。 | [练习](lessons/50-dpo-loss/exercise.py) · [答案](lessons/50-dpo-loss/solution.py) · [测试](lessons/50-dpo-loss/test_lab.py) · [进阶](lessons/50-dpo-loss/DEEP_DIVE.zh-CN.md) · [教材](lessons/50-dpo-loss/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/a_GrJAhLk-M) |
| [A08. GRPO 组相对优势](lessons/51-grpo-advantages/README.zh-CN.md) | 同一道题采样几份答案，用组内奖励作比较，决定哪份答案该变得更常出现。 | [练习](lessons/51-grpo-advantages/exercise.py) · [答案](lessons/51-grpo-advantages/solution.py) · [测试](lessons/51-grpo-advantages/test_lab.py) · [进阶](lessons/51-grpo-advantages/DEEP_DIVE.zh-CN.md) · [教材](lessons/51-grpo-advantages/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb) · [实验代码](lessons/51-grpo-advantages/research.py) · [🎥 视频](https://youtu.be/vrghjmdFGww) |
| [A09. 留一奖励基线 RLOO](lessons/72-rloo/README.zh-CN.md) | 评估一份答案时，用其他答案的平均奖励当基线，别把它自己的分数也算进去。 | [练习](lessons/72-rloo/exercise.py) · [答案](lessons/72-rloo/solution.py) · [测试](lessons/72-rloo/test_lab.py) · [进阶](lessons/72-rloo/DEEP_DIVE.zh-CN.md) · [教材](lessons/72-rloo/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/TI0V40N7l5Q) |
| [A10. 奖励投机与代理指标审计](lessons/73-reward-audit/README.zh-CN.md) | 奖励看起来涨了，答案却没更对？查查模型是不是学会了讨好评分规则。 | [练习](lessons/73-reward-audit/exercise.py) · [答案](lessons/73-reward-audit/solution.py) · [测试](lessons/73-reward-audit/test_lab.py) · [进阶](lessons/73-reward-audit/DEEP_DIVE.zh-CN.md) · [教材](lessons/73-reward-audit/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/LVNAaQwrctU) |

[↑ 返回总目录](#contents)

</details>

<a name="part-8"></a>

<details>
<summary><strong>B · 推理系统与性能</strong></summary>

### B · 推理系统与性能

**学什么：** 推导在线 Attention、计算 KV 显存，理解前缀复用、推测采样、批调度与延迟指标。

**什么情况下可以跳过：** 仅调用模型 API 可选学；Infra 工程师可通过推导和实测/模拟辨析跳过熟悉机制。

**学完应能做到：** 验证保分布采样与 KV 估算，解释吞吐和延迟权衡。

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [A11. 在线 Softmax 与分块 Attention](lessons/54-online-attention/README.zh-CN.md) | 不用一次把所有注意力分数放进显存，也能分块算出同样的结果。 | [练习](lessons/54-online-attention/exercise.py) · [答案](lessons/54-online-attention/solution.py) · [测试](lessons/54-online-attention/test_lab.py) · [进阶](lessons/54-online-attention/DEEP_DIVE.zh-CN.md) · [教材](lessons/54-online-attention/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb) · [实验代码](lessons/54-online-attention/research.py) · [🎥 视频](https://youtu.be/94vtku59Llg) |
| [A12. KV Cache 显存与分页碎片](lessons/55-kv-memory/README.zh-CN.md) | 估算一段对话要占多少 KV 缓存，再算算按页分配会留下多少空位。 | [练习](lessons/55-kv-memory/exercise.py) · [答案](lessons/55-kv-memory/solution.py) · [测试](lessons/55-kv-memory/test_lab.py) · [进阶](lessons/55-kv-memory/DEEP_DIVE.zh-CN.md) · [教材](lessons/55-kv-memory/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/djv3aTEG_ZA) |
| [A13. 前缀复用与缓存隔离](lessons/56-prefix-cache/README.zh-CN.md) | 两次请求开头相同时，可以少算一遍；但租户或模型不同，就不能直接共用。 | [练习](lessons/56-prefix-cache/exercise.py) · [答案](lessons/56-prefix-cache/solution.py) · [测试](lessons/56-prefix-cache/test_lab.py) · [进阶](lessons/56-prefix-cache/DEEP_DIVE.zh-CN.md) · [教材](lessons/56-prefix-cache/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/2Yz_rgCJxyg) |
| [A14. 推测采样的分布修正](lessons/57-speculative-sampling/README.zh-CN.md) | 让小模型先猜下几个 token，由大模型检查并修正，保住原来该有的输出分布。 | [练习](lessons/57-speculative-sampling/exercise.py) · [答案](lessons/57-speculative-sampling/solution.py) · [测试](lessons/57-speculative-sampling/test_lab.py) · [进阶](lessons/57-speculative-sampling/DEEP_DIVE.zh-CN.md) · [教材](lessons/57-speculative-sampling/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb) · [实验代码](lessons/57-speculative-sampling/research.py) · [🎥 视频](https://youtu.be/FzuG_PLOCMM) |
| [A15. 连续批处理调度](lessons/58-continuous-batching/README.zh-CN.md) | 有请求完成就立即让下一条进组，不等整批都结束，看看短请求能少排多久。 | [练习](lessons/58-continuous-batching/exercise.py) · [答案](lessons/58-continuous-batching/solution.py) · [测试](lessons/58-continuous-batching/test_lab.py) · [进阶](lessons/58-continuous-batching/DEEP_DIVE.zh-CN.md) · [教材](lessons/58-continuous-batching/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/fDzL0_cKncg) |
| [A16. TTFT、Token 间延迟与吞吐](lessons/98-stream-latency/README.zh-CN.md) | 区分用户等首字的时间、出字有多顺，以及系统每秒一共能产出多少。 | [练习](lessons/98-stream-latency/exercise.py) · [答案](lessons/98-stream-latency/solution.py) · [测试](lessons/98-stream-latency/test_lab.py) · [进阶](lessons/98-stream-latency/DEEP_DIVE.zh-CN.md) · [教材](lessons/98-stream-latency/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/iJRzUkC2hiU) |

[↑ 返回总目录](#contents)

</details>

<a name="part-9"></a>

<details>
<summary><strong>C · Coding Agent</strong></summary>

### C · Coding Agent

**学什么：** 索引符号与依赖、选代码上下文、保护补丁及选择回归测试。

**什么情况下可以跳过：** 非 Coding Agent 方向可选学；熟悉工具链可跳过 AST/图基础，但仍需验证陈旧编辑和沙箱边界。

**学完应能做到：** 构建拒绝陈旧补丁和越界路径、发布前测试的仓库 Agent。

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [A17. Python AST 与代码符号索引](lessons/59-ast-index/README.zh-CN.md) | 不用运行代码，先把仓库里的类、函数和方法做成索引，让 Coding Agent 能找得到。 | [练习](lessons/59-ast-index/exercise.py) · [答案](lessons/59-ast-index/solution.py) · [测试](lessons/59-ast-index/test_lab.py) · [进阶](lessons/59-ast-index/DEEP_DIVE.zh-CN.md) · [教材](lessons/59-ast-index/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/jr3a_ElpvZo) |
| [A18. 有界代码文件窗口](lessons/60-file-windows/README.zh-CN.md) | 长文件不必整份塞给模型：只读目标行附近的片段，并标清哪里被截断。 | [练习](lessons/60-file-windows/exercise.py) · [答案](lessons/60-file-windows/solution.py) · [测试](lessons/60-file-windows/test_lab.py) · [进阶](lessons/60-file-windows/DEEP_DIVE.zh-CN.md) · [教材](lessons/60-file-windows/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/e171CSlgoYg) |
| [A19. 受保护代码编辑与乐观并发](lessons/61-guarded-edits/README.zh-CN.md) | Agent 读完文件后，如果别人已经改过，就拒绝拿旧内容直接覆盖。 | [练习](lessons/61-guarded-edits/exercise.py) · [答案](lessons/61-guarded-edits/solution.py) · [测试](lessons/61-guarded-edits/test_lab.py) · [进阶](lessons/61-guarded-edits/DEEP_DIVE.zh-CN.md) · [教材](lessons/61-guarded-edits/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/9AWeeQl8gVY) |
| [A20. 静态 Import 依赖抽取](lessons/89-import-graph/README.zh-CN.md) | 从源代码提取 import 关系，不执行模块也能画出谁依赖谁。 | [练习](lessons/89-import-graph/exercise.py) · [答案](lessons/89-import-graph/solution.py) · [测试](lessons/89-import-graph/test_lab.py) · [进阶](lessons/89-import-graph/DEEP_DIVE.zh-CN.md) · [教材](lessons/89-import-graph/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/yoVWARE4160) |
| [A21. 反向依赖变更影响分析](lessons/90-change-impact/README.zh-CN.md) | 改了一个公共模块，沿着依赖关系找出哪些上游文件也可能受影响。 | [练习](lessons/90-change-impact/exercise.py) · [答案](lessons/90-change-impact/solution.py) · [测试](lessons/90-change-impact/test_lab.py) · [进阶](lessons/90-change-impact/DEEP_DIVE.zh-CN.md) · [教材](lessons/90-change-impact/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/TmzJH3QkMWU) |
| [A22. 精确行 Hunk 补丁应用](lessons/91-line-hunks/README.zh-CN.md) | 只有目标行仍与预期一致才贴补丁；对不上就停，别改到相似但错误的位置。 | [练习](lessons/91-line-hunks/exercise.py) · [答案](lessons/91-line-hunks/solution.py) · [测试](lessons/91-line-hunks/test_lab.py) · [进阶](lessons/91-line-hunks/DEEP_DIVE.zh-CN.md) · [教材](lessons/91-line-hunks/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/iHcOKEmXRaI) |
| [A23. 仓库路径边界与符号链接](lessons/92-path-boundary/README.zh-CN.md) | 让 Coding Agent 只能读写指定仓库，连指向目录外的符号链接也不能放行。 | [练习](lessons/92-path-boundary/exercise.py) · [答案](lessons/92-path-boundary/solution.py) · [测试](lessons/92-path-boundary/test_lab.py) · [进阶](lessons/92-path-boundary/DEEP_DIVE.zh-CN.md) · [教材](lessons/92-path-boundary/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/Yu4wAdqQEIo) |
| [A24. 基于覆盖率的回归测试选择](lessons/93-test-selection/README.zh-CN.md) | 测试时间有限时，优先跑能覆盖本次改动、又不太耗时的测试。 | [练习](lessons/93-test-selection/exercise.py) · [答案](lessons/93-test-selection/solution.py) · [测试](lessons/93-test-selection/test_lab.py) · [进阶](lessons/93-test-selection/DEEP_DIVE.zh-CN.md) · [教材](lessons/93-test-selection/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/IJKID5iDYXs) |

[↑ 返回总目录](#contents)

</details>

<a name="part-10"></a>

<details>
<summary><strong>D · 多模态与语音 Agent</strong></summary>

### D · 多模态与语音 Agent

**学什么：** 对齐时间戳证据，从流式事件检测轮次及打断。

**什么情况下可以跳过：** 纯文本系统可选学；语音工程师通过区间/VAD 验收可跳过熟悉基础。

**学完应能做到：** 测端点延迟和轮次拆合错误，区分声学活动与语义完成。

| 课程 | 学完能做什么 | 实践与进阶资料 |
|---|---|---|
| [A25. 多模态时间戳对齐](lessons/99-temporal-alignment/README.zh-CN.md) | 把视频帧、音频和字幕放回同一条时间轴，找出它们真正重叠的那段。 | [练习](lessons/99-temporal-alignment/exercise.py) · [答案](lessons/99-temporal-alignment/solution.py) · [测试](lessons/99-temporal-alignment/test_lab.py) · [进阶](lessons/99-temporal-alignment/DEEP_DIVE.zh-CN.md) · [教材](lessons/99-temporal-alignment/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/66vpLkp8rT4) |
| [A26. 语音 Agent 轮次切分与滞回](lessons/100-vad-turns/README.zh-CN.md) | 说话中间短暂停顿，不一定代表讲完了。给开始和结束设不同门槛，减少误切。 | [练习](lessons/100-vad-turns/exercise.py) · [答案](lessons/100-vad-turns/solution.py) · [测试](lessons/100-vad-turns/test_lab.py) · [进阶](lessons/100-vad-turns/DEEP_DIVE.zh-CN.md) · [教材](lessons/100-vad-turns/TEXTBOOK.zh-CN.md) · [🎥 视频](https://youtu.be/tPe47CdwXbQ) |

[↑ 返回总目录](#contents)

</details>

## 项目、论文与面试

[毕业设计：离线客服 Agent](capstone/README.zh-CN.md) · [论文总目录](papers/README.zh-CN.md) · [Agent Engineer / FDE 面试题库](docs/INTERVIEW.zh-CN.md)

<a name="part-11"></a>

<details>
<summary><strong>离线项目与毕业设计</strong></summary>

### 离线项目与毕业设计

**学什么：** 把机制组合成可测试的离线 Agent。Demo 是可运行教学基线，不是真实 LLM 集成或生产服务。

**什么情况下可以跳过：** 已有同类项目、测试和可复现评估，可跳过重复项目；建议至少选一个匹配方向，不必做完 12 个。

**学完应能做到：** 演示任务成功、失败恢复、测试与已知局限。

| 项目 | 仓库根目录运行 | 建议先修部分 |
|---|---|---|
| [客服 Agent](capstone/README.zh-CN.md) | `python capstone/demo.py` | 3,5 |
| [知识检索 Agent](capstone/README.zh-CN.md) | `python capstone/knowledge_demo.py` | 4 |
| [证据优先的研究 Agent](projects/research/README.zh-CN.md) | `python -m projects.demo research` | 3,4,6 |
| [持久化工作流与故障恢复](projects/durable/README.zh-CN.md) | `python -m projects.demo durable` | 5 |
| [版本感知记忆 Agent](projects/memory/README.zh-CN.md) | `python -m projects.demo memory` | 4,5 |
| [成本感知模型级联](projects/cascade/README.zh-CN.md) | `python -m projects.demo cascade` | 6 |
| [代码仓库导航与受保护编辑 Agent](projects/coding/README.zh-CN.md) | `python -m projects.demo coding` | 9,5 |
| [结构化查询数据分析 Agent](projects/analytics/README.zh-CN.md) | `python -m projects.demo analytics` | 3,5 |
| [带显式审批的日程助手](projects/calendar/README.zh-CN.md) | `python -m projects.demo calendar` | 3,5 |
| [文档抽取与 Schema 验证 Agent](projects/extraction/README.zh-CN.md) | `python -m projects.demo extraction` | 2,3 |
| [SRE 故障诊断 Agent](projects/incident/README.zh-CN.md) | `python -m projects.demo incident` | 5,6 |
| [多模态证据路由模拟器](projects/multimodal/README.zh-CN.md) | `python -m projects.demo multimodal` | 10 |

[毕业设计扩展任务（8 个方向）](capstone/README.zh-CN.md) · [专家架构设计与评分](docs/EXPERT.zh-CN.md) · [可选真实模型调用示例（未在线测试）](examples/live_model.py)

[↑ 返回总目录](#contents)

</details>

<a name="part-12"></a>

<details>
<summary><strong>50 篇论文精读</strong></summary>

### 50 篇论文精读

**学什么：** 通过双语精读教程理解原始研究、假设、失效模式与复现方案。已撰写研读及复现计划，不代表 50 篇均已完整复现。

**什么情况下可以跳过：** 应用方向按项目挑选论文即可；熟悉论文能解释机制和限制即可跳过，研究方向应实际复现选定组件。

**学完应能做到：** 解释一篇论文，复现一个机制并记录证据与差异。

### LLM 基础与指令微调

| 论文 / 精读 | 领域 | 状态 |
|---|---|---|
| [01. Attention Is All You Need](papers/01.zh-CN.md) | Foundation | 精读已发布 |
| [02. Language Models are Few-Shot Learners](papers/02.zh-CN.md) | Foundation | 精读已发布 |
| [03. Training language models to follow instructions with human feedback](papers/03.zh-CN.md) | RL | 精读已发布 |

### Agent 推理与工具

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [04. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](papers/04.zh-CN.md) | Reasoning | 精读已发布 |
| [05. Self-Consistency Improves Chain of Thought Reasoning in Language Models](papers/05.zh-CN.md) | Reasoning | 精读已发布 |
| [06. ReAct: Synergizing Reasoning and Acting in Language Models](papers/06.zh-CN.md) | Agent | 精读已发布 |
| [07. Toolformer: Language Models Can Teach Themselves to Use Tools](papers/07.zh-CN.md) | Agent | 精读已发布 |
| [08. Reflexion: Language Agents with Verbal Reinforcement Learning](papers/08.zh-CN.md) | Agent | 精读已发布 |
| [09. Self-Refine: Iterative Refinement with Self-Feedback](papers/09.zh-CN.md) | Agent | 精读已发布 |
| [10. Tree of Thoughts: Deliberate Problem Solving with Large Language Models](papers/10.zh-CN.md) | Reasoning | 精读已发布 |
| [11. Language Agent Tree Search Unifies Reasoning, Acting, and Planning in Language Models](papers/11.zh-CN.md) | Reasoning | 精读已发布 |
| [12. Large Language Models as Optimizers](papers/12.zh-CN.md) | Reasoning | 精读已发布 |

### 记忆与检索

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [13. Generative Agents: Interactive Simulacra of Human Behavior](papers/13.zh-CN.md) | Memory | 精读已发布 |
| [14. MemGPT: Towards LLMs as Operating Systems](papers/14.zh-CN.md) | Memory | 精读已发布 |
| [15. Lost in the Middle: How Language Models Use Long Contexts](papers/15.zh-CN.md) | Memory | 精读已发布 |
| [16. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](papers/16.zh-CN.md) | Retrieval | 精读已发布 |
| [17. Dense Passage Retrieval for Open-Domain Question Answering](papers/17.zh-CN.md) | Retrieval | 精读已发布 |
| [18. BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models](papers/18.zh-CN.md) | Retrieval | 精读已发布 |
| [19. ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](papers/19.zh-CN.md) | Retrieval | 精读已发布 |
| [20. HyDE: Precise Zero-Shot Dense Retrieval without Relevance Labels](papers/20.zh-CN.md) | Retrieval | 精读已发布 |
| [21. Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](papers/21.zh-CN.md) | Retrieval | 精读已发布 |
| [22. RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval](papers/22.zh-CN.md) | Retrieval | 精读已发布 |
| [23. Retrieval-Augmented Generation for Large Language Models: A Survey](papers/23.zh-CN.md) | Retrieval | 精读已发布 |

### 后训练与强化学习

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [24. Proximal Policy Optimization Algorithms](papers/24.zh-CN.md) | RL | 精读已发布 |
| [25. Trust Region Policy Optimization](papers/25.zh-CN.md) | RL | 精读已发布 |
| [26. Policy Gradient Methods for Reinforcement Learning with Function Approximation](papers/26.zh-CN.md) | RL | 精读已发布 |
| [27. High-Dimensional Continuous Control Using Generalized Advantage Estimation](papers/27.zh-CN.md) | RL | 精读已发布 |
| [28. Direct Preference Optimization: Your Language Model is Secretly a Reward Model](papers/28.zh-CN.md) | RL | 精读已发布 |
| [29. DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models](papers/29.zh-CN.md) | RL | 精读已发布 |
| [30. Back to Basics: Revisiting REINFORCE Style Optimization for Learning from Human Feedback in LLMs](papers/30.zh-CN.md) | RL | 精读已发布 |
| [31. DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](papers/31.zh-CN.md) | RL | 精读已发布 |

### 推理系统

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [32. FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](papers/32.zh-CN.md) | Inference | 精读已发布 |
| [33. FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning](papers/33.zh-CN.md) | Inference | 精读已发布 |
| [34. Efficient Memory Management for Large Language Model Serving with PagedAttention](papers/34.zh-CN.md) | Inference | 精读已发布 |
| [35. Fast Inference from Transformers via Speculative Decoding](papers/35.zh-CN.md) | Inference | 精读已发布 |
| [36. Accelerating Large Language Model Decoding with Speculative Sampling](papers/36.zh-CN.md) | Inference | 精读已发布 |
| [37. Orca: A Distributed Serving System for Transformer-Based Generative Models](papers/37.zh-CN.md) | Inference | 精读已发布 |
| [38. SGLang: Efficient Execution of Structured Language Model Programs](papers/38.zh-CN.md) | Inference | 精读已发布 |
| [39. DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving](papers/39.zh-CN.md) | Inference | 精读已发布 |

### Coding Agent

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [40. SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](papers/40.zh-CN.md) | Coding | 精读已发布 |
| [41. SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](papers/41.zh-CN.md) | Coding | 精读已发布 |
| [42. RepoCoder: Repository-Level Code Completion Through Iterative Retrieval and Generation](papers/42.zh-CN.md) | Coding | 精读已发布 |
| [43. Evaluating Large Language Models Trained on Code](papers/43.zh-CN.md) | Coding | 精读已发布 |

### Agent 评估与安全

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [44. AgentBench: Evaluating LLMs as Agents](papers/44.zh-CN.md) | Benchmark | 精读已发布 |
| [45. WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents](papers/45.zh-CN.md) | Benchmark | 精读已发布 |
| [46. WebArena: A Realistic Web Environment for Building Autonomous Agents](papers/46.zh-CN.md) | Benchmark | 精读已发布 |
| [47. OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments](papers/47.zh-CN.md) | Benchmark | 精读已发布 |
| [48. τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](papers/48.zh-CN.md) | Benchmark | 精读已发布 |
| [49. GAIA: a benchmark for General AI Assistants](papers/49.zh-CN.md) | Benchmark | 精读已发布 |
| [50. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](papers/50.zh-CN.md) | Security | 精读已发布 |

[↑ 返回总目录](#contents)

</details>

<a name="part-13"></a>

<details>
<summary><strong>基准测试与复现实验</strong></summary>

### 基准测试与复现实验

**学什么：** 比较基线、运行消融、记录实际结果与限制。

**什么情况下可以跳过：** 仅需第一个 Demo 可暂缓，作性能结论前应回来；比较 Agent 时不能跳过评估。

**学完应能做到：** 复现一个实验、保存结果，区分实测和模拟。

| 资料 | 范围 | 运行与证据 |
|---|---|---|
| [Benchmark 协议](benchmarks/README.zh-CN.md) | 真实公开 BEIR SciFact 检索；合成组件消融；未来评测方案 | `python -m benchmarks.scifact --download` · `python -m benchmarks.components` |
| [首批实测报告](benchmarks/RESULTS.zh-CN.md) | 实际 SciFact 分数与合成组件输出，非完整 Agent/GPU 成绩 | [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397) |
| [12 个教材研究实验](textbook/README.zh-CN.md) | 合成研究程序和 Notebook，已在上面课程表逐项列出 | `python -m textbook.run_research` · [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48983452921) |

未来尚未运行的方案：SWE-bench、AgentBench、AgentDojo（见 Benchmark 协议）。模拟 tick 不是 GPU 延迟，玩具奖励实验不是完整 LLM 训练。

[↑ 返回总目录](#contents)

</details>

<a name="part-14"></a>

<details>
<summary><strong>面试与进阶学习</strong></summary>

### 面试与进阶学习

**学什么：** 用 Coding、系统设计、故障排查、FDE 场景和架构答辩巩固能力，按需使用参考资源。

**什么情况下可以跳过：** 近期不求职可跳过面试题，按需查阅架构评分与资源。

**学完应能做到：** 完成一次相关模拟面试，用测试证明一项设计取舍。

### 60 道面试题

60 道题，附答案提纲，另有模拟面试方案。先看[总览页](docs/INTERVIEW.zh-CN.md)。

![Coding 题库地图：正确性与失败（6 道）](docs/diagrams/localized/interview-coding-map-correctness.zh-CN.svg)

![Coding 题库地图：检索与排序（3 道）](docs/diagrams/mermaid/interview-coding-map-retrieval.svg)

![Coding 题库地图：Agent 运行时——循环与上下文（4 道）](docs/diagrams/mermaid/interview-coding-map-runtime-loop.svg)

![Coding 题库地图：Agent 运行时——工具与流式（3 道）](docs/diagrams/mermaid/interview-coding-map-runtime-tools.svg)

![Coding 题库地图：评测与可观测性（4 道）](docs/diagrams/mermaid/interview-coding-map-eval.svg)

| 部分 | 内容要点 |
|---|---|
| [面试与架构答辩——用法说明](docs/INTERVIEW.zh-CN.md) | 训练格式与 90 分钟模拟方案：coding、设计、故障排查与 FDE 讨论。 |
| [A. Coding——20 道题](docs/interview-coding.zh-CN.md) | Python、HTTP、检索、循环与工具的短题，每题附答案提纲。 |
| [B. System design——20 道题](docs/interview-system-design.zh-CN.md) | 设计客服 agent、研究 agent、平台、记忆系统与评估等。 |
| [C. Troubleshooting——10 道题](docs/interview-troubleshooting.zh-CN.md) | 诊断 p95 翻倍、agent 死循环、租户泄露、成本激增等生产症状。 |
| [D. FDE-style scenarios——10 道题](docs/interview-fde.zh-CN.md) | 界定试点范围、拒绝不可能的需求、处理客户事故。 |

### 学习与架构指南

![毕业项目：客服 Agent](docs/diagrams/mermaid/capstone.svg)

| 项目 | 内容 |
|---|---|
| [毕业项目：从客服 Agent 到生产架构](capstone/README.zh-CN.md) | 不用框架、从组件搭建本地客服 agent：确定性模拟器、合成订单库、显式租户授权。 |
| [24 周学习与能力验收](docs/STUDY_GUIDE.zh-CN.md) | 学习计划：每周 8–12 小时，约 192–288 小时，按课程顺序而非编号学习。 |
| [专家专题研究与架构设计](docs/EXPERT.zh-CN.md) | 研究与设计作业：RFC、实验与架构研究，不是生产系统。 |
| [精选学习资源](docs/RESOURCES.zh-CN.md) | 官方教材、论文与工程博客精选；API 与协议以当前官方版本为准。 |

### 贡献与许可

[面试题库](docs/INTERVIEW.zh-CN.md) · [贡献指南](CONTRIBUTING.md) · [安全政策](SECURITY.md)

SciFact 使用真实公开数据，其余离线示例使用合成样例。核心实验不需要 API key。可选的在线模型示例需要网络与 key，且未经在线测试。采用 [MIT License](LICENSE) 授权。

[100 门进阶研读备用目录](docs/DEEP_DIVES.zh-CN.md) · [100 章完整教材备用目录](textbook/README.zh-CN.md) · [高级算法备用目录](docs/ADVANCED.zh-CN.md) · [专家机制备用目录](docs/MASTERY.zh-CN.md) · [基础长讲义备用目录](docs/foundations/README.zh-CN.md)

[↑ 返回总目录](#contents)

</details>

<details>
<summary>编辑与维护说明</summary>

[编辑与验收状态](docs/EDITORIAL_STATUS.md) · [长篇教程规范](docs/TUTORIAL_STYLE.md) · [图表规范](docs/VISUAL_STYLE.md)

</details>
