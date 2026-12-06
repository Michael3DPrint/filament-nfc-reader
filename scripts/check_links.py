#!/usr/bin/env python3
"""Every relative Markdown link and image in the repository's Markdown files must point at a file that exists.

Checks `[text](path)`, `![alt](path)` and `<img src="path">`. Web links, mailto links and links to an
anchor in the same page are skipped (anchors in other files are not checked). Exits 1 with one line per
broken link.
"""
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
files = subprocess.check_output(["git", "ls-files", "*.md"], cwd=root, text=True).split()
problems = []
for rel in files:
    path = root / rel
    if not path.exists():
        continue
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # code samples may show example paths
    targets = re.findall(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text)
    targets += re.findall(r'<img[^>]+src="([^"]+)"', text)
    for t in targets:
        if re.match(r"^(https?:|mailto:|#)", t):
            continue
        target = unquote(t.split("#", 1)[0])
        if not target:
            continue
        if not (path.parent / target).exists():
            problems.append(f"{rel}: link to '{t}' does not resolve")
if problems:
    print("Link check failed:")
    for p in sorted(set(problems)):
        print(" -", p)
    sys.exit(1)
print("Link check passed.")
