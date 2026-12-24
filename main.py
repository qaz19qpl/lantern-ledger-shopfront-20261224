#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""THE LANTERN LEDGER - a shopfront that is itself a giant hand-lit lantern.

Draws a 600x800 portrait PNG with Pillow: a bulging glass lantern building
with a capped roof and carry handle, standing on a sidewalk at dusk.
The shop sells hand-lit lanterns that keep a tiny ledger of every wish
whispered into their flame, so the windows show small lanterns, an open
ledger and a quill.
"""

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersample factor, downscaled at the end
W, H = 600 * S, 800 * S

FONT_DIR = Path(__file__).resolve().parent / "fonts"
SERIF_B = FONT_DIR / "DejaVuSerif-Bold.ttf"
SERIF = FONT_DIR / "DejaVuSerif.ttf"
SANS_B = FONT_DIR / "DejaVuSans-Bold.ttf"
SANS = FONT_DIR / "DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(str(path), int(size * S))
    except OSError:
        try:
            return ImageFont.load_default(size=int(size * S))
        except TypeError:
            return ImageFont.load_default()


def pt(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, top, bottom, y0=0, y1=800):
    """Paint a vertical gradient band onto img (600x800 coordinate space)."""
    d = ImageDraw.Draw(img)
    steps = max(1, int((y1 - y0) * S))
    for i in range(steps):
        t = i / max(1, steps - 1)
        y = (y0 + (y1 - y0) * i / steps) * S
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, t), width=2)


def glow(base, cx, cy, r, color, alpha=110):
    """Soft radial glow composited onto base."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(28 * S))
    base.alpha_composite(layer)


def centered(d, cx, cy, text, fnt, fill, stroke=0, stroke_fill=None):
    d.text(pt(cx, cy), text, font=fnt, fill=fill, anchor="mm",
           stroke_width=int(stroke * S), stroke_fill=stroke_fill)


def small_lantern(d, cx, cy, w, h, body, cap=(38, 34, 52), flame=(255, 236, 170)):
    """A little hanging lantern centred at (cx, cy)."""
    # string
    d.line([pt(cx, cy - h / 2 - 16), pt(cx, cy - h / 2)], fill=(30, 28, 44), width=2 * S)
    # cap and base
    d.polygon([pt(cx - w * 0.34, cy - h / 2), pt(cx + w * 0.34, cy - h / 2),
               pt(cx + w * 0.20, cy - h / 2 - 9), pt(cx - w * 0.20, cy - h / 2 - 9)],
              fill=cap)
    d.polygon([pt(cx - w * 0.30, cy + h / 2), pt(cx + w * 0.30, cy + h / 2),
               pt(cx + w * 0.20, cy + h / 2 + 7), pt(cx - w * 0.20, cy + h / 2 + 7)],
              fill=cap)
    # bulging glass body
    pts = []
    for i in range(25):
        t = i / 24
        y = cy - h / 2 + h * t
        half = w / 2 * (0.72 + 0.28 * math.sin(math.pi * t))
        pts.append(pt(cx - half, y))
    for i in range(24, -1, -1):
        t = i / 24
        y = cy - h / 2 + h * t
        half = w / 2 * (0.72 + 0.28 * math.sin(math.pi * t))
        pts.append(pt(cx + half, y))
    d.polygon(pts, fill=body, outline=(52, 36, 30), width=2 * S)
    # ribs
    for f in (-0.55, 0.0, 0.55):
        rib = []
        for i in range(13):
            t = i / 12
            y = cy - h / 2 + h * t
            half = w / 2 * (0.72 + 0.28 * math.sin(math.pi * t))
            rib.append(pt(cx + f * half, y))
        d.line(rib, fill=(90, 52, 34), width=max(1, S))
    # flame
    d.ellipse(box(cx - w * 0.13, cy - h * 0.20, cx + w * 0.13, cy + h * 0.22), fill=flame)
    d.ellipse(box(cx - w * 0.06, cy - h * 0.05, cx + w * 0.06, cy + h * 0.16),
              fill=(255, 255, 240))


