# Python 工程基础：从一次请求到一个可靠函数（第 3 部分，共 3 部分）

[English](01-python-part-3.md)

第 3 部分，共 3 部分。[← 第 2 部分](01-python-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)

## 单元测试与依赖注入

确定性测试验证的是一份契约。注入依赖，而不是每次测试都发起真实 API 请求：

```python
def order_status(fetch, order_id):
    return fetch(order_id)["status"]

assert order_status(lambda _: {"status": "shipped"}, "A100") == "shipped"
```

测试 happy path、缺失字段、错误类型、空输入和失败情况。断言最好写出期望值与实际值。标准库 `unittest` 支持 fixture 与异常断言。之后再区分纯单元测试、集成测试与端到端评测。

![依赖注入：注入假 fetch、假时钟和固定种子的随机数，测试毫秒级跑完，不发真实请求。](../diagrams/mermaid/foundations-01-python-part-3-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Unit test"] --> B["Inject fake fetch<br/>returns status shipped"]
    A --> C["Inject fake clock<br/>no real sleeping"]
    A --> D["Inject seeded RNG<br/>random.Random(42)"]
    B --> E["Function under test<br/>order_status(fetch, A100)"]
    C --> E
    D --> E
    E --> F["Deterministic, milliseconds<br/>no live API, no model call"]
```
</details>

*图 3：依赖注入：注入假 fetch、假时钟和固定种子的随机数，测试毫秒级跑完，不发真实请求。*

### 测试要写多少：一个测试矩阵

写之前先数矩阵。工具参数校验器有 3 种参数形状（合法、缺字段、类型错误）× 2 种角色（本人、陌生人）× 2 种传输（格式良好的 JSON、畸形 JSON），完整笛卡尔积是 3 × 2 × 2 = 12 个用例——少到可以穷举，而穷举正是关键：“陌生人 + 合法形状”就是授权测试，也是最容易被漏掉的那个。分页收集器有 4 种页面形状（正常、空页、重复游标、缺失游标）× 3 种结果（成功、429、超时），是 12 个用例；再加第 5 种页面形状（过期游标）就变成 15 个。矩阵超过约 30 个用例时，别再手写枚举，改用属性式检查（例如“收集器在随机页面序列上永不返回重复 ID”）或表驱动测试，每行一个用例。

注入的不只是网络：时钟和随机数生成器也要注入。真实睡眠的重试测试要跑几秒，还会在负载下抖动；注入假时钟和带种子的 `random.Random(42)` 的测试几毫秒跑完且确定。[第 03 课](../../lessons/03-async-resilience/README.md) 与 [第 13 课](../../lessons/13-harness/README.md) 都依赖这一点：harness 重放录制的工具结果而不是调用真实服务，这就是整个 agent 运行层面的依赖注入。

```python
import unittest

class TestPrice(unittest.TestCase):
    def test_bool_is_not_an_int(self):
        with self.assertRaises(ValueError):
            price(True, 100)

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            price(-1, 100)

    def test_zero_is_free(self):
        self.assertEqual(price(0, 100), 0)

if __name__ == "__main__":
    unittest.main()
```

![校验器测试矩阵：3 种形状 × 2 种角色 × 2 种传输 = 12 个用例，包括陌生人加合法形状的授权测试。](../diagrams/mermaid/foundations-01-python-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Validator test matrix"] --> B["3 argument shapes<br/>valid, missing field, wrong type"]
    A --> C["2 roles<br/>owner, stranger"]
    A --> D["2 transports<br/>well-formed JSON, malformed JSON"]
    B --> E["3 x 2 x 2 = 12 cases<br/>small enough to enumerate"]
    C --> E
    D --> E
    E --> F["The case people forget:<br/>stranger + valid shape<br/>must raise PermissionError"]
    F --> G["Past about 30 cases:<br/>stop hand-enumerating,<br/>switch to property checks"]
```
</details>

*图 1：校验器测试矩阵：3 种形状 × 2 种角色 × 2 种传输 = 12 个用例，包括陌生人加合法形状的授权测试。*

## 复杂度

扫描 n 条记录的列表是 O(n)；字典查找在普通哈希表假设下平均 O(1)。排序 n 个候选是 O(n log n)。游标收集器用 O(n) 输出内存和 O(p) 游标内存（p 为页数）。如果不需要把整个集合放进内存，就流式处理。要分清渐近复杂度与墙钟延迟（网络往往占主导）。

还有两个对 agent 重要的复杂度事实。第一，agent 每轮的成本由模型调用主导，而模型调用本身随上下文长度增长：历史翻倍，每轮处理的 token 大致翻倍——50 轮对话、每轮 10,000 token 历史，若从不摘要，模型要处理约 50 × 10,000 = 500,000 token 的上下文，这就是 [第 26 课](../../lessons/26-compaction/README.md) 压缩工作的一行算术论证。第二，循环里拼接字符串是 O(n²) 的总复制量：用 `s += chunk` 拼 1 MB 转录文本、共 10,000 个块，每次追加平均复制 500 KB，总计约 5 GB 的复制；`"".join(chunks)` 每个字符只复制一次。拼转录、日志和提示词时用 `join`。

![循环增长的代价：50 轮 × 10,000 token = 500,000 token；s += chunk 是 O(n²)，join 是 O(n)。](../diagrams/mermaid/foundations-01-python-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["50-turn conversation<br/>10,000-token history"] --> B["No compaction:<br/>50 x 10,000 = 500,000 tokens<br/>of context processing"]
    B --> C["Double the history,<br/>double the tokens per turn"]
    D["Build a 1 MB transcript<br/>from 10,000 chunks"] --> E["s += chunk: O(n^2)<br/>about 5 GB of copying"]
    D --> F["join(chunks): O(n)<br/>each character copied once"]
    E --> G["Use join for transcripts,<br/>logs and prompts"]
    F --> G
```
</details>

*图 2：循环增长的代价：50 轮 × 10,000 token = 500,000 token；s += chunk 是 O(n²)，join 是 O(n)。*

## 常见故障模式

每条遵循同一格式：症状 → 根本原因 → 如何发现 → 如何修复或预防。

1. **Agent 循环里的可变历史别名。**
   症状：某次对话的历史里出现另一场对话的消息，或只读组件每次运行历史就多一条。根本原因：共享的可变列表（默认参数，或交给会追加的 worker 的列表）。发现：测试里在调用每个组件前后断言 `len(history)`；只读调用不得改变长度。修复：`history=None` 加函数内复制，在每个所有权边界复制；事件用冻结 dataclass。

2. **JSON schema 通过了，授权没做。**
   症状：用户读到或退掉别人的订单；所有测试都通过，因为测试只用本人的数据。根本原因：把“合法 JSON”等同于“允许的操作”——校验只查了形状，没查操作者。发现：测试矩阵里加“陌生人 + 合法请求”用例，必须抛 `PermissionError`。修复：在边界处先校验形状、再按已认证操作者的身份授权，按此顺序——见 [第 16 课](../../lessons/16-security/README.md)。

3. **布尔值被当成整数接受。**
   症状：`quantity: true` 算出一件的价格，或 `true` 做 limit 只取一页，全程没有任何错误。根本原因：`isinstance(True, int)` 是 `True`，因为 `bool` 是 `int` 的子类。发现：写一个传 `True` 期待 `int` 的测试用例，必须被拒绝。修复：信任边界用 `type(value) is int`。

4. **替身（test double）掩盖真实失败。**
   症状：测试全绿，agent 第一次真实调用就失败——替身返回字典，真实服务返回列表；或替身从不抛超时。根本原因：替身与真实契约漂移，或替身太宽容、根本不会失败。发现：每个边界至少跑一个针对真实（或录制）服务的集成测试；把替身输出与录制的真实响应做 diff。修复：替身由录制的真实响应生成，替身契约只放一处，定时任务里用真实服务检验替身本身。这是 [第 13 课](../../lessons/13-harness/README.md) 的 harness 纪律。

5. **裸 `except` 把失败变成伪造的成功。**
   症状：agent 历史里出现一条从未发生的工具结果，模型据此用编造的数据继续推理。根本原因：工具边界写了 `except Exception: return {"status": "ok"}`，更糟的是裸 `except:`。发现：在代码库里搜 `except Exception` 和裸 `except`；每一处都必须在注释里说明理由。修复：窄捕（输入用 `ValueError`，网络用 `TimeoutError`），把失败如实记进历史，让程序错误向上传播。

6. **提示词组装时的平方级字符串拼接。**
   症状：长对话里组装提示词要花几秒，模型调用本身反而很快。根本原因：几千条消息上循环 `prompt += chunk`——O(n²) 复制。发现：对 10,000 条消息的组装做性能分析；`join` 在这个量级快约 100 倍。修复：把块收进列表，最后 `"".join()` 一次。

7. **浅拷贝其实不是拷贝。**
   症状：用 `history.copy()`“修”别名 bug 毫无变化——worker 仍在改你的消息字典。根本原因：浅拷贝共享内层字典。发现：测试里通过拷贝修改一个内层字段，断言原对象不变。修复：可能发生内层修改时用 `deepcopy`，或更好——让事件不可变，共享就天然安全。

## 实践

1. 解析一个 JSON 消息数组；在外部边界拒绝任何非 user 角色。
2. 对记录 ID 去重，同时保留顺序。
3. 为缺失字段、畸形 JSON、嵌套修改和重复 ID 写测试。
4. 解释为什么依赖注入让 agent 测试不用花钱调模型。
5. 写一个校验器：拒绝 `{"quantity": true}` 但接受 `{"quantity": 3}`；加上完整 12 用例测试矩阵（3 种形状 × 2 种角色 × 2 种传输），全部通过。
6. 在你的机器上测量 10,000 条消息历史的浅拷贝与深拷贝时间并记录比值；然后把消息字典换成冻结 dataclass，证明不用任何复制也能通过别名测试。
7. 用 `+=` 和 `"".join()` 各拼一份 10,000 块的转录文本；计时并用一段话解释差异。
8. 写一个假时钟和带种子的随机数生成器，再写一个不睡眠、10 毫秒内跑完的重试延迟测试——[第 03 课](../../lessons/03-async-resilience/README.md) 调退避用的就是同一技术。

资源：[Python 教程](https://docs.python.org/zh-cn/3/tutorial/)、[unittest](https://docs.python.org/zh-cn/3/library/unittest.html)、[JSON](https://docs.python.org/zh-cn/3/library/json.html)。

---

← [上一部分：第 2 部分](01-python-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)
