"""Render the bilingual, chapter-specific mobile examples from editorial JSON."""
import argparse
import json
import re
import unicodedata
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/diagrams/textbook"
SOURCE = ROOT / "editorial/mobile-examples.json"
SAMPLES = {"02", "38"}
WIDTH = 1200
INK = "#111111"
PALETTE = (
    ("#E5F0FE", "#245FBB"),
    ("#FFF0D6", "#9A5707"),
    ("#DDF5F1", "#087C78"),
)


def measure(value):
    # Conservative, font-independent estimate; preview with the actual fonts.
    return sum(1 if unicodedata.east_asian_width(c) in "WF" else
               0.36 if c in "ilI1.,:;! " else 0.92 if c in "MW@" else
               0.74 if c.isupper() else 0.63 for c in value)


def wrap(value, max_em):
    tokens = re.findall(r"[\u3000-\u9fff\uff00-\uffef]|[^\s\u3000-\u9fff\uff00-\uffef]+|\s+", value)
    result = [""]
    for token in tokens:
        if measure(result[-1] + token) > max_em and result[-1].strip():
            result[-1] = result[-1].rstrip()
            result.append("")
        result[-1] += token if result[-1] else token.lstrip()
    result = [line.rstrip() for line in result if line.strip()]
    if not (1 <= len(result) <= 2 and all(measure(line) <= max_em for line in result)):
        raise ValueError(f"Example text does not fit: {value!r}")
    return result


def render_pair(entry):
    chunks = {}
    for lang in ("en", "zh"):
        rows = []
        for label, value, note in entry[lang]["rows"]:
            rows.append([wrap(label, 22), wrap(value, 21), wrap(note, 23)])
        chunks[lang] = rows
    # Both locales reserve the same line heights, even when one wraps.
    counts = [[max(len(chunks[lang][i][j]) for lang in chunks) for j in range(3)]
              for i in range(3)]
    row_heights = [sum(n * step for n, step in zip(ns, (53, 60, 50))) + 56 for ns in counts]
    height = sum(row_heights) + 72
    result = {}
    for lang in ("en", "zh"):
        local = entry[lang]
        font = "Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif" if lang == "zh" else "Arial, sans-serif"
        desc = " / ".join(" — ".join(row) for row in local["rows"])
        title = "三步看懂这个例子" if lang == "zh" else "A worked example in three panels"
        lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{title}</title>',
            f'<desc id="desc">{escape(desc)}</desc>',
            f'<rect width="{WIDTH}" height="{height}" fill="#FFFFFF"/>',
            f'<g font-family="{font}" stroke-linecap="round" stroke-linejoin="round">',
        ]
        y = 16
        for i, row in enumerate(chunks[lang]):
            fill, accent = PALETTE[i]
            lines += [
                f'<rect x="28" y="{y}" width="1144" height="{row_heights[i]}" rx="24" fill="{fill}" stroke="{accent}" stroke-width="4"/>',
                f'<circle cx="81" cy="{y+59}" r="29" fill="{accent}"/>',
                f'<text x="81" y="{y+71}" text-anchor="middle" font-size="35" font-weight="700" fill="#FFFFFF">{i+1}</text>',
            ]
            baseline = y + 70
            for j, (text_lines, slots, step, size) in enumerate(zip(row, counts[i], (53, 60, 50), (44, 49, 42))):
                for k, line in enumerate(text_lines):
                    weight = 700 if j != 2 else 400
                    color = accent if j == 0 else INK
                    lines.append(f'<text x="136" y="{baseline+k*step}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(line)}</text>')
                baseline += slots * step
            y += row_heights[i] + 20
        result[lang] = "\n".join([*lines, "</g>", "</svg>", ""])
    return result


def load_entries():
    entries = json.loads(SOURCE.read_text(encoding="utf-8"))
    expected = {p.name.split("-")[0] for p in (ROOT / "lessons").iterdir() if (p / "TEXTBOOK.md").is_file()}
    if set(entries) != expected - SAMPLES:
        raise ValueError(f"Mobile example coverage mismatch: {sorted(set(entries) ^ (expected - SAMPLES))}")
    for key, entry in entries.items():
        for lang in ("en", "zh"):
            local = entry[lang]
            if not local["hook"].strip() or "\n" in local["hook"] or len(local["rows"]) != 3:
                raise ValueError(f"Invalid {key} {lang} example")
            for row in local["rows"]:
                if len(row) != 3 or any(not part.strip() or "\n" in part for part in row):
                    raise ValueError(f"Invalid {key} {lang} row")
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    entries = load_entries()
    for chapter, entry in entries.items():
        try:
            pair = render_pair(entry)
        except ValueError as error:
            raise SystemExit(f"Chapter {chapter}: {error}") from error
        for lang, image in pair.items():
            suffix = ".zh-CN" if lang == "zh" else ""
            path = ASSETS / f"{chapter}-mobile-example{suffix}.svg"
            if args.check:
                if not path.exists() or path.read_text(encoding="utf-8") != image:
                    raise SystemExit(f"Regenerate {path.relative_to(ROOT)} from the editorial source")
            else:
                path.write_text(image, encoding="utf-8")
    print(f"Verified/rendered {len(entries)} bilingual mobile teaching examples.")


if __name__ == "__main__":
    main()
