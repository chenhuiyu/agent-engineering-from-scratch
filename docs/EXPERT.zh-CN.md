# 专家专题研究与架构设计

[English](EXPERT.md) · [中文](EXPERT.zh-CN.md)


![持久执行：能在崩溃后恢复的检查点。](diagrams/mermaid/27-checkpoint.svg)

![Fencing token：拒绝分布式执行中的过期 worker。](diagrams/mermaid/41-fencing-tokens-1.svg)

![安全：信任边界、最小权限与审批绑定。](diagrams/mermaid/16-security.svg)


以下为研究与设计作业，并非已经实现的生产系统。每题需提交 RFC、实现/实验、基线、测试、结果、局限及复现命令。

## 1. 长任务 Harness

设计跨上下文窗口运行的 coding/research Agent。分离持久任务账本、临时模型上下文、沙箱、评估器和产物存储。模型提出计划，确定性控制器拥有状态转换。检查点含任务 ID、输入哈希、产物引用、策略版本和重试状态；恢复从证据重建上下文，不把模型摘要当权威。

**实验：** 在相同预算比较 one-shot、checkpoint、evaluator-reviser；工具完成后、检查点前注入崩溃。报告完成率、重复副作用、恢复时延和 token 成本。

https://www.anthropic.com/research/harness-design-long-running-apps

## 2. 记忆系统架构

定义写策略（明确事实 vs 推断）、读取相关性、冲突处理、事件来源、TTL、用户隔离、删除传播和重建。记忆建模为事件及物化视图，使用乐观版本和权限过滤。分别评估长程任务、矛盾、时效与隐私。

**实验：** 构造 50 个偏好持续变化的合成用户，比较无记忆、最近 N 轮、检索和版本记忆；测召回、过期事实率、跨用户泄露、存储成本。

https://github.com/chenhuiyu/awesome-llm-memory

## 3. 分布式任务执行

设计 API gateway、队列、租约 worker、持久状态及死信队列。租约是限时 claim，用 fencing token 拒绝过期 worker。ACK 可能丢失，操作必须能重放；明确一致性边界和网络分区行为。

**实验：** 模拟 worker 丢失、租约过期、重复投递和部分失败；比较至少一次投递与去重效果，记录不支持幂等的下游。

https://sre.google/sre-book/table-of-contents/

## 4. 企业级安全与治理

绘制用户、模型、检索内容、第三方工具、凭证与存储的信任边界。使用最小权限、租户隔离、出站网络限制、审批绑定和审计；检索指令作为数据。定义保留、删除、事故响应与风险责任。

**实验：** 构建合成对抗集：跨租户检索、伪造审批、过期 nonce、非法工具参数、文档内恶意指令。不用真实秘密或真实攻击。

https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

## 5. Agent 评估科学

定义任务分布、正确最终状态、轨迹约束、rubric 与人工一致性。区分单元、集成、端到端、随机与在线评估。按任务族采样并配对比较，保护独立集，记录模型、harness、工具与数据版本。

**实验：** 比较 pass@k（k 次至少成功一次）与 pass^k（k 次全部成功）；报告任务数、试验数、bootstrap 区间、judge 分歧和失败分类。

https://developers.openai.com/api/docs/guides/agent-evals

## 6. Agent 学习与后训练

学习轨迹行为克隆、偏好优化与可验证奖励强化学习。区分模型参数、prompt、工具和环境。奖励可能稀疏、有噪声或被投机利用；训练环境之外独立评估。工具任务的正确最终状态比表面模仿轨迹更重要。

**实验：** 设计具有状态、动作、奖励和终止条件的合成决策环境，比较脚本策略与学习/表格策略在未见任务上的表现；真实 LLM 训练可选。

https://spinningup.openai.com/

## 7. 多模态与语音 Agent

分离模态适配器（ASR、视觉、OCR、TTS）、带时间戳事件、模型决策与工具策略。语音需处理打断、轮次检测、时延预算和纠错；图片与文档也可能包含不可信指令。不能仅凭置信度授权。

**实验：** 使用合成事件模拟打断、部分转录与图像证据；比较首响应时延、任务正确率、打断恢复和确认行为。

https://developers.openai.com/cookbook/topic/agents

## 8. 企业 FDE 与系统设计

从 discovery 开始：用户流程、现有基线、数据所有权、集成契约、约束、风险与成功标准。把模糊目标转化为有边界 PoC，再分阶段上线。记录自建/采购取舍、变更管理、运维责任和人工兜底。

**实验：** 为虚构客服团队写客户方案。定义带分母的解决率、转人工率、p95、每解决任务成本和关键安全门槛。做 30 分钟架构评审并回应质疑。

https://www.anthropic.com/research/building-effective-agents

## 架构评审评分（100 分）

问题定义与指标 15；架构与契约 20；正确性与安全 20；可靠性与容量 15；评估方法 20；复现及沟通 10。任何跨租户泄露或未经授权副作用是阻断项，不因总分高而通过。
