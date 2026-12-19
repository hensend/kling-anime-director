"""Builds a numbered reference sheet for Kling. Free, local.
sheet.py OUT.png 1920x1080 IMG[@x0,y0,x1,y1] IMG ... + IMG ...     ("+" = new row, crop = fractions 0-1)"""

import sys
from PIL import Image, ImageDraw, ImageFont

GAP = 14


def load(arg):
    path, _, crop = arg.partition("@")
    im = Image.open(path).convert("RGB")
    if crop:
        x0, y0, x1, y1 = map(float, crop.split(","))
        assert 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, f"bad crop: {arg}"
        im = im.crop(
            (
                round(x0 * im.width),
                round(y0 * im.height),
                round(x1 * im.width),
                round(y1 * im.height),
            )
        )
    return im


def build(rows, W, H):
    """Every row fills the width, then all rows shrink together until they fit the height."""
    hs = [(W - GAP * (len(r) + 1)) / sum(i.width / i.height for i in r) for r in rows]
    k = min(1, (H - GAP * (len(rows) + 1)) / sum(hs))
    sheet = Image.new("RGB", (W, H), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(26)
    boxes, y = [], (H - k * sum(hs) - GAP * (len(rows) - 1)) / 2
    for r, h in zip(rows, hs):
        h *= k
        x = (W - sum(h * i.width / i.height for i in r) - GAP * (len(r) - 1)) / 2
        for im in r:
            w = h * im.width / im.height
            sheet.paste(
                im.resize((round(w), round(h)), Image.LANCZOS), (round(x), round(y))
            )
            boxes.append((round(x), round(y), round(x + w), round(y + h)))
            d.rectangle((x, y, x + 34, y + 34), fill=(24, 24, 28))
            d.text(
                (x + 17, y + 17), str(len(boxes)), fill="white", font=font, anchor="mm"
            )
            x += w + GAP
        y += h + GAP
    assert all(0 <= a and 0 <= b and c <= W and e <= H for a, b, c, e in boxes), boxes
    return sheet, boxes


if __name__ == "__main__":
    out, size, *args = sys.argv[1:]
    rows = [[]]
    for a in args:
        if a == "+":
            rows.append([])
        else:
            rows[-1].append(load(a))
    assert all(rows), "empty row"
    sheet, boxes = build(rows, *map(int, size.split("x")))
    sheet.save(out)
    for n, b in enumerate(boxes, 1):
        print(f"PANEL {n}: {b[2] - b[0]}x{b[3] - b[1]}")