def open_ledger(d, cx, cy, w, cover=(122, 44, 54)):
    """An open ledger book with ruled wish-lines, centred at (cx, cy)."""
    h = w * 0.62
    d.rounded_rectangle(box(cx - w / 2 - 5, cy - h / 2 - 4, cx + w / 2 + 5, cy + h / 2 + 6),
                        radius=6 * S, fill=cover, outline=(70, 26, 34), width=2 * S)
    # two pages
    d.polygon([pt(cx - w / 2, cy - h / 2 + 4), pt(cx, cy - h / 2 - 3),
               pt(cx, cy + h / 2), pt(cx - w / 2, cy + h / 2 - 5)], fill=(250, 240, 214))
    d.polygon([pt(cx + w / 2, cy - h / 2 + 4), pt(cx, cy - h / 2 - 3),
               pt(cx, cy + h / 2), pt(cx + w / 2, cy + h / 2 - 5)], fill=(244, 230, 198))
    d.line([pt(cx, cy - h / 2 - 3), pt(cx, cy + h / 2)], fill=(180, 150, 105), width=2 * S)
    rng = random.Random(32)
    for side in (-1, 1):
        for row in range(4):
            y = cy - h / 2 + 12 + row * (h - 20) / 4
            x0 = cx + side * 8
            x1 = cx + side * (w / 2 - 10 - rng.uniform(0, 14))
            wave = [(x0 + (x1 - x0) * i / 8, y + math.sin(i * 1.7 + row) * 1.6)
                    for i in range(9)]
            d.line([pt(x, yy) for x, yy in wave], fill=(96, 84, 120), width=max(1, S))


def quill(d, x, y, length=64, angle=-0.7):
    """A white feather quill with its nib at (x, y)."""
    dx, dy = math.sin(angle), -math.cos(angle)
    px, py = math.cos(angle), math.sin(angle)
    tip = (x + dx * length, y + dy * length)
    pts = []
    for i in range(15):
        t = i / 14
        wdt = 13 * math.sin(math.pi * min(1.0, t * 1.15)) * (1 - t * 0.35)
        pts.append(pt(x + dx * length * t + px * wdt, y + dy * length * t + py * wdt))
    for i in range(14, -1, -1):
        t = i / 14
        wdt = 9 * math.sin(math.pi * min(1.0, t * 1.15)) * (1 - t * 0.35)
        pts.append(pt(x + dx * length * t - px * wdt, y + dy * length * t - py * wdt))
    d.polygon(pts, fill=(252, 250, 244), outline=(190, 178, 160), width=max(1, S))
    d.line([pt(x, y), pt(*tip)], fill=(170, 150, 120), width=2 * S)
    for t in (0.3, 0.5, 0.7):
        bx, by = x + dx * length * t, y + dy * length * t
        d.line([pt(bx, by), pt(bx + px * 10, by + py * 10 - 6)],
               fill=(205, 195, 178), width=max(1, S))


def draw_background(img):
    vgrad(img, (24, 28, 72), (112, 62, 96), 0, 470)
    vgrad(img, (112, 62, 96), (238, 140, 84), 470, 640)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(7)
    for _ in range(110):
        x, y = rng.uniform(6, 594), rng.uniform(6, 380)
        r = rng.uniform(0.8, 2.2)
        a = int(rng.uniform(90, 230) * max(0.15, 1 - y / 420))
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 244, 205, a))
    # crescent moon, top left, clear of the handle
    crescent = []
    for i in range(25):
        a = math.radians(-115 + 230 * i / 24)
        crescent.append(pt(66 + 29 * math.cos(a), 63 + 29 * math.sin(a)))
    for i in range(24, -1, -1):
        a = math.radians(-115 + 230 * i / 24)
        crescent.append(pt(80 + 24 * math.cos(a), 58 + 24 * math.sin(a)))
    d.polygon(crescent, fill=(252, 238, 190))
    # distant rooftops either side
    for base_x, flip in ((0, 1), (600, -1)):
        houses = [(0, 470, 74, 640), (58, 520, 52, 640), (96, 560, 40, 640)]
        for hx, top, hw, bot in houses:
            x0 = base_x + flip * hx
            x1 = base_x + flip * (hx + hw)
            lo, hi = min(x0, x1), max(x0, x1)
            d.rectangle(box(lo, top + 26, hi, bot), fill=(40, 36, 74))
            d.polygon([pt(lo - 4, top + 28), pt(hi + 4, top + 28),
                       pt((lo + hi) / 2, top)], fill=(30, 27, 60))
            for wy in range(int(top) + 48, 620, 34):
                for wx in (lo + 12, lo + hw - 24):
                    if rng.random() < 0.72:
                        d.rectangle(box(wx, wy, wx + 11, wy + 15), fill=(255, 196, 96, 235))
    # bunting of wish-notes strung across the street
    for (x0, y0, x1, y1, sag) in ((16, 150, 168, 205, 34), (432, 205, 584, 150, 34)):
        wire = []
        for i in range(31):
            t = i / 30
            wire.append(pt(x0 + (x1 - x0) * t,
                           y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)))
        d.line(wire, fill=(24, 22, 44), width=2 * S)
        cols = [(244, 114, 96), (250, 196, 92), (96, 200, 188),
                (150, 140, 235), (246, 150, 190)]
        for i in range(1, 7):
            t = i / 7
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            d.polygon([pt(x - 9, y), pt(x + 9, y), pt(x, y + 22)], fill=cols[i % len(cols)])


