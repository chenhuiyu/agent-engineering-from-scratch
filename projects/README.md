# 12 end-to-end agent projects: offline teaching baselines

[中文](README.zh-CN.md) · [Course home](../README.md)

The first two projects are existing capstones; ten additional projects connect goals, policies, tools, outputs and acceptance tests through a shared runtime. All are small offline teaching baselines, not twelve production services or live-model systems.

| Project | Run command |
|---|---|
| [Customer support](../capstone/README.md) | `python capstone/demo.py` |
| [Knowledge retrieval](../capstone/README.md) | `python capstone/knowledge_demo.py` |
| [Evidence-first research agent](research/README.md) | `python -m projects.demo research` |
| [Durable workflow with recovery](durable/README.md) | `python -m projects.demo durable` |
| [Version-aware memory agent](memory/README.md) | `python -m projects.demo memory` |
| [Cost-aware model cascade](cascade/README.md) | `python -m projects.demo cascade` |
| [Repository navigation and guarded code edit agent](coding/README.md) | `python -m projects.demo coding` |
| [Data analysis agent with typed queries](analytics/README.md) | `python -m projects.demo analytics` |
| [Scheduling assistant with explicit approval](calendar/README.md) | `python -m projects.demo calendar` |
| [Document extraction and schema validation](extraction/README.md) | `python -m projects.demo extraction` |
| [SRE incident triage agent](incident/README.md) | `python -m projects.demo incident` |
| [Multimodal evidence routing simulator](multimodal/README.md) | `python -m projects.demo multimodal` |

```bash
python -m unittest discover -s projects -t . -v
```

Next: extend each baseline with a real model adapter, public datasets, durable task queues and observability; measure separately rather than conflating simulator tests with model accuracy.
