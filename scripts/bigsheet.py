"""bigsheet.py OUT.png LAST.png FACE FACE FACE FACE + IMG IMG ...   (crops as in sheet.py: IMG@x0,y0,x1,y1)
Sheet for part 2 on: the last picture large top left (panel 5), four faces in a 2x2 block beside it (panels 1-4), the rest in one strip below (6...).
Measured in one trial: with the last picture this large Kling opened on it to 2 px; small (675x384) it redrew it at 0.75-0.93 of the size."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet import load, GAP
from PIL import Image, ImageDraw, ImageFont

W, H, BW, BH = 1920, 1080, 1230, 698
out, last, *rest = sys.argv[1:]
cut = rest.index("+")
faces, strip = rest[:cut], [load(a) for a in rest[cut + 1 :]]
assert len(faces) == 4 and strip, (
    "four faces, then +, then the strip"
)  # ponytail: four faces only; other counts need their own block
S = Image.new("RGB", (W, H), (24, 24, 28))
d = ImageDraw.Draw(S)
font = ImageFont.load_default(26)
n = 0


def put(im, x, y, w, h):  # fits inside the cell, centred, numbered
    global n
    k = min(w / im.width, h / im.height)
    a, b = round(im.width * k), round(im.height * k)
    x += (w - a) // 2
    y += (h - b) // 2
    S.paste(im.resize((a, b), Image.LANCZOS), (x, y))
    n += 1
    d.rectangle((x, y, x + 34, y + 34), fill=(24, 24, 28))
    d.text((x + 17, y + 17), str(n), fill="white", font=font, anchor="mm")
    print(f"PANEL {n}: {a}x{b}")


fx = GAP * 2 + BW
fw = (W - GAP - fx - GAP) // 2
fh = (BH - GAP) // 2
for i, f in enumerate(faces):
    put(load(f), fx + (i % 2) * (fw + GAP), GAP + (i // 2) * (fh + GAP), fw, fh)
put(load(last), GAP, GAP, BW, BH)
h = min(
    H - BH - GAP * 3,
    (W - GAP * (len(strip) + 1)) / sum(i.width / i.height for i in strip),
)
x = GAP
y = BH + GAP * 2 + (H - BH - GAP * 3 - h) / 2
for im in strip:
    w = h * im.width / im.height
    put(im, round(x), round(y), round(w), round(h))
    x += w + GAP
S.save(out)
