"""Six Pluvia logo directions on one sheet (logo-options/sheet.png) + each at 800 px (logo-options/<n>-<name>.png)."""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "logo-options")
FONTS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "pluviaCode", "pluvia", "assets", "fonts")
S = 1600  # draw size, downsampled to 800


def font(name, size, weight):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def bg(inner, outer, center=(0.5, 0.45)):
    yy, xx = np.mgrid[0:S, 0:S] / S
    d = np.clip(np.hypot(xx - center[0], yy - center[1]) / 0.75, 0, 1)[..., None]
    return Image.fromarray((np.array(inner) * (1 - d) + np.array(outer) * d).astype(np.uint8)).convert("RGBA")


def layer():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def drop(cx, cy, a, m=1.6, n=300):
    return [(cx + a * 0.78 * math.sin(t) * math.sin(t / 2) ** m, cy - a * math.cos(t))
            for t in (2 * math.pi * i / n for i in range(n))]


def glow(img, shape_fn, color, blur):
    m = Image.new("L", (S, S), 0)
    shape_fn(ImageDraw.Draw(m))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (S, S), c) for c in color] + [m]))


# 1. Moon & rain: a crescent moon with soft drops falling past it. Sleep + rain in one picture.
def moon_rain():
    img = bg((26, 34, 70), (6, 8, 20))
    def crescent(d, on=255):
        d.ellipse([S*.24, S*.22, S*.66, S*.64], fill=on)
        d.ellipse([S*.36, S*.16, S*.78, S*.58], fill=0)
    glow(img, lambda d: crescent(d, 140), (255, 225, 170), S/22)
    moon = layer()
    d = ImageDraw.Draw(moon)
    d.ellipse([S*.24, S*.22, S*.66, S*.64], fill=(255, 226, 168, 255))
    d.ellipse([S*.36, S*.16, S*.78, S*.58], fill=(0, 0, 0, 0))
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([S*.24, S*.22, S*.66, S*.64], fill=255)
    md.ellipse([S*.36, S*.16, S*.78, S*.58], fill=0)
    moon.putalpha(mask)
    img.alpha_composite(moon)
    d = ImageDraw.Draw(img)
    for x, y, a in [(.66, .5, .07), (.78, .64, .055), (.56, .74, .06), (.42, .82, .045), (.74, .82, .04)]:
        d.polygon(drop(S*x, S*y, S*a), fill=(160, 196, 255, 255))
    return img


# 2. Rainy window: a warm-lit pane with beads and one drop running down. Cozy, matches the videos.
def window():
    img = bg((20, 26, 44), (5, 7, 14))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = S*.2, S*.18, S*.8, S*.82
    glow(img, lambda g: g.rounded_rectangle([x0, y0, x1, y1], S*.06, fill=150), (255, 180, 100), S/14)
    pane = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    yy = np.linspace(0, 1, S)[:, None, None]
    grad = (np.array([255, 196, 120]) * (1 - yy) + np.array([180, 100, 70]) * yy) * np.ones((1, S, 1))
    pane = Image.fromarray(grad.astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], S*.06, fill=255)
    pane.putalpha(m)
    img.alpha_composite(pane)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], S*.06, outline=(40, 28, 24, 255), width=int(S*.025))
    d.line([(S*.5, y0), (S*.5, y1)], fill=(40, 28, 24, 255), width=int(S*.022))
    d.line([(x0, S*.5), (x1, S*.5)], fill=(40, 28, 24, 255), width=int(S*.022))
    rng = np.random.default_rng(3)
    for _ in range(26):
        x, y, r = rng.uniform(x0+S*.04, x1-S*.04), rng.uniform(y0+S*.04, y1-S*.04), rng.uniform(S*.008, S*.02)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 240, 220, 200))
    d.line([(S*.34, S*.27), (S*.345, S*.44)], fill=(255, 238, 215, 170), width=int(S*.012))
    d.polygon(drop(S*.345, S*.46, S*.03), fill=(255, 245, 230, 255))
    return img


# 3. Monogram: a serif P whose bowl holds a drop. Simple, brand-like, works tiny.
def monogram():
    img = bg((18, 30, 58), (5, 8, 18))
    d = ImageDraw.Draw(img)
    f = font("CormorantGaramond.ttf", int(S*.78), 600)
    box = d.textbbox((0, 0), "P", font=f)
    w, h = box[2]-box[0], box[3]-box[1]
    d.text(((S-w)/2 - box[0] - S*.02, (S-h)/2 - box[1]), "P", font=f, fill=(236, 241, 252, 255))
    d.polygon(drop(S*.545, S*.385, S*.05), fill=(130, 175, 255, 255))
    return img


