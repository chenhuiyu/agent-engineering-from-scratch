"""Scoped version of check_visuals.py for one chapter (v4.0 cute style).

Usage: python scripts/check_visuals_chapter.py <lesson-dir-name>
Checks only that chapter's figures: viewBox, palette, font, primitives,
bounds, estimated outer whitespace, caption order/numbering, EN/zh geometry.
The full-book check (scripts/check_visuals.py) still runs at wrap-up.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs" / "diagrams" / "textbook"
NS = "{http://www.w3.org/2000/svg}"
PALETTE = {"#F2EAFE", "#7043B8", "#E5F0FE", "#245FBB", "#DDF5F1", "#087C78",
           "#E1F4E6", "#177245", "#FCE9EB", "#B4233A", "#FFF0D6", "#9A5707",
           "#18283D", "#536579", "#8292A6", "#DDE4EC", "#FFFFFF", "none",
           "#111111", "#DCE9FF", "#6E8FB8", "#8A94A6",
           "#2E2E2E", "#FFD66B", "#A8D8EA", "#FF9E9E", "#6FA8DC", "#FFFDF5",
           "#F7FBFF", "#F7FCF7", "#DBEAFE", "#93C5FD", "#60A5FA"}


def inspect(p, zh):
    root = ET.parse(p).getroot()
    assert root.tag == NS + "svg" and root.get("role") == "img", p
    assert root.find(NS + "title").text and root.find(NS + "desc").text, p
    _, _, w, h = map(float, root.get("viewBox").split())
    assert w == 1200 and 0 < h <= 1300, p
    group = root.find(NS + "g")
    assert group is not None, p
    if zh:
        assert group.get("font-family").startswith("Noto Sans CJK SC"), p
        assert any(re.search(r"[\u3400-\u9fff]", t.text or "")
                   for t in group.iter(NS + "text")), p
    points = []
    for node in group:
        name = node.tag.split("}")[-1]
        for attr in ("stroke", "fill"):
            if node.get(attr) is not None:
                assert node.get(attr) in PALETTE, (p, attr, node.get(attr))
        if name == "text":
            fs = float(node.get("font-size"))
            assert fs >= 15, (p, node.text)
            x, y = float(node.get("x")), float(node.get("y"))
            assert 0 <= x <= w and 0 <= y <= h, p
            width = sum(fs if ord(c) > 0x2e80 else fs * .52 for c in node.text or "")
            a = node.get("text-anchor")
            left = x - width if a == "end" else x - width / 2 if a == "middle" else x
            points.extend([(max(0, left), max(0, y - fs)),
                           (min(w, left + width), min(h, y + fs * .22))])
        elif name == "rect":
            x, y, bw, bh = (float(node.get(k)) for k in ("x", "y", "width", "height"))
            assert x >= 0 and y >= 0 and bw >= 0 and bh >= 0 and x + bw <= w and y + bh <= h, p
            points.extend([(x, y), (x + bw, y + bh)])
        elif name == "line":
            points.extend([(float(node.get("x1")), float(node.get("y1"))),
                           (float(node.get("x2")), float(node.get("y2")))])
        elif name == "circle":
            x, y, r = (float(node.get(k)) for k in ("cx", "cy", "r"))
            points.extend([(x - r, y - r), (x + r, y + r)])
        elif name == "ellipse":
            x, y, rx, ry = (float(node.get(k)) for k in ("cx", "cy", "rx", "ry"))
            points.extend([(x - rx, y - ry), (x + rx, y + ry)])
        elif name == "path":
            nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", node.get("d") or "")]
            points.extend(list(zip(nums[0::2], nums[1::2])))
        elif name == "polyline":
            points.extend(tuple(map(float, pair.split(",")))
                          for pair in node.get("points").split())
        else:
            raise AssertionError((p, "unexpected primitive", name))
    assert points and all(0 <= x <= w and 0 <= y <= h for x, y in points), p
    xs, ys = zip(*points)
    outer = 1 - (max(xs) - min(xs)) * (max(ys) - min(ys)) / (w * h)
    assert outer <= .30, (p, "estimated outer whitespace", round(outer, 3))
    return (w, h)


def main():
    lesson = sys.argv[1]
    manifest = json.loads((DIR / "manifest.json").read_text(encoding="utf-8"))
    ids = manifest[lesson]
    chapter = int(lesson.split("-")[0])
    for suffix in ("", ".zh-CN"):
        md = (ROOT / "lessons" / lesson / f"TEXTBOOK{suffix}.md").read_text(encoding="utf-8")
        last = -1
        for i, id in enumerate(ids, 1):
            file = f"{id}{suffix}.svg"
            image = re.search(
                r"!\[[^\]]+\]\(\.\./\.\./docs/diagrams/textbook/" + re.escape(file) +
                r"\)\s*\n\*\*" + ("图" if suffix else "Figure") + rf" {chapter}\.{i}\.\*\*", md)
            assert image and image.start() > last, (lesson, suffix, id, "missing or misordered caption")
            last = image.start()
            shape = inspect(DIR / file, bool(suffix))
            if suffix:
                assert shape == inspect(DIR / f"{id}.svg", False), (id, "locale geometry differs")
    print(f"OK {lesson}: {len(ids)} themes x2 verified")


if __name__ == "__main__":
    main()
