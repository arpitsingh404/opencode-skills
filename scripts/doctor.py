#!/usr/bin/env python3
"""Health check for opencode-skills: counts, frontmatter, JSON, secrets, sync."""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(ok, msg):
    print(("OK  " if ok else "FAIL"), msg)
    if not ok: fails.append(msg)
skills = sorted((R/".opencode/skills").glob("*/SKILL.md"))
check(len(skills) >= 61, f"{len(skills)} skills")
for f in skills:
    t = f.read_text()
    if not (t.startswith("---") and f"name: {f.parent.name}" in t): check(False, f"frontmatter {f.parent.name}")
for d, n in [("agents",7),("commands",9),("plugins",3),("tools",2)]:
    c = len(list((R/".opencode"/d).glob("*.*")))
    check(c >= n, f"{c} {d} (min {n})")
for f in R.rglob("*.json"):
    if ".git" in f.parts or "__pycache__" in f.parts: continue
    try: json.loads(f.read_text())
    except Exception as e: check(False, f"JSON {f.relative_to(R)}: {e}")
prof = json.loads((R/"channels/telegram/bot-profile.json").read_text())
cmds = json.loads((R/"channels/telegram/commands.json").read_text())
n = len(cmds) if isinstance(cmds, list) else len(cmds.get("commands", cmds))
check(n >= 53, f"{n} telegram commands, profile v{prof.get('version','?')}")
pat = re.compile(r"ghp_[A-Za-z0-9]{20,}|[0-9]{8,}:[A-Za-z0-9_-]{30,}|sk-[A-Za-z0-9]{20,}")
hits = [str(f.relative_to(R)) for f in R.rglob("*") if f.is_file() and ".git" not in f.parts
        and "__pycache__" not in f.parts and f.suffix in {".py",".md",".json",".sh",".ts",".yml"}
        and pat.search(f.read_text(errors="ignore"))]
check(not hits, f"secret scan clean {hits or ''}")
print(f"\n{'ALL OK' if not fails else str(len(fails))+' FAILURES'}: {len(skills)} skills")
sys.exit(1 if fails else 0)