def body_half(t):
    """Half-width of the lantern body; t=0 top, t=1 bottom."""
    return 128 + 72 * math.sin(math.pi * (0.12 + 0.80 * t)) ** 1.15


BODY_TOP, BODY_BOT, CX = 238, 668, 300


def body_outline():
    pts = []
    for i in range(41):
        t = i / 40
        pts.append(pt(CX - body_half(t), BODY_TOP + (BODY_BOT - BODY_TOP) * t))
    for i in range(40, -1, -1):
        t = i / 40
        pts.append(pt(CX + body_half(t), BODY_TOP + (BODY_BOT - BODY_TOP) * t))
    return pts


def draw_body(img):
    glow(img, CX, 470, 300, (255, 176, 80), 96)
    # warm glass: vertical gradient clipped to the bulging outline
    glass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vgrad(glass, (255, 214, 130), (246, 138, 62), BODY_TOP, BODY_BOT)
    # brighter heart where the great flame sits
    glow(glass, CX, 470, 185, (255, 244, 190), 150)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(body_outline(), fill=255)
    img.paste(glass, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # glass panes: horizontal bands following the bulge
    for t in (0.16, 0.34, 0.52, 0.70, 0.86):
        y = BODY_TOP + (BODY_BOT - BODY_TOP) * t
        half = body_half(t)
        arc = [pt(CX - half + 2 * half * i / 24,
                  y + 13 * math.sin(math.pi * i / 24)) for i in range(25)]
        d.line(arc, fill=(146, 74, 44, 190), width=3 * S)
    # vertical ribs
    for f in (-0.78, -0.52, -0.26, 0.26, 0.52, 0.78):
        rib = []
        for i in range(31):
            t = i / 30
            rib.append(pt(CX + f * body_half(t),
                          BODY_TOP + (BODY_BOT - BODY_TOP) * t))
        d.line(rib, fill=(146, 74, 44, 200), width=3 * S)
    # centre rib only above the sign and below the door head
    for t0, t1 in ((0.0, 0.055), (0.60, 1.0)):
        rib = [pt(CX, BODY_TOP + (BODY_BOT - BODY_TOP) * (t0 + (t1 - t0) * i / 12))
               for i in range(13)]
        d.line(rib, fill=(146, 74, 44, 200), width=3 * S)
    # sheen down the left glass
    sheen = []
    for i in range(21):
        t = 0.06 + 0.8 * i / 20
        sheen.append(pt(CX - 0.66 * body_half(t),
                        BODY_TOP + (BODY_BOT - BODY_TOP) * t))
    d.line(sheen, fill=(255, 250, 225, 64), width=6 * S)
    d.polygon(body_outline(), outline=(74, 40, 34), width=5 * S)


def draw_roof_and_handle(img):
    d = ImageDraw.Draw(img, "RGBA")
    # carry handle: a tall arch with a hanging ring, clear of the canvas top
    d.arc(box(CX - 86, 42, CX + 86, 252), start=180, end=360,
          fill=(44, 40, 64), width=11 * S)
    d.arc(box(CX - 86, 42, CX + 86, 252), start=196, end=318,
          fill=(212, 164, 84), width=3 * S)
    d.ellipse(box(CX - 17, 30, CX + 17, 64), outline=(212, 164, 84), width=6 * S)
    for sx in (-1, 1):
        # straps bolting the handle down onto the roof cap
        d.line([pt(CX + sx * 86, 149), pt(CX + sx * 64, 216)],
               fill=(44, 40, 64), width=9 * S)
        d.line([pt(CX + sx * 86, 149), pt(CX + sx * 64, 216)],
               fill=(212, 164, 84), width=3 * S)
        d.ellipse(box(CX + sx * 86 - 11, 138, CX + sx * 86 + 11, 160),
                  fill=(212, 164, 84), outline=(74, 40, 34), width=2 * S)
        d.ellipse(box(CX + sx * 64 - 8, 208, CX + sx * 64 + 8, 224),
                  fill=(212, 164, 84), outline=(74, 40, 34), width=2 * S)
    # tiered lantern-cap roof in verdigris copper with gold trim
    tiers = [(150, 238, 116, 208), (118, 212, 88, 182), (86, 186, 52, 158)]
    for half_bot, y_bot, half_top, y_top in tiers:
        d.polygon([pt(CX - half_bot, y_bot), pt(CX + half_bot, y_bot),
                   pt(CX + half_top, y_top), pt(CX - half_top, y_top)],
                  fill=(38, 128, 124), outline=(22, 72, 72), width=3 * S)
        d.line([pt(CX - half_bot, y_bot), pt(CX + half_bot, y_bot)],
               fill=(240, 190, 92), width=5 * S)
        for f in (-0.66, -0.33, 0.0, 0.33, 0.66):
            d.line([pt(CX + f * half_bot, y_bot - 3), pt(CX + f * half_top, y_top + 3)],
                   fill=(26, 94, 92), width=2 * S)
    # eaves scallops
    for i in range(13):
        x = CX - 144 + i * 24
        d.ellipse(box(x, 232, x + 24, 252), fill=(30, 108, 104),
                  outline=(22, 72, 72), width=2 * S)
    # finial flame
    d.rectangle(box(CX - 7, 138, CX + 7, 160), fill=(44, 40, 64))
    flame = [pt(CX, 96), pt(CX + 17, 126), pt(CX + 10, 146),
             pt(CX - 10, 146), pt(CX - 17, 126)]
    d.polygon(flame, fill=(255, 170, 64), outline=(190, 96, 36), width=2 * S)
    d.ellipse(box(CX - 6, 118, CX + 6, 142), fill=(255, 240, 180))


def draw_sign(img):
    d = ImageDraw.Draw(img, "RGBA")
    # hanging chains from the eaves
    for sx in (-1, 1):
        for i in range(4):
            y = 252 + i * 9
            d.ellipse(box(CX + sx * 138 - 4, y, CX + sx * 138 + 4, y + 8),
                      outline=(52, 44, 40), width=2 * S)
    # board, with the shop's promise as a third line inside it
    d.rounded_rectangle(box(122, 282, 478, 402), radius=16 * S,
                        fill=(30, 34, 74), outline=(240, 190, 92), width=5 * S)
    d.rounded_rectangle(box(134, 294, 466, 390), radius=11 * S,
                        outline=(240, 190, 92, 170), width=2 * S)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, y = CX + sx * 164, 342 + sy * 46
        d.ellipse(box(x - 5, y - 5, x + 5, y + 5), fill=(240, 190, 92))
    centered(d, CX, 314, "THE LANTERN", font(SERIF_B, 41), (255, 232, 170),
             stroke=1, stroke_fill=(16, 18, 44))
    centered(d, CX, 352, "LEDGER", font(SERIF_B, 41), (255, 232, 170),
             stroke=1, stroke_fill=(16, 18, 44))
    centered(d, CX, 382, "HAND-LIT LANTERNS  •  EVERY WISH KEPT",
             font(SANS_B, 13), (246, 196, 130))
    # tiny flames flanking the second line
    for sx in (-1, 1):
        x = CX + sx * 150
        d.polygon([pt(x, 336), pt(x + 8, 352), pt(x + 4, 362),
                   pt(x - 4, 362), pt(x - 8, 352)], fill=(255, 170, 64))


def awning(d, x0, x1, y, cols):
    """Striped scalloped awning over a window."""
    n = 6
    w = (x1 - x0) / n
    for i in range(n):
        d.polygon([pt(x0 + i * w, y), pt(x0 + (i + 1) * w, y),
                   pt(x0 + (i + 1) * w + 4, y + 26), pt(x0 + i * w - 4, y + 26)],
                  fill=cols[i % 2])
        d.ellipse(box(x0 + i * w - 4, y + 18, x0 + (i + 1) * w + 4, y + 36),
                  fill=cols[i % 2])
    d.line([pt(x0 - 4, y), pt(x1 + 4, y)], fill=(52, 36, 34), width=3 * S)


def shop_window(img, cx, kind):
    """One arched shop window: shelves of lanterns, or ledger and quill."""
    d = ImageDraw.Draw(img, "RGBA")
    x0, x1, y0, y1 = cx - 62, cx + 62, 428, 618
    # frame and warm interior
    d.rounded_rectangle(box(x0 - 7, y0 - 7, x1 + 7, y1 + 7), radius=30 * S,
                        fill=(46, 36, 58), outline=(240, 190, 92), width=3 * S)
    interior = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vgrad(interior, (255, 226, 156), (250, 170, 84), y0, y1)
    glow(interior, cx, 520, 95, (255, 248, 205), 130)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(x0, y0, x1, y1), radius=24 * S, fill=255)
    img.paste(interior, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    if kind == "lanterns":
        cols = [(244, 114, 96), (96, 200, 188), (250, 196, 92),
                (150, 140, 235), (246, 150, 190), (140, 210, 130)]
        for row, sy in enumerate((498, 572)):
            d.rectangle(box(x0 + 8, sy + 34, x1 - 8, sy + 40), fill=(96, 58, 40))
            for i in range(3):
                lx = cx - 38 + i * 38
                small_lantern(d, lx, sy, 30, 52, cols[row * 3 + i])
    else:
        # big open ledger on a stand, quill and inkwell beside it
        d.polygon([pt(cx - 34, 612), pt(cx + 34, 612), pt(cx + 18, 560),
                   pt(cx - 18, 560)], fill=(96, 58, 40))
        open_ledger(d, cx - 4, 524, 104)
        quill(d, cx + 38, 554, length=60, angle=-0.55)
        d.rounded_rectangle(box(cx + 34, 560, cx + 54, 578), radius=4 * S,
                            fill=(38, 40, 84), outline=(20, 20, 48), width=2 * S)
        d.ellipse(box(cx + 38, 556, cx + 50, 566), fill=(24, 24, 60))
        # rolled wish-scrolls in a jar
        d.polygon([pt(x0 + 14, 578), pt(x0 + 40, 578), pt(x0 + 36, 612),
                   pt(x0 + 18, 612)], fill=(38, 128, 124), outline=(22, 72, 72),
                  width=2 * S)
        for i, tilt in enumerate((-8, 0, 8)):
            sx = x0 + 20 + i * 8
            d.line([pt(sx, 582), pt(sx + tilt, 548)], fill=(250, 240, 214), width=7 * S)
            d.ellipse(box(sx + tilt - 4, 542, sx + tilt + 4, 552), fill=(244, 220, 180))
            d.line([pt(sx + tilt * 0.55 - 4, 563), pt(sx + tilt * 0.55 + 4, 563)],
                   fill=(196, 62, 74), width=3 * S)
    # mullions and glass sheen
    d.line([pt(cx, y0 + 4), pt(cx, y1 - 4)], fill=(46, 36, 58, 160), width=3 * S)
    d.line([pt(x0 + 12, y1 - 30), pt(x0 + 42, y0 + 34)],
           fill=(255, 255, 255, 55), width=4 * S)
    awning(d, x0 - 10, x1 + 10, 404,
           [(196, 62, 74), (250, 238, 214)] if kind == "lanterns"
           else [(38, 128, 124), (250, 238, 214)])


def draw_door(img):
    d = ImageDraw.Draw(img, "RGBA")
    # arched double door, deep teal with warm glass
    d.rounded_rectangle(box(252, 452, 348, 672), radius=44 * S,
                        fill=(24, 84, 88), outline=(16, 48, 54), width=4 * S)
    d.rounded_rectangle(box(252, 452, 348, 672), radius=44 * S,
                        outline=(240, 190, 92), width=2 * S)
    for sx in (-1, 1):
        gx0 = CX + (6 if sx > 0 else -40)
        d.rounded_rectangle(box(gx0, 478, gx0 + 34, 566), radius=16 * S,
                            fill=(255, 206, 116), outline=(16, 48, 54), width=3 * S)
        small_lantern(d, gx0 + 17, 524, 24, 42,
                      (244, 114, 96) if sx < 0 else (96, 200, 188))
        d.rounded_rectangle(box(gx0, 582, gx0 + 34, 648), radius=8 * S,
                            outline=(240, 190, 92, 200), width=2 * S)
        d.ellipse(box(CX + sx * 12 - 6, 570, CX + sx * 12 + 6, 582),
                  fill=(240, 190, 92), outline=(120, 84, 30), width=2 * S)
    d.line([pt(CX, 456), pt(CX, 668)], fill=(16, 48, 54), width=3 * S)
    # OPEN plaque on the door head
    d.rounded_rectangle(box(268, 414, 332, 444), radius=8 * S,
                        fill=(30, 34, 74), outline=(240, 190, 92), width=2 * S)
    centered(d, CX, 429, "OPEN", font(SANS_B, 17), (255, 232, 170))
    # big house number 32 on a gold-rimmed plaque beside the door
    glow(img, 392, 452, 52, (255, 210, 110), 90)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(356, 416, 428, 488), fill=(30, 34, 74),
              outline=(240, 190, 92), width=5 * S)
    d.ellipse(box(364, 424, 420, 480), outline=(240, 190, 92, 160), width=2 * S)
    centered(d, 392, 453, "32", font(SERIF_B, 46), (255, 232, 170),
             stroke=1, stroke_fill=(16, 18, 44))
    # matching small flame plaque on the other side, for balance
    d.ellipse(box(172, 416, 244, 488), fill=(30, 34, 74),
              outline=(240, 190, 92), width=5 * S)
    d.polygon([pt(208, 430), pt(226, 456), pt(218, 476), pt(198, 476),
               pt(190, 456)], fill=(255, 170, 64), outline=(190, 96, 36), width=2 * S)
    d.ellipse(box(201, 452, 215, 474), fill=(255, 240, 180))


