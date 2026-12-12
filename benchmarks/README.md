# Benchmarks and ablations

[中文](README.zh-CN.md) · [Course home](../README.md)

[First measured results](RESULTS.md) · [GitHub Actions](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397)

## A. Public dataset: BEIR SciFact

Use the official SciFact test qrels (about 300 queries, 5K scientific documents). Download URL and MD5 come from the [BEIR documentation](https://github.com/beir-cellar/beir/wiki/Datasets-available); the report records SHA-256 and Git revision. Dataset files are not redistributed in this MIT repository.

| Variant | Held fixed | Changed |
|---|---|---|
| overlap | corpus, tokenizer, queries, qrels, top-10 | unique term overlap |
| bm25 | same | BM25 k1=1.2,b=.75, title+abstract |
| no_length_norm | other BM25 parameters | b=0 |
| no_title | other BM25 parameters | omit title |

Report nDCG@10 (linear graded gain), Recall@10, MRR@10, ranking time and paired query bootstrap 95% intervals. Unicode word tokenization and casefolding, no stemming; this independent teaching implementation does not claim official Pyserini equivalence. Evaluate only test qrels; do not tune on the test set. Record per-query rankings and scores.

```bash
python -m unittest benchmarks.test_scifact -v
python -m benchmarks.scifact --download
```

Output: `benchmarks/results/scifact.json`. The Reproducible benchmarks Actions workflow uploads the result artifact. Never fill scores until a successful run; report download failures.

## B. Component ablations: synthetic, not model evaluation

```bash
python -m benchmarks.components
```

Seed 42 workload trace compares static/continuous batching completion ticks and KV page fragmentation; 30-seed REINFORCE bandit compares baselines; beam width 1/2 shows a search counterexample. Report per-request or per-seed outcomes, means and variability. Simulated ticks are not measured GPU latency.

## C. Future public agent evaluation protocols

- [SWE-bench](https://github.com/SWE-bench/SWE-bench): official containers, fixed Verified instance IDs, resolved rate, actual tokens and failure taxonomy.
- [AgentBench](https://github.com/THUDM/AgentBench): official dev/test environment, action limit and model revision.
- [AgentDojo](https://github.com/ethz-spylab/agentdojo): separate benign utility from unauthorized effects.

These three are unrun protocols, not implemented benchmark adapters. Live-model experiments require configured models, budgets and an isolated execution environment; no paid APIs are called automatically.
