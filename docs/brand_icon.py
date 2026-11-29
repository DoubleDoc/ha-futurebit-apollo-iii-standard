"""Draws the integration's brand icon: a chip with a pickaxe and a III.

An original design in FutureBit's crimson, silver and black. The pickaxe is
drawn here, not taken from FutureBit's dashboard. Run with Pillow from this
folder, then copy icon.png and icon@2x.png to custom_components/apollo_iii/brand/.
Home Assistant also uses the icon as the logo when there is no logo.png.
"""
import math

from PIL import Image, ImageDraw

S = 2048                       # drawn large, then scaled down
RED = (184, 8, 8, 255)         # FutureBit crimson (#AC0000), a touch brighter for dark themes
SILVER = (182, 182, 182, 255)  # FutureBit silver (#AFAFAF)
BODY = (16, 16, 18, 255)       # FutureBit black
B0, B1 = 384, S - 384          # chip body edges
EDGE = 64                      # crimson border width


def chip(d):
    pin_len, pin_w = 200, 120
    for c in [B0 + (B1 - B0) * f for f in (0.2, 0.4, 0.6, 0.8)]:
        for box in ((c - pin_w / 2, B0 - pin_len, c + pin_w / 2, B0 + 40),
                    (c - pin_w / 2, B1 - 40, c + pin_w / 2, B1 + pin_len),
                    (B0 - pin_len, c - pin_w / 2, B0 + 40, c + pin_w / 2),
                    (B1 - 40, c - pin_w / 2, B1 + pin_len, c + pin_w / 2)):
            d.rounded_rectangle(box, radius=36, fill=RED)
    d.rounded_rectangle((B0, B0, B1, B1), radius=170, fill=RED)
    d.rounded_rectangle((B0 + EDGE, B0 + EDGE, B1 - EDGE, B1 - EDGE), radius=120, fill=BODY)


def pickaxe(d, cx, cy, size, color, angle=-45):
    """A curved, pointed head across a straight handle."""
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a)  # along the handle, towards the head
    length, w = size * 0.95, size * 0.085
    hx0, hy0 = cx - ux * length * 0.5, cy - uy * length * 0.5
    hx1, hy1 = cx + ux * length * 0.42, cy + uy * length * 0.42
    d.line((hx0, hy0, hx1, hy1), fill=color, width=int(w * 2))
    d.ellipse((hx0 - w, hy0 - w, hx0 + w, hy0 + w), fill=color)
    radius = size * 0.62
    ox, oy = hx1 - ux * radius * 0.78, hy1 - uy * radius * 0.78
    span, n = math.radians(62), 60
    base = math.atan2(hy1 + uy * size * 0.05 - oy, hx1 + ux * size * 0.05 - ox)
    outer, inner = [], []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        th = base + t * span
        half = size * 0.095 * (1 - abs(t) ** 1.6) + size * 0.004
        outer.append((ox + (radius + half) * math.cos(th), oy + (radius + half) * math.sin(th)))
        inner.append((ox + (radius - half) * math.cos(th), oy + (radius - half) * math.sin(th)))
    d.polygon(outer + inner[::-1], fill=color)
    collar = size * 0.11
    d.ellipse((hx1 - collar, hy1 - collar, hx1 + collar, hy1 + collar), fill=color)


def roman_three(d):
    """III: three equal crimson bars in the lower right."""
    bw, step, h = 90, 135, 310
    x0 = B1 - EDGE - 140 - 3 * bw - 2 * 45
    bottom = B1 - EDGE - 130
    for i in range(3):
        x = x0 + i * step
        d.rounded_rectangle((x, bottom - h, x + bw, bottom), radius=26, fill=RED)


def main():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    chip(d)
    pickaxe(d, S / 2 - 110, S / 2 - 60, 680, SILVER)
    roman_three(d)
    for size, name in ((512, "icon@2x.png"), (256, "icon.png")):
        img.resize((size, size), Image.LANCZOS).save(name, optimize=True)


if __name__ == "__main__":
    main()
