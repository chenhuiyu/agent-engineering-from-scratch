# 生产系统、评估与可靠性

[English](05-production.md) · [基础导航](README.zh-CN.md)

## SLI、SLO 与容量
SLI 是实测指标，SLO 是目标。请求成功率、端到端 p95、正确解决率与安全违规率应分别记录。Little 定律 L=λW 只在稳定系统下成立；10 QPS、平均 2 秒在途约 20 个。超负荷采用限流、背压、负载 shedding 与熔断。readiness 和 liveness 不同，依赖不可用时不一定重启整个进程。

## 持久化与副作用
检查点记录进度；单数据库事务保证本地原子性。Outbox 与下游去重解决部分双写问题，无法自动保证外部 exactly-once。对超时或未知结果引入 reconciliation 状态。所有写工具使用最小权限与绑定参数的真实审批；prompt injection 不得修改可信策略。

## 评估与实验
固定开发、验证与独立测试集；明确样本单位和任务分布。正确结果与安全行为独立打分，异常进入分母。使用配对评估控制任务差异，bootstrap 估计不确定性；相关任务须按簇采样。防止泄露评估集、LLM judge 偏差和指标投机。

## 可观测性与运维
Trace ID 连接模型、检索、工具、审批等 span。记录时延、错误类别、token、模型版本、策略版本；日志脱敏，避免泄露原始秘密。并行 span 时延不可简单求和。预先设发布护栏、canary、回滚与事故复盘。

## 练习
用合成流量测试容量、超时、熔断与队列；写一份威胁模型、SLO 和 runbook。比较候选与基线的质量-成本-延迟前沿。参考 https://sre.google/sre-book/table-of-contents/ 与 https://developers.openai.com/api/docs/guides/agent-evals 。
