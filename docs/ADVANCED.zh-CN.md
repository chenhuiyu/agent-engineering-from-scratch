# 高级算法与系统专题

[English](ADVANCED.md) · [课程首页](../README.zh-CN.md)

[全部进阶研读](DEEP_DIVES.zh-CN.md)

18 门新增实验：Agent RL、推理优化、规划搜索、代码检索和约束解码。每课都有双语讲义、参考实现、练习、测试和图示。

| 课程 | 级别 | 核心知识 |
|---|---|---|
| [47. 折扣回报与终止掩码](../lessons/47-discounted-returns/README.zh-CN.md) · [进阶](../lessons/47-discounted-returns/DEEP_DIVE.zh-CN.md) | L5 | 奖励 [1,2,3]、终止标记 [False,True,False]、γ=.5、bootstrap=4，回报 [2,2,5]。 |
| [48. 广义优势估计 GAE](../lessons/48-gae/README.zh-CN.md) · [进阶](../lessons/48-gae/DEEP_DIVE.zh-CN.md) | L5 | 奖励 [1,2]、价值 [.5,1,9]、终止 [False,True]、γ=.9 时残差 [1.4,1]，λ=.5 时优势 [1.85,1]。 |
| [49. PPO 裁剪代理目标](../lessons/49-ppo-objective/README.zh-CN.md) · [进阶](../lessons/49-ppo-objective/DEEP_DIVE.zh-CN.md) | L5 | 比率 1.5、优势 2、ε=.2 时目标 2.4；比率 .5、优势 -2 时目标 -1.6。 |
| [50. DPO 成对偏好损失](../lessons/50-dpo-loss/README.zh-CN.md) · [进阶](../lessons/50-dpo-loss/DEEP_DIVE.zh-CN.md) | L5 | 策略和参考 margin 相同时损失 log(2)，大正 margin 的损失趋近零。 |
| [51. GRPO 组相对优势](../lessons/51-grpo-advantages/README.zh-CN.md) · [进阶](../lessons/51-grpo-advantages/DEEP_DIVE.zh-CN.md) | L5 | [0,2] 的归一化结果趋近 [-1,1]；[3,3] 两项均为零。 |
| [52. 可验证 Bandit 上的 REINFORCE](../lessons/52-reinforce-bandit/README.zh-CN.md) · [进阶](../lessons/52-reinforce-bandit/DEEP_DIVE.zh-CN.md) | L5 | 动作 1 奖励 1，否则 0。精确梯度 p(1−p)，多次更新应增大 p。 |
| [53. 有界 Beam Search 与规划](../lessons/53-beam-search/README.zh-CN.md) · [进阶](../lessons/53-beam-search/DEEP_DIVE.zh-CN.md) | L5 | 贪心选 A(+4) 后续 0；宽度 2 保留 B(+3) 后续 +10，总分 13。 |
| [54. 在线 Softmax 与分块 Attention](../lessons/54-online-attention/README.zh-CN.md) · [进阶](../lessons/54-online-attention/DEEP_DIVE.zh-CN.md) | L5 | 分数 [1000,1000] 对应值 [2,4] 得 3 且不溢出；新增 1001 必须重缩放历史项。 |
| [55. KV Cache 显存与分页碎片](../lessons/55-kv-memory/README.zh-CN.md) · [进阶](../lessons/55-kv-memory/DEEP_DIVE.zh-CN.md) | L5 | 32 层、8 KV 头、头维度 128、bf16：131072 字节/token。长度 [17,32]、页 16，分配 64 槽，浪费 15。 |
| [56. 前缀复用与缓存隔离](../lessons/56-prefix-cache/README.zh-CN.md) · [进阶](../lessons/56-prefix-cache/DEEP_DIVE.zh-CN.md) | L5 | 缓存 (tenant-A, model-v1, [1,2,3])；[1,2,4] 仅在含该前缀、相同租户和模型时复用两 token。 |
| [57. 推测采样的分布修正](../lessons/57-speculative-sampling/README.zh-CN.md) · [进阶](../lessons/57-speculative-sampling/DEEP_DIVE.zh-CN.md) | L5 | p=[.8,.2],q=[.5,.5]：接受质量 [.5,.2]、拒绝 .3、残差 [.3,0]。 |
| [58. 连续批处理调度](../lessons/58-continuous-batching/README.zh-CN.md) · [进阶](../lessons/58-continuous-batching/DEEP_DIVE.zh-CN.md) | L5 | 长度 [1,5,1,1]、容量 2 时静态完成 [1,5,6,6]，连续完成 [1,5,2,3]。 |
| [59. Python AST 与代码符号索引](../lessons/59-ast-index/README.zh-CN.md) · [进阶](../lessons/59-ast-index/DEEP_DIVE.zh-CN.md) | L3 | 类 A 及方法 run 产生 A 和 A.run；run 内 helper 为 A.run.helper。 |
| [60. 有界代码文件窗口](../lessons/60-file-windows/README.zh-CN.md) · [进阶](../lessons/60-file-windows/DEEP_DIVE.zh-CN.md) | L3 | 请求第 4–10 行且 max_lines=3 时返回 4–6 行并标记截断。 |
| [61. 受保护代码编辑与乐观并发](../lessons/61-guarded-edits/README.zh-CN.md) · [进阶](../lessons/61-guarded-edits/DEEP_DIVE.zh-CN.md) | L4 | 若哈希来自 x=1，但当前内容变成 x=2，即使另有匹配片段也必须失败。 |
| [62. 有限样本无偏 pass@k](../lessons/62-pass-at-k/README.zh-CN.md) · [进阶](../lessons/62-pass-at-k/DEEP_DIVE.zh-CN.md) | L5 | n=5,c=2,k=2 时结果 1−3/5×2/4=.7。 |
| [63. 后交互 Token 检索 MaxSim](../lessons/63-maxsim/README.zh-CN.md) · [进阶](../lessons/63-maxsim/DEEP_DIVE.zh-CN.md) | L3 | q=[[1,0],[0,1]], d=[[1,0],[0,1],[-1,0]] 得 MaxSim=2。 |
| [64. 有限语言约束解码](../lessons/64-constrained-decoding/README.zh-CN.md) · [进阶](../lessons/64-constrained-decoding/DEEP_DIVE.zh-CN.md) | L2 | 合法序列 [1,2] 与 [1,3]；前缀 [1] 允许 {2,3}，完整 [1,2] 允许 EOS。 |

进阶顺序：47–52 强化学习；53–58 搜索及推理；59–62 Coding Agent；63–64 检索及约束解码。