def draw_base_and_street(img):
    d = ImageDraw.Draw(img, "RGBA")
    # lantern base plinth the building stands in
    d.polygon([pt(168, 664), pt(432, 664), pt(452, 700), pt(148, 700)],
              fill=(52, 44, 66), outline=(30, 26, 44), width=3 * S)
    d.line([pt(160, 682), pt(440, 682)], fill=(240, 190, 92), width=3 * S)
    for i in range(9):
        x = 188 + i * 28
        d.ellipse(box(x, 668, x + 10, 678), fill=(240, 190, 92))
    # doorstep
    d.polygon([pt(246, 700), pt(354, 700), pt(366, 716), pt(234, 716)],
              fill=(120, 104, 116), outline=(74, 62, 78), width=2 * S)
    # sidewalk slabs in perspective
    vgrad(img, (148, 124, 140), (104, 88, 112), 700, 772)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(7):
        x_top = 60 + i * 80
        x_bot = -40 + i * 114
        d.line([pt(x_top, 700), pt(x_bot, 772)], fill=(78, 64, 88), width=2 * S)
    for y in (722, 748):
        d.line([pt(0, y), pt(600, y)], fill=(78, 64, 88), width=2 * S)
    # warm light spilling from the shop
    glow(img, CX, 712, 190, (255, 190, 96), 80)
    d = ImageDraw.Draw(img, "RGBA")
    # curb and street strip
    d.rectangle(box(0, 772, 600, 782), fill=(70, 60, 82))
    d.rectangle(box(0, 782, 600, 800), fill=(44, 42, 66))
    for x in range(24, 600, 84):
        d.rectangle(box(x, 789, x + 42, 794), fill=(250, 220, 150))
    # puddles reflecting the lantern, as broken streaks of light
    for (px0, py, px1) in ((92, 740, 232), (398, 748, 516)):
        d.ellipse(box(px0, py, px1, py + 17), fill=(72, 78, 124, 165))
        rng = random.Random(px0)
        for _ in range(7):
            sx = rng.uniform(px0 + 14, px1 - 44)
            sy = py + rng.uniform(3, 12)
            d.line([pt(sx, sy), pt(sx + rng.uniform(16, 38), sy)],
                   fill=(255, 200, 116, 150), width=2 * S)


