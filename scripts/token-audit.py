#!/usr/bin/env python3
"""Token-waste audit: always-on overhead + oversized files.

Usage: python3 scripts/token-audit.py [path ...]   (default: this repo)
Reports skill/agent/command counts, estimated always-on list overhead,
files >30KB (the tool-output waste threshold), and the three cuts.
Stdlib only.
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
targets = [pathlib.Path(a) for a in sys.argv[1:]] or [ROOT]
skills = sorted((ROOT / ".opencode/skills").glob("*/SKILL.md"))
agents = sorted((ROOT / ".opencode/agents").glob("*.md"))
commands = sorted((ROOT / ".opencode/commands").glob("*.md"))
# Always-on overhead: names+descriptions listed every turn (~chars/4 tokens)
overhead = 0
for f in skills:
    for line in f.read_text(errors="ignore").splitlines()[:4]:
        if line.startswith(("name:", "description:")):
            overhead += len(line)
print(f"skills={len(skills)} agents={len(agents)} commands={len(commands)}")
print(f"always-on skill-list overhead: ~{overhead//4} tokens/turn "
      f"(trim to ~10 core with ./install.sh --core)")
big = []
for t in targets:
    files = [t] if t.is_file() else [p for p in t.rglob("*")
             if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts]
    for f in files:
        n = f.stat().st_size
        if n > 30_000:
            big.append((n, f))
for n, f in sorted(big, reverse=True)[:15]:
    print(f">30KB: {n//1024}KB ~{n//4} tokens  {f}")
print(f"files >30KB: {len(big)} (never dump these raw; grep/slice/head)")
print("Cuts: 1) fresh session/compact  2) output cap 8-10KB + read slices  "
      "3) reasoning low + small_model + trim always-on")
