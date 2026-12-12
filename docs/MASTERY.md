# From foundations to expert systems: 36 additional labs

[中文](MASTERY.zh-CN.md) · [Course home](../README.md)

[All deep dives](DEEP_DIVES.md)

Lessons 65–100 deepen LLM math, agent RL/search, context, evaluation, reliability, coding agents and multimodal voice. Each includes bilingual readings, diagrams, worked examples, exercises, implementations, tests and research assignments.

| Lesson | Level | Worked case |
|---|---|---|
| [65. Byte-pair encoding: one merge step](../lessons/65-bpe/README.md) · [Deep dive](../lessons/65-bpe/DEEP_DIVE.md) | L1 | ('a','b') with count 3 and ('a','c') with count 1 choose ('a','b'); replace non-overlapping occurrences left to right. |
| [66. Masked sequence negative log-likelihood](../lessons/66-masked-nll/README.md) · [Deep dive](../lessons/66-masked-nll/DEEP_DIVE.md) | L1 | [1000,1000] for either target gives log(2); a masked position contributes no loss. |
| [67. Entropy, cross-entropy and KL divergence](../lessons/67-information-theory/README.md) · [Deep dive](../lessons/67-information-theory/DEEP_DIVE.md) | L1 | For p=[.5,.5], H=log2; KL(p||p)=0; KL([1,0]||[0,1])=∞. |
| [68. Cosine geometry and normalization](../lessons/68-cosine-geometry/README.md) · [Deep dive](../lessons/68-cosine-geometry/DEEP_DIVE.md) | L1 | [3,4] and [6,8] have cosine 1; [1,0] and [0,1] have 0. |
| [69. Streaming stop-sequence detection](../lessons/69-stop-sequences/README.md) · [Deep dive](../lessons/69-stop-sequences/DEEP_DIVE.md) | L1 | Stop [2,3]; chunks [1,2] then [3,4] emit only [1]. |
| [70. MDP value iteration and Bellman optimality](../lessons/70-value-iteration/README.md) · [Deep dive](../lessons/70-value-iteration/DEEP_DIVE.md) | L5 | A state with self-loop reward 1 and γ=.5 has V=2; a terminal with no actions has 0. |
| [71. Tabular Q-learning update](../lessons/71-q-learning/README.md) · [Deep dive](../lessons/71-q-learning/DEEP_DIVE.md) | L5 | old=2, r=1, next max=4, γ=.5, α=.1 → 2.1; terminal → 1.9. |
| [72. Leave-one-out reward baselines](../lessons/72-rloo/README.md) · [Deep dive](../lessons/72-rloo/DEEP_DIVE.md) | L5 | Rewards [0,1,2] give [-1.5,0,1.5]. K=1 is undefined. |
| [73. Reward hacking and proxy auditing](../lessons/73-reward-audit/README.md) · [Deep dive](../lessons/73-reward-audit/DEEP_DIVE.md) | L5 | Two format-perfect answers with one incorrect yield mean reward 1, correctness .5 and high-reward failure fraction .5. |
| [74. Upper confidence bound for exploration](../lessons/74-ucb/README.md) · [Deep dive](../lessons/74-ucb/DEEP_DIVE.md) | L5 | With observations [[1],[]], choose action 1; after all visited, compare means plus bonuses. |
| [75. Self-consistency and answer aggregation](../lessons/75-self-consistency/README.md) · [Deep dive](../lessons/75-self-consistency/DEEP_DIVE.md) | L5 | Answers ['2',' 2 ','3',None] give winner '2', support 2/4, one abstention. |
| [76. Best-of-N with an independent verifier](../lessons/76-best-of-n/README.md) · [Deep dive](../lessons/76-best-of-n/DEEP_DIVE.md) | L5 | Candidates [(A,.9),(B,.8)], budget 1 selects A; ties use first position. |
| [77. A* graph search and admissible heuristics](../lessons/77-a-star/README.md) · [Deep dive](../lessons/77-a-star/DEEP_DIVE.md) | L5 | S→A costs 4, S→B costs 1, B→A costs 1, A→G costs 1: optimal path S,B,A,G costs 3. |
| [78. Monte Carlo tree search with UCT](../lessons/78-mcts/README.md) · [Deep dive](../lessons/78-mcts/DEEP_DIVE.md) | L5 | A root has terminal children A=.2 and B=.9. After repeated UCT simulations B should receive more visits. |
| [79. Critical-path planning under dependencies](../lessons/79-critical-path/README.md) · [Deep dive](../lessons/79-critical-path/DEEP_DIVE.md) | L4 | A=2,B=4 depend on none; C=3 after A,B. Earliest completion C=7. |
| [80. Byte-budgeted LRU cache](../lessons/80-weighted-lru/README.md) · [Deep dive](../lessons/80-weighted-lru/DEEP_DIVE.md) | L4 | Budget 5, a=2,b=3; access a, insert c=3 → evict b. |
| [81. TTL and time-aware memory retrieval](../lessons/81-memory-ttl/README.md) · [Deep dive](../lessons/81-memory-ttl/DEEP_DIVE.md) | L3 | A fact stored at t=10 with TTL=5 is valid at 14.9 and invalid at 15. |
| [82. Recency, relevance and importance scoring](../lessons/82-memory-ranking/README.md) · [Deep dive](../lessons/82-memory-ranking/DEEP_DIVE.md) | L3 | Two equally relevant memories with equal importance: age 0 outranks age=half_life when recency weight is positive. |
| [83. Maximal marginal relevance for context diversity](../lessons/83-mmr/README.md) · [Deep dive](../lessons/83-mmr/DEEP_DIVE.md) | L3 | A relevance 1,B .9,C .7; sim(A,B)=1,sim(A,C)=0, λ=.5: after A choose C. |
| [84. Budgeted evidence coverage](../lessons/84-evidence-cover/README.md) · [Deep dive](../lessons/84-evidence-cover/DEEP_DIVE.md) | L3 | Budget 3; A covers {x,y} costs 2, B covers {z} costs 1, C covers {x} costs 2. A and B cover all. |
| [85. Expected calibration error and reliability bins](../lessons/85-ece/README.md) · [Deep dive](../lessons/85-ece/DEEP_DIVE.md) | L5 | Rows (.9,true),(.1,false), 2 bins: both absolute gaps .1, ECE .1. |
| [86. Paired binary testing: exact McNemar](../lessons/86-mcnemar/README.md) · [Deep dive](../lessons/86-mcnemar/DEEP_DIVE.md) | L5 | b=0,c=4 gives two-sided p=.125; no discordance p=1. |
| [87. SLO error budgets and burn rates](../lessons/87-error-budget/README.md) · [Deep dive](../lessons/87-error-budget/DEEP_DIVE.md) | L4 | SLO .99, 1000 requests, 20 failures: budget 10, remaining −10, burn 2. |
| [88. Deficit round-robin for variable-cost tools](../lessons/88-fair-queue/README.md) · [Deep dive](../lessons/88-fair-queue/DEEP_DIVE.md) | L4 | Tenant A job cost 3 and B three jobs cost 1, quantum 1: B completes small jobs while A accumulates credit. |
| [89. Static import dependency extraction](../lessons/89-import-graph/README.md) · [Deep dive](../lessons/89-import-graph/DEEP_DIVE.md) | L3 | import a.b, c; from .utils import f; from .. import x → {'a.b','c','.utils','..'}. |
| [90. Reverse dependency change-impact analysis](../lessons/90-change-impact/README.md) · [Deep dive](../lessons/90-change-impact/DEEP_DIVE.md) | L3 | A→B,B→C and D independent; change C affects {A,B,C}. |
| [91. Exact line-hunk patch application](../lessons/91-line-hunks/README.md) · [Deep dive](../lessons/91-line-hunks/DEEP_DIVE.md) | L4 | ['a','b','c'], replace line 2 ['b']→['B','B2'], line 3 ['c']→[] yields ['a','B','B2']. |
| [92. Repository path containment and symlinks](../lessons/92-path-boundary/README.md) · [Deep dive](../lessons/92-path-boundary/DEEP_DIVE.md) | L4 | root /repo, relative src/a.py passes; ../secret and link outside root reject. |
| [93. Regression test selection from coverage](../lessons/93-test-selection/README.md) · [Deep dive](../lessons/93-test-selection/DEEP_DIVE.md) | L4 | t1 covers a,b costs 2; t2 covers c costs 1; budget 3 covers a,b,c. |
| [94. Dependency-aware context packing](../lessons/94-context-dependencies/README.md) · [Deep dive](../lessons/94-context-dependencies/DEEP_DIVE.md) | L3 | A costs 4 depends on B cost 3; budget 6 cannot include A; B may still fit independently. |
| [95. Strict network egress policy for tools](../lessons/95-egress-policy/README.md) · [Deep dive](../lessons/95-egress-policy/DEEP_DIVE.md) | L4 | https://api.example.com/v1 passes exact allowed host; https://api.example.com.evil.test and user@host reject. |
| [96. Saga compensation for partial workflows](../lessons/96-saga/README.md) · [Deep dive](../lessons/96-saga/DEEP_DIVE.md) | L4 | Reserve stock, reserve payment, fail shipment: compensate payment then stock. |
| [97. End-to-end deadline propagation](../lessons/97-deadline-propagation/README.md) · [Deep dive](../lessons/97-deadline-propagation/DEEP_DIVE.md) | L4 | deadline=10, now=8, local limit=5 → 2 seconds; now=10 → 0. |
| [98. TTFT, inter-token latency and throughput](../lessons/98-stream-latency/README.md) · [Deep dive](../lessons/98-stream-latency/DEEP_DIVE.md) | L5 | start=0, token times [.5,.7,1.] → TTFT .5, gaps [.2,.3], mean .25, throughput 3/s. |
| [99. Multimodal timestamp alignment](../lessons/99-temporal-alignment/README.md) · [Deep dive](../lessons/99-temporal-alignment/DEEP_DIVE.md) | L5 | Window [2,5), evidence [1,3) overlaps 1, [5,7) overlaps 0. |
| [100. Voice agent turn segmentation with hysteresis](../lessons/100-vad-turns/README.md) · [Deep dive](../lessons/100-vad-turns/DEEP_DIVE.md) | L5 | Frames [0,1,1,0,1,0,0], onset=2, offset=2 → interval [1,5). |

Follow prerequisite links rather than ID order; see [advanced algorithms](ADVANCED.md) for lessons 47–64.
