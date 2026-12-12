# LLM、概率与推理基础

[English](03-llm.md) · [基础导航](README.zh-CN.md)

## 从 Token 到输出
Tokenizer 将文本映射成 token ID；embedding 将 ID 变成向量；Transformer 通过 attention 和前馈网络更新表示，语言模型头输出 vocabulary logits。自回归生成逐 token 预测条件分布。T>0 时 p_i=exp((z_i-max(z))/T)/sum_j exp((z_j-max(z))/T)。减最大值避免指数上溢；T 越小分布越尖锐，不代表更真实。贪心取最大 logit，top-p 保留累计概率足够高的子集。

## Attention 与上下文
缩放点积注意力为 softmax(QK^T/sqrt(d_k))V，并使用适当 mask。标准全注意力计算随序列长度平方增长；实际模型会采用优化或不同架构。KV cache 复用已处理 token 的 key/value；供应商 prompt cache 是另一层对合格前缀的复用。上下文窗口不是持久数据库，需预留工具和输出预算。

## 角色与工具
应用策略来自受信任配置；用户任务和检索内容不得升级权限。结构化输出保证形状不保证事实与授权；模型提出调用，runtime 执行并返回观察。训练与推理是不同过程；本课不要求 GPU。

## 成本与时延计算
假设输入每百万 token $2，输出 $8，6000 输入 + 500 输出成本为 0.016 美元。5 次同样请求为 0.08 美元；增长历史通常会增加输入。区分首 token 时延、输出速度、端到端延迟；实际价格和 cache 策略应查官方文档。

## 练习与资料
实现稳定 softmax，比较温度与熵；把分类结构合法率、语义准确率与校准误差分开。画出模型、工具与 runtime 的消息流。参考 https://stanford-cs336.github.io/spring2025/ 与 https://developers.google.com/machine-learning/crash-course/ 。
