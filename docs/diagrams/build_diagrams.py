#!/usr/bin/env python3
"""Generate the 4 rendered architecture diagrams for Agent Engineering from Scratch.
Hand-built SVG (no image generator) so every label is exact and readable.
Style: ink #131129, violet #6C5CE7, light fill #F1EFFC, amber #FFB454, grey #5A5670.
"""
import os

OUT = "/home/hatch/workspace/agent-engineering-from-scratch/v0.3/docs/diagrams"
os.makedirs(OUT, exist_ok=True)

INK = "#131129"
VIOLET = "#6C5CE7"
LIGHT = "#F1EFFC"
AMBER = "#FFB454"
GREY = "#5A5670"
WHITE = "#FFFFFF"
DASH = "#9A97AE"

HEADER = """<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Helvetica, Arial, sans-serif">
<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{violet}"/></marker>
<marker id="arrg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{grey}"/></marker></defs>
<rect width="{w}" height="{h}" fill="{white}"/>
"""

def title(s, text, sub, x=30, y=34):
    s.append(f'<text x="{x}" y="{y}" font-size="26" font-weight="bold" fill="{INK}">{text}</text>')
    s.append(f'<text x="{x}" y="{y+24}" font-size="15" fill="{GREY}">{sub}</text>')

def box(s, x, y, w, h, t1, t2="", fill=LIGHT, stroke=VIOLET, sw=2, fs1=19, fs2=13.5, dashed=False):
    dash = f' stroke-dasharray="7 5"' if dashed else ""
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
    cy = y + h / 2 - (10 if t2 else -7)
    s.append(f'<text x="{x + w/2}" y="{cy}" font-size="{fs1}" font-weight="bold" fill="{INK}" text-anchor="middle">{t1}</text>')
    if t2:
        s.append(f'<text x="{x + w/2}" y="{cy + 22}" font-size="{fs2}" fill="{GREY}" text-anchor="middle">{t2}</text>')

