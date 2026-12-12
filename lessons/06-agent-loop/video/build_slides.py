#!/usr/bin/env python3
"""Generate 24 HTML slides (1920x1080) for lesson 06 agent-loop video."""
import os

OUT = os.path.dirname(os.path.abspath(__file__))
HTML_DIR = os.path.join(OUT, "slides")
os.makedirs(HTML_DIR, exist_ok=True)
ASSETS = "assets"  # relative from video/ root; slides live in slides/, so use ../assets

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
body { width:1920px; height:1080px; overflow:hidden; font-family:"Noto Sans CJK SC","Arial",sans-serif;
  background:linear-gradient(135deg,#1e1b4b 0%,#312e81 45%,#4c1d95 100%); color:#f1f5f9; }
.deco { position:absolute; border-radius:50%; opacity:.16; }
.d1 { width:560px; height:560px; background:#a78bfa; top:-180px; right:-120px; }
.d2 { width:420px; height:420px; background:#a3e635; bottom:-200px; left:-140px; }
.d3 { width:260px; height:260px; border:2px solid #a78bfa; background:transparent; top:120px; left:62%; opacity:.25; }
.wrap { position:relative; z-index:2; height:100%; padding:72px 96px 56px; display:flex; flex-direction:column; }
.kicker { color:#a3e635; font-size:26px; font-weight:700; letter-spacing:4px; margin-bottom:22px; }
h1 { font-size:76px; line-height:1.15; font-weight:800; margin-bottom:26px; }
h1 .hl { color:#a3e635; }
.lede { font-size:34px; line-height:1.5; color:#e0e7ff; max-width:1500px; }
.body { flex:1; display:flex; flex-direction:column; justify-content:center; gap:28px; }
.foot { display:flex; justify-content:space-between; color:#a5b4fc; font-size:22px; margin-top:24px; }
.foot b { color:#a3e635; }
.card { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.16); border-radius:20px; padding:30px 34px; }
.card h3 { font-size:34px; margin-bottom:12px; }
.card h3 .tag { color:#a3e635; font-size:26px; }
.card p, .card li { font-size:29px; line-height:1.55; color:#e0e7ff; }
.card ul { list-style:none; } .card li { margin:10px 0; } .card li::before { content:"▸ "; color:#a3e635; }
.cols { display:flex; gap:28px; } .cols .card { flex:1; }
.pill { display:inline-block; background:#a3e635; color:#1e1b4b; font-weight:800; border-radius:999px; padding:8px 22px; font-size:28px; margin-bottom:14px; }
.pill.v { background:#a78bfa; color:#1e1b4b; }
.big { font-size:44px; line-height:1.4; }
.imgcard { background:#fff; border-radius:20px; padding:18px; display:flex; align-items:center; justify-content:center; }
.imgcard img { max-width:100%; max-height:100%; object-fit:contain; }
.split { display:flex; gap:40px; align-items:center; flex:1; }
.split .txt { flex:1.15; } .split .imgcard { flex:1; height:780px; }
.bar-row { display:flex; align-items:center; gap:24px; margin:18px 0; }
.bar-label { width:340px; font-size:32px; text-align:right; }
.bar-track { flex:1; background:rgba(255,255,255,.12); border-radius:12px; height:56px; overflow:hidden; }
.bar-fill { height:100%; background:linear-gradient(90deg,#a78bfa,#a3e635); border-radius:12px; }
.bar-val { width:170px; font-size:36px; font-weight:800; color:#a3e635; }
.chat { display:flex; flex-direction:column; gap:22px; }
.bubble { max-width:1250px; border-radius:20px; padding:24px 30px; font-size:31px; line-height:1.5; }
.bubble.user { background:#312e81; border:1px solid #818cf8; align-self:flex-start; }
.bubble.tool { background:rgba(163,230,53,.14); border:1px solid #a3e635; align-self:flex-end; color:#ecfccb; }
.bubble.model { background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.25); align-self:flex-end; }
.bubble .who { font-size:23px; color:#a3e635; font-weight:700; display:block; margin-bottom:8px; letter-spacing:2px; }
.bubble.tool .who { color:#bef264; }
.steps { display:flex; flex-direction:column; gap:18px; }
.step { display:flex; gap:22px; align-items:flex-start; background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.16); border-radius:18px; padding:22px 28px; }
.step .n { background:#a3e635; color:#1e1b4b; font-weight:800; font-size:28px; border-radius:50%; width:52px; height:52px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.step p { font-size:30px; line-height:1.45; color:#e0e7ff; }
.step p b { color:#fff; }
code, .mono { font-family:"DejaVu Sans Mono",monospace; background:rgba(0,0,0,.35); padding:4px 12px; border-radius:8px; font-size:.92em; }
.loop { display:flex; align-items:center; justify-content:center; gap:18px; margin:30px 0; flex-wrap:wrap; }
.node { background:#312e81; border:2px solid #a78bfa; border-radius:18px; padding:26px 34px; font-size:36px; font-weight:800; text-align:center; }
.node.g { border-color:#a3e635; background:rgba(163,230,53,.15); }
.arrow { font-size:44px; color:#a3e635; }
table { border-collapse:collapse; width:100%; font-size:28px; }
th { color:#a3e635; text-align:left; padding:14px 18px; border-bottom:2px solid rgba(163,230,53,.4); font-size:26px; letter-spacing:2px; }
td { padding:16px 18px; border-bottom:1px solid rgba(255,255,255,.14); color:#e0e7ff; line-height:1.4; }
td b { color:#fff; }
"""

TEMPLATE = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{css}</style></head>
<body><div class="deco d1"></div><div class="deco d2"></div><div class="deco d3"></div>
<div class="wrap"><div class="kicker">{kicker}</div><h1>{title}</h1><div class="body">{body}</div>
<div class="foot"><span>Agent Engineering from Scratch · 第 06 课 Agent Loop</span><span><b>{num:02d}</b> / 24</span></div></div></body></html>"""

IMG = "../assets/diagram-loop.png"
IMG2 = "../assets/diagram-exits.png"

def slide(num, kicker, title, body):
    html = TEMPLATE.format(css=CSS, kicker=kicker, title=title, body=body, num=num)
    with open(os.path.join(HTML_DIR, f"slide-{num:02d}.html"), "w", encoding="utf-8") as f:
        f.write(html)

# 01 title
slide(1, "第 06 课 · AGENT LOOP", "Agent Loop<br><span class='hl'>智能体循环</span>",
"""<p class="lede">模型能不能自己决定，下一步干什么？<br>答案是能，靠的就是一个循环：<b>观察、决策、行动，再观察</b>。</p>
<div class="loop"><div class="node">Observe<br><span style="font-size:26px;color:#c7d2fe">观察</span></div><div class="arrow">→</div>
<div class="node">Decide<br><span style="font-size:26px;color:#c7d2fe">决策</span></div><div class="arrow">→</div>
<div class="node g">Act<br><span style="font-size:26px;color:#c7d2fe">行动</span></div><div class="arrow">→</div>
<div class="node">Observation<br><span style="font-size:26px;color:#c7d2fe">新观察</span></div></div>
<p class="lede" style="text-align:center;color:#c7d2fe">一节课讲透：它是什么 · 每一步在干什么 · 什么时候停 · 失败了怎么办</p>""")

# 02 workflow vs agent
slide(2, "先分清 · 两种范式", "Workflow <span class='hl'>vs</span> Agent",
"""<div class="cols">
<div class="card"><span class="pill v">WORKFLOW · 工作流</span><h3>路径是代码写死的</h3><ul><li>第几步干什么，写代码时就定好了</li><li>跑起来不会变</li><li>可预测，但不灵活</li></ul></div>
<div class="card"><span class="pill">AGENT · 智能体</span><h3>路是模型自己选的</h3><ul><li>每一步先看现状，再决定下一步</li><li>查哪个工具、查几次，模型说了算</li><li>灵活，但更难控制</li></ul></div></div>
<p class="lede">同样查订单：工作流是先查库、再查物流、再拼答案；Agent 是模型自己决定先查什么。</p>""")

# 03 definition
slide(3, "定义 · 一句话", "Agent Loop = <span class='hl'>模型驱动的状态机</span>",
"""<div class="split"><div class="txt">
<div class="card"><h3>状态 = 到目前为止的全部历史</h3><ul><li>用户说了什么</li><li>调过哪些工具</li><li>工具返回了什么</li></ul></div>
<div class="card"><h3>三个角色</h3><ul><li><b>模型</b>负责想</li><li><b>Runtime</b> 负责做</li><li><b>工具</b>负责碰真实世界</li></ul></div></div>
<div class="imgcard"><img src="{IMG}"></div></div>""".replace("{IMG}", IMG))

# 04 state machine
slide(4, "视角 · 为什么是状态机", "每一步的输入输出<br><span class='hl'>都清清楚楚</span>",
"""<div class="steps">
<div class="step"><div class="n">入</div><p><b>输入：事件列表</b> —— 用户输入、工具结果、环境事件，全部显式记录</p></div>
<div class="step"><div class="n">出</div><p><b>输出：下一个动作</b>，或者一个最终答案 —— 没有藏起来的状态</p></div>
<div class="step"><div class="n">调</div><p><b>好调试：</b>哪一步出错，打印那一步的输入输出就能定位</p></div>
<div class="step"><div class="n">放</div><p><b>可回放：</b>存下事件列表，任何一次运行都能原样重放、复现 bug</p></div>
</div><p class="lede">写 Agent 的第一件事：把状态显式化。</p>""")

# 05 observe
slide(5, "第一步 · OBSERVE", "观察：<span class='hl'>模型这一轮能看到什么</span>",
"""<div class="cols">
<div class="card"><h3>👤 用户输入</h3><p>一句话，一个问题。循环开始时唯一的观察。</p></div>
<div class="card"><h3>🔧 工具结果</h3><p>每调一次工具，返回的结果加进历史，变成新的观察。</p></div>
<div class="card"><h3>🌍 环境事件</h3><p>时间到了、用户又发了一条新消息，都是观察。</p></div></div>
<div class="card"><h3>观察的质量，决定决策的质量</h3><p>缺了关键信息，模型只能猜；全是噪音，模型会被带偏。好的观察是结构化的：返回什么字段、什么格式，提前定好。</p></div>""")

# 06 decide
slide(6, "第二步 · DECIDE", "决策：<span class='hl'>唯一由模型说了算的一步</span>",
"""<div class="cols">
<div class="card"><span class="pill">输出 1</span><h3>最终答案</h3><p>够了，可以回答用户了。循环到此结束。</p></div>
<div class="card"><span class="pill v">输出 2</span><h3>工具调用</h3><p>还不够，我要先查一下，或者先做点什么。</p></div></div>
<div class="card"><h3>⚠️ 文字 ≠ 动作</h3><p>模型输出的只是文字，是对动作的描述。动作本身还没发生。把文字当成动作，是最常见的错误。</p></div>
<p class="lede">决策是唯一需要模型的一步，其他步骤全是确定性的代码。</p>""")

# 07 act
slide(7, "第三步 · ACT", "行动：<span class='hl'>先校验，再执行</span>",
"""<div class="steps">
<div class="step"><div class="n">1</div><p><b>校验：</b>工具名真的存在吗？参数合法吗？有权限吗？</p></div>
<div class="step"><div class="n">2</div><p><b>执行：</b>查数据库、调接口、发消息 —— 工具是 Agent 唯一能碰真实世界的东西</p></div>
<div class="step"><div class="n">3</div><p><b>失败就报错：</b>校验不过，直接报错让模型重新决策。不要猜，不要补参数，不要静默通过。</p></div>
</div><p class="lede">模型自己碰不到真实世界，它只能通过工具去读、去写、去改。</p>""")

# 08 observation loop-back
slide(8, "第四步 · 观察回流", "结果写进历史，<span class='hl'>循环再转一圈</span>",
"""<div class="split"><div class="txt">
<div class="card"><ul><li>工具执行完，结果以<b>事件</b>的形式写进历史</li><li>模型再看一遍更新后的历史，再做一次决策</li><li>不会重复问同一个问题，也不会在信息不足时硬答</li><li>历史只增不减，每一轮都比上一轮知道得多</li></ul></div>
<p class="lede">一圈一圈积累信息，直到够回答为止 —— 这就是循环收敛的原因。</p></div>
<div class="imgcard"><img src="{IMG}"></div></div>""".replace("{IMG}", IMG))

# 09 example intro
slide(9, "例子 · 查订单", "用户问：<span class='hl'>A100 订单到哪了？</span>",
"""<div class="chat">
<div class="bubble user"><span class="who">USER · 用户</span>A100 这个订单到哪了？</div>
<div class="bubble tool"><span class="who">TOOLS · 模型手里的工具</span><span class="mono">lookup(order_id)</span> 查订单 &nbsp;·&nbsp; <span class="mono">track(shipment_id)</span> 查物流</div>
<div class="bubble model"><span class="who">MODEL · 模型</span>我不知道 A100 的状态，必须先调工具 —— 循环开始转。</div>
</div><p class="lede">例子来自课程实验代码：<span class="mono">run(model, tool, max_steps=5)</span></p>""")

# 10 example trace
slide(10, "例子 · 三步走完", "三轮，两次工具调用，<span class='hl'>一次回答</span>",
"""<div class="steps">
<div class="step"><div class="n">1</div><p><b>模型决定查订单：</b><span class="mono">lookup("A100")</span> → 工具返回：订单已发货，单号 SF123</p></div>
<div class="step"><div class="n">2</div><p><b>还差物流信息：</b><span class="mono">track("SF123")</span> → 工具返回：包裹昨天已到达本地网点</p></div>
<div class="step"><div class="n">3</div><p><b>信息够了：</b>模型输出最终答案 —— 您的订单已发货，昨天到达本地网点，预计今天派送</p></div>
</div><p class="lede">注意：模型没有重复查订单，它记得已经查过了。</p>""")

# 11 stop overview
slide(11, "停止条件 · 总览", "循环不能无限跑，<span class='hl'>停，必须写在代码里</span>",
"""<div class="cols">
<div class="card"><span class="pill">1</span><h3>最终答案</h3><p>模型说够了，可以回答了</p></div>
<div class="card"><span class="pill">2</span><h3>预算用完</h3><p>步数、token、时间、钱，任何一个超了</p></div></div>
<div class="cols">
<div class="card"><span class="pill">3</span><h3>需要批准</h3><p>花钱、删数据、对外发消息，先等人的点头</p></div>
<div class="card"><span class="pill v">4</span><h3>出错了</h3><p>畸形动作、工具异常、卡死、超时，都要停</p></div></div>
<p class="lede">先写停下来的条件，再写跑起来的逻辑。</p>""")

# 12 final answer
slide(12, "停止一 · 最终答案", "答案的格式，<span class='hl'>要提前定死</span>",
"""<div class="card"><h3>正常结束的样子</h3><ul><li>Runtime 收到最终答案，连同整个事件历史一起返回</li><li>答案必须是纯文本，不能再夹带工具调用</li><li>否则模型一边说答案、一边又想调工具，Runtime 不知道该停还是继续</li></ul></div>
<div class="card"><h3>格式定死了，停，才停得干净</h3><p>答案和事件历史要一起返回 —— 历史是审计和调试的依据。</p></div>""")

# 13 budget
slide(13, "停止二 · 预算", "预算 = <span class='hl'>Agent 的安全带</span>",
"""<div class="card"><h3>四种预算，一起设</h3></div>
<div class="steps">
<div class="step"><div class="n">步</div><p><b>步数：</b>最多跑 5 步 —— 实验里的 <span class="mono">max_steps=5</span></p></div>
<div class="step"><div class="n">币</div><p><b>Token：</b>最多花 20,000 token</p></div>
<div class="step"><div class="n">时</div><p><b>时间：</b>最多跑 30 秒</p></div>
<div class="step"><div class="n">钱</div><p><b>费用：</b>最多花 1 元 —— 任何一个超了，立刻停</p></div>
</div><p class="lede">没有预算的循环，就是一辆没有刹车的车。</p>""")

# 14 approval
slide(14, "停止三 · 需要批准", "控制权，<span class='hl'>留在人手里</span>",
"""<div class="steps">
<div class="step"><div class="n">1</div><p><b>扣款、删数据、给客户发消息</b> —— 这些动作，Agent 不能自己说了算</p></div>
<div class="step"><div class="n">2</div><p><b>Runtime 先检查：</b>这个工具需不需要批准？</p></div>
<div class="step"><div class="n">3</div><p><b>需要的话，</b>把动作和理由一起推给人，人点了确认，才执行</p></div>
</div><p class="lede">英文叫 <span class="mono">human-in-the-loop</span>：人在回路里，机器才敢放手跑。</p>""")

# 15 math
slide(15, "预算的数学", "每步 95% 成功，<span class='hl'>二十步只剩 36%</span>",
"""<p class="lede">整体成功率 = p<sup>H</sup>，p = 每步成功率，H = 步数（p = 0.95）</p>
<div class="bar-row"><div class="bar-label">H = 5 步</div><div class="bar-track"><div class="bar-fill" style="width:77%"></div></div><div class="bar-val">77%</div></div>
<div class="bar-row"><div class="bar-label">H = 10 步</div><div class="bar-track"><div class="bar-fill" style="width:60%"></div></div><div class="bar-val">60%</div></div>
<div class="bar-row"><div class="bar-label">H = 20 步</div><div class="bar-track"><div class="bar-fill" style="width:36%"></div></div><div class="bar-val">36%</div></div>
<p class="lede">二十步的任务，三次里有两次会在半路出错。真实情况更糟：一步错，步步错。<br>结论：步数越短越好，能三步做完的，别写成十步。再加校验和恢复。</p>""")

# 16 failure exits overview
slide(16, "失败出口 · 总览", "五种失败，<span class='hl'>每一种都要有处理</span>",
"""<div class="split"><div class="txt">
<div class="card"><ul><li><b>畸形动作</b> —— 模型返回的东西，程序读不懂</li><li><b>工具异常</b> —— 工具自己报错了</li><li><b>卡死循环</b> —— 反复做同一个动作，停不下来</li><li><b>超时</b> —— 工具半天不返回</li><li><b>无效工具</b> —— 想调一个根本不存在的工具</li></ul></div></div>
<div class="imgcard"><img src="{IMG2}"></div></div>""".replace("{IMG2}", IMG2))

# 17 malformed
slide(17, "失败一 · 畸形动作", "读不懂的动作，<span class='hl'>直接报错，不要猜</span>",
"""<div class="cols">
<div class="card"><h3>❌ 模型可能输出</h3><p><span class="mono">{"tool": "look_up", "args": {}}</span><br>工具名写错 · 参数缺失 · 根本不是 JSON</p></div>
<div class="card"><h3>✅ 应该是什么</h3><p><span class="mono">{"tool": "lookup", "args": {"order_id": "A100"}}</span><br>工具名存在 · 参数完整 · 格式合法</p></div></div>
<p class="lede">实验里，畸形动作抛 <span class="mono">RuntimeError</span>。宁可报错停下来，也不要猜着执行。<br>用结构化输出强制模型按 schema 返回，也能减少格式错误。</p>""")

# 18 tool exception
slide(18, "失败二 · 工具异常", "失败，<span class='hl'>必须是可见的</span>",
"""<div class="steps">
<div class="step"><div class="n">✕</div><p><b>工具也会失败：</b>数据库连不上、接口返回 500、下游超时</p></div>
<div class="step"><div class="n">↑</div><p><b>异常原样往上传，</b>交给调用方处理 —— 不要在 Runtime 里吞掉</p></div>
<div class="step"><div class="n">↺</div><p><b>正确做法：</b>把异常写进历史，让模型重新决策 —— 重试、换工具，或直接告诉用户失败了</p></div>
</div><p class="lede">吞掉异常，模型会在错误的前提下继续推理，最后给出一个很自信、完全错误的答案。</p>""")

# 19 stuck loop
slide(19, "失败三 · 卡死循环", "同一个动作，<span class='hl'>查了一遍又一遍</span>",
"""<div class="chat">
<div class="bubble tool"><span class="who">STEP 1 · 动作</span><span class="mono">lookup("A100")</span> → 已发货</div>
<div class="bubble tool"><span class="who">STEP 2 · 同一个动作</span><span class="mono">lookup("A100")</span> → 已发货</div>
<div class="bubble tool"><span class="who">STEP 3 · 还是同一个动作</span><span class="mono">lookup("A100")</span> → 已发货 ……</div>
</div>
<div class="card"><h3>🛑 repeated-action detector</h3><p>Runtime 维护一个最近动作的集合，新动作如果已经在里面，就报警、停下来。实现不到十行代码。</p></div>""")

# 20 polling vs stuck
slide(20, "区分 · 轮询 vs 死循环", "重复动作，<span class='hl'>不一定就是卡死</span>",
"""<div class="cols">
<div class="card"><span class="pill">✅ 合法轮询</span><h3>查订单处理状态</h3><ul><li>第一次查：处理中</li><li>过一会儿再查：还是处理中</li><li>再查：完成了 —— 有进展</li></ul></div>
<div class="card"><span class="pill v">❌ 死循环</span><h3>同一个动作原地打转</h3><ul><li>没有新的信息</li><li>状态没有往前走</li><li>永远停不下来</li></ul></div></div>
<p class="lede">怎么区分？看两点：动作带不带新信息（时间戳变了没有）；有没有进展。分不清就设上限：同一个动作最多重复三次，超过就停。再加退避等待，越等越久。</p>""")

# 21 timeout + unknown tool
slide(21, "失败四五 · 超时与无效工具", "让模型知道，<span class='hl'>不要悄悄处理掉</span>",
"""<div class="cols">
<div class="card"><span class="pill">⏱ 超时 TIMEOUT</span><h3>工具半天不返回</h3><ul><li>不能无限等，设一个 deadline</li><li>到了时间就停，返回超时错误</li></ul></div>
<div class="card"><span class="pill v">❓ 无效工具</span><h3>模型想调不存在的工具</h3><ul><li>把 <span class="mono">lookup</span> 写成 <span class="mono">look_up</span></li><li>通常是幻觉，或工具列表没给清楚</li><li>校验不通过，直接报错，让模型重新决策</li></ul></div></div>""")

# 22 full trace
slide(22, "完整 trace · 走一遍", "<span class='mono'>run(model, tool, max_steps=5)</span>",
"""<table>
<tr><th>步骤</th><th>模型输出</th><th>发生什么</th></tr>
<tr><td><b>第 1 步</b></td><td>调 <span class="mono">lookup</span> 查订单</td><td>调工具，记录事件</td></tr>
<tr><td><b>第 2 步</b></td><td>最终答案</td><td>返回答案和事件列表，结束</td></tr>
<tr><td><b>分支 A</b></td><td>动作格式不对</td><td>立刻抛 <span class="mono">RuntimeError</span></td></tr>
<tr><td><b>分支 B</b></td><td>五步用完还没答案</td><td>抛 <span class="mono">RuntimeError</span></td></tr>
<tr><td><b>分支 C</b></td><td>同一个动作重复出现</td><td>卡死检测触发，停下来</td></tr>
</table>
<p class="lede">整个 run 函数不到五十行代码 —— Agent 的核心逻辑，真的就这么小。</p>""")

# 23 mistakes
slide(23, "四个常见错误", "四个坑，<span class='hl'>其实一个根</span>",
"""<div class="cols">
<div class="card"><span class="pill">错 1</span><h3>文字当动作</h3><p>模型输出的文字，只是建议；执行是 Runtime 的事</p></div>
<div class="card"><span class="pill">错 2</span><h3>没有显式终止</h3><p>循环靠模型自觉停下来 —— 模型不会自觉</p></div></div>
<div class="cols">
<div class="card"><span class="pill">错 3</span><h3>吞掉工具异常</h3><p>让模型在错误的前提下继续推理</p></div>
<div class="card"><span class="pill v">错 4</span><h3>预算只算步数</h3><p>不算 token 和钱 —— 步数没超，账单先爆了</p></div></div>
<p class="lede">根：把不确定的东西，当成了确定的。实验里每个错误都有对应的测试，跑一遍就明白了。</p>""")

# 24 lab + next
slide(24, "动手 · 下一课", "写出你的第一个 <span class='hl'>Agent</span>",
"""<div class="card"><h3>📝 实验：实现 <span class="mono">run(model, tool, max_steps=5)</span></h3><ul><li>接收历史，返回答案或者工具调用</li><li>非法动作抛错，超步数抛错</li><li>再加至少两个边界用例：空历史、工具连续失败</li></ul></div>
<div class="card"><h3>想一想：每个分支为什么存在？</h3><p>做完对照答案，再看一遍每个分支存在的理由。</p></div>
<p class="lede">下一课 · 工作流编排：什么时候用写死的流程，什么时候让模型自由发挥，怎么把两者拼在一起。</p>""")

print("slides:", len([f for f in os.listdir(HTML_DIR) if f.endswith(".html")]))
