"""Keep the root bilingual READMEs complete and synchronized."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
lessons = {p.parent.name for p in (root / "lessons").glob("*/test_lab.py")}
papers = {p.stem for p in (root / "papers").glob("[0-9][0-9].md")}
orders = []
for suffix in ("", ".zh-CN"):
    page = root / f"README{suffix}.md"
    s = page.read_text(encoding="utf-8")
    rows = list(re.finditer(
        r"^\| \[([AS]?\d{2})\. [^\]]+\]\(lessons/(\d+-[^/]+)/README(?:\.zh-CN)?\.md\)",
        s, re.M,
    ))
    ids = [m[2] for m in rows]
    assert set(ids) == lessons and len(ids) == len(lessons), page
    orders.append([(m[1], m[2]) for m in rows])

    supplement = s.index('<a name="supplement"></a>')
    electives = s.index('<a name="part-7"></a>')
    assert supplement < electives, page
    for prefix, start, stop in (("", 0, supplement), ("S", supplement, electives),
                                ("A", electives, len(s))):
        codes = [m[1] for m in rows if start <= m.start() < stop]
        assert codes and codes == [f"{prefix}{i:02}" for i in range(1, len(codes) + 1)], (page, prefix)
    assert rows[0][2] == "06-agent-loop" and rows[1][2] == "05-tool-calling", page
    for i in range(15):
        assert f'<a name="part-{i}"></a>' in s, (page, i)
    for lesson in lessons:
        prefix = f"lessons/{lesson}/"
        for name in (f"README{suffix}.md", f"DEEP_DIVE{suffix}.md", "exercise.py", "solution.py", "test_lab.py"):
            assert f"]({prefix}{name})" in s, (page, lesson, name)
        for name in (f"TEXTBOOK{suffix}.md", "research.py"):
            if (root / prefix / name).exists():
                assert f"]({prefix}{name})" in s, (page, lesson, name)
        for name in ("notebook.ipynb", "research.ipynb"):
            if (root / prefix / name).exists():
                assert f"/blob/main/{prefix}{name})" in s, (page, lesson, name)
    for paper in papers:
        assert f"](papers/{paper}{suffix}.md)" in s, (page, paper)
    for directory in ("foundations", "basics"):
        for p in (root / "docs" / directory).glob(f"*{suffix}.md"):
            if p.name.startswith("README") or (not suffix and p.name.endswith(".zh-CN.md")):
                continue
            assert f"]({p.relative_to(root).as_posix()})" in s, (page, p)
    for p in (root / "projects").glob(f"*/README{suffix}.md"):
        assert f"]({p.relative_to(root).as_posix()})" in s, (page, p)
    for target in re.findall(r"\]\(([^)\s]+)\)", s):
        if "://" not in target and not target.startswith("#"):
            assert (root / target.split("#", 1)[0]).exists(), (page, target)
assert orders[0] == orders[1], "Lesson order differs between languages"
print(f"Verified both homepages: {len(lessons)} lessons, {len(papers)} papers, projects, foundations, notebooks and local links.")
