"""A more natural night-window logo: out-of-focus city lights, a crescent moon, misted glass, raindrops that refract
the scene behind them, and a wooden frame with grain and moonlit edges. Writes logo-options/natural-*.png."""

import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "logo-options")
S = 1600
rng = np.random.default_rng(11)


def outside(w, h):
    """The night beyond the glass, as float RGB 0..255."""
    yy = np.linspace(0, 1, h)[:, None, None]
    sky = np.array([8, 13, 32]) * (1 - yy) + np.array([30, 40, 78]) * yy ** 1.5
    img = np.ones((h, w, 1)) * sky
    # Moon with a soft halo, top right.
    cx, cy, r = w * 0.74, h * 0.22, w * 0.07
    Y, X = np.mgrid[0:h, 0:w]
    d = np.hypot(X - cx, Y - cy)
    img += (np.exp(-(d / (r * 3.2)) ** 2) * 55)[..., None] * np.array([1.0, 0.92, 0.75])
    disc = np.clip((r - d) / 2.5, 0, 1)
    bite = np.clip((r * 0.95 - np.hypot(X - (cx + r * 0.45), Y - (cy - r * 0.32))) / 2.5, 0, 1)
    moon = np.clip(disc - bite, 0, 1)[..., None]
    img = img * (1 - moon) + moon * np.array([255, 233, 186])
    # City lights near the horizon, far out of focus: soft discs with brighter rims.
    lights = Image.new("RGB", (w, h), (0, 0, 0))
    ld = ImageDraw.Draw(lights)
    for _ in range(85):
        rr = rng.uniform(w * 0.008, w * 0.03)
        x, y = rng.uniform(0, w), h * (0.62 + 0.38 * rng.beta(1.6, 1.2))
        c = [(255, 178, 96), (255, 206, 140), (255, 150, 90), (140, 175, 255), (255, 228, 180)][int(rng.choice(5, p=[.32, .28, .12, .14, .14]))]
        k = rng.uniform(0.2, 0.6)
        ld.ellipse([x - rr, y - rr, x + rr, y + rr], fill=tuple(int(v * k) for v in c))
    lights = np.asarray(lights.filter(ImageFilter.GaussianBlur(w / 160)), dtype=np.float32)
    img = img + lights
    return np.clip(img, 0, 255)


