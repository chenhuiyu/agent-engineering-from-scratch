import argparse, os, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument("lesson", nargs="?", default="all")
p.add_argument("--exercise", action="store_true")
a = p.parse_args()
lessons = sorted((root/"lessons").iterdir())
if a.lesson != "all": lessons = [x for x in lessons if x.name == a.lesson]
if not lessons: p.error("unknown lesson")
env = dict(os.environ, AGENT_LAB_EXERCISE="1" if a.exercise else "0")
failures = []
for lesson in lessons:
    print(f"\n=== {lesson.name} ===", flush=True)
    try:
        r = subprocess.run([sys.executable,"-m","unittest","discover","-s",str(lesson),"-p","test_lab.py","-v"],cwd=root,env=env,timeout=30)
        if r.returncode: failures.append(lesson.name)
    except subprocess.TimeoutExpired:
        print("Lab timed out after 30s", flush=True)
        failures.append(lesson.name)
if a.lesson == "all" and not a.exercise:
    r = subprocess.run([sys.executable,"-m","unittest","discover","-s",str(root/"capstone"),"-p","test_*.py","-v"],cwd=root,env=env)
    if r.returncode: failures.append("capstone")
print(f"\n{len(lessons)-len([x for x in failures if x!='capstone'])}/{len(lessons)} lesson suites passed; failures: {failures}")
sys.exit(bool(failures))
