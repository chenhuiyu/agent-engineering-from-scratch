# 成本感知模型级联

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../cascade.py) · [测试](../test_cascade.py)

## 场景与边界

使用确定性模型模拟器、置信度门槛及严格调用计数。真实置信度需要留出校准；样例仅演示路由，不证明真实模型优越。

## 架构

```
cheap prediction → uncertainty gate → expensive prediction
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo cascade
python -m unittest projects.test_cascade -v
```

高置信度样例避免升级，低置信度使用第二模型。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
