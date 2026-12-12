"""Generate batch-2 figure HTML templates from the parsed legacy sources.

Reads docs/diagrams/handdrawn/batch2-parsed.json + batch2-inventory.json
(+ docs/diagrams/localized-spec.json for the 30 localized redesigns) and
writes one HTML per topic into docs/diagrams/handdrawn/figures-batch2/
(mermaid/ and localized/). Each HTML embeds its graph as JSON; the shared
docs/diagrams/handdrawn/flow-layout.js lays it out at render time in the
browser (exact font metrics) and draws it with the Doodle primitives.

Generated files are the editable source: re-run to regenerate after a
parser/layout change. Never hand-edit the generated SVGs.

Usage: python3 scripts/gen_batch2_figures.py [--only <id> ...]
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HAND = ROOT / "docs" / "diagrams" / "handdrawn"
OUT_MERMAID = HAND / "figures-batch2" / "mermaid"
OUT_LOCALIZED = HAND / "figures-batch2" / "localized"

TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{id} — hand-drawn figure</title>
<style>body {{ margin: 0; background: #fff; }}</style>
<script src="../../doodle.js"></script>
<script src="../../flow-layout.js"></script>
</head>
<body>
<div id="fig"></div>
<script>
// {id} — generated from {source} by scripts/gen_batch2_figures.py.
// Do not hand-edit: regenerate after changing the parser or layout engine.
const GRAPH = {graph_json};
function draw(locale) {{
  const D = window.Doodle;
  const R = D.Rng('{id}');
  return window.FlowLayout.renderFigure(D, R, GRAPH, locale);
}}
window.__draw = draw;
document.getElementById('fig').innerHTML = draw('en').svg;
</script>
</body>
</html>
"""


def title_from_id(fid):
    base = re.sub(r"-\d+$", "", fid)
    words = base.replace("-", " ").strip()
    suffix = re.search(r"-(\d+)$", fid)
    title = words[:1].upper() + words[1:] if words else fid
    if suffix:
        title += f" ({suffix.group(1)})"
    return title


def flowchart_desc(g):
    nodes = g["nodes"]
    if not nodes:
        return f"Flowchart with {len(g['edges'])} connections."
    srcs = {n["id"] for n in nodes} - {e["b"] for e in g["edges"]}
    sinks = {n["id"] for n in nodes} - {e["a"] for e in g["edges"]}
    by_id = {n["id"]: n["label"] for n in nodes}
    first = next((by_id[s["id"]] for s in nodes if s["id"] in srcs), nodes[0]["label"])
    last = next((by_id[s["id"]] for s in reversed(nodes) if s["id"] in sinks), nodes[-1]["label"])
    first = first.split("<br/>")[0][:60]
    last = last.split("<br/>")[0][:60]
    return f"Flowchart: {first} to {last} ({len(nodes)} steps, {len(g['edges'])} connections)."


def sequence_desc(g):
    names = ", ".join(p["label"] for p in g["participants"])
    return f"Sequence diagram: {names} exchange {len(g['messages'])} messages."


def build_mermaid(fid, graph, inv):
    desc = flowchart_desc(graph) if graph["kind"] == "flowchart" else sequence_desc(graph)
    g = json.loads(json.dumps(graph))  # deep copy: label renames mutate nodes
    if g["kind"] == "flowchart":
        for n in g["nodes"]:
            n["label_en"] = n.pop("label")
            n["label_zh"] = n["label_en"]
        for e in g["edges"]:
            e["label_en"] = e.pop("label", "")
            e["label_zh"] = e["label_en"]
    title_en = inv.get("title_en") or title_from_id(fid)
    g["id"] = fid
    g["title"] = {"en": title_en}
    g["desc"] = {"en": desc}
    g["locales"] = ["en"]
    return g


def build_localized(spec_diagram, inv):
    nodes = []
    for i, n in enumerate(spec_diagram["nodes"], 1):
        num = f"{i:02d}  "
        nodes.append({"id": n["key"], "label_en": num + n["en"], "label_zh": num + n["zh"],
                      "shape": "rect", "role": n["role"], "sub": None})
    edges = [{"a": e["a"], "b": e["b"], "label_en": e["en"], "label_zh": e["zh"],
              "style": "solid", "aSub": False, "bSub": False} for e in spec_diagram["edges"]]
    fid = spec_diagram["id"]
    title_en = inv.get("title_en") or title_from_id(fid)
    title_zh = inv.get("title_zh") or title_en
    seq_en = " → ".join(n["en"] for n in spec_diagram["nodes"])[:220]
    seq_zh = " → ".join(n["zh"] for n in spec_diagram["nodes"])[:220]
    return {"id": fid, "kind": "flowchart", "direction": spec_diagram["dir"],
            "nodes": nodes, "edges": edges, "subgraphs": [],
            "title": {"en": title_en, "zh-CN": title_zh},
            "desc": {"en": f"Redesigned diagram: {seq_en}.",
                     "zh-CN": f"重绘示意图：{seq_zh}。"},
            "locales": ["en", "zh-CN"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()
    parsed = json.loads((HAND / "batch2-parsed.json").read_text(encoding="utf-8"))
    inv = {t["id"]: t for t in json.loads((HAND / "batch2-inventory.json").read_text(encoding="utf-8"))["topics"]}
    spec = json.loads((ROOT / "docs" / "diagrams" / "localized-spec.json").read_text(encoding="utf-8"))["diagrams"]
    spec_by_id = {d["id"]: d for d in spec}
    only = set(args.only) if args.only else None
    OUT_MERMAID.mkdir(parents=True, exist_ok=True)
    OUT_LOCALIZED.mkdir(parents=True, exist_ok=True)
    n_m, n_l = 0, 0
    for fid, graph in sorted(parsed.items()):
        if only and fid not in only:
            continue
        if fid in spec_by_id:
            g = build_localized(spec_by_id[fid], inv[fid])
            out = OUT_LOCALIZED / f"{fid}.html"
            src = "docs/diagrams/localized-spec.json"
            n_l += 1
        else:
            g = build_mermaid(fid, graph, inv[fid])
            out = OUT_MERMAID / f"{fid}.html"
            src = f"docs/diagrams/mermaid/{fid}.mmd"
            n_m += 1
        out.write_text(TEMPLATE.format(id=fid, source=src,
                                       graph_json=json.dumps(g, ensure_ascii=False)),
                       encoding="utf-8")
    print(f"wrote {n_m} mermaid + {n_l} localized HTML templates")


if __name__ == "__main__":
    main()
