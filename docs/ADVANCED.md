# Advanced algorithms and systems

[中文](ADVANCED.zh-CN.md) · [Course home](../README.md)

[All deep dives](DEEP_DIVES.md)

18 new labs in agent RL, inference optimization, planning, code retrieval and constrained decoding. Each ships bilingual readings, reference implementation, exercise, tests and a diagram.

| Lesson | Level | Core concept |
|---|---|---|
| [47. Discounted returns and terminal masks](../lessons/47-discounted-returns/README.md) · [Deep dive](../lessons/47-discounted-returns/DEEP_DIVE.md) | L5 | For rewards [1,2,3], done=[False,True,False], γ=.5 and bootstrap=4, returns are [2,2,5]. |
| [48. Generalized advantage estimation](../lessons/48-gae/README.md) · [Deep dive](../lessons/48-gae/DEEP_DIVE.md) | L5 | Rewards [1,2], values [.5,1,9], done [False,True], γ=.9 give δ=[1.4,1]. λ=.5 gives [1.85,1]. |
| [49. PPO clipped surrogate](../lessons/49-ppo-objective/README.md) · [Deep dive](../lessons/49-ppo-objective/DEEP_DIVE.md) | L5 | At ratio 1.5, A=2 and ε=.2, surrogate=2.4; at ratio .5, A=-2, surrogate=-1.6. |
| [50. Direct preference optimization loss](../lessons/50-dpo-loss/README.md) · [Deep dive](../lessons/50-dpo-loss/DEEP_DIVE.md) | L5 | Identical policy/reference margins give loss log(2). A large positive preference margin approaches zero loss. |
| [51. GRPO group-relative advantages](../lessons/51-grpo-advantages/README.md) · [Deep dive](../lessons/51-grpo-advantages/DEEP_DIVE.md) | L5 | For [0,2] the normalized values approach [-1,1]. For [3,3] both are zero. |
| [52. REINFORCE on a verifiable bandit](../lessons/52-reinforce-bandit/README.md) · [Deep dive](../lessons/52-reinforce-bandit/DEEP_DIVE.md) | L5 | Reward is 1 for action 1, else 0. Exact gradient is p(1−p); repeated updates should increase p. |
| [53. Bounded beam search and planning](../lessons/53-beam-search/README.md) · [Deep dive](../lessons/53-beam-search/DEEP_DIVE.md) | L5 | Greedy picks A (+4) then 0; width 2 retains B (+3) then +10, finding total 13. |
| [54. Online softmax and tiled attention](../lessons/54-online-attention/README.md) · [Deep dive](../lessons/54-online-attention/DEEP_DIVE.md) | L5 | Scores [1000,1000] with values [2,4] yield 3 without overflow; adding score 1001 must rescale prior terms. |
| [55. KV cache memory and page fragmentation](../lessons/55-kv-memory/README.md) · [Deep dive](../lessons/55-kv-memory/DEEP_DIVE.md) | L5 | 32 layers, 8 KV heads, head dim 128, bf16: 131072 bytes/token. Lengths [17,32] with block 16 allocate 64 slots, waste 15. |
| [56. Prefix reuse and cache isolation](../lessons/56-prefix-cache/README.md) · [Deep dive](../lessons/56-prefix-cache/DEEP_DIVE.md) | L5 | Cache (tenant-A, model-v1, [1,2,3]); [1,2,4] reuses two tokens only if the cache includes that prefix, same tenant and model. |
| [57. Speculative sampling distribution correction](../lessons/57-speculative-sampling/README.md) · [Deep dive](../lessons/57-speculative-sampling/DEEP_DIVE.md) | L5 | p=[.8,.2], q=[.5,.5]: accepted mass [.5,.2], rejection .3, residual [.3,0]. |
| [58. Continuous batching scheduling](../lessons/58-continuous-batching/README.md) · [Deep dive](../lessons/58-continuous-batching/DEEP_DIVE.md) | L5 | For lengths [1,5,1,1], capacity 2, static finish [1,5,6,6]; continuous [1,5,2,3]. |
| [59. Python AST symbol indexing](../lessons/59-ast-index/README.md) · [Deep dive](../lessons/59-ast-index/DEEP_DIVE.md) | L3 | class A with method run has symbols A and A.run; nested def helper under run becomes A.run.helper. |
| [60. Bounded repository context windows](../lessons/60-file-windows/README.md) · [Deep dive](../lessons/60-file-windows/DEEP_DIVE.md) | L3 | Lines 4–10 with max_lines=3 returns lines 4–6 and marks truncated. |
| [61. Guarded edits and optimistic concurrency](../lessons/61-guarded-edits/README.md) · [Deep dive](../lessons/61-guarded-edits/DEEP_DIVE.md) | L4 | If the hash is from 'x=1' but content is now 'x=2', the edit must fail even when another matching fragment exists. |
| [62. Unbiased finite-sample pass@k](../lessons/62-pass-at-k/README.md) · [Deep dive](../lessons/62-pass-at-k/DEEP_DIVE.md) | L5 | n=5,c=2,k=2: 1−3/5×2/4=.7. |
| [63. Late-interaction token retrieval](../lessons/63-maxsim/README.md) · [Deep dive](../lessons/63-maxsim/DEEP_DIVE.md) | L3 | q=[[1,0],[0,1]], d=[[1,0],[0,1],[-1,0]] gives MaxSim=2. |
| [64. Finite-language constrained decoding](../lessons/64-constrained-decoding/README.md) · [Deep dive](../lessons/64-constrained-decoding/DEEP_DIVE.md) | L2 | Allowed sequences [1,2] and [1,3]; prefix [1] allows {2,3}, complete [1,2] allows EOS. |

Suggested sequence: 47–52 RL; 53–58 search and inference; 59–62 coding agents; 63–64 retrieval and constrained decoding.
