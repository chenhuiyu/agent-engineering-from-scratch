# 持久化工作流与故障恢复

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../durable.py) · [测试](../test_durable.py)

## 场景与边界

将命名步骤结果写入 SQLite，恢复时不重复已完成本地步骤。原子操作仅涵盖本地写入，不保证外部 API exactly-once。

## 架构

```
load checkpoint → persist missing step → summarize
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo durable
python -m unittest projects.test_durable -v
```

通过调用方提供数据库测试重启，不进行外部修改。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
