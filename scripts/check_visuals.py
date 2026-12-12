"""Check migrated figures, not the legacy backlog.

Visual standard v4.0 (cute flat characters style): SVG viewBox width 1200,
height up to 1300; allowed elements path/circle/ellipse/rect/line/text;
palette is the cute set plus the semantic series colors. One flat <g> with
primitive children only: no nested <g>, no <polygon> (use path), no gradients.
"""
from pathlib import Path
import importlib.util
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs" / "diagrams" / "textbook"
NS = "{http://www.w3.org/2000/svg}"
manifest = json.loads((DIR / "manifest.json").read_text(encoding="utf-8"))
data = json.loads((DIR / "sample-results.json").read_text(encoding="utf-8"))

def load(lesson):
    p = ROOT / "lessons" / lesson / "research.py"
    spec = importlib.util.spec_from_file_location(lesson, p)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.verify()
    return module.experiment()

assert load("06-agent-loop") == data["loop"], "stale detector data"
assert {k: v["unauthorized_reads"] for k, v in load("05-tool-calling").items()} == data["tool"], "stale tool data"
# Verify deterministic chart data against the actual lab functions.
specs = {s["id"]: s for s in json.loads((DIR/"expanded-spec.json").read_text(encoding="utf-8"))}
def chart(lesson, values):
    assert len(specs[lesson]["values"]) == len(values), lesson
    assert all(abs(a-b)<1e-9 for a,b in zip(specs[lesson]["values"], values)), lesson
r=load("02-http-pagination")
chart("02-http-pagination",[r[k]["duplicates"] for k in ("offset","keyset","snapshot")])
r=load("08-context-engineering")
chart("08-context-engineering",[r["example_greedy"][0],r["example_exact"][0]])
r=load("09-rag-retrieval")
chart("09-rag-retrieval",[r[k]["evidence_coverage"] for k in ("rewrite=False,k=1","rewrite=True,k=1","rewrite=True,k=2")])
r=load("10-memory")
chart("10-memory",[r[k]["accuracy"] for k in ("latest","scoped")])
r=load("13-harness")
chart("13-harness",[r[k]["after_effect"]["effect_count"] for k in ("new_key","same_key")])
r=load("33-paired-evals")
chart("33-paired-evals",[.8,.8+r["delta"]])
load("49-ppo-objective")
load("51-grpo-advantages")
load("54-online-attention")
r=load("57-speculative-sampling")
chart("57-speculative-sampling",[row["expected_accept"] for row in r["rows"]])
palette = {"#F2EAFE","#7043B8","#E5F0FE","#245FBB","#DDF5F1","#087C78",
           "#E1F4E6","#177245","#FCE9EB","#B4233A","#FFF0D6","#9A5707",
           "#18283D","#536579","#8292A6","#DDE4EC","#FFFFFF","none",
           "#111111","#DCE9FF","#6E8FB8","#8A94A6",
           "#2E2E2E","#FFD66B","#A8D8EA","#FF9E9E","#6FA8DC","#FFFDF5",
           "#F7FBFF","#F7FCF7","#DBEAFE","#93C5FD","#60A5FA"}  # v4.0 cute: blob characters, macaron fills, flat icons