def misted(scene):
    """Seen through wet glass: softer, with patchy condensation."""
    h, w = scene.shape[:2]
    soft = np.asarray(Image.fromarray(scene.astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 320)), dtype=np.float32)
    fog = np.asarray(Image.fromarray((rng.random((h // 40, w // 40)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
                     .filter(ImageFilter.GaussianBlur(w / 30)), dtype=np.float32) / 255
    return soft * (1 - 0.12 * fog[..., None]) + np.array([90, 105, 140]) * 0.10 * fog[..., None]


def add_drop(pane, behind, x, y, rx, ry):
    """A drop is a tiny lens: the scene behind it, upside down and squeezed, a darker rim, a glint, a faint shadow."""
    h, w = pane.shape[:2]
    x0, x1 = int(max(0, x - rx - 2)), int(min(w, x + rx + 3))
    y0, y1 = int(max(0, y - ry - 2)), int(min(h, y + ry + 3))
    if x1 <= x0 or y1 <= y0:
        return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u, v = (X - x) / rx, (Y - y) / ry
    d = np.sqrt(u * u + v * v)
    inside = np.clip((1 - d) * min(rx, ry) / 1.2, 0, 1)
    if inside.max() <= 0:
        return
    # Refraction: sample a wider area, flipped through the center (what a water lens does).
    k = 4.0
    sx = np.clip(x - u * rx * k, 0, w - 1).astype(int)
    sy = np.clip(y - v * ry * k, 0, h - 1).astype(int)
    seen = behind[sy, sx] * 1.15 + 6
    rim = np.clip(1 - np.abs(d - 0.86) * 7, 0, 1)[..., None]
    seen = seen * (1 - 0.3 * rim)
    gx, gy = x - rx * 0.35, y - ry * 0.4
    glint = np.exp(-(((X - gx) / (rx * 0.2)) ** 2 + ((Y - gy) / (ry * 0.16)) ** 2))[..., None] * 230
    seen = seen + glint
    shadow = np.clip(1 - np.hypot((X - x - rx * 0.12) / (rx * 1.15), (Y - y - ry * 0.25) / (ry * 1.15)), 0, 1)[..., None] * 0.25
    region = pane[y0:y1, x0:x1]
    region *= 1 - shadow * (1 - inside[..., None])
    region[:] = region * (1 - inside[..., None]) + seen * inside[..., None]


def glass(w, h):
    scene = outside(w, h)
    pane = misted(scene)
    behind = pane.copy()
    # Many small beads, some larger drops, a few elongated ones.
    for _ in range(int(w * h / 9000)):
        r = rng.uniform(w * 0.004, w * 0.008)
        add_drop(pane, behind, rng.uniform(0, w), rng.uniform(0, h), r, r * rng.uniform(0.9, 1.1))
    for _ in range(34):
        r = rng.uniform(w * 0.014, w * 0.03)
        add_drop(pane, behind, rng.uniform(0, w), rng.uniform(0, h), r, r * rng.uniform(1.0, 1.3))
    # One drop running down, leaving a broken trail of tiny beads.
    for tx, ty0, ty1 in [(w * 0.26, h * 0.06, h * 0.40), (w * 0.62, h * 0.50, h * 0.78)]:
        for t in np.linspace(0, 1, 30):
            if rng.random() < 0.8:
                add_drop(pane, behind, tx + math.sin(t * 6) * w * 0.006, ty0 + t * (ty1 - ty0),
                         w * (0.003 + 0.005 * t), w * (0.004 + 0.007 * t))
        add_drop(pane, behind, tx, ty1 + h * 0.04, w * 0.03, w * 0.042)
    return np.clip(pane, 0, 255)


def wood(w, h):
    """Dark painted wood with a little grain."""
    grain = rng.random((h, max(4, w // 6)))
    grain = np.asarray(Image.fromarray((grain * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
                       .filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32) / 255
    streaks = (np.sin(np.linspace(0, 60, w)[None, :] + grain * 6) * 0.5 + 0.5)
    base = np.array([38, 32, 34]) + (streaks * 10 + grain * 12)[..., None]
    return base


def compose():
    img = np.zeros((S, S, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:S, 0:S] / S
    dist = np.clip(np.hypot(xx - 0.5, yy - 0.47) / 0.72, 0, 1)[..., None]
    img[:] = np.array([20, 26, 48]) * (1 - dist) + np.array([3, 4, 9]) * dist
    x0, y0, x1, y1 = int(S * .17), int(S * .15), int(S * .83), int(S * .85)
    fw = int(S * .035)  # frame width
    mw = int(S * .022) // 2 * 2  # muntin (bars) width, even
    # Moonlight spilling onto the wall around the window.
    glow = Image.new("L", (S, S), 0)
    ImageDraw.Draw(glow).rounded_rectangle([x0, y0, x1, y1], S * .03, fill=110)
    glow = np.asarray(glow.filter(ImageFilter.GaussianBlur(S / 12)), dtype=np.float32)[..., None] / 255
    img += glow * np.array([60, 80, 140])
    # Frame.
    frame = wood(x1 - x0, y1 - y0)
    img[y0:y1, x0:x1] = frame
    ix0, iy0, ix1, iy1 = x0 + fw, y0 + fw, x1 - fw, y1 - fw
    img[iy0:iy1, ix0:ix1] = glass(ix1 - ix0, iy1 - iy0)
    # Muntins (the cross).
    cx, cy = (ix0 + ix1) // 2, (iy0 + iy1) // 2
    bars = wood(x1 - x0, y1 - y0)
    img[iy0:iy1, cx - mw // 2:cx + mw // 2] = bars[:iy1 - iy0, :mw]
    img[cy - mw // 2:cy + mw // 2, ix0:ix1] = bars[:mw, :ix1 - ix0]
    # Bevels: light on edges facing the moon (top/right), shade on the others; inner shadow on the glass.
    def shade(xa, ya, xb, yb, amount):
        img[ya:yb, xa:xb] = np.clip(img[ya:yb, xa:xb] + amount, 0, 255)
    e = max(3, S // 300)
    shade(x0, y0, x1, y0 + e, np.array([70, 85, 120]))           # top outer edge (moonlit)
    shade(x1 - e, y0, x1, y1, np.array([55, 70, 110]))           # right outer edge
    shade(x0, y1 - e, x1, y1, -20)                               # bottom outer edge
    shade(ix0, iy1, ix1, iy1 + e, np.array([40, 50, 80]))        # inner sill catches light
    shade(cx - mw // 2, iy0, cx - mw // 2 + e, iy1, np.array([35, 45, 75]))
    shade(ix0, cy - mw // 2, ix1, cy - mw // 2 + e, np.array([35, 45, 75]))
    inner = np.zeros((S, S), dtype=np.float32)
    inner[iy0:iy1, ix0:ix1] = 1
    inner = np.asarray(Image.fromarray((inner * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(S / 160)), dtype=np.float32) / 255
    edge = np.clip(1 - inner, 0, 1) * (inner > 0)
    img[iy0:iy1, ix0:ix1] *= 1 - 0.0 * edge[iy0:iy1, ix0:ix1, None]
    # Round the outer corners of the frame.
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], S * .03, fill=255)
    m = np.asarray(mask, dtype=np.float32)[..., None] / 255
    backdrop = np.array([20, 26, 48]) * (1 - dist) + np.array([3, 4, 9]) * dist + glow * np.array([60, 80, 140])
    img = img * m + backdrop * (1 - m)
    # Film grain, vignette.
    img += rng.normal(0, 2.2, img.shape)
    img *= (1 - 0.25 * dist ** 2)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def main():
    os.makedirs(OUT, exist_ok=True)
    big = compose().resize((800, 800), Image.LANCZOS)
    big.save(os.path.join(OUT, "natural-800.png"))
    tile = 400
    sheet = Image.new("RGB", (tile * 2 + 200, tile + 60), (242, 242, 245))
    sheet.paste(big.resize((tile, tile), Image.LANCZOS), (20, 30))
    circ = big.resize((300, 300), Image.LANCZOS)
    m = Image.new("L", circ.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, 299, 299], fill=255)
    sheet.paste(circ, (tile + 50, 30), m)
    sheet.paste(big.resize((120, 120), Image.LANCZOS), (tile + 380, 30))
    sheet.paste(big.resize((48, 48), Image.LANCZOS), (tile + 416, 180))
    sheet.save(os.path.join(OUT, "natural-sheet.png"))
    print("ok")


if __name__ == "__main__":
    main()
