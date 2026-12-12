#!/usr/bin/env python3
"""Build contact sheets from batch-2 proof PNGs for visual review.

Usage:
  python3 batch2_contact_sheets.py [--proofs DIR] [--out DIR] [--per-sheet N]
Defaults: proofs = docs/diagrams/handdrawn/proofs-batch2, out = /tmp/batch2-sheets.
Each sheet holds N figures (2 cols), each labelled with its id + size.
"""
import argparse
import math
import os
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("--proofs", default=None)
ap.add_argument("--out", default="/tmp/batch2-sheets")
ap.add_argument("--per-sheet", type=int, default=6)
ap.add_argument("--locales", default="en")
args = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
proofs = args.proofs or os.path.join(HERE, "proofs-batch2")
os.makedirs(args.out, exist_ok=True)

ids = sorted({f.rsplit(".", 2)[0] for f in os.listdir(proofs) if f.endswith(".png")})
print(f"{len(ids)} figures")
sheets = []
for loc in args.locales.split(","):
    loc = loc.strip()
    for start in range(0, len(ids), args.per_sheet):
        group = ids[start:start + args.per_sheet]
        cells = []
        for fid in group:
            p = os.path.join(proofs, f"{fid}.{loc}.png")
            if not os.path.exists(p):
                print("MISSING", p)
                continue
            im = Image.open(p)
            cells.append((fid, im))
        if not cells:
            continue
        col_w = 440
        rows = math.ceil(len(cells) / 2)
        row_h = []
        scaled = []
        for fid, im in cells:
            w, h = im.size
            nw = col_w
            nh = int(h * col_w / w)
            scaled.append((fid, im.resize((nw, nh)), (w, h)))
            row_h.append(nh + 28)
        sheet_h = sum(row_h[r] for r in range(0, rows, 1) if r % 1 == 0) if False else 0
        # compute per-row heights (2 cells per row)
        heights = []
        for r in range(rows):
            pair = scaled[r * 2:(r + 1) * 2]
            heights.append(max(s[1].size[1] for s in pair) + 28)
        sheet_h = sum(heights) + 10
        sheet = Image.new("RGB", (col_w * 2 + 30, sheet_h), "white")
        d = ImageDraw.Draw(sheet)
        y = 10
        for r in range(rows):
            pair = scaled[r * 2:(r + 1) * 2]
            rh = heights[r]
            for c, (fid, sim, (w, h)) in enumerate(pair):
                x = 10 + c * (col_w + 10)
                d.text((x, y), f"{fid}  {w}x{h}", fill="black")
                sheet.paste(sim, (x, y + 24))
            y += rh
        out = os.path.join(args.out, f"sheet-{loc}-{start // args.per_sheet + 1:02d}.png")
        sheet.save(out)
        sheets.append(out)
        print(out, sheet.size)
print(f"{len(sheets)} sheets in {args.out}")
