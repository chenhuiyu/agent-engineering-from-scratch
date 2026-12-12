"""Normalize legacy Mermaid SVG appearance without changing topology or labels.

This is a CSS migration, not a layout redesign or translation. Reapply after
rendering .mmd sources. No third-party libraries or network access.

Hand-drawn doodle SVGs (docs/diagrams/handdrawn pipeline, role="img") are
skipped in both modes: restyling them would corrupt the doodle output.
"""
from pathlib import Path
import argparse
import re
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
directory=root/"docs"/"diagrams"/"mermaid"
NS="{http://www.w3.org/2000/svg}"
MARK="agent-visual-v1"
# No font-size increase: foreignObject boxes were measured at the original size.
# Preserve geometry to avoid silently clipping text.
CSS="""
/* agent-visual-v1: deterministic style layer */
#my-svg {font-family:Arial, 'Noto Sans CJK SC', sans-serif!important; color:#18283D!important; fill:#18283D!important; background-color:#FFFFFF!important}
#my-svg .nodeLabel, #my-svg .edgeLabel, #my-svg .label, #my-svg .nodeLabel p {color:#18283D!important;fill:#18283D!important}
#my-svg .node rect, #my-svg .node polygon, #my-svg .node circle, #my-svg .node ellipse, #my-svg .node .label-container {fill:#E5F0FE!important;stroke:#245FBB!important;stroke-width:1.5px!important;filter:none!important}
#my-svg .cluster rect {fill:#F8FAFC!important;stroke:#8292A6!important;stroke-width:1.5px!important}
#my-svg .flowchart-link, #my-svg .edgePath path {stroke:#8292A6!important;stroke-width:2px!important}
#my-svg marker path, #my-svg .marker {fill:#8292A6!important;stroke:#8292A6!important}
#my-svg .edgeLabel .labelBkg {background-color:#FFFFFF!important}
#my-svg .edgeLabel rect {fill:#FFFFFF!important;opacity:1!important}
"""
def is_doodle(s):
    # Hand-drawn doodle SVGs (batches 1-2): role="img" + <title id="title">.
    # Legacy Mermaid SVGs carry role="graphics-document document" instead.
    return 'role="img"' in s and '<title id="title">' in s

def migrate(s):
    if MARK in s:return s
    if is_doodle(s):return s
    svg=ET.fromstring(s)
    if svg.tag != NS+"svg" or "</svg>" not in s:
        raise ValueError("unsupported SVG root")
    # Scope the stylesheet to the actual root ID, including sequence diagrams.
    root_id=svg.get("id")
    selector="#"+root_id if root_id and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*",root_id) else "svg"
    css=CSS.replace("#my-svg",selector)
    result=s.rsplit("</svg>",1)[0]+f'<style id="{MARK}">{css}</style></svg>'+s.rsplit("</svg>",1)[1]
    ET.fromstring(result)
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    svgs=sorted(directory.glob("*.svg"))
    assert {x.stem for x in svgs}=={x.stem for x in directory.glob("*.mmd")}, "source pairs differ"
    skipped=0
    for f in svgs:
        s=f.read_text(encoding="utf-8")
        if is_doodle(s):
            skipped+=1
            continue
        normalized=migrate(s)
        if args.check:
            assert normalized==s,f
        elif normalized!=s:
            f.write_text(normalized,encoding="utf-8")
    print(f"{'Verified' if args.check else 'Styled'} {len(svgs)-skipped} legacy source/SVG pairs; topology and labels unchanged ({skipped} doodle SVGs skipped)")
if __name__=="__main__":main()