def draw_foreground(img):
    d = ImageDraw.Draw(img, "RGBA")
    # lamp posts flanking the shop, each a small lantern
    for sx in (-1, 1):
        x = CX + sx * 238
        glow(img, x, 512, 62, (255, 196, 110), 90)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle(box(x - 4, 540, x + 4, 706), fill=(34, 32, 54))
        d.polygon([pt(x - 16, 706), pt(x + 16, 706), pt(x + 9, 686),
                   pt(x - 9, 686)], fill=(34, 32, 54))
        small_lantern(d, x, 512, 44, 72,
                      (250, 196, 92) if sx < 0 else (246, 150, 190))
    # planters with greenery and flowers
    for sx in (-1, 1):
        x = CX + sx * 168
        d.polygon([pt(x - 42, 672), pt(x + 42, 672), pt(x + 34, 708),
                   pt(x - 34, 708)], fill=(150, 74, 58),
                  outline=(104, 48, 38), width=2 * S)
        d.rectangle(box(x - 46, 662, x + 46, 676), fill=(172, 90, 66),
                    outline=(104, 48, 38), width=2 * S)
        rng = random.Random(11 + sx)
        for _ in range(16):
            lx = x + rng.uniform(-38, 38)
            ly = 662 - rng.uniform(2, 30)
            r = rng.uniform(7, 13)
            d.ellipse(box(lx - r, ly - r, lx + r, ly + r),
                      fill=rng.choice([(52, 140, 92), (74, 168, 104), (38, 116, 84)]))
        for _ in range(8):
            lx = x + rng.uniform(-36, 36)
            ly = 656 - rng.uniform(0, 26)
            d.ellipse(box(lx - 4, ly - 4, lx + 4, ly + 4),
                      fill=rng.choice([(246, 150, 190), (250, 220, 120), (244, 114, 96)]))
    # stack of ledgers waiting by the door
    bx, by = 362, 700
    for i, col in enumerate([(122, 44, 54), (38, 96, 110), (70, 60, 140)]):
        y = by - i * 17
        d.rounded_rectangle(box(bx, y - 15, bx + 62 - i * 7, y), radius=3 * S,
                            fill=col, outline=(40, 30, 40), width=2 * S)
        d.rectangle(box(bx + 6, y - 11, bx + 54 - i * 7, y - 4), fill=(250, 240, 214))
    quill(d, bx + 48, by - 50, length=40, angle=0.9)
    # a cat keeping the wishes company on the step
    cx, cy = 216, 700
    d.ellipse(box(cx - 26, cy - 20, cx + 20, cy + 4), fill=(36, 34, 56))
    d.ellipse(box(cx + 6, cy - 42, cx + 36, cy - 14), fill=(36, 34, 56))
    d.polygon([pt(cx + 10, cy - 38), pt(cx + 14, cy - 52), pt(cx + 20, cy - 40)],
              fill=(36, 34, 56))
    d.polygon([pt(cx + 24, cy - 40), pt(cx + 30, cy - 52), pt(cx + 34, cy - 38)],
              fill=(36, 34, 56))
    tail = [pt(cx - 24 + i * 3, cy - 4 - 26 * math.sin(i / 9 * math.pi * 0.7))
            for i in range(10)]
    d.line(tail, fill=(36, 34, 56), width=6 * S)
    d.ellipse(box(cx + 26, cy - 32, cx + 31, cy - 27), fill=(255, 220, 130))
    # drifting wish-notes in the dusk air, beside the upper glass
    rng = random.Random(23)
    for _ in range(5):
        x = rng.choice([rng.uniform(26, 80), rng.uniform(500, 552)])
        y = rng.uniform(296, 408)
        d.rounded_rectangle(box(x, y, x + 24, y + 16), radius=2 * S,
                            fill=(250, 240, 214, 230), outline=(190, 160, 120),
                            width=max(1, S))
        d.line([pt(x + 5, y + 6), pt(x + 19, y + 6)], fill=(150, 130, 160),
               width=max(1, S))
        d.line([pt(x + 5, y + 11), pt(x + 16, y + 11)], fill=(150, 130, 160),
               width=max(1, S))


def main():
    img = Image.new("RGBA", (W, H), (24, 28, 72, 255))
    draw_background(img)
    draw_body(img)
    draw_roof_and_handle(img)
    shop_window(img, 188, "lanterns")
    shop_window(img, 412, "ledger")
    draw_door(img)
    draw_sign(img)
    draw_base_and_street(img)
    draw_foreground(img)
    # thin gilt frame so nothing reads as cropped
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle(box(5, 5, 595, 795), outline=(240, 190, 92, 200), width=3 * S)
    out_img = img.convert("RGB").resize((600, 800), Image.LANCZOS)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except PermissionError:
        pass
    out_path = out_dir / "entry.png"
    out_img.save(out_path, "PNG", optimize=True)
    os.chmod(out_path, 0o644)
    print(f"wrote {out_path} {out_img.size[0]}x{out_img.size[1]} "
          f"{out_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()