# 4. Cloud: a soft rounded cloud with three rain lines, line-art, calm blue gradient tile.
def cloud():
    img = bg((70, 110, 200), (24, 40, 92), center=(0.3, 0.2))
    c = layer()
    d = ImageDraw.Draw(c)
    white = (245, 248, 255, 255)
    for cx, cy, r in [(.36, .47, .12), (.5, .38, .16), (.65, .47, .11)]:
        d.ellipse([S*(cx-r), S*(cy-r), S*(cx+r), S*(cy+r)], fill=white)
    d.rounded_rectangle([S*.24, S*.44, S*.76, S*.59], S*.075, fill=white)
    img.alpha_composite(c)
    d = ImageDraw.Draw(img)
    for x in (.38, .5, .62):
        d.line([(S*x, S*.67), (S*(x-.025), S*.79)], fill=white, width=int(S*.04))
        d.ellipse([S*(x-.02), S*.67-S*.02, S*(x+.02), S*.67+S*.02], fill=white)
        d.ellipse([S*(x-.045), S*.79-S*.02, S*(x-.005), S*.79+S*.02], fill=white)
    return img


# 5. Ripples from above: one drop hitting still dark water, rings spreading. Minimal and hypnotic.
def ripples():
    img = bg((12, 40, 56), (3, 10, 16))
    rip = layer()
    d = ImageDraw.Draw(rip)
    for k, (r, a) in enumerate([(.07, 255), (.15, 200), (.24, 140), (.33, 85), (.42, 40)]):
        d.ellipse([S*(.5-r), S*(.5-r), S*(.5+r), S*(.5+r)], outline=(150, 235, 230, a), width=int(S*(.022 - k*.003)))
    img.alpha_composite(rip.filter(ImageFilter.GaussianBlur(S/600)))
    ImageDraw.Draw(img).ellipse([S*.48, S*.48, S*.52, S*.52], fill=(220, 255, 250, 255))
    return img


# 6. Wordmark: "pluvia" in a light serif, the i's dot is a raindrop. For banner and avatar.
def wordmark():
    img = bg((22, 26, 40), (8, 9, 14))
    d = ImageDraw.Draw(img)
    f = font("CormorantGaramond.ttf", int(S*.27), 500)
    text = "pluvıa"  # dotless i: the drop is the dot
    box = d.textbbox((0, 0), text, font=f)
    w, h = box[2]-box[0], box[3]-box[1]
    x, y = (S-w)/2 - box[0], (S-h)/2 - box[1] - S*.02
    d.text((x, y), text, font=f, fill=(236, 240, 250, 255))
    ibox = d.textbbox((x + d.textlength("pluv", font=f), y), "ı", font=f)
    ix = (ibox[0] + ibox[2]) / 2
    d.polygon(drop(ix, ibox[1] - S*.055, S*.032), fill=(130, 175, 255, 255))
    return img


OPTIONS = [("moon-rain", moon_rain), ("window", window), ("monogram", monogram), ("cloud", cloud),
           ("ripples", ripples), ("wordmark", wordmark)]


def main():
    os.makedirs(OUT, exist_ok=True)
    tile = 380
    sheet = Image.new("RGB", (3 * (tile * 2 + 80) , 2 * (tile + 120)), (242, 242, 245))
    d = ImageDraw.Draw(sheet)
    label = font("Montserrat.ttf", 30, 700)
    for i, (name, fn) in enumerate(OPTIONS):
        big = fn().resize((800, 800), Image.LANCZOS).convert("RGB")
        big.save(os.path.join(OUT, f"{i+1}-{name}.png"))
        col, row = i % 3, i // 3
        x, y = col * (tile * 2 + 80) + 30, row * (tile + 120) + 70
        d.text((x, y - 50), f"{i+1}. {name}", font=label, fill=(30, 30, 40))
        sq = big.resize((tile, tile), Image.LANCZOS)
        sheet.paste(sq, (x, y))
        circ = big.resize((tile * 3 // 4, tile * 3 // 4), Image.LANCZOS)
        m = Image.new("L", circ.size, 0)
        ImageDraw.Draw(m).ellipse([0, 0, circ.size[0] - 1, circ.size[1] - 1], fill=255)
        sheet.paste(circ, (x + tile + 20, y), m)
        small = big.resize((48, 48), Image.LANCZOS)
        sheet.paste(small, (x + tile + 20, y + tile * 3 // 4 + 20))
    sheet.save(os.path.join(OUT, "sheet.png"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
