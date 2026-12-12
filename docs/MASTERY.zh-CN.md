# 从基础机制到专家系统：36 门进阶课程

[English](MASTERY.md) · [课程首页](../README.zh-CN.md)

[全部进阶研读](DEEP_DIVES.zh-CN.md)

第 65–100 课补全 LLM 数学、Agent RL 与搜索、上下文、评估、分布式可靠性、Coding Agent 和多模态语音专题。每课含双语讲义、流程图、手算、练习、参考实现、自动测试与研究作业。

| 课程 | 级别 | 手算或案例 |
|---|---|---|
| [65. BPE 分词：单步合并](../lessons/65-bpe/README.zh-CN.md) · [进阶](../lessons/65-bpe/DEEP_DIVE.zh-CN.md) | L1 | ('a','b') 词频 3 与 ('a','c') 词频 1 时选 ('a','b')；从左到右非重叠合并。 |
| [66. 带 Mask 的序列负对数似然](../lessons/66-masked-nll/README.zh-CN.md) · [进阶](../lessons/66-masked-nll/DEEP_DIVE.zh-CN.md) | L1 | [1000,1000] 对任一目标损失 log(2)，被 mask 位置不贡献损失。 |
| [67. 熵、交叉熵与 KL 散度](../lessons/67-information-theory/README.zh-CN.md) · [进阶](../lessons/67-information-theory/DEEP_DIVE.zh-CN.md) | L1 | p=[.5,.5] 时熵 log2；KL(p||p)=0；KL([1,0]||[0,1])=∞。 |
| [68. 余弦几何与向量归一化](../lessons/68-cosine-geometry/README.zh-CN.md) · [进阶](../lessons/68-cosine-geometry/DEEP_DIVE.zh-CN.md) | L1 | [3,4] 与 [6,8] 余弦 1，[1,0] 与 [0,1] 为 0。 |
| [69. 流式停止序列检测](../lessons/69-stop-sequences/README.zh-CN.md) · [进阶](../lessons/69-stop-sequences/DEEP_DIVE.zh-CN.md) | L1 | 停止 [2,3]，chunk [1,2] 与 [3,4]，只输出 [1]。 |
| [70. MDP 价值迭代与 Bellman 最优性](../lessons/70-value-iteration/README.zh-CN.md) · [进阶](../lessons/70-value-iteration/DEEP_DIVE.zh-CN.md) | L5 | 自环奖励 1、γ=.5 的状态价值为 2；无动作终止状态为 0。 |
| [71. 表格 Q-learning 更新](../lessons/71-q-learning/README.zh-CN.md) · [进阶](../lessons/71-q-learning/DEEP_DIVE.zh-CN.md) | L5 | 旧值 2、奖励 1、下一最大 4、γ=.5、α=.1 得 2.1；终止得 1.9。 |
| [72. 留一奖励基线 RLOO](../lessons/72-rloo/README.zh-CN.md) · [进阶](../lessons/72-rloo/DEEP_DIVE.zh-CN.md) | L5 | 奖励 [0,1,2] 得 [-1.5,0,1.5]；K=1 未定义。 |
| [73. 奖励投机与代理指标审计](../lessons/73-reward-audit/README.zh-CN.md) · [进阶](../lessons/73-reward-audit/DEEP_DIVE.zh-CN.md) | L5 | 两个格式满分答案中一个错误，平均奖励 1、正确率 .5、高奖励失败比例 .5。 |
| [74. UCB 上置信界探索](../lessons/74-ucb/README.zh-CN.md) · [进阶](../lessons/74-ucb/DEEP_DIVE.zh-CN.md) | L5 | 观察 [[1],[]] 时选动作 1；全部访问后比较均值加 bonus。 |
| [75. Self-Consistency 与答案聚合](../lessons/75-self-consistency/README.zh-CN.md) · [进阶](../lessons/75-self-consistency/DEEP_DIVE.zh-CN.md) | L5 | ['2',' 2 ','3',None] 得胜者 '2'，支持 2/4，一次拒答。 |
| [76. 独立验证器驱动 Best-of-N](../lessons/76-best-of-n/README.zh-CN.md) · [进阶](../lessons/76-best-of-n/DEEP_DIVE.zh-CN.md) | L5 | 候选 [(A,.9),(B,.8)]、预算 1 选 A；平局取首个。 |
| [77. A* 图搜索与可采纳启发式](../lessons/77-a-star/README.zh-CN.md) · [进阶](../lessons/77-a-star/DEEP_DIVE.zh-CN.md) | L5 | S→A 成本 4，S→B 为 1，B→A 为 1，A→G 为 1，最优 S,B,A,G 成本 3。 |
| [78. 蒙特卡洛树搜索 UCT](../lessons/78-mcts/README.zh-CN.md) · [进阶](../lessons/78-mcts/DEEP_DIVE.zh-CN.md) | L5 | 根节点有终止子节点 A=.2、B=.9，多次 UCT 后 B 应访问更多。 |
| [79. 依赖任务的关键路径规划](../lessons/79-critical-path/README.zh-CN.md) · [进阶](../lessons/79-critical-path/DEEP_DIVE.zh-CN.md) | L4 | A=2、B=4 无依赖，C=3 依赖 A、B，最早完成为 7。 |
| [80. 字节预算 LRU Cache](../lessons/80-weighted-lru/README.zh-CN.md) · [进阶](../lessons/80-weighted-lru/DEEP_DIVE.zh-CN.md) | L4 | 预算 5，a=2、b=3；访问 a，再插入 c=3，淘汰 b。 |
| [81. TTL 与时间感知记忆检索](../lessons/81-memory-ttl/README.zh-CN.md) · [进阶](../lessons/81-memory-ttl/DEEP_DIVE.zh-CN.md) | L3 | t=10 写入 TTL=5 的事实，14.9 有效，15 无效。 |
| [82. 新鲜度、相关性与重要性记忆排序](../lessons/82-memory-ranking/README.zh-CN.md) · [进阶](../lessons/82-memory-ranking/DEEP_DIVE.zh-CN.md) | L3 | 相关性与重要性相同，年龄 0 在新鲜度权重大于零时胜过年龄等于半衰期的记忆。 |
| [83. MMR 最大边际相关性与上下文多样性](../lessons/83-mmr/README.zh-CN.md) · [进阶](../lessons/83-mmr/DEEP_DIVE.zh-CN.md) | L3 | A 相关性 1、B .9、C .7；sim(A,B)=1、sim(A,C)=0、λ=.5，A 后选 C。 |
| [84. 预算约束证据覆盖](../lessons/84-evidence-cover/README.zh-CN.md) · [进阶](../lessons/84-evidence-cover/DEEP_DIVE.zh-CN.md) | L3 | 预算 3；A 覆盖 {x,y} 成本 2，B 覆盖 {z} 成本 1，C 覆盖 {x} 成本 2，A+B 全覆盖。 |
| [85. ECE 与可靠性分箱](../lessons/85-ece/README.zh-CN.md) · [进阶](../lessons/85-ece/DEEP_DIVE.zh-CN.md) | L5 | (.9,true)、(.1,false)，2 箱：绝对差均 .1，ECE .1。 |
| [86. 配对二元检验：精确 McNemar](../lessons/86-mcnemar/README.zh-CN.md) · [进阶](../lessons/86-mcnemar/DEEP_DIVE.zh-CN.md) | L5 | b=0、c=4 时双侧 p=.125；无不一致时 p=1。 |
| [87. SLO 错误预算与燃烧率](../lessons/87-error-budget/README.zh-CN.md) · [进阶](../lessons/87-error-budget/DEEP_DIVE.zh-CN.md) | L4 | SLO .99、1000 请求、20 失败，预算 10、剩余 -10、燃烧率 2。 |
| [88. 变成本工具的亏损轮询调度](../lessons/88-fair-queue/README.zh-CN.md) · [进阶](../lessons/88-fair-queue/DEEP_DIVE.zh-CN.md) | L4 | A 任务成本 3、B 三个成本 1 的任务，quantum=1：A 累积信用期间 B 执行小任务。 |
| [89. 静态 Import 依赖抽取](../lessons/89-import-graph/README.zh-CN.md) · [进阶](../lessons/89-import-graph/DEEP_DIVE.zh-CN.md) | L3 | import a.b, c；from .utils import f；from .. import x 得 {'a.b','c','.utils','..'}。 |
| [90. 反向依赖变更影响分析](../lessons/90-change-impact/README.zh-CN.md) · [进阶](../lessons/90-change-impact/DEEP_DIVE.zh-CN.md) | L3 | A→B、B→C、D 独立；C 变更影响 {A,B,C}。 |
| [91. 精确行 Hunk 补丁应用](../lessons/91-line-hunks/README.zh-CN.md) · [进阶](../lessons/91-line-hunks/DEEP_DIVE.zh-CN.md) | L4 | ['a','b','c'] 中第 2 行 ['b']→['B','B2']、第 3 行 ['c']→[]，得 ['a','B','B2']。 |
| [92. 仓库路径边界与符号链接](../lessons/92-path-boundary/README.zh-CN.md) · [进阶](../lessons/92-path-boundary/DEEP_DIVE.zh-CN.md) | L4 | 根目录 /repo，src/a.py 通过；../secret 及指向外部的链接拒绝。 |
| [93. 基于覆盖率的回归测试选择](../lessons/93-test-selection/README.zh-CN.md) · [进阶](../lessons/93-test-selection/DEEP_DIVE.zh-CN.md) | L4 | t1 覆盖 a,b 成本 2，t2 覆盖 c 成本 1，预算 3 覆盖 a,b,c。 |
| [94. 依赖感知的上下文打包](../lessons/94-context-dependencies/README.zh-CN.md) · [进阶](../lessons/94-context-dependencies/DEEP_DIVE.zh-CN.md) | L3 | A 成本 4 依赖 B 成本 3，预算 6 无法含 A；B 可独立放入。 |
| [95. 工具网络出口白名单策略](../lessons/95-egress-policy/README.zh-CN.md) · [进阶](../lessons/95-egress-policy/DEEP_DIVE.zh-CN.md) | L4 | https://api.example.com/v1 精确匹配通过，api.example.com.evil.test 与 user@host 拒绝。 |
| [96. 部分工作流的 Saga 补偿](../lessons/96-saga/README.zh-CN.md) · [进阶](../lessons/96-saga/DEEP_DIVE.zh-CN.md) | L4 | 预留库存、预留付款、配送失败：先补偿付款再补偿库存。 |
| [97. 端到端 Deadline 传播](../lessons/97-deadline-propagation/README.zh-CN.md) · [进阶](../lessons/97-deadline-propagation/DEEP_DIVE.zh-CN.md) | L4 | deadline=10、now=8、本地上限 5，得 2 秒；now=10 得 0。 |
| [98. TTFT、Token 间延迟与吞吐](../lessons/98-stream-latency/README.zh-CN.md) · [进阶](../lessons/98-stream-latency/DEEP_DIVE.zh-CN.md) | L5 | start=0，token 时刻 [.5,.7,1.]，TTFT .5，间隔 [.2,.3]，均值 .25，吞吐 3/s。 |
| [99. 多模态时间戳对齐](../lessons/99-temporal-alignment/README.zh-CN.md) · [进阶](../lessons/99-temporal-alignment/DEEP_DIVE.zh-CN.md) | L5 | 窗口 [2,5)，证据 [1,3) 重叠 1，[5,7) 重叠 0。 |
| [100. 语音 Agent 轮次切分与滞回](../lessons/100-vad-turns/README.zh-CN.md) · [进阶](../lessons/100-vad-turns/DEEP_DIVE.zh-CN.md) | L5 | 帧 [0,1,1,0,1,0,0]，onset=2、offset=2，输出 [1,5)。 |

按前置课链接学习，编号为稳定 ID；第 47–64 课见[高级算法专题](ADVANCED.zh-CN.md)。
