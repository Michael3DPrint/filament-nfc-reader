#!/usr/bin/env python3
"""Pattern lint for the firmware's look and screen structure (design 08, step 7).

Checks that every screen uses the shared pieces instead of its own copy:
  1. colors and font sizes come from the substitutions in common/station.yaml, not literals;
  2. the three colors station.h repeats equal their substitutions;
  3. every page sets the current screen in on_load, with a name from station_core.h;
  4. nothing asks a page whether it is showing (is_showing); the Screen value is the one source;
  5. sub-screen headers and bottom-row buttons come from common/parts/;
  6. the Scan screen clears the reader's remembered tag when it opens (design 05, Q6).
Exits 1 with one line per problem.
"""
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "firmware"
common = root / "common"
problems = []

subs = dict(re.findall(r'^\s+(c_\w+|f_\w+):\s*"?([^"\s#]+)"?', (common / "station.yaml").read_text(), re.M))
if not subs:
    problems.append("common/station.yaml: palette and font substitutions not found")

for f in sorted(common.rglob("*.yaml")):
    if f.name == "station.yaml":
        continue
    rel = f.relative_to(root)
    for n, line in enumerate(f.read_text().splitlines(), 1):
        code = line.split("#", 1)[0]
        if re.search(r"0x[0-9A-Fa-f]{6}\b", code):
            problems.append(f"{rel}: color literal in a layout or script file, use a c_ substitution (line has {re.search(r'0x[0-9A-Fa-f]{6}', code).group(0)})")
        if re.search(r"text_font:\s*montserrat_", code):
            problems.append(f"{rel}: text_font names a size, use f_value, f_main, f_support or f_caption")
        if "is_showing" in code:
            problems.append(f"{rel}: asks a page if it is showing, use station::st().screen")

# 6: the screen that waits for a tag forgets the last one, so a tag already on the reader is read.
if "forget_last_tag" not in (common / "pages" / "scan.yaml").read_text():
    problems.append("common/pages/scan.yaml: on_load must call station::forget_last_tag (design 05, Q6)")

# station.h repeats three colors; they must match.
h = (root / "station.h").read_text()
for const, sub in (("kWhite", "c_white"), ("kBlue", "c_blue"), ("kBtn", "c_btn")):
    m = re.search(rf"constexpr uint32_t {const} = (0x[0-9A-Fa-f]+);", h)
    if not m or m.group(1).lower() != subs.get(sub, "").lower():
        problems.append(f"station.h {const} does not equal {sub} in common/station.yaml")

# Every page names its screen.
core = (root / "station_core.h").read_text()
enum = re.search(r"enum class Screen \{([^}]*)\}", core)
names = {x.strip() for x in enum.group(1).split(",")} if enum else set()
for f in sorted((common / "pages").glob("*.yaml")):
    t = f.read_text()
    m = re.search(r"station::Screen::(\w+)", t)
    if not m or m.group(1) not in names:
        problems.append(f"{f.relative_to(root)}: on_load must set station::Screen:: to a name from station_core.h")

# Headers and bottom-row buttons come from parts/.
for name in ("scale", "spool", "pick", "link", "empty"):
    if "parts/header.yaml" not in (common / "pages" / f"{name}.yaml").read_text():
        problems.append(f"pages/{name}.yaml: sub-screen header must include parts/header.yaml")
for name in ("confirm", "scan", "write", "result", "ask"):
    t = (common / "pages" / f"{name}.yaml").read_text()
    if "parts/button.yaml" not in t or re.search(r"^  - button:", t, re.M):
        problems.append(f"pages/{name}.yaml: bottom-row buttons must come from parts/button.yaml")
for name in ("main", "spool", "scale"):
    t = (common / "pages" / f"{name}.yaml").read_text()
    if "parts/button.yaml" not in t or re.search(r"^\s+y: 256\b", t, re.M):
        problems.append(f"pages/{name}.yaml: bottom-row buttons (y 256) must come from parts/button.yaml")
for name in ("main", "pick"):
    if "parts/slot_card.yaml" not in (common / "pages" / f"{name}.yaml").read_text():
        problems.append(f"pages/{name}.yaml: slot cards must come from parts/slot_card.yaml")

if problems:
    print("Pattern check failed:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("Pattern check passed.")
