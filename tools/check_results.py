#!/usr/bin/env python3
"""Re-score every raw answer in results/raw/ and check that the published tables match."""
import difflib, glob, os, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = True
for md in sorted(glob.glob(os.path.join(HERE, "results", "*.md"))):
    name = os.path.splitext(os.path.basename(md))[0]
    raw = os.path.join(HERE, "results", "raw")
    out = subprocess.run([sys.executable, os.path.join(HERE, "eval.py"), "--raw", raw], capture_output=True, text=True,
                         check=True).stdout
    published = open(md, encoding="utf-8").read()
    if out.strip() not in published:
        print(f"{name}: the table does not match a fresh scoring of results/raw/")
        sys.stdout.writelines(difflib.unified_diff(published.splitlines(True), out.splitlines(True),
                                                   "published", "fresh"))
        ok = False
    else:
        print(f"{name}: reproduced")
sys.exit(0 if ok else 1)
