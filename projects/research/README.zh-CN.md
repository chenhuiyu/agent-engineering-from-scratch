# 证据优先的研究 Agent

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../research.py) · [测试](../test_research.py)

## 场景与边界

先找到来源，再读取原始记录，最后返回带来源 ID 的答案。词法命中不是真值证明：回答引用可信本地样例，不推断未知结论。

## 架构

```
search → read → cited answer
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo research
python -m unittest projects.test_research -v
```

检索未命中必须拒答，来源 ID 必须与已读取原文一致。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
