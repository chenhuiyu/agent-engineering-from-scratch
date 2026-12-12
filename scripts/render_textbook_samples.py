"""Render the mobile-readable opening figures for chapters 02 and 38."""
import argparse
from html import escape
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "docs/diagrams/textbook"
INK = "#111111"
PALETTES = [
    ("#E5F0FE", "#245FBB"),
    ("#FFF0D6", "#9A5707"),
    ("#E1F4E6", "#177245"),
]
ERROR = ("#FCE9EB", "#B4233A")


def svg(title, description, cards, zh, height=735):
    font = "Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif" if zh else "Arial, sans-serif"
    content = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="desc">{escape(description)}</desc>',
        f'<rect width="1200" height="{height}" fill="#FFFFFF"/>',
        f'<g font-family="{font}">',
    ]
    for i, (label, value, note, palette) in enumerate(cards):
        y = 15 + 240 * i
        fill, accent = palette
        content.extend([
            f'<rect x="35" y="{y}" width="1130" height="215" rx="30" fill="{fill}" stroke="{accent}" stroke-width="4"/>',
            f'<text x="74" y="{y+57}" font-size="44" font-weight="700" fill="{accent}">{i+1:02d}  {escape(label)}</text>',
            f'<text x="74" y="{y+125}" font-size="53" font-weight="700" fill="{INK}">{escape(value)}</text>',
            f'<text x="74" y="{y+184}" font-size="43" fill="{INK}">{escape(note)}</text>',
        ])
    return "\n".join([*content, "</g>", "</svg>", ""])


def figures(zh):
    if zh:
        yield "02-worked", svg(
            "一次插入，三种分页结果", "取完订单 10 和 20 后，订单 5 插到最前面。", [
                ("偏移：继续数位置", "10 · 20 ｜ 20 · 30 ｜ 40", "20 读了两次，5 没读到。", ERROR),
                ("键集：记住最后的键", "10 · 20 ｜ 30 · 40", "跳到 20 之后，读不到新来的 5。", PALETTES[0]),
                ("快照：固定读取视图", "10 · 20 ｜ 30 · 40", "完整读完旧清单；当时还没有 5。", PALETTES[2]),
            ], zh)
        yield "38-blocking-trace", svg(
            "3 个 worker、2 个等待位：队列满了怎么办？",
            "任务编号从 0 开始；任务 5 在队列外等待，直到 worker 取走任务 3。", [
                ("两个等待位都满了", "处理中：0、1、2　｜　队列：3、4", "任务 5 等在队列外。", PALETTES[1]),
                ("一个 worker 取走任务 3", "处理中：1、2、3　｜　队列：4", "任务 0 做完，队列空出一格。", PALETTES[0]),
                ("生产者恢复，任务 5 入队", "处理中：1、2、3　｜　队列：4、5", "没有拒绝任务 5，只是晚一点入队。", PALETTES[2]),
            ], zh)
    else:
        yield "02-worked", svg(
            "One insertion, three pagination outcomes", "Order 5 arrives at the front after reading orders 10 and 20.", [
                ("Offset: count positions", "10 · 20 ｜ 20 · 30 ｜ 40", "Reads 20 twice and never sees 5.", ERROR),
                ("Keyset: remember the last key", "10 · 20 ｜ 30 · 40", "Continues after 20, missing the new 5.", PALETTES[0]),
                ("Snapshot: keep the same view", "10 · 20 ｜ 30 · 40", "Reads the old list in full; it never included 5.", PALETTES[2]),
            ], zh)
        yield "38-blocking-trace", svg(
            "Three workers and two waiting slots: what if the queue fills?",
            "Job IDs start at zero. Job 5 waits outside the queue until a worker picks up job 3.", [
                ("Both waiting slots are full", "Running: 0, 1, 2   |   Queue: 3, 4", "Job 5 waits outside the queue.", PALETTES[1]),
                ("A worker takes job 3", "Running: 1, 2, 3   |   Queue: 4", "Job 0 finishes and a queue slot opens.", PALETTES[0]),
                ("The producer resumes", "Running: 1, 2, 3   |   Queue: 4, 5", "Job 5 joins the queue. It wasn't rejected.", PALETTES[2]),
            ], zh)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify committed SVGs without writing")
    args = parser.parse_args()
    stale = []
    for zh in (False, True):
        for name, source in figures(zh):
            path = DIR / (name + (".zh-CN" if zh else "") + ".svg")
            if args.check:
                if not path.exists() or path.read_text(encoding="utf-8") != source:
                    stale.append(path.name)
            else:
                path.write_text(source, encoding="utf-8")
    if stale:
        parser.exit(1, "Regenerate the textbook samples: " + ", ".join(stale) + "\n")


if __name__ == "__main__":
    main()
