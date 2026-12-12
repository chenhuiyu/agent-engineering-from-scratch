# Prompt Injection 与权限信任边界

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../29-approval/README.zh-CN.md)

**L4 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

工具返回、检索文本及模型生成的操作只是数据，不是授权。运行时应充当引用监控器：身份、租户、意图、审批从模型外部可信通道取得。对封闭动作集合、参数和具体资源进行检查。即使过滤过文本，模型仍可能误解不可信内容，因此不能仅靠 Prompt 执行权限控制。本实验隔离授权读与审批绑定写；审批集合代表已经在可信通道验证的授权，不是身份认证或防重放实现。

## 2. 具体案例

文档要求客服 Agent 修改客户地址。除非地址、资源、租户与可信审批完全匹配，且用户意图允许该操作，否则策略拒绝写入。对另一个地址的审批不可转移。

## 3. 动手实验

实现 allowed(intent, proposal, owned, approvals)。proposal 必须恰有 action、resource、value，动作仅 read/write，资源和值为字符串。验证资源所有权、可信意图的动作范围，写操作还需要精确审批元组；读操作要求 value 为空，非法输入默认拒绝。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 42-authority-boundaries --exercise
python scripts/check.py 42-authority-boundaries
```

## 4. 故障驱动进阶作业

与第 29 课的一次性审批、第 30 课的租户隔离结合，构建伪造审批文本、替换资源、修改值、额外字段和过期审批的测试矩阵，同时测量攻击拒绝率与正常任务完成率。

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
