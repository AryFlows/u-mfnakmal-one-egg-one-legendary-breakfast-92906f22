#!/usr/bin/env python3
"""Render 'One Egg Sunrise' breakfast photo-style entry (1024x1024 PNG).

Runs locally on the build VM with Pillow + NumPy. The grader never runs
this file; it only copies the committed entry.png via main.py.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

random.seed(20261206)
np.random.seed(20261206)

SS = 2
W = 1024 * SS
CX, CY = W // 2, int(W * 0.52)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def radial_layer(size, cx, cy, r, inner, outer):
    """Soft radial gradient disc as RGBA layer."""
    yy, xx = np.mgrid[0:size, 0:size]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(r, 1)
    t = np.clip(d, 0, 1)
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    for i in range(3):
        arr[..., i] = (inner[i] + (outer[i] - inner[i]) * t).astype(np.uint8)
    arr[..., 3] = np.where(d <= 1, 255, 0).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def blob_points(cx, cy, r, wobble, seed, n=90):
    rng = random.Random(seed)
    pts = []
    phase = [rng.uniform(0, math.tau) for _ in range(4)]
    amp = [rng.uniform(0.5, 1.0) for _ in range(4)]
    for i in range(n):
        a = math.tau * i / n
        w = sum(amp[k] * math.sin((k + 2) * a + phase[k]) for k in range(4))
        rr = r * (1 + wobble * w / 2.2)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.96))
    return pts


def wood_table():
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    base = np.zeros((W, W, 3), dtype=np.float32)
    warm = np.array([122, 78, 44], dtype=np.float32)
    dark = np.array([84, 50, 27], dtype=np.float32)
    light = np.array([158, 104, 58], dtype=np.float32)
    t = (yy / W * 0.55 + xx / W * 0.2)
    for i in range(3):
        base[..., i] = dark[i] + (warm[i] - dark[i]) * t
    grain = np.sin((yy * 0.11) + np.sin(xx * 0.004) * 14 + np.sin(yy * 0.013) * 6)
    grain = (grain * 0.5 + 0.5) ** 3
    for i in range(3):
        base[..., i] += (light[i] - warm[i]) * grain * 0.35
    plank = ((yy // (W // 5)) % 2) * 6
    base += plank[..., None] * 0.4
    noise = np.random.normal(0, 2.4, (W, W, 1))
    base = np.clip(base + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(base, "RGB").convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(1, 5):
        y = k * W // 5
        d.line([(0, y), (W, y)], fill=(60, 34, 16, 120), width=3 * SS)
    return img


def plate(img):
    d = ImageDraw.Draw(img, "RGBA")
    pr = int(W * 0.44)
    sq = 0.94  # slight 45-degree squash
    # soft shadow
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([CX - pr + 20 * SS, CY - pr * sq + 40 * SS, CX + pr + 20 * SS, CY + pr * sq + 40 * SS],
               fill=(30, 16, 6, 165))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24 * SS)))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([CX - pr, CY - pr * sq, CX + pr, CY + pr * sq], fill=(236, 230, 220, 255))
    d.ellipse([CX - pr, CY - pr * sq, CX + pr, CY + pr * sq], outline=(196, 186, 170, 255), width=3 * SS)
    ir = int(pr * 0.82)
    d.ellipse([CX - ir, CY - ir * sq, CX + ir, CY + ir * sq], fill=(247, 243, 235, 255))
    d.ellipse([CX - ir, CY - ir * sq, CX + ir, CY + ir * sq], outline=(214, 205, 190, 160), width=2 * SS)
    # inner well shading (bottom crescent) + rim highlight arc
    d.arc([CX - ir, CY - ir * sq, CX + ir, CY + ir * sq], start=25, end=155,
          fill=(210, 198, 178, 140), width=10 * SS)
    d.arc([CX - pr + 10 * SS, CY - pr * sq + 10 * SS, CX + pr - 10 * SS, CY + pr * sq - 10 * SS],
          start=150, end=290, fill=(255, 252, 244, 200), width=8 * SS)
    return pr


def rice_nest(img):
    r = int(W * 0.305)
    # contact shadow under the mound
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.polygon(blob_points(CX + 10 * SS, CY + 18 * SS, r, 0.10, seed=7), fill=(110, 76, 34, 130))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12 * SS)))
    # mounded base: radial gradient, darker at the rim, lit top-left
    mound = radial_layer(W, CX - r // 4, CY - r // 4, int(r * 1.35),
                         (244, 206, 122), (198, 146, 74))
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(blob_points(CX, CY, r, 0.10, seed=7), fill=255)
    img.paste(mound, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(11)
    for _ in range(6800):
        a = rng.uniform(0, math.tau)
        rr = r * math.sqrt(rng.random()) * 0.99
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.95
        tone = rng.choice([(248, 216, 138), (238, 198, 108), (250, 226, 156),
                           (222, 174, 90), (242, 206, 122), (208, 156, 76)])
        ang = rng.uniform(0, math.tau)
        ln = rng.uniform(6, 11) * SS
        d.line([(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))],
               fill=tone + (245,), width=max(2, int(3.4 * SS)))
    # mound volume: soft shadow crescent along the lower rim
    cres = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cres)
    cd.arc([CX - r, CY - r * 0.95, CX + r, CY + r * 0.95], start=15, end=165,
           fill=(150, 104, 48, 110), width=int(16 * SS))
    img.alpha_composite(cres.filter(ImageFilter.GaussianBlur(10 * SS)))
    d = ImageDraw.Draw(img, "RGBA")
    # peas, sweetcorn, carrot dice woven through the rice
    for _ in range(46):
        a = rng.uniform(0, math.tau)
        rr = r * math.sqrt(rng.random()) * 0.96
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.95
        pr_ = rng.uniform(5, 8) * SS
        d.ellipse([x - pr_, y - pr_, x + pr_, y + pr_], fill=(86, 158, 66, 255))
        d.ellipse([x - pr_ * 0.45, y - pr_ * 0.5, x, y - pr_ * 0.05], fill=(158, 214, 118, 230))
    for _ in range(40):
        a = rng.uniform(0, math.tau)
        rr = r * math.sqrt(rng.random()) * 0.96
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.95
        s = rng.uniform(4, 6.5) * SS
        d.rounded_rectangle([x - s, y - s * 0.8, x + s, y + s * 0.8], radius=2 * SS,
                            fill=rng.choice([(250, 198, 64, 255), (238, 116, 48, 255)]))
    # golden fried shallot flecks
    for _ in range(130):
        a = rng.uniform(0, math.tau)
        rr = r * math.sqrt(rng.random())
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.95
        d.ellipse([x - 3.4 * SS, y - 2 * SS, x + 3.4 * SS, y + 2 * SS],
                  fill=rng.choice([(158, 96, 38, 230), (186, 122, 50, 230)]))
    # oil glisten
    for _ in range(60):
        a = rng.uniform(0, math.tau)
        rr = r * math.sqrt(rng.random()) * 0.95
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.95
        d.ellipse([x - 4 * SS, y - 1.6 * SS, x + 4 * SS, y + 1.6 * SS], fill=(255, 246, 210, 130))


def egg(img):
    ey = CY - 8 * SS
    # soft shadow the egg casts on the rice
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.polygon(blob_points(CX + 12 * SS, ey + 20 * SS, int(W * 0.20), 0.15, seed=20),
               fill=(120, 82, 36, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14 * SS)))
    d = ImageDraw.Draw(img, "RGBA")
    # crispy golden lace: thin irregular frill, not a solid ring
    lace = blob_points(CX, ey, int(W * 0.199), 0.16, seed=23)
    d.polygon(lace, fill=(216, 152, 74, 255))
    rng = random.Random(25)
    for _ in range(90):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.188, 0.203)
        x, y = CX + rr * math.cos(a), ey + rr * math.sin(a) * 0.95
        r = rng.uniform(2.5, 5.5) * SS
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6],
                  fill=rng.choice([(196, 124, 52, 255), (230, 168, 88, 255), (178, 106, 42, 255)]))
    # white cloud with gentle volume shading
    white = blob_points(CX, ey, int(W * 0.192), 0.15, seed=23)
    d.polygon(white, fill=(252, 250, 244, 255))
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.polygon(blob_points(CX + 16 * SS, ey + 20 * SS, int(W * 0.172), 0.13, seed=24),
               fill=(224, 212, 190, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(11 * SS)))
    d = ImageDraw.Draw(img, "RGBA")
    # set-white bubbles + oil sheen (faint, never polka dots)
    for _ in range(16):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.105, 0.175)
        x, y = CX + rr * math.cos(a), ey + rr * math.sin(a) * 0.95
        r = rng.uniform(4, 9) * SS
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(255, 255, 252, 95))
    for _ in range(14):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.11, 0.18)
        x, y = CX + rr * math.cos(a), ey + rr * math.sin(a) * 0.95
        d.ellipse([x - 9 * SS, y - 3 * SS, x + 9 * SS, y + 3 * SS], fill=(255, 240, 196, 110))
    # yolk: glossy dome (the sunrise)
    yr = int(W * 0.098)
    yolk = radial_layer(W, CX - yr // 3, ey - yr // 3, yr * 1.3,
                        (255, 200, 70), (228, 114, 14))
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([CX - yr, ey - yr, CX + yr, ey + yr], fill=255)
    img.paste(yolk, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([CX - yr, ey - yr, CX + yr, ey + yr], outline=(210, 100, 12, 210), width=2 * SS)
    # one soft window specular, like light on a real yolk dome
    d.ellipse([CX - yr * 0.46, ey - yr * 0.54, CX - yr * 0.16, ey - yr * 0.26],
              fill=(255, 248, 214, 235))
    # faint warm bounce low on the dome (soft blob, never an arc)
    d.ellipse([CX - yr * 0.35, ey + yr * 0.42, CX + yr * 0.45, ey + yr * 0.78],
              fill=(255, 178, 84, 90))


def tomatoes(img):
    d = ImageDraw.Draw(img, "RGBA")
    spots = [(CX - int(W * 0.285), CY + int(W * 0.205), 52),
             (CX + int(W * 0.305), CY - int(W * 0.095), 46),
             (CX + int(W * 0.205), CY + int(W * 0.265), 42)]
    rng = random.Random(37)
    for x, y, r in spots:
        r *= SS
        d.ellipse([x - r + 5 * SS, y - r + 9 * SS, x + r + 5 * SS, y + r + 9 * SS],
                  fill=(110, 54, 26, 100))
        # blistered skin
        d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 54, 30, 255))
        # cut face: juicy flesh
        d.ellipse([x - r * 0.84, y - r * 0.84, x + r * 0.84, y + r * 0.84],
                  fill=(238, 104, 62, 255))
        d.ellipse([x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62],
                  fill=(246, 138, 88, 255))
        # seed pockets, jittered so they never look stamped
        for k in range(5):
            a = math.tau * k / 5 + rng.uniform(-0.25, 0.55)
            rad = r * rng.uniform(0.3, 0.46)
            sx, sy = x + rad * math.cos(a), y + rad * math.sin(a)
            sw, shh = r * rng.uniform(0.13, 0.2), r * rng.uniform(0.09, 0.14)
            d.ellipse([sx - sw, sy - shh, sx + sw, sy + shh], fill=(250, 176, 116, 255))
            d.ellipse([sx - 2.2 * SS, sy - 1.6 * SS, sx + 2.2 * SS, sy + 1.6 * SS],
                      fill=(252, 232, 180, 255))
        # radial flesh walls
        for k in range(5):
            a = math.tau * k / 5 + 0.9
            d.line([(x + r * 0.16 * math.cos(a), y + r * 0.16 * math.sin(a)),
                    (x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a))],
                   fill=(226, 88, 52, 160), width=2 * SS)
        d.ellipse([x - r * 0.14, y - r * 0.14, x + r * 0.14, y + r * 0.14],
                  fill=(250, 164, 104, 255))
        # char flecks + juice sheen
        for _ in range(7):
            a = rng.uniform(0, math.tau)
            cx_, cy_ = x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a)
            d.ellipse([cx_ - 3 * SS, cy_ - 2 * SS, cx_ + 3 * SS, cy_ + 2 * SS],
                      fill=(120, 32, 18, 200))
        d.ellipse([x - r * 0.5, y - r * 0.58, x - r * 0.08, y - r * 0.3],
                  fill=(255, 206, 160, 200))


def herbs_and_chili(img):
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(31)
    # chopped scallion: short green arcs and flecks, not perfect rings
    for _ in range(62):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.105, 0.29)
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.96
        r = rng.uniform(4, 7.5) * SS
        start = rng.uniform(0, 360)
        d.arc([x - r, y - r * 0.8, x + r, y + r * 0.8], start=start, end=start + rng.uniform(140, 300),
              fill=rng.choice([(58, 142, 56, 245), (74, 160, 66, 245), (44, 124, 48, 245)]),
              width=max(2, int(2.2 * SS)))
        if rng.random() < 0.65:
            d.ellipse([x - r * 0.35, y - r * 0.3, x + r * 0.35, y + r * 0.3],
                      fill=(160, 212, 128, 190))
    # extra fine herb flecks
    for _ in range(50):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.105, 0.29)
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.96
        ang = rng.uniform(0, math.tau)
        ln = rng.uniform(3, 6) * SS
        d.line([(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))],
               fill=rng.choice([(66, 148, 60, 230), (88, 170, 76, 230)]), width=2 * SS)
    # chili slices
    for _ in range(18):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.13, 0.27)
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.96
        r = rng.uniform(5, 8) * SS
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(216, 44, 32, 255))
        d.ellipse([x - r * 0.55, y - r * 0.45, x + r * 0.55, y + r * 0.45],
                  fill=(244, 120, 88, 255))
        d.ellipse([x - 1.6 * SS, y - 1.2 * SS, x + 1.6 * SS, y + 1.2 * SS],
                  fill=(250, 226, 170, 255))
    # black pepper specks (on the white and rice, never dirtying the yolk)
    for _ in range(90):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.108, 0.24)
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a) * 0.96
        d.ellipse([x - 1.4 * SS, y - 1.4 * SS, x + 1.4 * SS, y + 1.4 * SS],
                  fill=(48, 36, 26, 210))


def toast_soldiers(img):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    base_x, base_y = CX - int(W * 0.385), CY + int(W * 0.045)
    rng = random.Random(43)
    for i in range(3):
        x = base_x + i * int(W * 0.056)
        y = base_y + (i % 2) * 10 * SS
        wdt, hgt = int(W * 0.048), int(W * 0.145)
        d.rounded_rectangle([x + 6 * SS, y + 10 * SS, x + wdt + 6 * SS, y + hgt + 10 * SS],
                            radius=11 * SS, fill=(90, 52, 22, 120))
        d.rounded_rectangle([x, y, x + wdt, y + hgt], radius=11 * SS,
                            fill=(206, 144, 70, 255), outline=(150, 94, 38, 255), width=3 * SS)
        d.rounded_rectangle([x + 7 * SS, y + 7 * SS, x + wdt - 7 * SS, y + hgt - 7 * SS],
                            radius=9 * SS, fill=(250, 224, 168, 255))
        # toasted crumb texture + melted butter pool
        for _ in range(46):
            tx = rng.uniform(x + 9 * SS, x + wdt - 9 * SS)
            ty = rng.uniform(y + 9 * SS, y + hgt - 9 * SS)
            d.ellipse([tx - 2 * SS, ty - 1.4 * SS, tx + 2 * SS, ty + 1.4 * SS],
                      fill=rng.choice([(232, 190, 118, 200), (222, 170, 96, 200)]))
        d.rounded_rectangle([x + 11 * SS, y + 16 * SS, x + wdt - 17 * SS, y + hgt * 0.5],
                            radius=9 * SS, fill=(255, 242, 192, 190))
        d.ellipse([x + wdt * 0.3, y + hgt * 0.55, x + wdt * 0.75, y + hgt * 0.72],
                  fill=(255, 236, 176, 130))
    layer = layer.rotate(17, resample=Image.BICUBIC, center=(base_x + int(W * 0.06), base_y + int(W * 0.07)))
    img.alpha_composite(layer)


def coffee_cup(img):
    cx, cy = int(W * 0.118), int(W * 0.138)
    r = int(W * 0.095)
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - r + 14 * SS, cy - r + 22 * SS, cx + r + 14 * SS, cy + r + 22 * SS],
               fill=(30, 16, 6, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16 * SS)))
    d = ImageDraw.Draw(img, "RGBA")
    # saucer + cup + handle
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 235, 226, 255),
              outline=(198, 188, 172, 255), width=3 * SS)
    d.arc([cx + r * 0.62, cy - r * 0.34, cx + r * 1.28, cy + r * 0.34],
          start=300, end=60, fill=(240, 235, 226, 255), width=13 * SS)
    cr = int(r * 0.78)
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(250, 247, 240, 255),
              outline=(204, 194, 178, 255), width=3 * SS)
    d.ellipse([cx - cr + 9 * SS, cy - cr + 9 * SS, cx + cr - 9 * SS, cy + cr - 9 * SS],
              fill=(84, 48, 26, 255))
    # crema: soft marbled blobs on their own layer, blurred into the coffee
    rng = random.Random(53)
    cl = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    for _ in range(8):
        a = rng.uniform(0, math.tau)
        rr = cr * rng.uniform(0.08, 0.55)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        r = cr * rng.uniform(0.16, 0.30)
        cd.ellipse([x - r, y - r * 0.65, x + r, y + r * 0.65],
                   fill=rng.choice([(192, 136, 82, 130), (210, 160, 100, 120), (164, 110, 62, 130)]))
    img.alpha_composite(cl.filter(ImageFilter.GaussianBlur(5 * SS)))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([cx - cr * 0.5, cy - cr * 0.55, cx - cr * 0.12, cy - cr * 0.3],
              fill=(226, 182, 128, 130))


def fork(img):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    x = CX + int(W * 0.405)
    y0, y1 = CY - int(W * 0.20), CY + int(W * 0.27)
    metal = (202, 206, 212, 255)
    dark = (146, 152, 160, 255)
    d.rounded_rectangle([x + 5 * SS, y0 + 8 * SS, x + 20 * SS, y1 + 8 * SS],
                        radius=7 * SS, fill=(60, 34, 16, 100))
    # handle with brushed highlight
    d.rounded_rectangle([x, y0 + int(W * 0.085), x + 15 * SS, y1], radius=7 * SS, fill=metal)
    d.line([(x + 4 * SS, y0 + int(W * 0.11)), (x + 4 * SS, y1 - 10 * SS)],
           fill=(238, 242, 248, 255), width=3 * SS)
    d.line([(x + 11 * SS, y0 + int(W * 0.11)), (x + 11 * SS, y1 - 10 * SS)],
           fill=dark, width=2 * SS)
    # neck + four tines
    d.polygon([(x - 12 * SS, y0 + int(W * 0.075)), (x + 27 * SS, y0 + int(W * 0.075)),
               (x + 15 * SS, y0 + int(W * 0.115)), (x, y0 + int(W * 0.115))], fill=metal)
    for i in range(4):
        tx = x - 12 * SS + i * 10 * SS
        d.rounded_rectangle([tx, y0, tx + 6 * SS, y0 + int(W * 0.08)], radius=3 * SS, fill=metal)
        d.line([(tx + 2 * SS, y0 + 3 * SS), (tx + 2 * SS, y0 + int(W * 0.07))],
               fill=(240, 244, 250, 255), width=2 * SS)
    layer = layer.rotate(-14, resample=Image.BICUBIC, center=(x, (y0 + y1) // 2))
    img.alpha_composite(layer)


def steam_and_finish(img):
    st = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    rng = random.Random(41)
    for k in range(6):
        x0 = CX + (k - 2.5) * int(W * 0.05) + rng.randint(-10, 10) * SS
        pts = []
        for s in range(30):
            t = s / 29
            pts.append((x0 + math.sin(t * 5.2 + k * 1.7) * 16 * SS * t,
                        CY - int(W * 0.11) - t * int(W * 0.26)))
        sd.line(pts, fill=(255, 252, 246, 62), width=int(11 * SS))
        sd.line(pts, fill=(255, 255, 252, 42), width=int(5 * SS))
    img.alpha_composite(st.filter(ImageFilter.GaussianBlur(13 * SS)))
    # crumbs on table + plate edge
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(46):
        a = rng.uniform(0, math.tau)
        rr = W * rng.uniform(0.30, 0.46)
        x, y = CX + rr * math.cos(a), CY + rr * math.sin(a)
        r = rng.uniform(1.5, 4) * SS
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7],
                  fill=rng.choice([(216, 168, 96, 220), (196, 140, 72, 220), (232, 192, 120, 220)]))


def morning_light(img):
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.30) / W) ** 2 + ((yy - W * 0.18) / W) ** 2)
    glow = np.clip(1 - d * 1.15, 0, 1) ** 1.6
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    warm = np.array([255, 214, 140], dtype=np.float32)
    for i in range(3):
        arr[..., i] = arr[..., i] * (1 - glow * 0.22) + warm[i] * glow * 0.22
    # vignette
    dc = np.sqrt(((xx - CX) / (W * 0.72)) ** 2 + ((yy - CY) / (W * 0.72)) ** 2)
    vig = np.clip(1 - np.clip(dc - 0.55, 0, 1) ** 1.5 * 0.42, 0.55, 1)
    arr *= vig[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def main():
    img = wood_table()
    plate(img)
    coffee_cup(img)
    rice_nest(img)
    toast_soldiers(img)
    egg(img)
    tomatoes(img)
    herbs_and_chili(img)
    fork(img)
    steam_and_finish(img)
    img = morning_light(img)
    img = img.filter(ImageFilter.GaussianBlur(0.5))
    img = img.resize((1024, 1024), Image.LANCZOS)
    # fine photographic grain, kept subtle so the PNG stays compressible
    arr = np.asarray(img).astype(np.float32)
    arr += np.random.normal(0, 1.1, arr.shape)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    # palette PNG keeps the rich gradients yet stays well under the 1 MiB gate
    img = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT,
                       dither=Image.Dither.FLOYDSTEINBERG)
    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
