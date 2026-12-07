#!/usr/bin/env python3
"""Draws the design mocks of the screens in docs/images/screens/ from the firmware's own palette.

These are mocks with invented sample data, not photographs of the device. Colors, font sizes and
positions come from common/station.yaml and the layout rules in design 08, so a change to the look
is made there and the mocks are redrawn with:  python3 scripts/mock_screens.py
Screens drawn: main (both builds), spool (both builds), scale (the Config screen), pick slot, confirm, scan,
insert into AMS (both builds), result.
The pictures not listed (empty weight, link, write, rewrite confirmations, save blocked) are older and are not
redrawn by this script.
"""
import glob
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images" / "screens"
subs = dict(re.findall(r'^\s+([cf]_\w+):\s*"?([^"\s#]+)"?', (ROOT / "firmware/common/station.yaml").read_text(), re.M))
C = {k: "#%06X" % int(v, 16) for k, v in subs.items() if k.startswith("c_")}
F = {k: int(v.split("_")[1]) for k, v in subs.items() if k.startswith("f_")}
S = 2  # supersampling


def font(px, bold=False):
    names = ["Montserrat-%s" % ("SemiBold" if bold else "Regular"), "Inter-%s" % ("SemiBold" if bold else "Regular")]
    for n in names:
        found = glob.glob("/usr/share/fonts/**/%s.*" % n, recursive=True)
        if found:
            return ImageFont.truetype(found[0], px * S)
    return ImageFont.load_default()


