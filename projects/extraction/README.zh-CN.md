# 文档抽取与 Schema 验证 Agent

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../extraction.py) · [测试](../test_extraction.py)

## 场景与边界

从模拟发票记录提取结构化字段，校验精确类型与总金额一致性，再返回带证据字段。尚未实现真实 OCR 或自由文本抽取。

## 架构

```
read fixture → parse record → validate totals → answer
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo extraction
python -m unittest projects.test_extraction -v
```

格式非法或总金额不一致不得接受。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
