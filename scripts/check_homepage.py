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
    ids = re.findall(r"^\| \[[^\]]+\]\(lessons/(\d+-[^/]+)/README(?:\.zh-CN)?\.md\)", s, re.M)
    assert set(ids) == lessons and len(ids) == len(lessons), page
    orders.append(ids)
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