class Screen:
    def __init__(self):
        self.im = Image.new("RGB", (480 * S, 320 * S), C["c_bg"])
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x, y, w, h, fill=None, outline=None, r=0, bw=1):
        self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S, fill=fill, outline=outline, width=bw * S)

    def text(self, x, y, t, role, color="c_text", anchor="la", bold=False):
        self.d.text((x * S, y * S), t, font=font(F[role], bold), fill=C[color], anchor=anchor)

    def header(self, title):
        self.rect(0, 0, 480, 40, C["c_panel"])
        self.text(6, 2, "<", "f_support")
        self.text(30, 2, title, "f_support")

    def button(self, x, w, label, color, role="f_main"):
        self.rect(x, 256, w, 56, C[color], r=14)
        self.text(x + w / 2, 284, label, role, "c_white", "mm")

    def card(self, x, y, n, title, detail, pct, rgb, fill):
        self.rect(x, y, 226, 98, C["c_panel"], C["c_btn"], 14)
        self.rect(x + 10, y + 7, 14, 14, rgb, C["c_muted"], 7)
        self.text(x + 30, y + 6, "SLOT %d" % n, "f_caption", "c_muted")
        if pct:
            self.text(x + 216, y + 4, pct, "f_support", "c_text", "ra")
        for i, line in enumerate(title):
            self.text(x + 10, y + 24 + 23 * i, line, "f_main")
        if detail:
            self.text(x + 10, y + 72, detail, "f_caption", "c_muted")
        self.rect(x + 12, y + 90, 202, 6, C["c_btn"], r=3)
        if fill:
            self.rect(x + 12, y + 90, max(4, 202 * fill // 100), 6, rgb, r=3)

    def save(self, name):
        self.im.resize((480, 320), Image.LANCZOS).save(OUT / name)


CARDS = [
    (1, ["Bambu Lab PLA", "Basic Jade White"], "AMS data: PLA, PLA Basic", "72%", "#E8EFEA", 72),
    (2, ["Polymaker PolyLite", "PETG Blue"], "AMS data: PETG, PETG HF", "40%", "#1F6FEB", 40),
    (3, ["Empty"], "", "", C["c_btn"], 0),
    (4, ["Sunlu PLA+ Matte", "Black"], "AMS data: PLA, PLA Matte", "15%", "#2A2A2A", 15),
]
POS = [(8, 46), (246, 46), (8, 150), (246, 150)]


def main(vb):
    s = Screen()
    s.rect(0, 0, 480, 40, C["c_panel"])
    s.text(14, 11, "AMS", "f_support", "c_muted")
    s.text(54, 11, "24 C  18%", "f_support")
    if vb:
        s.rect(240, 8, 1, 24, C["c_btn"])
        s.text(254, 11, "Shelf", "f_support", "c_muted")
        s.text(305, 11, "22 C  41%", "f_support")
    for (n, t, dt, p, rgb, f), (x, y) in zip(CARDS, POS):
        s.card(x, y, n, t, dt, p, rgb, f)
    s.rect(8, 256, 306 if vb else 464, 56, C["c_blue"], r=14)
    s.text(161 if vb else 240, 284, "Scan spool", "f_main", "c_white", "mm")
    if vb:
        s.rect(322, 256, 150, 56, C["c_btn"], r=14)
        s.text(397, 284, "Config", "f_main", "c_white", "mm")
    return s


def spool(vb):
    s = Screen()
    s.header("Spool #14   Bambu Lab")
    s.rect(16, 54, 96, 96, "#E8EFEA", C["c_muted"], 14)
    s.text(64, 158, "PLA", "f_caption", "c_muted", "ma")
    s.text(130, 50, "PLA Basic Jade White", "f_main")
    if vb:
        s.text(130, 82, "Gross  828 g   stable", "f_support")
        s.text(130, 109, "Empty spool  250 g (spool)", "f_support")
        s.text(130, 138, "Net 578 g", "f_value")
        s.text(130, 172, "Spoolman now 742 g", "f_caption", "c_muted")
        s.text(130, 196, "Ready to save", "f_caption", "c_warn")
        s.button(8, 104, "Zero", "c_btn")
        s.button(120, 124, "Save weight", "c_green", "f_support")
        s.button(252, 104, "Write tag", "c_btn", "f_support")
        s.button(364, 108, "Assign", "c_blue")
    else:
        s.text(130, 82, "Gross  --", "f_support")
        s.text(130, 109, "Empty spool  250 g (spool)", "f_support")
        s.text(130, 138, "742 g left", "f_value")
        s.text(130, 172, "of 1000 g, from Spoolman", "f_caption", "c_muted")
        s.button(8, 226, "Write tag", "c_btn", "f_support")
        s.button(246, 226, "Assign", "c_blue")
    return s


def scale():
    s = Screen()
    s.header("Scale")
    s.text(16, 60, "828 g   stable", "f_value")
    s.text(16, 98, "Raw 412873", "f_caption", "c_muted")
    s.d.multiline_text((16 * S, 130 * S), "Zero: nothing on the scale, tap Zero.\nCalibrate: nothing on the scale, tap Empty;\nthen put the known weight on and tap Known.",
                       font=font(F["f_support"]), fill=C["c_text"], spacing=4 * S)
    s.button(8, 148, "Zero", "c_btn")
    s.button(166, 148, "Empty", "c_btn")
    s.button(324, 148, "Known", "c_btn")
    return s


def pick():
    s = Screen()
    s.header("Assign spool #14 to which slot?")
    for (n, t, dt, p, rgb, f), (x, y) in zip(CARDS, POS):
        s.card(x, y, n, t, dt, p, rgb, f)
    return s


def confirm(vb):
    s = Screen()
    s.rect(208, 22, 64, 64, "#E8EFEA", C["c_muted"], 32, 3)
    s.text(240, 100, "Spool #14  Bambu Lab", "f_main", anchor="ma")
    s.text(240, 126, "PLA Basic Jade White", "f_main", anchor="ma")
    s.text(240, 156, "Slot 1", "f_support", "c_muted", "ma")
    s.text(240, 180, "Spoolman: 742 g left", "f_support", anchor="ma")
    if vb:
        s.text(240, 202, "On scale: 828 g", "f_support", anchor="ma")
    s.button(8, 224, "Confirm", "c_green")
    s.button(248, 224, "Cancel", "c_btn")
    return s


def scan():
    s = Screen()
    for r, col in ((90, C["c_ring2"]), (62, C["c_ring1"]), (34, C["c_blue"])):
        s.d.ellipse([(240 - r) * S, (100 - r) * S, (240 + r) * S, (100 + r) * S], outline=col, width=3 * S)
    s.rect(230, 90, 20, 20, C["c_blue"], r=10)
    s.text(240, 206, "Assigning to Slot 1", "f_main", anchor="mm")
    s.text(240, 232, "Hold a spool tag on the reader", "f_caption", "c_muted", "mm")
    s.button(128, 224, "Cancel", "c_btn")
    return s


def insert(vb):
    s = Screen()
    s.text(16, 16, "Insert into AMS slot 1", "f_main")
    body = ("Spool #14  PLA Basic Jade White\n\n"
            + ("Take the spool off the scale and insert it into slot 1." if vb else "Insert the spool into slot 1.")
            + "\nThen tap Loaded into AMS. Nothing is sent until you do.")
    s.d.multiline_text((16 * S, 54 * S), body, font=font(F["f_support"]), fill=C["c_text"], spacing=4 * S)
    if vb:
        s.text(16, 206, "Scale  828 g", "f_support", "c_muted")
    s.button(8, 224, "Cancel", "c_btn")
    s.button(248, 224, "Loaded into AMS", "c_green")
    return s


def result():
    s = Screen()
    s.text(240, 130, "Assigned to slot 1", "f_value", anchor="mm")
    s.button(128, 224, "OK", "c_blue")
    return s


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main(True).save("vb-01-main.png")
    main(False).save("reader-01-main.png")
    spool(True).save("vb-02-spool.png")
    spool(False).save("reader-02-spool.png")
    scale().save("vb-06-scale.png")
    pick().save("vb-07-pick-slot.png")
    confirm(True).save("vb-15-confirm.png")
    scan().save("vb-16-scan.png")
    insert(True).save("vb-12-load.png")
    insert(False).save("reader-04-load.png")
    result().save("vb-08-result.png")
    print("mocks written to", OUT)
