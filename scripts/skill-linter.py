#!/usr/bin/env python3
"""Lint SKILL.md files: frontmatter name/description, name matches folder, size cap."""
import pathlib, sys
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else ".opencode/skills")
bad=0
for f in sorted(root.glob("*/SKILL.md")):
    t=f.read_text(); ok=t.startswith("---") and f"name: {f.parent.name}" in t and "description:" in t
    if not ok or len(t)>6000:
        print("FAIL", f, "frontmatter" if not ok else "too big"); bad+=1
print(f"{len(list(root.glob('*/SKILL.md')))} skills, {bad} failures")
raise SystemExit(1 if bad else 0)
