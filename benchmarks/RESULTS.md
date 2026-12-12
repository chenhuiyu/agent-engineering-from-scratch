# First reproducible experiment results · 2026-12-12

[中文](RESULTS.zh-CN.md) · [Protocol](README.md)

**Evidence:** [Actual GitHub Actions run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397); code commit [f10b4f7](https://github.com/chenhuiyu/agent-engineering-from-scratch/commit/f10b4f75009f3f1a3843c8e5c43b663046c487cc). Both jobs succeeded and produced scifact-results and component-results artifacts. These rounded measurements come from logs; per-query results, revisions and intervals are in artifacts, subject to retention.

## Public dataset: BEIR SciFact test

| Variant | nDCG@10 | Recall@10 | MRR@10 |
|---|---:|---:|---:|
| Overlap | 0.4830 | 0.5969 | 0.4569 |
| BM25 | 0.6617 | 0.7909 | 0.6276 |
| No length normalization | 0.6456 | 0.7596 | 0.6174 |
| No title | 0.6472 | 0.7715 | 0.6151 |

Under this fixed protocol BM25 improves nDCG@10 over overlap by about 0.1787. Removing length normalization or titles reduces the point estimate. Do not claim statistical significance without inspecting paired intervals. This measures retrieval, not generated answers or full agents, and does not claim official leaderboard equivalence.

## Synthetic component experiments (not GPU measurements)

| Scheduler | Mean completion (ticks) | Makespan (ticks) |
|---|---:|---:|
| Static | 1376.375 | 2821 |
| Continuous | 770.375 | 1585 |

| KV block size | Reserved bytes | Unused fraction |
|---|---:|---:|
| 4 | 1,650,458,624 | 2.39% |
| 16 | 1,809,842,176 | 10.99% |
| 32 | 1,992,294,400 | 19.14% |
| 64 | 2,407,530,496 | 33.08% |

30-seed Bernoulli bandit: mean final action-1 probabilities 0.994755 and 0.994864 with baselines 0 and .5; sample standard deviations 0.0000200 and 0.0005640. The small difference does not prove general superiority. Scheduler ticks are simulated; KV bytes are model geometry estimates, not measured GPU memory.

## Reproduce

```bash
python -m benchmarks.scifact --download
python -m benchmarks.components
```

Preserve full JSON and Git revision; create a new run for changed configurations.
