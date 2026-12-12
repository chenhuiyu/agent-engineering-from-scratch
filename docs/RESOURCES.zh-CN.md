# 精选学习资源
[English](RESOURCES.md) · [中文](RESOURCES.zh-CN.md)
优先官方教材、论文和工程博客。2026-12-12 核实了部分 Agent/Harness/Eval 指南与 Google ML 资料，其余为待逐项核验的稳定参考入口。API 与协议以当前官方版本为准。避免把已停止的托管评估平台作为必需依赖。
| 资源 | 阅读任务 |
|---|---|
| [Python 官方教程](https://docs.python.org/3/tutorial/) | 类型、函数、异常与类 |
| [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP) | 方法、状态码、header 与缓存 |
| [asyncio 官方文档](https://docs.python.org/3/library/asyncio-task.html) | 任务、取消与 TaskGroup |
| [Google 机器学习速成课](https://developers.google.com/machine-learning/crash-course/) | 概率、分类、embedding 及练习 |
| [Stanford CS336 2025](https://stanford-cs336.github.io/spring2025/) | 分词、架构与推理；讲义和作业 |
| [有效 Agent 设计](https://www.anthropic.com/research/building-effective-agents) | 工作流模式与 Agent 取舍 |
| [ReAct 论文](https://arxiv.org/abs/2210.03629) | 动作观察循环，与 runtime 比较 |
| [上下文工程](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | 压缩、选择性检索、任务状态 |
| [长任务 Harness](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | 持久进度与故障恢复 |
| [长任务 Harness 架构](https://www.anthropic.com/research/harness-design-long-running-apps) | 比较 harness 设计与模型能力 |
| [斯坦福信息检索教材](https://nlp.stanford.edu/IR-book/) | 倒排索引、排序与评估 |
| [RAG 论文](https://arxiv.org/abs/2005.11401) | 检索增强生成 |
| [Memory 研究索引](https://github.com/chenhuiyu/awesome-llm-memory) | 记忆方法与 benchmark |
| [MCP 规范](https://modelcontextprotocol.io/specification) | 固定版本；生命周期与安全 |
| [OpenAI Agent 评估指南](https://developers.openai.com/api/docs/guides/agent-evals) | 轨迹检查与任务级评估 |
| [OpenAI Agent Cookbook](https://developers.openai.com/cookbook/topic/agents) | 实战集成；核实当前 API |
| [Google SRE 教材](https://sre.google/sre-book/table-of-contents/) | SLO、过载、事故响应 |
| [OWASP Agent 安全](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) | 威胁建模与最小权限 |
| [AWS 重试退避](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | 超时预算与重试抖动 |
| [SWE-bench](https://www.swebench.com/) | Coding Agent 评估；任务采样与 harness |
| [WebArena](https://webarena.dev/) | 网页任务与最终状态检查 |
| [AgentBench](https://arxiv.org/abs/2308.03688) | 跨环境 Agent 评估 |
| [τ-bench](https://arxiv.org/abs/2406.12045) | 工具、Agent、用户交互和可靠性 |

## 图解总览

![课程地图：从 L0 系统到 L5 架构。](diagrams/mermaid/readme-overview.svg)

![Python 基础：其他一切建立其上的积木。](diagrams/mermaid/basics-python-basics-1.svg)

![检索：RAG 如何把文档变成答案。](diagrams/mermaid/09-rag-retrieval.svg)
