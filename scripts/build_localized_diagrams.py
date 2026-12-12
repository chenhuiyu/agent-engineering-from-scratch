"""Render individually authored bilingual graph redesigns using Graphviz.

The legacy source/SVG pairs remain untouched. Localized SVGs and DOT sources
are generated in their own folder and referenced from Markdown.
"""
from pathlib import Path
import argparse
import json
import re
import subprocess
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

def check_svg(path,g,zh):
    svg=ET.parse(path).getroot()
    assert svg.tag==NS+"svg",path
    nodes=[n for n in svg.iter(NS+"g") if n.get("class")=="node"]
    edges=[n for n in svg.iter(NS+"g") if n.get("class")=="edge"]
    assert len(nodes)==len(g["nodes"]) and len(edges)==len(g["edges"]),path
    lang="zh" if zh else "en"
    found={n.find(NS+"title").text:"".join(t.text or "" for t in n.iter(NS+"text")) for n in nodes}
    for i,n in enumerate(g["nodes"],1):
        assert " ".join(f"{i:02d} {n[lang]}".split())==" ".join(found[n["key"]].split()),(path,n["key"],found.get(n["key"]))
    if zh:
        assert any(re.search(r"[\u3400-\u9fff]",s) for s in found.values()),path
    view=list(map(float,svg.get("viewBox").split()))
    assert len(view)==4 and view[2]>0 and view[3]>0,path

def render(g,zh,check):
    suffix=".zh-CN" if zh else ""
    stem=g["id"]+suffix
    dot=DIR/(stem+".dot")
    svg=DIR/(stem+".svg")
    source=dot_source(g,zh)
    if check:
        assert dot.read_text(encoding="utf-8")==source,dot
    else:
        dot.write_text(source,encoding="utf-8")
        subprocess.run(["dot","-Tsvg",str(dot),"-o",str(svg)],check=True)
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
    if not args.check:DIR.mkdir(exist_ok=True)
    for g in spec:
        assert (ROOT/"docs/diagrams/mermaid"/(g["id"]+".mmd")).exists(),g["id"]
        keys={n["key"] for n in g["nodes"]}
        assert len(keys)==len(g["nodes"])
        assert all(n["role"] in PALETTE and n["en"] and n["zh"] for n in g["nodes"])
        assert all(e["a"] in keys and e["b"] in keys for e in g["edges"])
        for zh in (False,True):render(g,zh,args.check)
    replace_links(spec,args.check)
    print(f"{'Verified' if args.check else 'Rendered'} {len(spec)} redesigned diagrams in two languages, with 60 SVGs and DOT sources.")

if __name__=="__main__":
    main()
