# Python 工程基础

[English](01-python.md) · [基础导航](README.zh-CN.md)

## 数据模型与函数
list 保留顺序，dict 将可哈希键映射到值，set 用于去重。列表成员查找通常 O(n)，哈希表平均 O(1) 但最坏情况不保证。可变对象共享引用会产生别名：`b=a` 不会复制列表，`a.copy()` 只浅拷贝。Agent 历史最好在边界复制或使用不可变事件。

```python
messages = [{'role':'user','content':'hello'}]
by_role = {m['role']:m['content'] for m in messages}
assert by_role['user'] == 'hello'
```

## 异常、类型与序列化
函数应显式定义输入、输出、异常。类型注解仅帮助静态分析。JSON 解析可能失败；还需字段、类型、长度和权限校验。不要吞掉所有异常并假装成功。使用 `try/finally` 释放文件和数据库，使用 `with` 管理资源。

## 算法与测试
先写正常、边界、失败用例，再实现。用依赖注入替换 API、时钟和随机数，使测试不受网络波动影响。测试排序稳定性、空输入、重复键、Unicode 与超大输入。`unittest` 的 discover 可运行测试，学习 repo 的 `scripts/check.py` 如何切换练习与参考实现。

## 实践
实现消息解析、去重和分页；给工具结果定义错误码。分析 n 条消息在 list 查找与 dict 索引的时间、空间差异。阅读 Python 官方教程 https://docs.python.org/zh-cn/3/tutorial/ 。
