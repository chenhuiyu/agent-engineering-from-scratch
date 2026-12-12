# Module resolution and static dependency limits

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

AST import statements give syntactic dependency candidates. Relative import level is interpreted relative to package identity, not current working directory; from package import name can refer to attribute or submodule. Static extraction sees conditional and type-checking imports but cannot resolve arbitrary runtime dynamic imports. A dependency graph needs stable file/module mapping and classification of external vs internal dependencies.

## 2. Worked counterexample

In pkg.sub.mod, from ..util import x refers to pkg.util, assuming normal package layout. importlib.import_module(variable) cannot be resolved from syntax alone; mark unknown rather than invent target.

## 3. Layered experiment and research

Build module map for synthetic package with __init__, relative imports, TYPE_CHECKING and dynamic imports. Compare syntactic and resolved graphs; test package ambiguity and cycles. Use trusted fixture runtime import trace only for comparison, report unresolved/false edges and incremental indexing cost.

Complete the original [exercise](exercise.py) with `python scripts/check.py 89-import-graph --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
