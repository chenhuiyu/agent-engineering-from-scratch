# 代码仓库导航与受保护编辑 Agent

[English](README.md) · [项目目录](../README.zh-CN.md) · [代码](../coding.py) · [测试](../test_coding.py)

## 场景与边界

检查内存仓库样例，定位函数，提出版本绑定的精确替换并解析验证语法。演示不运行生成代码；语法正确不等于功能正确。

## 架构

```
index → read revision → guarded edit → syntax check
```

共用[有界运行时](../runtime.py)，包含工具字段类型校验、步数预算、错误状态及可审计轨迹；策略与工具均为可信的确定性教学代码。外部模型、真实数据、生产部署尚未实现。

## 运行与验收

```bash
python -m projects.demo coding
python -m unittest projects.test_coding -v
```

拒绝陈旧哈希与歧义匹配，仅返回语法检查后的代码。

## 进阶

用真实模型替换策略但保留工具白名单及可信授权；增加 held-out 任务、异常注入和回归评估。若涉及真实副作用，先在隔离环境测试并绑定审批。报告轨迹、失败分类、实测延迟和版本，不用模拟结果冒充真实模型指标。
