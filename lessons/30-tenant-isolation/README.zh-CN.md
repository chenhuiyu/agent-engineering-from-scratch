# 多租户隔离与检索 ACL

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

租户隔离是数据平面不变量。检索排序前执行授权，不只是生成后过滤。top-k 后过滤可能结果不足，并经缓存或分数泄露。缓存键需含身份与策略版本。默认拒绝，公开数据显式标记。

图：每个请求携带租户作用域，工具与数据在执行前按作用域过滤。

```mermaid
graph LR
    A["Request"] --> B["Resolve tenant"]
    B --> C["Scope tools"]
    B --> D["Scope data query"]
    C --> E["Execute"]
    D --> E
    E --> F["Tenant scoped result"]
```

## 2. 工程案例

租户 B 的私密文档更符合租户 A 查询，也不能成为候选。

## 3. 动手实验与契约

实现 retrieve(actor,documents,k)，文档有 id、owner、score；仅 owner 等于 actor 或 public=True 可见；分数降序、ID 升序。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 30-tenant-isolation --exercise
```

## 4. 进阶研究作业

设计多租户缓存，测试身份混淆、删除、撤权与审计可见性。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
