"""Pluvia brand assets, drawn in code (re-run to regenerate):

    python3 tools/make_brand.py <fonts dir>     # pluviaCode/pluvia/assets/fonts (Montserrat, Cormorant Garamond; OFL)

The icon is the natural night window from tools/logo_natural.py (logo-options/natural-800.png; run that first).
logo.png (120, Google OAuth consent screen), logo-480.png (site), logo-800.png (YouTube profile picture),
logo-mark.png (150, YouTube video watermark), banner.png (2560x1440 YouTube channel art).
"""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NIGHT_IN, NIGHT_OUT = np.array([30, 46, 82]), np.array([6, 9, 18])
DROP_TOP, DROP_BOTTOM = np.array([226, 238, 255]), np.array([104, 150, 236])


def radial(size, inner, outer, center=(0.5, 0.42)):
    yy, xx = np.mgrid[0:size, 0:size] / size
    d = np.clip(np.hypot(xx - center[0], yy - center[1]) / 0.75, 0, 1) ** 1.2
    return Image.fromarray((inner * (1 - d[..., None]) + outer * d[..., None]).astype(np.uint8))


def drop_polygon(cx, cy, a, m=1.6, n=400):
    """Classic teardrop: x = a sin t sin^m(t/2), y = -a cos t (tip up)."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = a * 0.78 * math.sin(t) * math.sin(t / 2) ** m
        y = -a * math.cos(t)
        pts.append((cx + x, cy + y))
    return pts


def mark(size, background=True):
    s = size * 4  # supersample
    img = radial(s, NIGHT_IN, NIGHT_OUT).convert("RGBA") if background else Image.new("RGBA", (s, s), (0, 0, 0, 0))
    cx, cy, a = s * 0.5, s * 0.44, s * 0.27
    # Ripples where the drop will land.
    rip = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(rip)
    for k, (rx, ry, alpha) in enumerate([(0.15, 0.034, 160), (0.23, 0.051, 105), (0.31, 0.068, 60)]):
        y0 = s * 0.78
        d.ellipse([cx - s * rx, y0 - s * ry, cx + s * rx, y0 + s * ry], outline=(150, 190, 255, alpha), width=max(2, s // 120))
    img.alpha_composite(rip.filter(ImageFilter.GaussianBlur(s / 500)))
    # Glow behind the drop.
    glow = Image.new("L", (s, s), 0)
    ImageDraw.Draw(glow).polygon(drop_polygon(cx, cy, a * 1.08), fill=110)
    glow = glow.filter(ImageFilter.GaussianBlur(s / 18))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (s, s), 120), Image.new("L", (s, s), 165), Image.new("L", (s, s), 255), glow]))
    # The drop: vertical gradient through a teardrop mask.
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).polygon(drop_polygon(cx, cy, a), fill=255)
    y = np.linspace(0, 1, s)[:, None, None]
    top, bottom = cy - a, cy + a
    t = np.clip((y * s - top) / (bottom - top), 0, 1)
    grad = (DROP_TOP * (1 - t) + DROP_BOTTOM * t) * np.ones((1, s, 1))
    fill = Image.fromarray(grad.astype(np.uint8)).convert("RGBA")
    fill.putalpha(mask)
    img.alpha_composite(fill)
    # Highlight: a soft crescent on the upper left of the drop's belly.
    hi = Image.new("L", (s, s), 0)
    ImageDraw.Draw(hi).ellipse([cx - a * 0.48, cy + a * 0.02, cx - a * 0.18, cy + a * 0.62], fill=170)
    hi = Image.composite(hi.filter(ImageFilter.GaussianBlur(s / 90)), Image.new("L", (s, s), 0), mask)
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (s, s), 255)] * 3 + [hi]))
    return img.resize((size, size), Image.LANCZOS)


def font(fonts, name, size, weight):
    f = ImageFont.truetype(os.path.join(fonts, name), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def banner(fonts):
    w, h = 2560, 1440
    yy = np.linspace(0, 1, h)[:, None, None]
    xx = np.linspace(0, 1, w)[None, :, None]
    d = np.clip(np.hypot((xx - 0.5) * 1.6, yy - 0.5) / 0.9, 0, 1)
    img = Image.fromarray((NIGHT_IN * (1 - d) + NIGHT_OUT * d).astype(np.uint8)).convert("RGBA")
    rng = np.random.default_rng(7)
    rain = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(rain)
    for _ in range(900):
        x, y, L = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(30, 110)
        dr.line([(x, y), (x + 0.12 * L, y + L)], fill=int(rng.uniform(25, 70)), width=2)
    rain = rain.filter(ImageFilter.GaussianBlur(1.2))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (w, h), 190), Image.new("L", (w, h), 210), Image.new("L", (w, h), 255), rain]))
    # Everything that matters inside YouTube's safe area (1546x423, centered).
    icon = Image.open(os.path.join(OUT, "logo-options", "natural-800.png")).convert("RGBA").resize((300, 300), Image.LANCZOS)
    rounded = Image.new("L", (300, 300), 0)
    ImageDraw.Draw(rounded).rounded_rectangle([0, 0, 299, 299], 54, fill=255)
    logo = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    logo.paste(icon, (0, 0), rounded)
    title = font(fonts, "CormorantGaramond.ttf", 200, 600)
    tag = font(fonts, "Montserrat.ttf", 54, 500)
    draw = ImageDraw.Draw(img)
    tw = draw.textlength("Pluvia", font=title)
    gap = 56
    total = 300 + gap + tw
    x0 = (w - total) / 2
    img.alpha_composite(logo, (int(x0), int(h / 2 - 190)))
    draw.text((x0 + 300 + gap, h / 2 - 175), "Pluvia", font=title, fill=(236, 241, 252))
    line = "Rain for sleep, study & calm"
    draw.text(((w - draw.textlength(line, font=tag)) / 2, h / 2 + 140), line, font=tag, fill=(150, 190, 255))
    return img.convert("RGB")


def main():
    fonts = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "..", "pluviaCode", "pluvia", "assets", "fonts")
    big = Image.open(os.path.join(OUT, "logo-options", "natural-800.png")).convert("RGB")
    big.save(os.path.join(OUT, "logo-800.png"))
    big.resize((480, 480), Image.LANCZOS).save(os.path.join(OUT, "logo-480.png"))
    big.resize((120, 120), Image.LANCZOS).save(os.path.join(OUT, "logo.png"))
    big.resize((150, 150), Image.LANCZOS).save(os.path.join(OUT, "logo-mark.png"))
    banner(fonts).save(os.path.join(OUT, "banner.png"), optimize=True)
    print("wrote logo.png logo-480.png logo-800.png logo-mark.png banner.png")


if __name__ == "__main__":
    main()
