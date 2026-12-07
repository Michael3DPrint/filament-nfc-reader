#!/bin/sh
# Definition of done for this repository. Exit 0 only when every step ran and passed.
# A step that cannot run is a failure, never a pass.
set -eu
cd "$(dirname "$0")/.."

echo "== standards (docs, ledger, line limit, secrets)"
python3 -I scripts/check_standards.py
echo "== firmware patterns (shared colors, fonts, headers, buttons, screens)"
python3 -I scripts/check_patterns.py
echo "== screen layout (inside the screen, no partly overlapping buttons)"
python3 -I scripts/check_layout.py
echo "== documents: retired names, duplicate sentences, cited names, overview map"
python3 -I scripts/check_docs.py
echo "== every relative Markdown link and image resolves"
python3 -I scripts/check_links.py

echo "== guides name keys, not line numbers"
if grep -nEi '\blines? [0-9]' README.md docs/*.md docs/guides/*.md docs/builds/*.md docs/reference/*.md; then
  echo "FAIL: cite a key or a search string instead of a line number (line numbers go stale)"; exit 1
fi

echo "== every API path in the firmware is in docs/reference/API.md"
missing=0
paths=$(find firmware -name '*.yaml' ! -name 'secrets.yaml*' -exec cat {} + | grep -o '/api/v1/[A-Za-z0-9_/-]*' | sed 's:/*$::' | sort -u)
if [ -z "$paths" ]; then echo "FAIL: no /api/v1/ path found in firmware/ (the check would pass for nothing)"; exit 1; fi
for path in $paths; do
  if ! grep -qF -- "$path" docs/reference/API.md; then echo "FAIL: $path is used by the firmware but not in docs/reference/API.md"; missing=1; fi
done
[ "$missing" = 0 ] || exit 1

echo "== station logic host tests (g++)"
CXX="${CXX:-$(command -v g++ || command -v c++ || true)}"
if [ -z "$CXX" ]; then
  echo "FAIL: no C++ compiler found (install g++, or set CXX). Not run is not clean."; exit 1
fi
testbin=$(mktemp)
"$CXX" -std=c++20 -Wall -Wextra -Werror -o "$testbin" firmware/tests/station_core_test.cpp
"$testbin"
rm -f "$testbin"

echo "== every result message is in docs/guides/USING.md and every CHANGE ME key in a guide"
python3 -I - <<'PY'
import re, sys
units = open("firmware/filament-selector.yaml").read() + open("firmware/verticalbuddy.yaml").read()
yaml = units
import glob
code = units + "".join(open(f).read() for f in sorted(glob.glob("firmware/common/**/*.yaml", recursive=True))) + open("firmware/station_core.h").read()
readme = open("docs/guides/USING.md").read()
guides = open("docs/guides/SETUP.md").read() + open("docs/builds/verticalbuddy.md").read()
problems = []
starts = ("Lookup failed", "Assign failed", "Assigned to", "Unknown tag", "Weight saved", "Save failed",
          "Empty weight not saved", "Empty weight saved; brand default not saved", "Tag data not loaded",
          "This tag's ID cannot be linked", "Tag written and linked to", "Tag written, but linking failed",
          "Written", "First write failed", "Write failed twice", "A different tag was written",
          "Calibrate the scale first", "No empty spool weight", "Lighter than the")
pattern = r'"((?:' + "|".join(re.escape(s) for s in starts) + r')[^"]*)"'
for m in sorted(set(re.findall(pattern, code))):
    msg = m.split("\\n")[0].rstrip(" :")
    if msg and msg not in readme:
        problems.append(f"message '{msg}' is shown by the firmware but missing from the message table in docs/guides/USING.md")
for line in yaml.splitlines():
    if "CHANGE ME" in line:
        key = re.match(r"\s*([A-Za-z_]+):", line)
        if key and f"`{key.group(1)}`" not in guides:
            problems.append(f"CHANGE ME key '{key.group(1)}' is missing from docs/guides/SETUP.md and the VerticalBuddy guide")
if problems:
    print("\n".join("FAIL: " + p for p in problems)); sys.exit(1)
PY

echo "== secrets.yaml is not tracked"
if git ls-files --error-unmatch firmware/secrets.yaml >/dev/null 2>&1; then
  echo "FAIL: firmware/secrets.yaml is tracked"; exit 1
fi

echo "== VerticalBuddy CAD, attachments and 3MF in step (scripts/vb_sync_check.py)"
python3 scripts/vb_sync_check.py

echo "== esphome config (offline validation, dummy secrets)"
ESPHOME_CMD="${ESPHOME_BIN:-$(command -v esphome || true)}"
if [ -z "$ESPHOME_CMD" ]; then
  echo "FAIL: esphome not found (install it, or set ESPHOME_BIN). Not run is not clean."; exit 1
fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp firmware/filament-selector.yaml firmware/verticalbuddy.yaml firmware/station_core.h firmware/station.h "$tmp/"
cp -r firmware/common "$tmp/common"
cat > "$tmp/secrets.yaml" <<SEC
wifi_ssid: "dummy-network"
wifi_password: "dummy-password-123"
api_encryption_key: "$(python3 -I -c 'import base64;print(base64.b64encode(bytes(range(32))).decode())')"
ap_password: "dummy-fallback-123"
bambuddy_api_key: "dummy-key"
SEC
for unit in filament-selector verticalbuddy; do
  echo "-- $unit"
  (cd "$tmp" && "$ESPHOME_CMD" config "$unit.yaml" > /dev/null)
done
echo "All checks passed."
