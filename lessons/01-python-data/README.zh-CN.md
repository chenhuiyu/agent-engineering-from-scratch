# Python 数据与消息协议

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

JSON 只有对象、数组、数字、字符串、布尔值和 null。Python 类型注解不会在运行时阻挡非法输入。用户输入不能选择 system 等特权角色。解析与校验应分离，返回新对象，避免修改调用者的状态。

图：JSON 消息经解析与校验后成为可信字典——不可信输入永远不能设置特权角色。

```mermaid
graph LR
    A["JSON text"] --> B["Parse JSON"]
    B --> C["Validate schema"]
    C --> D["Check role"]
    D -->|"role valid"| E["Clean dict"]
    D -->|"privileged role"| F["Reject"]
    C -->|"invalid"| F
```

## 2. 工程案例与运行机制

接收 {"role":"user","content":"  hello  "}，输出清理后的消息。空字符串、数组、额外字段、非法角色均拒绝。

## 3. 动手实验

实现 parse_message(raw)，仅允许 role 和 content 两个字段，role 必须是 user，content 为非空字符串。非法 JSON 或字段抛出 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 01-python-data --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加 UTF-8 字节长度上限；测试重复 JSON 键、Unicode 和超大请求。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [Python tutorial](https://docs.python.org/3/tutorial/)
- [JSON module](https://docs.python.org/3/library/json.html)
- [Type hints](https://docs.python.org/3/library/typing.html)
