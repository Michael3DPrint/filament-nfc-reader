#!/usr/bin/env python3
"""Layout lint for the screens (design 08, step 7).

Reads every page in firmware/common/pages/ (with the parts it includes, their vars filled in) and checks:
  1. every widget with numeric x, y, width and height lies inside its parent (the page is 480 x 320);
  2. two sibling buttons or boxes never overlap partly: they are apart, or one lies wholly inside the other.
Labels have no fixed size here, so text that runs long is not checked (see mock_screens.py for a picture).
Exits 1 with one line per problem.
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent / "firmware" / "common"
W, H = 480, 320
SUBS = {}
for k, v in re.findall(r'^  (\w+):\s*"?([^"\s#]+)"?', (ROOT / "station.yaml").read_text().split("packages:")[0], re.M):
    SUBS[k] = v


class Inc:
    def __init__(self, file, vars):
        self.file, self.vars = file, vars


def _inc(loader, node):
    if isinstance(node, yaml.ScalarNode):
        return Inc(loader.construct_scalar(node), {})
    d = loader.construct_mapping(node, deep=True)
    return Inc(d["file"], d.get("vars", {}))


class L(yaml.SafeLoader):
    pass


L.add_constructor("!include", _inc)
L.add_constructor("!lambda", lambda l, n: "")
L.add_constructor("!secret", lambda l, n: "")


def num(v, vars):
    """Resolve a number or a ${name} substitution to an int, or None."""
    if isinstance(v, str):
        m = re.fullmatch(r"\$\{(\w+)\}", v)
        if m:
            v = vars.get(m.group(1), SUBS.get(m.group(1)))
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def expand(item, base, vars):
    """Turn a list item into (kind, props, children) with includes loaded."""
    if isinstance(item, Inc):
        text = (base / item.file).read_text()
        v = {**item.vars}
        text = re.sub(r"\$\{(\w+)\}", lambda m: str(v.get(m.group(1), m.group(0))), text)
        data = yaml.load(text, Loader=L)
        (kind, props), = data.items()
        return kind, props or {}, (base / item.file).parent, v
    (kind, props), = item.items()
    return kind, props or {}, base, vars


def walk(items, base, vars, parent, where, problems):
    boxes = []
    for item in items or []:
        kind, props, b, v = expand(item, base, vars)
        x, y, w, h = (num(props.get(k), v) for k in ("x", "y", "width", "height"))
        if None not in (x, y, w, h):
            px, py, pw, ph = parent
            if x < 0 or y < 0 or x + w > pw or y + h > ph:
                problems.append(f"{where}: {kind} {props.get('id', '')} at ({x},{y}) size {w}x{h} lies outside its parent ({pw}x{ph})")
            if kind in ("button", "obj"):
                boxes.append((kind, props.get("id", ""), x, y, w, h))
            walk(props.get("widgets"), b, v, (0, 0, w, h), where, problems)
        else:
            walk(props.get("widgets"), b, v, (0, 0, parent[2], parent[3]), where, problems)
    for i, a in enumerate(boxes):
        for c in boxes[i + 1:]:
            ax, ay, aw, ah, cx, cy, cw, ch = a[2:] + c[2:]
            apart = ax + aw <= cx or cx + cw <= ax or ay + ah <= cy or cy + ch <= ay
            a_in_c = cx <= ax and cy <= ay and ax + aw <= cx + cw and ay + ah <= cy + ch
            c_in_a = ax <= cx and ay <= cy and cx + cw <= ax + aw and cy + ch <= ay + ah
            if not (apart or a_in_c or c_in_a):
                problems.append(f"{where}: {a[0]} {a[1]} and {c[0]} {c[1]} overlap partly")


problems = []
for f in sorted((ROOT / "pages").glob("*.yaml")):
    page = yaml.load(f.read_text(), Loader=L)
    walk(page.get("widgets"), f.parent, {}, (0, 0, W, H), f"pages/{f.name}", problems)
if problems:
    print("Layout check failed:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("Layout check passed.")
