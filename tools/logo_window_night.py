"""Night versions of the window logo (logo-options/window-night-*.png + window-night-sheet.png)."""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_options import OUT, S, bg, drop  # noqa: E402

FRAME = (58, 70, 108, 255)
RIM = (120, 140, 200, 255)


def night_window(moon=False, seed=3):
    img = bg((16, 22, 42), (3, 5, 11))
    x0, y0, x1, y1 = S*.2, S*.18, S*.8, S*.82
    rad = S*.06
    # Faint cool glow around the frame, like moonlight on the wall.
    g = Image.new("L", (S, S), 0)
    ImageDraw.Draw(g).rounded_rectangle([x0, y0, x1, y1], rad, fill=90)
    g = g.filter(ImageFilter.GaussianBlur(S/14))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (S, S), c) for c in (90, 130, 220)] + [g]))
    # The night outside: deep navy sky, a little lighter near the horizon.
    yy = np.linspace(0, 1, S)[:, None, None]
    sky = (np.array([10, 16, 40]) * (1 - yy) + np.array([34, 44, 86]) * yy) * np.ones((1, S, 1))
    pane = Image.fromarray(sky.astype(np.uint8)).convert("RGBA")
    # Far-off city lights, out of focus behind the wet glass.
    lights = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lights)
    rng = np.random.default_rng(seed)
    for _ in range(55):
        r = rng.uniform(S*.009, S*.024)
        x, y = rng.uniform(x0, x1), rng.uniform(S*.6, y1)
        c = [(255, 196, 120), (255, 220, 160), (140, 180, 255)][int(rng.integers(3))]
        d.ellipse([x-r, y-r, x+r, y+r], fill=c + (int(rng.uniform(120, 230)),))
    pane.alpha_composite(lights.filter(ImageFilter.GaussianBlur(S/250)))
    if moon:
        m = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        md = ImageDraw.Draw(m)
        cx, cy, r = S*.67, S*.31, S*.065
        glow = Image.new("L", (S, S), 0)
        ImageDraw.Draw(glow).ellipse([cx-r*1.8, cy-r*1.8, cx+r*1.8, cy+r*1.8], fill=70)
        pane.alpha_composite(Image.merge("RGBA", [Image.new("L", (S, S), c) for c in (255, 230, 180)]
                                         + [glow.filter(ImageFilter.GaussianBlur(S/40))]))
        md.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255, 230, 175, 255))
        md.ellipse([cx-r*0.55, cy-r*1.15, cx+r*1.35, cy+r*0.75], fill=(0, 0, 0, 0))
        mask = Image.new("L", (S, S), 0)
        mm = ImageDraw.Draw(mask)
        mm.ellipse([cx-r, cy-r, cx+r, cy+r], fill=255)
        mm.ellipse([cx-r*0.55, cy-r*1.15, cx+r*1.35, cy+r*0.75], fill=0)
        m.putalpha(mask)
        pane.alpha_composite(m)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], rad, fill=255)
    pane.putalpha(mask)
    img.alpha_composite(pane)
    # Raindrops on the glass: cool highlights, a few bigger beads, one running drop with its trail.
    beads = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(beads)
    rng = np.random.default_rng(seed + 1)
    for _ in range(34):
        x, y = rng.uniform(x0+S*.04, x1-S*.04), rng.uniform(y0+S*.04, y1-S*.04)
        r = rng.choice([rng.uniform(S*.006, S*.012), rng.uniform(S*.014, S*.022)], p=[0.7, 0.3])
        d.ellipse([x-r, y-r, x+r, y+r], fill=(200, 220, 255, 150))
        d.ellipse([x-r*0.45, y-r*0.6, x-r*0.05, y-r*0.2], fill=(255, 255, 255, 220))
    for k in range(24):  # the trail thins out above the running drop
        t = k / 23
        yy0 = S*.27 + t * S*.17
        w = S*.003 + t * S*.006
        d.ellipse([S*.343 - w, yy0 - w, S*.343 + w, yy0 + w], fill=(190, 212, 255, int(60 + 90 * t)))
    d.polygon(drop(S*.345, S*.47, S*.03, m=1.2), fill=(210, 226, 255, 240))
    d.ellipse([S*.333, S*.468, S*.343, S*.482], fill=(255, 255, 255, 230))
    beads.putalpha(Image.fromarray(np.minimum(np.asarray(beads.getchannel("A")), np.asarray(mask))))
    img.alpha_composite(beads)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 - S*.004, y0 - S*.004, x1 + S*.004, y1 + S*.004], rad + S*.004, outline=RIM, width=int(S*.006))
    d.rounded_rectangle([x0, y0, x1, y1], rad, outline=FRAME, width=int(S*.026))
    d.line([(S*.5, y0), (S*.5, y1)], fill=FRAME, width=int(S*.022))
    d.line([(x0, S*.5), (x1, S*.5)], fill=FRAME, width=int(S*.022))
    return img


def main():
    variants = [("window-night", night_window(False)), ("window-night-moon", night_window(True))]
    tile = 380
    sheet = Image.new("RGB", (2 * (tile * 2 + 80), tile + 80), (242, 242, 245))
    for i, (name, im) in enumerate(variants):
        big = im.resize((800, 800), Image.LANCZOS).convert("RGB")
        big.save(os.path.join(OUT, f"{name}.png"))
        x, y = i * (tile * 2 + 80) + 30, 40
        sheet.paste(big.resize((tile, tile), Image.LANCZOS), (x, y))
        circ = big.resize((tile * 3 // 4, tile * 3 // 4), Image.LANCZOS)
        m = Image.new("L", circ.size, 0)
        ImageDraw.Draw(m).ellipse([0, 0, circ.size[0] - 1, circ.size[1] - 1], fill=255)
        sheet.paste(circ, (x + tile + 20, y), m)
        sheet.paste(big.resize((48, 48), Image.LANCZOS), (x + tile + 20, y + tile * 3 // 4 + 20))
    sheet.save(os.path.join(OUT, "window-night-sheet.png"))
    print("ok")


if __name__ == "__main__":
    main()
