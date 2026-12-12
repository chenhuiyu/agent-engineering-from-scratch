# 结构化查询数据分析 Agent

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../analytics.py) · [测试](../test_analytics.py)

## 场景与边界

Agent 选择指标，通过白名单查询获得聚合行并计算考虑分母的比例。禁止任意 SQL 或生成 Python 执行。

## 架构

```
metric definition → aggregate query → denominator check → answer
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo analytics
python -m unittest projects.test_analytics -v
```

加权比率应不同于简单均值；分母为零时拒答。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
