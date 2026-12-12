# 多模态证据路由模拟器

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../multimodal.py) · [测试](../test_multimodal.py)

## 场景与边界

将文本、图像和音频元数据路由至显式模态工具，再合并证据 ID。字幕/转录为样例，不评价实际视觉或音频模型。

## 架构

```
inspect modality → modality tool → evidence merge
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo multimodal
python -m unittest projects.test_multimodal -v
```

未知模态拒绝，证据引用正确来源。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
