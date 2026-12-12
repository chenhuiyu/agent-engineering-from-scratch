"""Batch-2 inventory: all 261 redraw topics (30 localized + 231 Mermaid-only).

For every topic: source kind, node/edge counts, direction, output path(s),
and where it is referenced in Markdown (alt text becomes the SVG title).

Writes docs/diagrams/handdrawn/batch2-inventory.json and
docs/diagrams/handdrawn/batch2-inventory.md. Read-only wrt the figures.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mermaid_parse import parse_mmd, ParseError

ROOT = Path(__file__).resolve().parents[1]
MMD_DIR = ROOT / "docs" / "diagrams" / "mermaid"
LOC_DIR = ROOT / "docs" / "diagrams" / "localized"
SPEC = ROOT / "docs" / "diagrams" / "localized-spec.json"
HAND = ROOT / "docs" / "diagrams" / "handdrawn"


def references():
    """Map figure stem -> {en_alt, zh_alt, files:[...]} from Markdown image links."""
    refs = defaultdict(lambda: {"en_alt": None, "zh_alt": None, "files": []})
    pat = re.compile(r"!\[([^\]\n]*)\]\(((?:\.\./)*(?:docs/)?diagrams/(mermaid|localized)/([^/()]+?)(?:\.zh-CN)?\.svg)\)")
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        zh = md.name.endswith(".zh-CN.md")
        for m in pat.finditer(md.read_text(encoding="utf-8", errors="replace")):
            alt, kind, stem = m.group(1), m.group(3), m.group(4)
            r = refs[(kind, stem)]
            if zh:
                r["zh_alt"] = r["zh_alt"] or alt
            else:
                r["en_alt"] = r["en_alt"] or alt
            if str(md.relative_to(ROOT)) not in r["files"]:
                r["files"].append(str(md.relative_to(ROOT)))
    return refs


def analyze_flow(g):
    """Cycles (DFS), components, longest label, shapes."""
    adj = defaultdict(list)
    for e in g["edges"]:
        if not e["aSub"] and not e["bSub"]:
            adj[e["a"]].append(e["b"])
    ids = [n["id"] for n in g["nodes"]]
    color = {i: 0 for i in ids}
    cycles = []

    def dfs(u, stack):
        color[u] = 1
        for v in adj[u]:
            if v not in color:
                continue
            if color[v] == 1:
                cycles.append(stack[stack.index(v):] + [v])
            elif color[v] == 0:
                dfs(v, stack + [v])
        color[u] = 2

    for i in ids:
        if color[i] == 0:
            dfs(i, [i])
    # Undirected components over node-node edges.
    und = defaultdict(set)
    for e in g["edges"]:
        if not e["aSub"] and not e["bSub"]:
            und[e["a"]].add(e["b"])
            und[e["b"]].add(e["a"])
    seen, comps = set(), 0
    for i in ids:
        if i in seen:
            continue
        comps += 1
        seen.add(i)
        stack = [i]
        while stack:
            u = stack.pop()
            for v in und[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    longest = max((len(n["label"]) for n in g["nodes"]), default=0)
    return {"cycles": cycles, "components": comps,
            "shapes": dict(Counter(n["shape"] for n in g["nodes"])),
            "longest_label": longest,
            "subgraphs": len(g["subgraphs"])}


def main():
    refs = references()
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    localized_ids = [d["id"] for d in spec["diagrams"]]
    assert len(localized_ids) == 30, len(localized_ids)

    items = []
    errors = []
    for mmd in sorted(MMD_DIR.glob("*.mmd")):
        stem = mmd.stem
        try:
            g = parse_mmd(mmd.read_text(encoding="utf-8"))
        except ParseError as e:
            errors.append(f"{stem}: {e}")
            continue
        is_loc = stem in localized_ids
        kind = "localized" if is_loc else "mermaid"
        if g["kind"] == "flowchart":
            info = analyze_flow(g)
            rec = {"id": stem, "source": kind, "type": "flowchart",
                   "direction": g["direction"], "nodes": len(g["nodes"]),
                   "edges": len(g["edges"]), **info}
        else:
            rec = {"id": stem, "source": kind, "type": "sequence",
                   "participants": len(g["participants"]),
                   "messages": len(g["messages"]), "notes": len(g["notes"])}
        if is_loc:
            rec["outputs"] = [f"docs/diagrams/localized/{stem}.svg",
                              f"docs/diagrams/localized/{stem}.zh-CN.svg"]
            r = refs.get(("localized", stem), {})
        else:
            rec["outputs"] = [f"docs/diagrams/mermaid/{stem}.svg"]
            r = refs.get(("mermaid", stem), {})
        rec["title_en"] = r.get("en_alt")
        rec["title_zh"] = r.get("zh_alt")
        rec["referenced_by"] = r.get("files", [])
        rec["graph"] = g
        items.append(rec)

    mermaid_only = [x for x in items if x["source"] == "mermaid"]
    localized = [x for x in items if x["source"] == "localized"]
    print(f"parsed {len(items)} topics: {len(localized)} localized + {len(mermaid_only)} mermaid-only")
    print(f"parse errors: {len(errors)}")
    for e in errors:
        print("  ERR", e)
    print("types:", dict(Counter(x["type"] for x in items)))
    print("directions:", dict(Counter(x.get("direction") for x in items if x["type"] == "flowchart")))
    print("max nodes:", max(x.get("nodes", 0) for x in items),
          "max edges:", max(x.get("edges", 0) for x in items))
    print("with cycles:", [x["id"] for x in items if x.get("cycles")])
    print("multi-component:", [(x["id"], x["components"]) for x in items if x.get("components", 1) > 1])
    print("no EN title:", [x["id"] for x in items if not x["title_en"]][:20])
    print("no references:", [x["id"] for x in items if not x["referenced_by"]])
    print("output files:", sum(len(x["outputs"]) for x in items))

    out = {"topics": [{k: v for k, v in x.items() if k != "graph"} for x in items]}
    (HAND / "batch2-inventory.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = ["# Batch-2 inventory — 261 redraw topics",
             "",
             "| id | source | type | dir | nodes | edges | outputs | referenced by |",
             "|---|---|---|---|---|---|---|---|"]
    for x in items:
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            x["id"], x["source"], x["type"], x.get("direction", "—"),
            x.get("nodes", x.get("participants", "—")),
            x.get("edges", x.get("messages", "—")),
            "<br>".join(x["outputs"]), len(x["referenced_by"])))
    (HAND / "batch2-inventory.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Parsed graphs for the generator (kept next to the inventory).
    (HAND / "batch2-parsed.json").write_text(
        json.dumps({x["id"]: x["graph"] for x in items}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("wrote batch2-inventory.json/.md, batch2-parsed.json")


if __name__ == "__main__":
    main()