def inspect(p, zh):
    root = ET.parse(p).getroot()
    assert root.tag == NS+"svg" and root.get("role") == "img", p
    assert root.find(NS+"title").text and root.find(NS+"desc").text, p
    _, _, w, h = map(float, root.get("viewBox").split())
    assert w == 1200 and 0 < h <= 1300, p  # v4.0 cute: landscape figures, sample is 1200x900
    group = root.find(NS+"g")
    assert group is not None, p
    if zh:
        assert group.get("font-family").startswith("Noto Sans CJK SC"), p
        assert any(re.search(r"[\u3400-\u9fff]", t.text or "") for t in group.iter(NS+"text")), p
    points = []
    for node in group:
        name = node.tag.split("}")[-1]
        for attr in ("stroke","fill"):
            if node.get(attr) is not None:
                assert node.get(attr) in palette, (p,attr,node.get(attr))
        if name == "text":
            fs = float(node.get("font-size"))
            assert fs >= 15, (p,node.text)
            x,y = float(node.get("x")),float(node.get("y"))
            assert 0 <= x <= w and 0 <= y <= h, p
            # Approximate text bounds; not a substitute for render inspection.
            width = sum(fs if ord(c)>0x2e80 else fs*.52 for c in node.text or "")
            a = node.get("text-anchor")
            left = x-width if a=="end" else x-width/2 if a=="middle" else x
            points.extend([(max(0,left),max(0,y-fs)),(min(w,left+width),min(h,y+fs*.22))])
        elif name == "rect":
            x,y,bw,bh = (float(node.get(k)) for k in ("x","y","width","height"))
            assert x>=0 and y>=0 and bw>=0 and bh>=0 and x+bw<=w and y+bh<=h, p
            points.extend([(x,y),(x+bw,y+bh)])
        elif name == "line":
            points.extend([(float(node.get("x1")),float(node.get("y1"))),(float(node.get("x2")),float(node.get("y2")))])
        elif name == "circle":
            x,y,r = (float(node.get(k)) for k in ("cx","cy","r"))
            points.extend([(x-r,y-r),(x+r,y+r)])
        elif name == "ellipse":
            x,y,rx,ry = (float(node.get(k)) for k in ("cx","cy","rx","ry"))
            points.extend([(x-rx,y-ry),(x+rx,y+ry)])
        elif name == "path":
            # v4.0 cute: clean flat strokes are paths. Approximate bounds from
            # the numbers in d, paired as (x, y); Q control points are
            # included, which only widens the box (conservative).
            nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", node.get("d") or "")]
            points.extend(list(zip(nums[0::2], nums[1::2])))
        elif name == "polyline":
            points.extend(tuple(map(float, pair.split(","))) for pair in node.get("points").split())
        else:
            raise AssertionError((p,"unexpected primitive",name))
    assert points and all(0<=x<=w and 0<=y<=h for x,y in points),p
    xs,ys=zip(*points)
    outer=1-(max(xs)-min(xs))*(max(ys)-min(ys))/(w*h)
    assert outer<=.30, (p,"estimated outer whitespace",round(outer,3))  # v4.0 cute: whitespace-heavy by design; 20% was too tight for left-aligned lists
    return (w,h)

# Chapters whose TEXTBOOK.md exists but whose figures are still pending live in
# pending.json (figure batch fills them in later). They must carry at least one
# [FIGURE NEEDED] marker so the figure handoff is explicit.
pending_path = DIR / "pending.json"
pending = set(json.loads(pending_path.read_text(encoding="utf-8"))) if pending_path.exists() else set()
assert set(manifest) | pending == {p.parent.name for p in (ROOT/'lessons').glob('*/TEXTBOOK.md')}, 'missing textbook chapter'
assert not (set(manifest) & pending), 'chapter in both manifest and pending'
for lesson in pending:
    for suffix in ("", ".zh-CN"):
        md = (ROOT/"lessons"/lesson/f"TEXTBOOK{suffix}.md").read_text(encoding="utf-8")
        assert "[FIGURE NEEDED" in md, (lesson, suffix, "pending chapter without figure markers")
for lesson, ids in manifest.items():
    assert len(ids)>=3 and len(ids)==len(set(ids)), lesson
    chapter=int(lesson.split("-")[0])
    for suffix in ("",".zh-CN"):
        md=(ROOT/"lessons"/lesson/f"TEXTBOOK{suffix}.md").read_text(encoding="utf-8")
        last=-1
        for i,id in enumerate(ids,1):
            file=f"{id}{suffix}.svg"
            image=re.search(r"!\[[^\]]+\]\(\.\./\.\./docs/diagrams/textbook/"+re.escape(file)+r"\)\s*\n\*\*"+("图" if suffix else "Figure")+rf" {chapter}\.{i}\.\*\*",md)
            assert image and image.start()>last,(lesson,suffix,id,"missing or misordered caption")
            last=image.start()
            shape=inspect(DIR/file,bool(suffix))
            if suffix:
                assert shape==inspect(DIR/f"{id}.svg",False),(id,"locale geometry differs")
print(f"Verified {len(manifest)} migrated chapters, {sum(map(len,manifest.values()))*2} localized figures, captions, palette, estimated outer extent and actual research data.")
