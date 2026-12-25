#!/usr/bin/env python3
"""Estimate tokens (chars/4) for files or stdin."""
import sys, pathlib
total=0
paths=sys.argv[1:]
if not paths:
    data=sys.stdin.read(); print(f"stdin: ~{len(data)//4} tokens ({len(data)} chars)"); raise SystemExit
for p in paths:
    n=len(pathlib.Path(p).read_text(errors="ignore")); total+=n
    print(f"{p}: ~{n//4} tokens")
print(f"total: ~{total//4} tokens")
