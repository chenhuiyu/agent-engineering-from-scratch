"""Check bilingual depth companions, headings, navigation and local links."""
import re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
lessons=sorted((root/"lessons").glob("*/test_lab.py"))
assert len(lessons)==100, f"Expected 100 labs, found {len(lessons)}"
seen=set()
for test in lessons:
    d=test.parent
    for suffix,headings in [
        ("",["First principles","Worked counterexample","Layered experiment","Design review"]),
        (".zh-CN",["第一性原理","手算与反例","分层实验","设计评审"])
    ]:
        path=d/f"DEEP_DIVE{suffix}.md"
        content=path.read_text(encoding="utf-8")
        assert all(h in content for h in headings), path
        # Chinese and English convey information at different character densities.
        # Check the actual sections rather than an arbitrary shared character count.
        sections=re.split(r"^## [^\n]+\n",content,flags=re.M)[1:]
        assert len(sections)>=4 and all(s.strip() for s in sections), path
        assert content not in seen, f"Duplicate companion: {path}"
        seen.add(content)
        for target in re.findall(r"\]\(([^)]+)\)",content):
            if "://" not in target and not target.startswith("#"):
                assert (d/target.split("#",1)[0]).exists(), (path,target)
for suffix in ("",".zh-CN"):
    index=(root/"docs"/f"DEEP_DIVES{suffix}.md").read_text(encoding="utf-8")
    for test in lessons:
        assert f"../lessons/{test.parent.name}/DEEP_DIVE{suffix}.md" in index, test
print(f"Verified {len(lessons)} lessons, {len(seen)} distinct bilingual deep dives and index links.")