def arrow(s, x1, y1, x2, y2, label="", lx=None, ly=None, color=VIOLET):
    m = "arr" if color == VIOLET else "arrg"
    s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.5" marker-end="url(#{m})"/>')
    if label:
        s.append(f'<text x="{lx if lx is not None else (x1+x2)/2}" y="{ly if ly is not None else (y1+y2)/2 - 6}" font-size="13.5" fill="{color}" text-anchor="middle">{label}</text>')

def elbow(s, pts, label="", lx=None, ly=None, color=VIOLET):
    d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    m = "arr" if color == VIOLET else "arrg"
    s.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" marker-end="url(#{m})"/>')
    if label:
        s.append(f'<text x="{lx}" y="{ly}" font-size="13.5" fill="{color}" text-anchor="middle">{label}</text>')

def note(s, x, y, w, h, text, fs=14.5):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{WHITE}" stroke="{DASH}" stroke-width="1.5" stroke-dasharray="7 5"/>')
    s.append(f'<text x="{x + 14}" y="{y + h/2 + 5}" font-size="{fs}" fill="{GREY}">{text}</text>')

def save(name, w, h, parts):
    body = "\n".join(parts)
    svg = HEADER.format(w=w, h=h, violet=VIOLET, grey=GREY, white=WHITE) + body + "\n</svg>\n"
    p = os.path.join(OUT, name)
    open(p, "w").write(svg)
    print("wrote", p, len(svg), "bytes")

# ---------------- 1. Agent loop ----------------
s = []
title(s, "The agent loop", "Each iteration consumes budget. Termination is explicit — never implicit.")
box(s, 30, 80, 160, 72, "User request", "task + identity")
arrow(s, 190, 116, 222, 116)
box(s, 222, 80, 160, 72, "Build context", "system + history + tools")
arrow(s, 382, 116, 414, 116)
box(s, 414, 80, 160, 72, "Model call", "logits → action")
arrow(s, 574, 116, 606, 116)
box(s, 606, 68, 220, 96, "Decide", "final answer or tool call?")
# tool branch down
arrow(s, 716, 164, 716, 196, "tool", lx=754, ly=186)
box(s, 606, 196, 220, 72, "Tool call", "registry validates + executes")
arrow(s, 716, 268, 716, 300)
box(s, 606, 300, 220, 72, "Observation", "result or error, as data")
# loop back: observation -> build context (vertical at x=360 clears the note boxes)
elbow(s, [(716, 372), (716, 420), (360, 420), (360, 152)], "loop back", lx=530, ly=412)
# final branch: decide right edge -> return answer
elbow(s, [(826, 116), (892, 116), (892, 470), (826, 470)], "final", lx=898, ly=300)
box(s, 606, 434, 220, 72, "Return answer", "with evidence + next steps")
note(s, 30, 196, 300, 72, "Stop: max steps · deadline · cost cap")
note(s, 30, 300, 300, 72, "State: every step appends an event")
note(s, 30, 434, 300, 72, "Tools never trust model text as policy")
save("agent-loop.svg", 960, 540, s)

# ---------------- 2. RAG pipeline ----------------
s = []
title(s, "RAG pipeline: ingest once, retrieve every query", "Source IDs and tenant filters travel with every chunk — the model never sees unfiltered data.")
s.append(f'<text x="30" y="96" font-size="13" font-weight="bold" letter-spacing="2" fill="{VIOLET}">INGEST (OFFLINE)</text>')
box(s, 30, 110, 130, 64, "Documents", "with source_id")
arrow(s, 160, 142, 188, 142)
box(s, 188, 110, 130, 64, "Chunk", "overlap windows")
arrow(s, 318, 142, 346, 142)
box(s, 346, 110, 130, 64, "Embed", "dense vectors")
arrow(s, 476, 142, 504, 142)
box(s, 504, 110, 150, 64, "Index", "vector + BM25")
box(s, 684, 110, 150, 64, "Filter", "tenant · ACL · expiry", fill=WHITE, stroke=AMBER, sw=2)
s.append(f'<text x="30" y="238" font-size="13" font-weight="bold" letter-spacing="2" fill="{VIOLET}">QUERY (ONLINE)</text>')
box(s, 30, 252, 120, 64, "Question", "")
arrow(s, 150, 284, 176, 284)
box(s, 176, 252, 120, 64, "Embed", "query vector")
arrow(s, 296, 284, 322, 284)
box(s, 322, 252, 130, 64, "Retrieve", "top-k candidates")
arrow(s, 452, 284, 478, 284)
box(s, 478, 252, 130, 64, "Rerank", "RRF / cross-encoder")
arrow(s, 608, 284, 634, 284)
box(s, 634, 252, 130, 64, "Pack prompt", "budgeted context")
arrow(s, 764, 284, 790, 284)
box(s, 790, 252, 140, 64, "Answer", "cited or abstain")
elbow(s, [(579, 174), (579, 214), (387, 214), (387, 252)], "", lx=420, ly=206)
s.append(f'<text x="420" y="206" font-size="13.5" fill="{VIOLET}" text-anchor="middle">index feeds retrieval</text>')
elbow(s, [(759, 174), (759, 214), (543, 214), (543, 252)], "", lx=730, ly=206)
s.append(f'<text x="730" y="206" font-size="13.5" fill="{AMBER}" text-anchor="middle">filters apply before the model</text>')
note(s, 30, 360, 560, 64, "Measure retrieval (recall@k, MRR) and answers (grounded, cited) separately")
note(s, 620, 360, 310, 64, "No source → abstain, never invent")
save("rag-pipeline.svg", 960, 460, s)

# ---------------- 3. Memory system ----------------
s = []
title(s, "Memory: three layers, one scope rule", "Working context is temporary. Session state replays. Long-term memory is versioned, scoped and deletable.")
# layer 1
box(s, 30, 80, 900, 96, "Working context — this run only", "system prompt · recent history · retrieved chunks · tool schemas · output reserve", fill=LIGHT)
# layer 2
box(s, 30, 206, 900, 106, "Session memory — replayable state", "event log · checkpoints · outbox · per-step artifacts  (SQLite in this course)", fill=WHITE, stroke=VIOLET)
# layer 3
box(s, 30, 342, 900, 106, "Long-term memory — versioned facts", "tenant_id · user_id · key · value · source · updated_at · expires_at — conflicts resolved by explicit rules", fill=LIGHT)
# write path (right side, downward)
arrow(s, 900, 176, 900, 206, "write: selective", lx=838, ly=196)
arrow(s, 900, 312, 900, 342, "write: verified only", lx=830, ly=332)
# read path (left side, upward) — arrows at x=110 so labels fit on canvas
arrow(s, 110, 342, 110, 312, "", color=GREY)
arrow(s, 110, 206, 110, 176, "", color=GREY)
s.append(f'<text x="110" y="330" font-size="13.5" fill="{GREY}" text-anchor="middle">read</text>')
s.append(f'<text x="110" y="196" font-size="13.5" fill="{GREY}" text-anchor="middle">read</text>')
s.append(f'<text x="110" y="232" font-size="13.5" fill="{GREY}" text-anchor="middle">on resume</text>')
note(s, 30, 478, 900, 52, "A request to forget deletes the fact and blocks future retrieval — it must not just hide it from the next prompt.")
save("memory-system.svg", 960, 560, s)

# ---------------- 4. Production topology ----------------
s = []
title(s, "Production agent topology", "One owner per irreversible side effect. Telemetry and evals sit outside the model, not inside it.")
box(s, 30, 80, 130, 64, "Client", "user / app")
arrow(s, 160, 112, 200, 112)
box(s, 200, 80, 160, 64, "Gateway", "auth · rate limit")
arrow(s, 360, 112, 400, 112)
box(s, 400, 80, 170, 64, "Worker pool", "builds context")
arrow(s, 570, 100, 640, 100)
box(s, 640, 68, 150, 64, "Model", "calls + scoring")
arrow(s, 570, 124, 640, 124)
box(s, 810, 68, 120, 64, "Tools", "allowlisted")
# lower row
arrow(s, 485, 144, 485, 200)
box(s, 385, 200, 200, 80, "State stores", "checkpoints · outbox")
arrow(s, 640, 240, 700, 240)
box(s, 700, 200, 230, 80, "Telemetry", "traces · metrics · evals")
arrow(s, 280, 144, 280, 200, "needs approval", lx=352, ly=180, color=AMBER)
box(s, 200, 200, 160, 80, "Approvals", "human-in-the-loop", fill=WHITE, stroke=AMBER, sw=2)
arrow(s, 870, 132, 870, 200, "audit", lx=912, ly=180, color=GREY)
note(s, 30, 320, 900, 64, "Guardrails: circuit breaker · per-task budget cap · eval release gates · rollback on breach")
note(s, 30, 404, 900, 64, "What the toy capstone cannot guarantee: exactly-once effects, tenant isolation proofs, SLOs — see docs/EXPERT.md")
save("production-topology.svg", 960, 500, s)

print("done")
