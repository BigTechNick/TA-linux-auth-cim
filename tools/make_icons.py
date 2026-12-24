"""Draws the add-on's icons (a terminal prompt): static/appIcon*.png."""
import os
import sys
from PIL import Image, ImageDraw

SLATE = (30, 100, 80, 255)


def draw(size, background):
    s = size * 8
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fg = (255, 255, 255, 255) if background else SLATE
    if background:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=s // 6, fill=SLATE)
    w = s // 11
    d.line([(0.24 * s, 0.30 * s), (0.46 * s, 0.50 * s), (0.24 * s, 0.70 * s)], fill=fg, width=w, joint="curve")
    d.rectangle([0.52 * s, 0.66 * s, 0.78 * s, 0.66 * s + w], fill=fg)
    return img.resize((size, size), Image.LANCZOS)


for name, size, bg in (("appIcon.png", 36, True), ("appIcon_2x.png", 72, True),
                       ("appIconAlt.png", 36, False), ("appIconAlt_2x.png", 72, False)):
    draw(size, bg).save(os.path.join(sys.argv[1], name))
