#!/usr/bin/env python3
"""Documentation drift checks. Exit 1 with one line per problem.

  1. retired names: a name the firmware no longer uses (scripts/standards.json, "retired_terms") appears in a document
  2. one home per fact: no sentence of 70 or more characters appears in two documents ("duplicate_ok" lists exceptions)
  3. a design with Status BUILT carries no flowchart; the screen flow has one home, docs/guides/USING.md
  4. names that documents cite exist: a file path or a snake_case code name in backticks is found in the repository
     ("doc_token_ok" and "doc_token_ok_prefixes" list outside or historical names, each with a reason)
  5. every document under docs/ is listed in docs/PROJECT_OVERVIEW.md
  6. CLAUDE.md stays short ("claude_md_max_lines")
  7. each check examined something; a check that finds nothing to examine fails
Run from the project root:  python3 scripts/check_docs.py
"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
os.chdir(ROOT)
CFG = json.load(open("scripts/standards.json"))
problems = []

tracked = [f for f in subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard"], text=True).split("\n") if f and os.path.exists(f)]
docs = [f for f in tracked if f.endswith(".md") and not f.startswith("firmware/tests/vendor")]
history = "docs/TASK_LEDGER.md"
prose = [f for f in docs if f != history]


def text(f):
    return open(f, errors="ignore").read()


def strip_code(t):
    return re.sub(r"```.*?```", "", t, flags=re.S)


# 1 retired names
retired = CFG.get("retired_terms", [])
if not retired:
    problems.append("standards.json has no retired_terms; the retired-name check would examine nothing")
for f in prose:
    t = strip_code(text(f))
    for r in retired:
        m = re.search(r["pattern"], t)
        if m and f not in r.get("except", []):
            problems.append(f"{f} uses the retired name '{m.group(0)}'; use {r['use']}")

# 2 duplicate sentences
seen = {}
ok_dup = set(CFG.get("duplicate_ok", []))
for f in prose:
    for s in re.split(r"(?<=[.!?])\s+|\n", strip_code(text(f))):
        s = re.sub(r"\s+", " ", s.strip(" |-*#>"))
        if len(s) >= 70 and s not in ok_dup:
            seen.setdefault(s, set()).add(f)
for s, fs in sorted(seen.items(), key=lambda x: sorted(x[1])):
    if len(fs) > 1:
        problems.append(f"the same sentence is in {', '.join(sorted(fs))}: '{s[:70]}...'; keep one home and link to it")

# 3 BUILT designs carry no flowchart
designs = [f for f in docs if f.startswith("docs/design/") and os.path.basename(f) != "TEMPLATE.md"]
for f in designs:
    t = text(f)
    if re.search(r"^Status:\s*BUILT", t, re.M) and "```mermaid" in t:
        problems.append(f"{f} is BUILT and holds a flowchart; replace it with a link to docs/guides/USING.md")

# 4 cited names exist
corpus = ""
for f in tracked:
    if f.endswith((".stl", ".3mf", ".png", ".pdf", ".npy", ".svg", ".html")):
        continue
    if f.startswith("docs/") and f.endswith(".md") or f in ("CLAUDE.md", "README.md"):
        continue
    corpus += text(f) + "\n"
tracked_set = set(tracked)
ok_tok = set(CFG.get("doc_token_ok", {}))
ok_prefix = tuple(CFG.get("doc_token_ok_prefixes", []))
checked = 0
for f in prose:
    for tok in sorted(set(re.findall(r"`([^`\n]+)`", strip_code(text(f))))):
        if tok in ok_tok or tok.startswith(ok_prefix):
            continue
        if re.fullmatch(r"[A-Za-z0-9_./-]+\.(yaml|yml|h|py|sh|md|json|svg|3mf|stl|html|pdf)", tok):
            checked += 1
            name = tok.split("/")[-1]
            if not any(x == tok or x.endswith("/" + tok) or x.endswith("/" + name) for x in tracked_set):
                problems.append(f"{f} cites the file `{tok}`, which is not in the repository")
        elif re.fullmatch(r"[a-z]+(_[a-z0-9]+)+", tok):
            checked += 1
            if tok not in corpus:
                problems.append(f"{f} cites `{tok}`, which no source file contains")
if checked == 0:
    problems.append("the cited-name check examined no names")

# 5 every document is in the overview
overview = text("docs/PROJECT_OVERVIEW.md")
for f in docs:
    if f.startswith("docs/") and f != "docs/PROJECT_OVERVIEW.md" and os.path.basename(f) != "TEMPLATE.md":
        if f not in overview and os.path.basename(f) not in overview:
            problems.append(f"{f} is not listed in docs/PROJECT_OVERVIEW.md")

# 6 CLAUDE.md stays short
limit = CFG.get("claude_md_max_lines", 60)
n = len(text("CLAUDE.md").splitlines())
if n > limit:
    problems.append(f"CLAUDE.md has {n} lines, over the limit of {limit}; move detail to the standards or the guide")

if problems:
    print("Documentation check failed:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print(f"Documentation check passed ({len(prose)} documents, {checked} cited names).")
