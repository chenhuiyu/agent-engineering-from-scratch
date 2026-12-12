# 可选真实模型 API 示例

[English](README.md)

核心实验完全离线。live_model.py 演示一次文本请求，需要账户可用模型、网络与 API key。通过安全的环境变量 OPENAI_API_KEY 和 OPENAI_MODEL 配置，绝不提交密钥。只有同意可能发生 API 费用时才运行 `python examples/live_model.py`。该示例没有在线验证，不是自主工具执行器；接入 Agent 时仍需独立授权、预算、schema 校验与终止条件。当前 API 以官方文档为准：https://developers.openai.com/cookbook/topic/agents

## 这个例子做了什么

![一次 LLM 调用：prompt 进，结构化输出出。](../docs/diagrams/localized/04-llm-foundations.zh-CN.svg)

![工具调用：模型提问、工具执行、结果返回。](../docs/diagrams/localized/05-tool-calling.zh-CN.svg)

![调用之外的 agent 循环：决策、行动、观察、重复。](../docs/diagrams/localized/06-agent-loop.zh-CN.svg)
