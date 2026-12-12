# 带显式审批的日程助手

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../calendar.py) · [测试](../test_calendar.py)

## 场景与边界

寻找共同模拟时段，精确核验可信审批后才创建本地事件。不调用真实日历连接器。

## 架构

```
availability → select → exact approval → local event
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo calendar
python -m unittest projects.test_calendar -v
```

缺失或不匹配的审批不得修改本地事件。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
