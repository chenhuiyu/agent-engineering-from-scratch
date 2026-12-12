"""Validate the bilingual localized diagrams (now hand-drawn doodle SVGs).

The 30 redesigned diagrams live in docs/diagrams/localized/ as doodle SVGs
(rendered by docs/diagrams/handdrawn/render.mjs from
docs/diagrams/handdrawn/figures-batch2/localized/*.html, spec in
docs/diagrams/localized-spec.json). The Graphviz DOT sources are kept on disk
as historical sources only: this script NEVER runs `dot` and NEVER writes an
SVG. Render mode validates the doodle SVGs in place and fails loudly if one
is missing or stale, so the localized-visual-publication workflow cannot
clobber them with Graphviz output.
"""
from pathlib import Path
import argparse
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT/"docs/diagrams/localized"
SPEC = ROOT/"docs/diagrams/localized-spec.json"
NS = "{http://www.w3.org/2000/svg}"
PALETTE = {"m":("#F2EAFE","#7043B8"),"t":("#E5F0FE","#245FBB"),"s":("#DDF5F1","#087C78"),
           "g":("#E1F4E6","#177245"),"r":("#FCE9EB","#B4233A"),"b":("#FFF0D6","#9A5707")}

def q(s):
    return json.dumps(s,ensure_ascii=False)

def dot_source(g,zh):
    lang="zh" if zh else "en"
    font="Noto Sans CJK SC" if zh else "DejaVu Sans"
    lines=["digraph G {",
           f'graph [rankdir={g["dir"]}, bgcolor="white", margin=0, pad=.12, nodesep=.22, ranksep=.38, splines=polyline, outputorder=edgesfirst];',
           f'node [shape=box,style="rounded,filled",fontname={q(font)},fontsize=16,margin=".15,.10",penwidth=1.6,fontcolor="#18283D"];',
           f'edge [fontname={q(font)},fontsize=12,color="#8292A6",fontcolor="#536579",penwidth=1.5,arrowsize=.7];']
    for i,n in enumerate(g["nodes"],1):
        bg,fg=PALETTE[n["role"]]
        label=f"{i:02d}  {n[lang]}"
        lines.append(f'{n["key"]} [label={q(label)},fillcolor="{bg}",color="{fg}"];')
    for e in g["edges"]:
        label=f' [label={q(e[lang])}]' if e[lang] else ""
        lines.append(f'{e["a"]} -> {e["b"]}{label};')
    return "\n".join(lines+["}",""])

def svg_text(path):
    raw = path.read_text(encoding="utf-8")
    assert 'role="img"' in raw and '<title id="title">' in raw, f"not a doodle SVG: {path}"
    root = ET.fromstring(raw)
    assert root.tag == NS + "svg", path
    texts = ["".join(t.itertext()) for t in root.iter(NS + "text")]
    return root, " ".join(" ".join(texts).split())

def view_height(path):
    root, _ = svg_text(path)
    view = list(map(float, root.get("viewBox").split()))
    assert len(view) == 4 and view[2] == 900 and 0 < view[3] <= 1300, path
    return view[3]

def check_svg(path,g,zh):
    """Validate a doodle SVG against the spec: viewBox 900 wide, title/desc,
    every numbered node label and every edge label present, CJK in zh.
    Labels may wrap across lines, so comparison strips all whitespace."""
    _, text = svg_text(path)
    flat = "".join(text.split())
    lang = "zh" if zh else "en"
    for i, n in enumerate(g["nodes"], 1):
        want = "".join(f"{i:02d} {n[lang]}".split())
        assert want in flat, (path, n["key"], want)
    for e in g["edges"]:
        if e[lang]:
            want = "".join(e[lang].split())
            assert want in flat, (path, e["a"], e["b"], want)
    if zh:
        assert re.search(r"[\u3400-\u9fff]", text), path

def render(g,zh,check):
    suffix=".zh-CN" if zh else ""
    stem=g["id"]+suffix
    dot=DIR/(stem+".dot")
    svg=DIR/(stem+".svg")
    if check:
        # DOT sources are historical: they must still match the spec, but
        # the SVG is validated as a doodle file, never regenerated from DOT.
        assert dot.read_text(encoding="utf-8")==dot_source(g,zh),dot
    if not svg.exists():
        raise SystemExit(
            f"missing doodle SVG: {svg}\n"
            "Regenerate it with the hand-drawn pipeline, e.g.:\n"
            "  cd docs/diagrams/handdrawn && node render.mjs --all "
            "--figures-dir figures-batch2/localized "
            "--out ../../diagrams/localized --locales en,zh-CN\n"
            "This script no longer runs Graphviz and will not recreate it.")
    check_svg(svg,g,zh)

def replace_links(spec,check):
    ids={g["id"] for g in spec}
    pattern=re.compile(r"(!\[[^\]\n]*\]\()((?:\.\./)*docs/diagrams/)mermaid/([^/()]+)\.svg(\))")
    for path in ROOT.rglob("*.md"):
        if ".git" in path.parts or path.name=="VISUAL_STYLE.md":
            continue
        src=path.read_text(encoding="utf-8")
        zh=path.name.endswith(".zh-CN.md")
        suffix=".zh-CN" if zh else ""
        def sub(m):
            if m[3] not in ids:return m[0]
            # Keep original diagram source in the legacy folder. These are
            # redesigned diagrams, not exact translations of embedded Mermaid.
            return m[1]+m[2]+"localized/"+m[3]+suffix+".svg"+m[4]
        out=pattern.sub(sub,src)
        if check:
            assert out==src,f"unmigrated reference: {path}"
        elif out!=src:
            path.write_text(out,encoding="utf-8")

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--check",action="store_true")
    args=a.parse_args()
    spec=json.loads(SPEC.read_text(encoding="utf-8"))["diagrams"]
    assert len(spec)==30 and len({g["id"] for g in spec})==30
    for g in spec:
        assert (ROOT/"docs/diagrams/mermaid"/(g["id"]+".mmd")).exists(),g["id"]
        keys={n["key"] for n in g["nodes"]}
        assert len(keys)==len(g["nodes"])
        assert all(n["role"] in PALETTE and n["en"] and n["zh"] for n in g["nodes"])
        assert all(e["a"] in keys and e["b"] in keys for e in g["edges"])
        for zh in (False,True):render(g,zh,args.check)
        # EN/zh twins share one geometry: identical viewBox height.
        en_h = view_height(DIR/(g["id"]+".svg"))
        zh_h = view_height(DIR/(g["id"]+".zh-CN.svg"))
        assert en_h == zh_h, (g["id"], en_h, zh_h)
    replace_links(spec,args.check)
    print(f"{'Verified' if args.check else 'Validated'} {len(spec)} redesigned doodle diagrams in two languages (60 SVGs, same geometry per pair).")

if __name__=="__main__":
    main()
