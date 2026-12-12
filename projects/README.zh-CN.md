# 12 个端到端 Agent 项目：离线教学基线

[English](README.md) · [课程首页](../README.zh-CN.md)

前两个项目沿用原 capstone；另外十个项目由共用运行时串联目标、策略、工具、结果与验收测试。全部为小型离线教学基线，而非十二套生产服务或真实模型系统。

| 项目 | 运行命令 |
|---|---|
| [客服 Agent](../capstone/README.zh-CN.md) | `python capstone/demo.py` |
| [知识检索 Agent](../capstone/README.zh-CN.md) | `python capstone/knowledge_demo.py` |
| [证据优先的研究 Agent](research/README.zh-CN.md) | `python -m projects.demo research` |
| [持久化工作流与故障恢复](durable/README.zh-CN.md) | `python -m projects.demo durable` |
| [版本感知记忆 Agent](memory/README.zh-CN.md) | `python -m projects.demo memory` |
| [成本感知模型级联](cascade/README.zh-CN.md) | `python -m projects.demo cascade` |
| [代码仓库导航与受保护编辑 Agent](coding/README.zh-CN.md) | `python -m projects.demo coding` |
| [结构化查询数据分析 Agent](analytics/README.zh-CN.md) | `python -m projects.demo analytics` |
| [带显式审批的日程助手](calendar/README.zh-CN.md) | `python -m projects.demo calendar` |
| [文档抽取与 Schema 验证 Agent](extraction/README.zh-CN.md) | `python -m projects.demo extraction` |
| [SRE 故障诊断 Agent](incident/README.zh-CN.md) | `python -m projects.demo incident` |
| [多模态证据路由模拟器](multimodal/README.zh-CN.md) | `python -m projects.demo multimodal` |

```bash
python -m unittest discover -s projects -t . -v
```

下一步：用真实模型适配器、公开数据集、持久化任务队列和可观测性逐项目提升，分别测量，不混淆模拟器测试与模型准确率。
