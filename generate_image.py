#!/usr/bin/env python3
"""Draw entry.png: one editorial front page for Thursday 26 November 2026.

Every fact below is taken from news-image-20261126-stories.md (31 stories,
nine regions, all dated 2026-11-26, UTC). Nothing is invented: the copy is a
compression of the verified lines, the sources are the ones recorded there,
and events that belong to another day are named only in the DATE CHECK
footer, never shown as the day's news.

The page is a broadsheet: the date, the day in UTC, the day in numbers, nine
region chips with counts, three illustrated leads, ten illustrated cards, an
also-on list, a dotted world map with numbered pins, and the date-check
footer. Flat vector art, no photographs, no randomness.

This is a build-time tool, run by hand to draw the committed entry.png; the
competition's entrypoint is main.py at the repository root, which only copies
that PNG to /output/entry.png and imports nothing from here.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 18
CW = W - 2 * M
OUT = os.environ.get("ENTRY_OUT", "entry.png")

# ----------------------------------------------------------------- palette
PAPER = (250, 247, 239)
PAPER2 = (243, 238, 227)
INK = (22, 20, 17)
INK2 = (74, 69, 61)
INK3 = (118, 111, 100)
RULE = (30, 27, 22)
RULE_L = (201, 194, 179)
RED = (138, 27, 21)
NAVY = (26, 38, 56)
GOLD = (232, 205, 152)
WHITE = (255, 253, 247)

REGION = {
    "EUROPE": (56, 112, 178),
    "MIDDLE EAST": (188, 128, 38),
    "EAST ASIA": (176, 58, 48),
    "SOUTH ASIA": (205, 106, 28),
    "SE ASIA": (40, 134, 110),
    "AFRICA": (102, 132, 50),
    "N. AMERICA": (32, 56, 92),
    "S. AMERICA": (152, 64, 100),
    "OCEANIA": (116, 86, 158),
}
REGION_ORDER = ["EUROPE", "MIDDLE EAST", "EAST ASIA", "SOUTH ASIA", "SE ASIA",
                "AFRICA", "N. AMERICA", "S. AMERICA", "OCEANIA"]

BADGE = {
    "CONFIRMED": ((235, 244, 237), (21, 102, 66)),
    "OFFICIAL": ((232, 238, 247), (28, 58, 104)),
    "REPORTED": ((250, 240, 224), (138, 82, 14)),
    "CLAIM": ((239, 237, 233), (84, 76, 66)),
}

# ------------------------------------------------------------------- fonts
NOTO = "/usr/share/fonts/truetype/noto"
LIB = "/usr/share/fonts/truetype/liberation"


def _pick(*cands):
    for p in cands:
        if os.path.isfile(p):
            return p
    return cands[-1]


FONTS = {
    "date": _pick(f"{NOTO}/NotoSerifDisplay-CondensedBlack.ttf",
                  f"{NOTO}/NotoSerifDisplay-Black.ttf",
                  f"{LIB}/LiberationSerif-Bold.ttf"),
    "date_x": _pick(f"{NOTO}/NotoSerifDisplay-ExtraCondensedBlack.ttf",
                    f"{NOTO}/NotoSerifDisplay-CondensedBlack.ttf"),
    "num": _pick(f"{NOTO}/NotoSerifDisplay-CondensedBold.ttf",
                 f"{NOTO}/NotoSerif-Bold.ttf"),
    "serif_b": _pick(f"{NOTO}/NotoSerif-Bold.ttf",
                     f"{LIB}/LiberationSerif-Bold.ttf"),
    "serif": _pick(f"{NOTO}/NotoSerif-Regular.ttf",
                   f"{LIB}/LiberationSerif-Regular.ttf"),
    "serif_i": _pick(f"{NOTO}/NotoSerifDisplay-Italic.ttf",
                     f"{NOTO}/NotoSerif-Italic.ttf",
                     f"{LIB}/LiberationSerif-Italic.ttf"),
    "sans": _pick(f"{NOTO}/NotoSans-Regular.ttf",
                  f"{LIB}/LiberationSans-Regular.ttf"),
    "sans_m": _pick(f"{NOTO}/NotoSans-Medium.ttf",
                    f"{LIB}/LiberationSans-Regular.ttf"),
    "sans_i": _pick(f"{NOTO}/NotoSans-Italic.ttf",
                    f"{LIB}/LiberationSans-Italic.ttf"),
    "sans_sb": _pick(f"{NOTO}/NotoSans-SemiBold.ttf",
                     f"{LIB}/LiberationSans-Bold.ttf"),
    "sans_b": _pick(f"{NOTO}/NotoSans-Bold.ttf",
                    f"{LIB}/LiberationSans-Bold.ttf"),
    "cond_b": _pick(f"{NOTO}/NotoSans-CondensedBold.ttf",
                    f"{NOTO}/NotoSansDisplay-CondensedBold.ttf",
                    f"{LIB}/LiberationSans-Bold.ttf"),
    "cond_black": _pick(f"{NOTO}/NotoSans-CondensedBlack.ttf",
                        f"{NOTO}/NotoSansDisplay-CondensedBlack.ttf",
                        f"{LIB}/LiberationSans-Bold.ttf"),
}
_fcache = {}


def F(key, size):
    k = (key, round(size, 2))
    f = _fcache.get(k)
    if f is None:
        f = ImageFont.truetype(FONTS[key], max(4, int(round(size))))
        _fcache[k] = f
    return f


# ----------------------------------------------------------------- helpers
def tlen(d, s, f, tracking=0.0):
    if not s:
        return 0.0
    return d.textlength(s, font=f) + tracking * max(0, len(s) - 1)


def put(d, x, y, s, f, fill=INK, tracking=0.0, anchor="la"):
    if not s:
        return
    if tracking <= 0.001:
        d.text((x, y), s, font=f, fill=fill, anchor=anchor)
        return
    w = tlen(d, s, f, tracking)
    if anchor[0] == "m":
        x -= w / 2.0
    elif anchor[0] == "r":
        x -= w
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
        x += d.textlength(ch, font=f) + tracking


def wrap(d, s, f, max_w, tracking=0.0):
    out, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if not cur or tlen(d, trial, f, tracking) <= max_w:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def fit(d, s, key, max_w, start, tracking=0.0, floor=4.0):
    size = start
    while size > floor:
        if tlen(d, s, F(key, size), tracking) <= max_w:
            return size
        size -= 0.5
    return floor


def para(d, x, y, s, f, max_w, lh, fill=INK2, tracking=0.0, lines=None):
    rows = wrap(d, s, f, max_w, tracking)
    if lines:
        rows = rows[:lines]
    for i, row in enumerate(rows):
        put(d, x, y + i * lh, row, f, fill, tracking)
    return len(rows)


def rule(d, x0, y, x1, w=1, fill=RULE):
    d.rectangle([x0, y, x1, y + w], fill=fill)


def hair(d, y, x0=M, x1=M + CW, fill=RULE_L):
    d.rectangle([x0, y, x1, y + 1], fill=fill)



def rrect(d, box, radius=1.5, fill=None, outline=None, width=1):
    """rounded_rectangle that tolerates boxes shorter than 2*radius."""
    x0, y0, x1, y1 = box
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    r = max(0.0, min(radius, (x1 - x0 - 2.0) / 2.0, (y1 - y0 - 2.0) / 2.0))
    if r < 0.7:
        d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)
    else:
        d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill,
                            outline=outline, width=width)

def pill(d, x, y, s, f, fill, fg, padx=3.4, pady=1.4, tracking=0.3,
         h=None, radius=2.0):
    tw = tlen(d, s, f, tracking)
    hh = h if h else f.size + 2 * pady + 1.5
    d.rounded_rectangle([x, y, x + tw + 2 * padx, y + hh], radius=radius,
                        fill=fill)
    put(d, x + padx, y + (hh - f.size) / 2 - f.size * 0.12, s, f, fg, tracking)
    return tw + 2 * padx, hh


def badge(d, x, y, cred, fs=5.6, h=8.6):
    bg, fg = BADGE[cred]
    f = F("sans_b", fs)
    tr = 0.42
    tw = tlen(d, cred, f, tr)
    d.rounded_rectangle([x, y, x + tw + 5.2, y + h], radius=1.5, fill=bg,
                        outline=fg, width=1)
    put(d, x + 2.6, y + (h - fs) / 2 - 1.1, cred, f, fg, tr)
    return tw + 5.2


def badge_w(d, cred, fs=5.6):
    """Width badge() draws, so a label can be laid out beside it."""
    return tlen(d, cred, F("sans_b", fs), 0.42) + 5.2


def num_chip(d, x, y, n, color, r=5.6, fs=6.8):
    d.rounded_rectangle([x, y, x + 2 * r, y + 2 * r], radius=1.7, fill=color)
    put(d, x + r, y + r - 0.6, str(n), F("cond_b", fs), WHITE, anchor="ma")


# ------------------------------------------------------------------- art
def canvas(w, h):
    im = Image.new("RGB", (int(w), int(h)), PAPER)
    return im, ImageDraw.Draw(im)


def blit(img, sub, x, y, radius=1.5):
    mask = Image.new("L", sub.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, sub.size[0] - 1, sub.size[1] - 1], radius=radius, fill=255)
    img.paste(sub, (int(round(x)), int(round(y))), mask)


def vgrad(d, box, top, bot, steps=28):
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / (steps - 1.0)
        col = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        yy0 = y0 + (y1 - y0) * i / steps
        yy1 = y0 + (y1 - y0) * (i + 1) / steps + 1
        d.rectangle([x0, yy0, x1, yy1], fill=col)


def buildings(d, base_y, cols, wcol, gap, hmin, hmax, col, win=None, seed=1,
              x0=0):
    """Row of tower silhouettes with lit windows, deterministic pattern."""
    x = x0
    i = 0
    hs = []
    while x < cols:
        hh = hmin + ((i * 37 + seed * 53) % (hmax - hmin + 1))
        hs.append((x, hh))
        x += wcol + gap
        i += 1
    for i, (xx, hh) in enumerate(hs):
        top = base_y - hh
        d.rectangle([xx, top, xx + wcol, base_y], fill=col)
        if win:
            wy = top + 4
            r = 0
            while wy < base_y - 3:
                cx = xx + 3
                while cx < xx + wcol - 2:
                    if ((cx * 7 + wy * 13 + i * 29 + seed) % 5) < 2:
                        d.rectangle([cx, wy, cx + 1.6, wy + 2], fill=win)
                    cx += 4.5
                wy += 4.6
                r += 1
    return hs


def hk_art(d, w, h):
    vgrad(d, [0, 0, w, h], (24, 40, 62), (86, 104, 116), 30)
    # moon
    mx, my, mr = w * 0.66, h * 0.20, h * 0.10
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(247, 241, 218))
    # towers, back row
    back = [(0.02, 0.62, 30), (0.11, 0.52, 22), (0.19, 0.66, 26),
            (0.29, 0.44, 24), (0.37, 0.58, 20), (0.44, 0.70, 34),
            (0.57, 0.50, 26), (0.67, 0.40, 22), (0.75, 0.56, 28),
            (0.85, 0.62, 24), (0.93, 0.48, 26)]
    for fx, fh, tw in back:
        x = w * fx
        top = h * (0.92 - fh * 0.62)
        d.rectangle([x, top, x + tw, h * 0.94], fill=(30, 44, 58))
        # windows
        wy = top + 4
        while wy < h * 0.9:
            wx = x + 2.5
            while wx < x + tw - 2:
                if ((int(wx) * 13 + int(wy) * 7) % 11) < 3:
                    d.rectangle([wx, wy, wx + 1.6, wy + 2.0],
                                fill=(238, 214, 156))
                wx += 4.2
            wy += 4.6
    # foreground silhouettes
    for fx, fh, tw in [(0.0, 0.36, 46), (0.46, 0.30, 40), (0.86, 0.34, 44)]:
        x = w * fx
        d.rectangle([x, h * 0.92 - h * fh, x + tw, h * 0.96], fill=(18, 26, 34))
    d.rectangle([0, h * 0.93, w, h], fill=(24, 22, 22))
    # candles
    for i in range(7):
        cx = w * (0.08 + i * 0.048)
        d.rectangle([cx - 1.5, h - 15, cx + 1.5, h - 6], fill=(248, 242, 226))
        d.ellipse([cx - 1.7, h - 21, cx + 1.7, h - 15], fill=(252, 186, 92))
        d.ellipse([cx - 0.7, h - 20, cx + 0.7, h - 17.4], fill=(255, 248, 206))
    # flowers
    for i in range(10):
        fx = w * (0.42 + (i % 5) * 0.032 + (i // 5) * 0.018)
        fy = h - 12 - (i // 5) * 5.5
        d.ellipse([fx, fy, fx + 5.2, fy + 5.2], fill=(246, 244, 234))
        d.ellipse([fx + 1.6, fy + 1.6, fx + 3.6, fy + 3.6], fill=(226, 214, 186))


def travel_art(d, w, h):
    vgrad(d, [0, 0, w, h], (250, 226, 186), (236, 190, 140), 26)
    d.ellipse([w * 0.76, h * 0.06, w * 0.76 + w * 0.14, h * 0.06 + w * 0.14],
              fill=(240, 158, 78))
    # plane
    px, py = w * 0.16, h * 0.20
    d.polygon([(px, py + 3), (px + 22, py + 3), (px + 30, py + 6),
               (px + 22, py + 9), (px, py + 9), (px - 4, py + 6)],
              fill=(252, 250, 243))
    d.polygon([(px + 8, py + 5), (px + 2, py - 6), (px + 7, py - 6),
               (px + 16, py + 5)], fill=(240, 236, 226))
    d.polygon([(px + 8, py + 7), (px + 18, py + 18), (px + 13, py + 18),
               (px + 3, py + 7)], fill=(228, 223, 212))
    # land
    d.ellipse([-w * 0.2, h * 0.60, w * 0.7, h * 1.4], fill=(206, 184, 144))
    d.ellipse([w * 0.45, h * 0.56, w * 1.3, h * 1.5], fill=(196, 176, 138))
    d.rectangle([0, h * 0.56, w, h * 0.60], fill=(150, 142, 128))
    # road
    d.polygon([(w * 0.30, h), (w * 0.42, h * 0.60), (w * 0.60, h * 0.60),
               (w * 0.78, h)], fill=(74, 71, 68))
    for k in range(3):
        off = (k - 1) * 0.0
        d.polygon([(w * (0.405 + k * 0.11), h), (w * (0.455 + k * 0.11), h * 0.60),
                   (w * (0.462 + k * 0.11), h * 0.60), (w * (0.418 + k * 0.11), h)],
                  fill=(248, 240, 196))
    d.polygon([(w * 0.30, h), (w * 0.42, h * 0.60), (w * 0.428, h * 0.60),
               (w * 0.315, h)], fill=(238, 232, 210))
    # cars
    for cx, cy, cw_, ch in [(0.545, 0.99, 30, 15), (0.635, 0.885, 24, 11),
                            (0.455, 0.815, 19, 9), (0.705, 0.73, 14, 7)]:
        x, y = w * cx, h * cy
        rrect(d, [x - cw_ / 2, y - ch, x + cw_ / 2, y], 2.4, (176, 56, 42))
        rrect(d, [x - cw_ * 0.31, y - ch * 1.5, x + cw_ * 0.31, y - ch * 0.75],
              2.0, (204, 84, 64))
        d.rectangle([x - cw_ * 0.26, y - ch * 1.34, x + cw_ * 0.26,
                     y - ch * 0.92], fill=(238, 230, 212))
        d.ellipse([x - cw_ * 0.46, y - 2.6, x - cw_ * 0.14, y + 2.6],
                  fill=(32, 30, 28))
        d.ellipse([x + cw_ * 0.14, y - 2.6, x + cw_ * 0.46, y + 2.6],
                  fill=(32, 30, 28))
        d.rectangle([x + cw_ * 0.3, y - ch * 0.85, x + cw_ * 0.4,
                     y - ch * 0.68], fill=(250, 236, 176))
    # gantry sign
    d.rectangle([w * 0.335, h * 0.40, w * 0.352, h * 0.60], fill=(96, 92, 84))
    d.rectangle([w * 0.63, h * 0.48, w * 0.647, h * 0.62], fill=(96, 92, 84))
    d.rectangle([w * 0.335, h * 0.40, w * 0.647, h * 0.475], fill=(58, 96, 70))
    d.rectangle([w * 0.345, h * 0.412, w * 0.637, h * 0.464], fill=(74, 120, 88))
    d.line([(w * 0.40, h * 0.412), (w * 0.40, h * 0.464)], fill=(230, 236, 226), width=1)
    d.line([(w * 0.48, h * 0.412), (w * 0.48, h * 0.464)], fill=(230, 236, 226), width=1)


def delhi_art(d, w, h):
    vgrad(d, [0, 0, w, h], (250, 240, 218), (243, 224, 190), 20)
    d.rectangle([0, h * 0.70, w, h], fill=(236, 210, 170))
    import math
    # chakra
    cx, cy, r = w * 0.83, h * 0.34, h * 0.26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(36, 58, 110), width=1)
    for i in range(24):
        a = i * math.pi / 12
        d.line([(cx + math.cos(a) * r * 0.16, cy + math.sin(a) * r * 0.16),
                (cx + math.cos(a) * r * 0.98, cy + math.sin(a) * r * 0.98)],
               fill=(36, 58, 110), width=1)
    d.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16],
              fill=(36, 58, 110))
    # open book
    bx, by, bw, bh = w * 0.05, h * 0.26, w * 0.58, h * 0.52
    d.polygon([(bx, by + bh * 0.12), (bx + bw * 0.5, by), (bx + bw * 0.5, by + bh),
               (bx, by + bh * 0.88)], fill=(253, 251, 246))
    d.polygon([(bx + bw, by + bh * 0.12), (bx + bw * 0.5, by),
               (bx + bw * 0.5, by + bh), (bx + bw, by + bh * 0.88)],
              fill=(245, 242, 233))
    d.line([(bx, by + bh * 0.12), (bx, by + bh * 0.88)], fill=(206, 196, 176),
           width=1)
    d.line([(bx + bw, by + bh * 0.12), (bx + bw, by + bh * 0.88)],
           fill=(206, 196, 176), width=1)
    d.line([(bx + bw * 0.5, by), (bx + bw * 0.5, by + bh)], fill=(198, 188, 168),
           width=1)
    for i in range(9):
        ly = by + 10 + i * 6.4
        d.line([(bx + 5, ly + 2), (bx + bw * 0.455, ly - 1.5)],
               fill=(132, 136, 146), width=1)
        d.line([(bx + bw * 0.545, ly - 1.5), (bx + bw - 5, ly + 2)],
               fill=(132, 136, 146), width=1)
    # tricolour
    for i, col in enumerate([(212, 120, 46), (250, 248, 242), (44, 116, 64)]):
        d.rectangle([bx, h * 0.84 + i * 5.0, bx + bw * 0.62,
                     h * 0.84 + i * 5.0 + 5], fill=col)


def kyiv_art(d, w, h):
    vgrad(d, [0, 0, w, h], (18, 28, 50), (48, 62, 84), 20)
    # distant flats
    x = 0
    hs = [0.30, 0.42, 0.22, 0.36, 0.26, 0.44, 0.30, 0.38, 0.24, 0.34, 0.28]
    widths = [26, 18, 30, 22, 26, 18, 28, 22, 30, 20, 26]
    for i, hh in enumerate(hs):
        bw = widths[i]
        top = h * (0.94 - hh)
        d.rectangle([x, top, x + bw, h * 0.95], fill=(16, 22, 36))
        wy = top + 4
        while wy < h * 0.9:
            wx = x + 3
            while wx < x + bw - 2:
                if ((int(wx) * 11 + int(wy) * 5) % 13) < 3:
                    d.rectangle([wx, wy, wx + 1.5, wy + 2],
                                fill=(214, 190, 132))
                wx += 4.4
            wy += 5.2
        x += bw + 5
    for sx, sy, ex, ey in [(0.20, 0.04, 0.40, 0.66), (0.52, 0.0, 0.64, 0.60)]:
        d.line([(w * sx, h * sy), (w * ex, h * ey)], fill=(226, 176, 118), width=1)
        d.ellipse([w * ex - 6, h * ey - 6, w * ex + 7, h * ey + 8],
                  fill=(250, 168, 64))
        d.ellipse([w * ex - 2.5, h * ey - 2.5, w * ex + 3.5, h * ey + 4],
                  fill=(255, 240, 194))
    for dx, dy in [(0.72, 0.18), (0.80, 0.30), (0.66, 0.34), (0.86, 0.52)]:
        x, y = w * dx, h * dy
        d.polygon([(x, y - 3.4), (x + 4.4, y + 3.2), (x - 4.4, y + 3.2)],
                  fill=(188, 200, 214))
    d.rectangle([0, h * 0.95, w, h], fill=(10, 14, 24))


def brussels_art(d, w, h):
    import math
    vgrad(d, [0, 0, w, h], (26, 44, 84), (16, 26, 52), 18)
    cx, cy, r = w * 0.34, h * 0.50, min(w, h) * 0.34
    for i in range(12):
        a = i * math.pi / 6
        sx = cx + math.cos(a) * r
        sy = cy + math.sin(a) * r
        d.ellipse([sx - 2.6, sy - 2.6, sx + 2.6, sy + 2.6], fill=(240, 204, 100))
    d.ellipse([cx - r * 0.46, cy - r * 0.46, cx + r * 0.46, cy + r * 0.46],
              outline=(216, 180, 100), width=1)
    ex, ey = w * 0.68, h * 0.42
    d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=(226, 190, 106))
    d.ellipse([ex - 9.4, ey - 9.4, ex + 9.4, ey + 9.4], fill=(198, 160, 80))
    d.arc([ex - 6.6, ey - 6.6, ex + 6.6, ey + 6.6], 40, 320, fill=(252, 246, 228),
          width=2)
    d.line([(ex - 6.4, ey - 2.6), (ex + 2.2, ey - 2.6)], fill=(252, 246, 228), width=2)
    d.line([(ex - 6.4, ey + 1.4), (ex + 2.2, ey + 1.4)], fill=(252, 246, 228), width=2)
    for i, bh in enumerate([7, 10, 14, 18, 22]):
        bx = w * 0.80 + i * 6.4
        d.rectangle([bx, h * 0.84 - bh, bx + 4.4, h * 0.84], fill=(118, 154, 208))


def gaza_art(d, w, h):
    vgrad(d, [0, 0, w, h], (240, 222, 192), (220, 198, 164), 16)
    d.rectangle([0, h * 0.90, w, h], fill=(202, 180, 146))
    # broken block
    d.rectangle([w * 0.05, h * 0.46, w * 0.40, h * 0.90], fill=(152, 140, 124))
    d.polygon([(w * 0.05, h * 0.46), (w * 0.13, h * 0.34),
               (w * 0.19, h * 0.44), (w * 0.25, h * 0.30),
               (w * 0.32, h * 0.42), (w * 0.40, h * 0.36),
               (w * 0.40, h * 0.52), (w * 0.05, h * 0.52)],
              fill=(152, 140, 124))
    for i in range(4):
        d.rectangle([w * (0.09 + i * 0.075), h * 0.58, w * (0.13 + i * 0.075),
                     h * 0.72], fill=(88, 80, 70))
    d.rectangle([w * 0.42, h * 0.58, w * 0.66, h * 0.90], fill=(170, 156, 138))
    d.polygon([(w * 0.42, h * 0.58), (w * 0.50, h * 0.50),
               (w * 0.58, h * 0.60), (w * 0.66, h * 0.54),
               (w * 0.66, h * 0.62), (w * 0.42, h * 0.62)],
              fill=(170, 156, 138))
    d.rectangle([w * 0.48, h * 0.64, w * 0.54, h * 0.78], fill=(86, 78, 68))
    # dust
    for sx, sy, sr in [(0.22, 0.26, 24), (0.31, 0.18, 17), (0.15, 0.19, 13)]:
        d.ellipse([w * sx - sr, h * sy - sr * 0.75, w * sx + sr,
                   h * sy + sr * 0.75], fill=(198, 190, 178))
    # aid roundel: white disc, red crescent
    rx, ry, rr = w * 0.82, h * 0.52, min(w, h) * 0.20
    d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(250, 248, 242))
    d.ellipse([rx - rr * 0.62, ry - rr * 0.70, rx + rr * 0.62, ry + rr * 0.70],
              fill=(188, 44, 40))
    d.ellipse([rx - rr * 0.34, ry - rr * 0.74, rx + rr * 0.90, ry + rr * 0.66],
              fill=(250, 248, 242))


def doha_art(d, w, h):
    vgrad(d, [0, 0, w, h], (14, 34, 30), (22, 54, 44), 16)
    d.ellipse([-w * 0.15, h * 0.34, w * 1.15, h * 1.55], fill=(28, 88, 58))
    d.ellipse([-w * 0.15, h * 0.48, w * 1.15, h * 1.55], fill=(40, 116, 70))
    d.arc([w * 0.04, h * 0.06, w * 0.96, h * 0.90], 198, 342, fill=(240, 242, 234),
          width=3)
    for i in range(9):
        import math
        a = math.radians(202 + i * 17)
        x = w * 0.5 + math.cos(a) * w * 0.46
        y = h * 0.48 + math.sin(a) * h * 0.42
        d.ellipse([x - 1.7, y - 1.7, x + 1.7, y + 1.7], fill=(246, 216, 122))
    bx, by, br = w * 0.47, h * 0.58, min(w, h) * 0.21
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=(250, 248, 240))
    d.ellipse([bx - br * 0.36, by - br * 0.38, bx + br * 0.30, by + br * 0.28],
              fill=(32, 32, 30))
    for a in range(5):
        import math
        ang = math.radians(a * 72 + 18)
        px = bx + math.cos(ang) * br * 0.66
        py = by + math.sin(ang) * br * 0.66
        d.polygon([(px, py - 2.4), (px + 2.2, py + 1.2), (px - 2.2, py + 1.2)],
                  fill=(32, 32, 30))
    d.rectangle([w * 0.80, h * 0.50, w * 0.96, h * 0.80], outline=(246, 246, 238),
                width=1)


def ebola_art(d, w, h):
    import math
    vgrad(d, [0, 0, w, h], (252, 240, 232), (243, 221, 211), 14)
    cx, cy, r = w * 0.66, h * 0.50, min(w, h) * 0.24
    for i in range(16):
        a = i * 2 * math.pi / 16
        d.line([(cx + math.cos(a) * r, cy + math.sin(a) * r),
                (cx + math.cos(a) * (r + 5), cy + math.sin(a) * (r + 5))],
               fill=(174, 50, 38), width=1)
        d.ellipse([cx + math.cos(a) * (r + 5.6) - 1.5,
                   cy + math.sin(a) * (r + 5.6) - 1.5,
                   cx + math.cos(a) * (r + 5.6) + 1.5,
                   cy + math.sin(a) * (r + 5.6) + 1.5], fill=(174, 50, 38))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(184, 56, 42))
    d.ellipse([cx - r * 0.46, cy - r * 0.52, cx + r * 0.08, cy - r * 0.04],
              fill=(212, 96, 76))
    for i, bh in enumerate([7, 11, 15, 19, 24]):
        bx = w * 0.07 + i * 7.4
        d.rectangle([bx, h * 0.86 - bh, bx + 4.8, h * 0.86], fill=(174, 50, 38))


def singapore_art(d, w, h):
    vgrad(d, [0, 0, w, h], (28, 72, 90), (36, 92, 102), 16)
    d.rectangle([0, h * 0.68, w, h], fill=(22, 52, 64))
    # quay
    d.rectangle([0, h * 0.62, w, h * 0.70], fill=(58, 74, 78))
    # cranes
    for cx in (0.10, 0.40, 0.70):
        x = w * cx
        d.line([(x, h * 0.70), (x, h * 0.16)], fill=(228, 198, 140), width=2)
        d.line([(x, h * 0.16), (x + 26, h * 0.16)], fill=(228, 198, 140), width=2)
        d.line([(x, h * 0.26), (x + 20, h * 0.16)], fill=(228, 198, 140), width=1)
        d.line([(x + 22, h * 0.16), (x + 22, h * 0.30)], fill=(206, 176, 122), width=1)
        d.rectangle([x + 17, h * 0.30, x + 27, h * 0.40], fill=(186, 156, 104))
    # containers
    cols = [(198, 98, 64), (54, 116, 150), (210, 170, 86), (88, 132, 94),
            (176, 74, 78)]
    for row in range(3):
        for i in range(8):
            cx = w * 0.02 + i * (w * 0.122)
            cy = h * 0.92 - row * (h * 0.105)
            d.rectangle([cx, cy - h * 0.10, cx + w * 0.112, cy],
                        fill=cols[(i + row * 2) % 5])
            d.rectangle([cx, cy - h * 0.10, cx + w * 0.112, cy - h * 0.10 + 1.5],
                        fill=(255, 255, 255))
    # ship
    d.polygon([(w * 0.50, h * 1.02), (w * 1.02, h * 1.02), (w * 0.96, h * 0.90),
               (w * 0.56, h * 0.90)], fill=(14, 28, 36))


def storm_art(d, w, h):
    vgrad(d, [0, 0, w, h], (44, 56, 74), (92, 100, 110), 18)
    for sx, sy, r in [(0.26, 0.20, 30), (0.48, 0.12, 26), (0.70, 0.20, 22),
                      (0.38, 0.30, 24), (0.58, 0.28, 22)]:
        d.ellipse([w * sx - r, h * sy - r * 0.62, w * sx + r,
                   h * sy + r * 0.72], fill=(108, 118, 132))
    d.ellipse([w * 0.22, h * 0.06, w * 0.76, h * 0.40], fill=(98, 108, 124))
    d.ellipse([w * 0.28, h * 0.14, w * 0.52, h * 0.36], fill=(118, 128, 142))
    d.polygon([(w * 0.44, h * 0.32), (w * 0.53, h * 0.32), (w * 0.47, h * 0.54),
               (w * 0.55, h * 0.54), (w * 0.41, h * 0.86), (w * 0.46, h * 0.60),
               (w * 0.38, h * 0.60)], fill=(250, 210, 96))
    for i in range(10):
        x = w * (0.06 + i * 0.095)
        d.line([(x, h * 0.44), (x - 6, h * 0.70)], fill=(146, 172, 194), width=1)
    # pylon, leaning
    px, py = w * 0.84, h * 0.98
    top = (px - 14, h * 0.30)
    d.line([(px - 12, py), top], fill=(26, 32, 40), width=2)
    d.line([(px + 12, py), (top[0] + 6, top[1])], fill=(26, 32, 40), width=2)
    for k in range(3):
        yy = h * (0.44 + k * 0.16)
        d.line([(px - 11 + k * 1.5, yy), (px + 11 - k * 1.5, yy)],
               fill=(26, 32, 40), width=1)
        d.line([(px - 12 + k * 1.5, yy + h * 0.10),
                (px + 12 - k * 1.5, yy)], fill=(26, 32, 40), width=1)
    d.line([(px - 20, h * 0.36), (px + 20, h * 0.36)], fill=(26, 32, 40), width=2)


def nfl_art(d, w, h):
    vgrad(d, [0, 0, w, h], (24, 56, 38), (32, 72, 48), 14)
    for i in range(7):
        d.rectangle([0, h * (0.46 + i * 0.075), w, h * (0.46 + i * 0.075) + 0.8],
                    fill=(56, 100, 64))
    d.rectangle([w * 0.10, 0, w * 0.12, h], fill=(228, 232, 226))
    d.rectangle([w * 0.88, 0, w * 0.90, h], fill=(228, 232, 226))
    for i in range(6):
        yy = h * (0.30 + i * 0.09)
        d.rectangle([w * 0.30, yy, w * 0.34, yy + 1], fill=(206, 214, 204))
        d.rectangle([w * 0.66, yy, w * 0.70, yy + 1], fill=(206, 214, 204))
    cx, cy = w * 0.5, h * 0.50
    d.ellipse([cx - 22, cy - 13, cx + 22, cy + 13], fill=(152, 82, 44))
    d.ellipse([cx - 22, cy - 13, cx + 22, cy + 13], outline=(96, 50, 28), width=1)
    d.line([(cx - 7, cy), (cx + 7, cy)], fill=(250, 248, 238), width=1)
    for i in range(4):
        d.line([(cx - 3.6 + i * 2.4, cy - 3), (cx - 3.6 + i * 2.4, cy + 3)],
               fill=(250, 248, 238), width=1)
    for lx in (0.20, 0.80):
        d.line([(w * lx, h * 0.04), (w * lx, h * 0.26)], fill=(88, 96, 92), width=1)
        d.rectangle([w * lx - 9, h * 0.0, w * lx + 9, h * 0.06],
                    fill=(246, 234, 182))


def brasilia_art(d, w, h):
    vgrad(d, [0, 0, w, h], (168, 202, 232), (226, 228, 206), 18)
    d.rectangle([0, h * 0.74, w, h], fill=(146, 166, 112))
    d.ellipse([w * 0.06, h * 0.34, w * 0.30, h * 0.62], fill=(250, 250, 246))
    d.polygon([(w * 0.34, h * 0.58), (w * 0.56, h * 0.58), (w * 0.50, h * 0.42),
               (w * 0.40, h * 0.42)], fill=(250, 250, 246))
    d.ellipse([w * 0.36, h * 0.52, w * 0.54, h * 0.66], fill=(244, 244, 238))
    # palacio: slab on columns
    d.rectangle([w * 0.58, h * 0.44, w * 0.94, h * 0.50], fill=(252, 252, 248))
    d.rectangle([w * 0.58, h * 0.50, w * 0.94, h * 0.54], fill=(238, 238, 232))
    for i in range(7):
        cx = w * (0.60 + i * 0.05)
        d.rectangle([cx, h * 0.54, cx + 2.6, h * 0.80], fill=(250, 250, 246))
    d.rectangle([w * 0.56, h * 0.80, w * 0.96, h * 0.84], fill=(246, 246, 240))
    # palms
    for px in (0.99, 0.02):
        d.rectangle([w * px - 1.2, h * 0.42, w * px + 1.2, h * 0.82],
                    fill=(96, 118, 74))


def london_art(d, w, h):
    vgrad(d, [0, 0, w, h], (28, 42, 66), (54, 68, 90), 16)
    d.rectangle([0, h * 0.88, w, h], fill=(20, 30, 46))
    d.polygon([(w * 0.04, h * 0.28), (w * 0.40, h * 0.24), (w * 0.42, h * 0.66),
               (w * 0.06, h * 0.70)], fill=(248, 246, 238))
    d.polygon([(w * 0.04, h * 0.28), (w * 0.23, h * 0.46), (w * 0.40, h * 0.24)],
              fill=(230, 226, 214))
    for i in range(3):
        d.line([(w * 0.09, h * (0.42 + i * 0.08)), (w * 0.34, h * (0.40 + i * 0.08))],
               fill=(152, 148, 138), width=1)
    d.ellipse([w * 0.27, h * 0.52, w * 0.35, h * 0.62], fill=(160, 44, 38))
    # reservist
    fx = w * 0.66
    d.ellipse([fx - 6.5, h * 0.26, fx + 6.5, h * 0.40], fill=(216, 210, 196))
    d.polygon([(fx - 9, h * 0.29), (fx - 6.5, h * 0.19), (fx + 6.5, h * 0.19),
               (fx + 9, h * 0.29), (fx + 6, h * 0.32), (fx - 6, h * 0.32)],
              fill=(164, 172, 142))
    d.polygon([(fx - 11, h * 0.42), (fx + 11, h * 0.42), (fx + 14, h * 0.76),
               (fx - 14, h * 0.76)], fill=(96, 112, 90))
    d.rectangle([fx - 11, h * 0.56, fx + 11, h * 0.60], fill=(72, 86, 68))
    d.line([(fx - 10, h * 0.50), (fx - 17, h * 0.66)], fill=(96, 112, 90), width=3)
    d.line([(fx + 10, h * 0.50), (fx + 17, h * 0.66)], fill=(96, 112, 90), width=3)
    for i in range(3):
        d.arc([fx + 18 + i * 5, h * 0.28 - i * 3, fx + 40 + i * 5, h * 0.60 + i * 3],
              300, 60, fill=(188, 174, 136), width=1)


ART = {"hk": hk_art, "travel": travel_art, "delhi": delhi_art,
       "kyiv": kyiv_art, "brussels": brussels_art, "gaza": gaza_art,
       "doha": doha_art, "ebola": ebola_art, "singapore": singapore_art,
       "storm": storm_art, "nfl": nfl_art, "brasilia": brasilia_art,
       "london": london_art}


def art_box(img, box, name, radius=1.5):
    x0, y0, x1, y1 = box
    w, h = int(x1 - x0), int(y1 - y0)
    sub, sd = canvas(w, h)
    ART[name](sd, w, h)
    blit(img, sub, x0, y0, radius)


# ------------------------------------------------------------------- data
LEADS = [
    dict(n=1, region="EAST ASIA", place="HONG KONG", field="ANNIVERSARY",
         cred="CONFIRMED",
         head="Hong Kong marks a year since its deadliest fire",
         body="168 people died at Wang Fuk Court on 26 November 2025. More "
              "than 96% of its 1,984 households have signed the HK$6.8bn "
              "buy-out; mourners gathered at Kwong Fuk Park, Tai Po.",
         src="AP · AFP · SCMP", tag=("WANG FUK COURT · ONE YEAR ON", "168 DEAD"),
         ill="hk"),
    dict(n=2, region="N. AMERICA", place="UNITED STATES", field="TRAVEL",
         cred="OFFICIAL",
         head="Thanksgiving week travel: 81.5 million Americans",
         body="AAA projects 81.5m people will go 50 miles or more between 24 "
              "and 30 November, 72.9m of them by car — 0.1% below last "
              "year's record.",
         src="AAA", tag=("THANKSGIVING WEEK", "81.5M"),
         ill="travel"),
    dict(n=3, region="SOUTH ASIA", place="NEW DELHI", field="CONSTITUTION",
         cred="OFFICIAL",
         head="India reads its Constitution aloud, 77 years on",
         body="Constitution Day: the Preamble was read in 23 languages "
              "through MyGov and at Parliament House from 05:30 UTC, 77 "
              "years after the Constituent Assembly adopted it in 1949.",
         src="PIB · PRID 2341449, 2342098", tag=("CONSTITUTION DAY", "23 LANGUAGES"),
         ill="delhi"),
]

GRID = [
    dict(n=4, region="EUROPE", place="KYIV", field="WAR", cred="CONFIRMED",
         head="Russian missiles and 113 drones hit Ukraine",
         body="At least 7 injured in Kyiv; 10 killed and 58 hurt across "
              "Ukraine, with outages in 7 oblasts.",
         src="Reuters · Al Jazeera · Kyiv Independent",
         tag=("BALLISTIC STRIKES", "113 DRONES"), ill="kyiv"),
    dict(n=5, region="EUROPE", place="BRUSSELS", field="SUMMIT",
         cred="CONFIRMED",
         head="EU leaders agree a €45bn loan for Ukraine",
         body="The 2027 loan covers part of a €70bn gap; a €1.582trn budget "
              "for 2028–34 was also on the table.",
         src="AP · Straits Times", tag=("EU SUMMIT", "€45BN"), ill="brussels"),
    dict(n=6, region="MIDDLE EAST", place="GAZA", field="CEASEFIRE",
         cred="CONFIRMED",
         head="At least nine die in a third night of Gaza strikes",
         body="A third straight night despite the ceasefire; among the dead "
              "was Hamas-appointed deputy education minister Khaled Abu "
              "Nada, 56.",
         src="Reuters", tag=("DEIR AL-BALAH", "≥9 KILLED"), ill="gaza"),
    dict(n=7, region="MIDDLE EAST", place="DOHA", field="FOOTBALL",
         cred="OFFICIAL",
         head="U-17 World Cup plays its last group games",
         body="Eight matches at Aspire Zone from 13:00 UTC, among them "
              "Morocco–Spain and China–Fiji.",
         src="FIFA", tag=("U-17 WORLD CUP", "8 MATCHES"), ill="doha"),
    dict(n=8, region="AFRICA", place="DR CONGO", field="OUTBREAK",
         cred="CONFIRMED",
         head="Ebola cases in DR Congo pass 12,000",
         body="12,021 cases and 5,904 deaths from the Bundibugyo species, "
              "in 8 of 26 provinces.",
         src="Reuters, 05:29 UTC", tag=("EBOLA", "12,021 CASES"), ill="ebola"),
    dict(n=9, region="SE ASIA", place="SINGAPORE", field="TRADE",
         cred="OFFICIAL",
         head="Singapore and Malaysia push back on US tariffs",
         body="Both reject the excess-capacity charge behind proposed "
              "tariffs of up to 20% and 18%.",
         src="CNA · AP", tag=("US TARIFFS", "20% · 18%"), ill="singapore"),
    dict(n=10, region="N. AMERICA", place="US EAST", field="WEATHER",
         cred="CONFIRMED",
         head="Nor'easter leaves 358,007 customers without power",
         body="Outages at 12:00 UTC: Missouri 125,718 and Virginia 123,965, "
              "as the storm moved up the coast.",
         src="PowerOutage.us via Men's Journal", tag=("NOR'EASTER", "358,007"),
         ill="storm"),
    dict(n=11, region="N. AMERICA", place="UNITED STATES",
         field="NFL", cred="OFFICIAL",
         head="Thanksgiving tripleheader runs into the night",
         body="Bears at Lions 18:00 UTC, Eagles at Cowboys 21:30, Chiefs at "
              "Bills 01:20 UTC on 27 November.",
         src="NFL.com · USA Today", tag=("NFL THANKSGIVING", "3 GAMES"),
         ill="nfl"),
    dict(n=12, region="S. AMERICA", place="BRASÍLIA", field="POLITICS",
         cred="REPORTED",
         head="Lula sounds out Trabuco for finance minister",
         body="Two sources say the president approached Bradesco chairman "
              "Luiz Carlos Trabuco about the post.",
         src="Reuters", tag=("BRAZIL CABINET", None), ill="brasilia"),
    dict(n=13, region="EUROPE", place="LONDON", field="DEFENCE",
         cred="OFFICIAL",
         head="Britain calls on 100,000 strategic reservists",
         body="The first such approach since the Cold War, confirmed by "
              "Defence Secretary Wes Streeting.",
         src="Sky News · The Times", tag=("RESERVE CALL-OUT", "100,000"),
         ill="london"),
]

ALSO = [
    dict(n=14, region="OCEANIA", head="Victoria's Coalition costings: a "
         "$14.47bn “asset recycling” plan, 90-year sewage lease included",
         src="Guardian · ABC"),
    dict(n=15, region="OCEANIA", head="Australia on track for −42% by 2030, "
         "but its 2035 target slips", src="Guardian"),
    dict(n=16, region="AFRICA", head="$600m sought to revive four Zimbabwe "
         "gold mines", src="Reuters 12:36 UT"),
    dict(n=17, region="AFRICA", head="Rwanda raises its rate 75bp to 9.5% as "
         "inflation runs at 19.5%", src="Reuters 08:35 UT"),
    dict(n=18, region="AFRICA", head="Hetero starts shipping generic "
         "lenacapavir to Africa", src="Reuters"),
    dict(n=19, region="AFRICA", head="Tiger Brands sees a hard year: HEPS "
         "+10.5%, revenue R33.4bn", src="Reuters 06:09 UT"),
    dict(n=20, region="OCEANIA", head="Liberal senator Leah Blyth defects to "
         "One Nation", src="Guardian"),
    dict(n=21, region="S. AMERICA", head="Brazil weighs inviting another "
         "Argentine official, not Milei, to Lula's 5 Jan 2027 inauguration",
         src="Anadolu · UOL"),
    dict(n=22, region="S. AMERICA", head="Peru's north coast on red alert for "
         "an extraordinary coastal El Niño", src="Senamhi 481"),
    dict(n=23, region="EAST ASIA", head="China rejects the US overcapacity "
         "charge as a “false premise”", src="AP · CNA"),
    dict(n=24, region="EAST ASIA", head="Tokyo-area data-centre boom meets a "
         "resident revolt", src="Reuters via CNA"),
    dict(n=25, region="EAST ASIA", head="Russia's farm exports to China "
         "surge: $8bn in nine months, +42%", src="SCMP"),
    dict(n=26, region="SOUTH ASIA", head="India rejects the US tariff "
         "premise", src="AP"),
    dict(n=27, region="SOUTH ASIA", head="Hasina's ex-deputy press secretary "
         "and two others arrested in Dhaka", src="BSS · Daily Star · TBS"),
    dict(n=28, region="SOUTH ASIA", head="26/11 remembered in Mumbai: 166 "
         "victims, 18 years on", src="ANI"),
    dict(n=29, region="MIDDLE EAST", head="Iraq gives eight French IS "
         "members life terms; two get 15 years", src="AFP via Arab News"),
    dict(n=30, region="SE ASIA", head="Nvidia halts server shipments to four "
         "Southeast Asian markets", src="FT"),
    dict(n=31, region="SE ASIA", head="CPTPP and ASEAN trade ministers meet "
         "in Hanoi as US tariffs land", src="Reuters"),
]

UTC = [("01:00", "Hong Kong mourners"), ("05:30", "Delhi reads Preamble"),
       ("08:35", "Rwanda rate hike"), ("12:00", "US storm outages"),
       ("12:36", "Zimbabwe gold deal"), ("13:00", "Doha U-17 kick-offs"),
       ("18:00", "Bears at Lions")]

NUMBERS = [("81.5m", ["Americans travel,", "24–30 November"]),
           ("12,021", ["Ebola cases,", "DR Congo"]),
           ("358,007", ["customers without", "power, US East"]),
           ("€45bn", ["EU loan for", "Ukraine, 2027"]),
           ("168", ["dead, Hong Kong", "fire a year ago"]),
           ("19.5%", ["Rwanda inflation,", "October, y/y"])]

DATE_CHECK = (
    "Every story here happened, or was first reported, on Thursday 26 "
    "November 2026 (UTC). Left out as other days' news: US tariffs on 14 "
    "partners (announced Wed 25 Nov; today has only the reactions) · Macy's "
    "100th parade (postponed to Sat 28 Nov) · Cairo Ring Road tanker fire, "
    "31 dead (Wed 25 Nov) · Beijing–Irkutsk train relaunch (Wed 25) · NZ "
    "dollar at a 17-year low (Mon 23) · FedEx MD-11 overrun in Miami (Wed "
    "25, 8:26pm EST) · Houthi strike on Jizan port (Wed 25) · Andy Taylor's "
    "death, the Anmer Hall break-in (Mon 23) · Iowa lead-azide detonation "
    "(Wed 25) · Jolie–Pitt winery settlement, Musk's SpaceX share pledge "
    "(Wed 25) · North Korea's nuclear inspection, the birthright order "
    "blocked, UN peacekeepers pulling Ebola workers out (Wed 25) · Kroger's "
    "cuts (13 Oct).")

# story number -> (lon, lat) of the place it reports
PIN_LL = {
    1: (114.2, 22.3), 2: (-86.0, 38.0), 3: (77.2, 28.6), 4: (30.5, 50.4),
    5: (4.4, 50.8), 6: (34.4, 31.4), 7: (51.5, 25.3), 8: (23.0, -3.0),
    9: (103.8, 1.3), 10: (-80.0, 37.0), 11: (-83.0, 42.3),
    12: (-47.9, -15.8), 13: (-0.1, 51.5),
}

# ------------------------------------------------------------------- map
LAND = [
    # North America
    [(-168, 65), (-160, 70), (-140, 70), (-125, 70), (-110, 68), (-95, 68),
     (-85, 66), (-80, 62), (-78, 57), (-70, 54), (-64, 49), (-60, 46),
     (-66, 44), (-70, 42), (-74, 40), (-76, 36), (-80, 32), (-81, 26),
     (-84, 30), (-89, 29), (-94, 29), (-97, 26), (-97, 21), (-94, 18),
     (-90, 15), (-86, 13), (-83, 9), (-79, 9), (-82, 14), (-88, 21),
     (-92, 20), (-97, 16), (-102, 18), (-106, 21), (-110, 24), (-114, 29),
     (-117, 33), (-122, 37), (-124, 42), (-124, 47), (-130, 54), (-136, 58),
     (-150, 59), (-158, 57), (-163, 60), (-168, 65)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-19, 76), (-25, 80), (-40, 80),
     (-55, 76), (-58, 70), (-52, 62), (-45, 60)],
    # South America
    [(-79, 9), (-75, 11), (-71, 12), (-64, 10), (-60, 7), (-52, 5), (-50, 0),
     (-44, -2), (-35, -8), (-39, -14), (-41, -22), (-48, -26), (-53, -33),
     (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-69, -54), (-72, -54),
     (-73, -49), (-73, -43), (-72, -37), (-71, -30), (-70, -20), (-70, -18),
     (-75, -15), (-77, -12), (-80, -5), (-81, 1), (-79, 9)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (33, 31),
     (35, 28), (35, 24), (37, 22), (39, 20), (40, 15), (43, 12), (48, 11),
     (51, 12), (51, 10), (48, 5), (42, -1), (40, -8), (39, -15), (36, -20),
     (35, -24), (33, -27), (27, -33), (20, -35), (17, -32), (15, -27),
     (12, -18), (13, -12), (9, -1), (9, 4), (6, 4), (-2, 5), (-8, 5),
     (-13, 8), (-17, 14), (-17, 21), (-16, 24), (-13, 28), (-9, 31), (-6, 35)],
    # Madagascar
    [(43, -16), (47, -14), (50, -16), (47, -25), (44, -25), (43, -16)],
    # Eurasia
    [(-9, 43), (-9, 37), (-6, 36), (-2, 37), (0, 39), (3, 42), (7, 44),
     (10, 44), (13, 45), (15, 42), (18, 40), (19, 42), (21, 40), (23, 37),
     (24, 38), (26, 40), (28, 41), (30, 46), (33, 46), (35, 45), (38, 47),
     (40, 48), (42, 50), (40, 52), (38, 55), (35, 58), (30, 60), (28, 61),
     (30, 64), (28, 66), (25, 67), (20, 69), (15, 68), (12, 65), (10, 62),
     (5, 60), (5, 58), (8, 57), (10, 57), (18, 56), (21, 55), (24, 58),
     (21, 60), (18, 60), (16, 58), (13, 55), (8, 55), (5, 53), (2, 51),
     (0, 49), (-2, 49), (-5, 48), (-2, 44), (-9, 43)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-5, 50)],
    # Asia, from Turkey east
    [(26, 41), (30, 41), (36, 36), (36, 33), (34, 28), (35, 24), (38, 21),
     (40, 15), (43, 12), (45, 12), (48, 14), (52, 15), (55, 17), (58, 20),
     (59, 22), (57, 24), (52, 25), (50, 26), (48, 28), (49, 30), (50, 29),
     (54, 26), (56, 27), (57, 27), (61, 25), (66, 25), (67, 24), (72, 20),
     (73, 16), (76, 10), (77, 8), (80, 10), (80, 13), (82, 16), (86, 20),
     (88, 22), (92, 16), (93, 17), (94, 16), (97, 10), (99, 7), (100, 6),
     (103, 1), (104, 2), (103, 5), (100, 8), (98, 10), (98, 13), (100, 13),
     (101, 12), (103, 10), (105, 9), (107, 11), (109, 12), (109, 15),
     (106, 17), (108, 18), (110, 20), (114, 22), (118, 25), (120, 27),
     (122, 29), (121, 31), (120, 34), (122, 37), (120, 35), (119, 35),
     (118, 39), (120, 40), (122, 40), (124, 40), (126, 41), (128, 42),
     (130, 42), (132, 43), (135, 45), (138, 46), (140, 48), (142, 50),
     (141, 52), (142, 54), (143, 59), (150, 60), (155, 59), (158, 52),
     (160, 55), (162, 58), (162, 60), (170, 66), (178, 65), (178, 68),
     (170, 69), (160, 69), (150, 71), (140, 72), (130, 72), (120, 73),
     (110, 74), (100, 77), (90, 75), (80, 73), (70, 72), (60, 69),
     (50, 68), (45, 68), (40, 66), (35, 65), (33, 67), (30, 70),
     (25, 71), (18, 69), (20, 64), (25, 60), (28, 59), (30, 60),
     (28, 61), (24, 59), (21, 60), (24, 58), (28, 55), (30, 52),
     (32, 50), (35, 48), (38, 47), (40, 48), (38, 45), (36, 42),
     (33, 42), (30, 41), (26, 41)],
    # Indochina / Malaya
    [(95, 5), (100, 0), (104, -3), (106, -6), (102, -4), (98, 2), (95, 5)],
    # Sumatra
    [(95, 6), (100, 1), (104, -6), (101, -3), (97, 3), (95, 6)],
    # Java
    [(105, -6), (110, -7), (114, -8), (114, -9), (108, -8), (105, -7)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 2), (117, -2), (113, -3), (110, -2),
     (109, 1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (137, -7), (132, -4), (131, -1)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 43), (139, 38), (136, 34), (132, 33), (130, 31)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (146, -15),
     (143, -13), (142, -11), (142, -14), (141, -17), (140, -18), (136, -15),
     (135, -12), (132, -11), (130, -12), (126, -14), (122, -17), (118, -20),
     (114, -22), (113, -22)],
    # New Zealand
    [(167, -45), (169, -43), (172, -41), (174, -39), (176, -38), (178, -37),
     (175, -37), (174, -41), (172, -43), (169, -46), (167, -45)],
]


def in_poly(lon, lat, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            if lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                inside = not inside
        j = i
    return inside


def draw_map(d, box, pins, sep=12.0, max_push=25.0):
    x0, y0, x1, y1 = box
    lon0, lon1, lat1, lat0 = -170.0, 190.0, 80.0, -56.0
    d.rectangle(box, fill=(246, 245, 238))
    step, r = 3.6, 1.1
    gy = y0 + 4
    while gy < y1 - 3:
        lat = lat1 - (gy - y0) / (y1 - y0) * (lat1 - lat0)
        gx = x0 + 4
        while gx < x1 - 3:
            lon = lon0 + (gx - x0) / (x1 - x0) * (lon1 - lon0)
            if any(in_poly(lon, lat, p) for p in LAND):
                d.ellipse([gx - r, gy - r, gx + r, gy + r],
                          fill=(176, 179, 164))
            gx += step
        gy += step
    rad = 4.9
    pts = []
    for n, (lon, lat), color in pins:
        ax = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
        ay = y0 + (lat1 - lat) / (lat1 - lat0) * (y1 - y0)
        pts.append([n, ax, ay, ax, ay, color])
    for _ in range(260):
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][1] - pts[i][1]
                dy = pts[j][2] - pts[i][2]
                dist = (dx * dx + dy * dy) ** 0.5
                if dist < sep:
                    if dist < 0.01:
                        dx, dy, dist = 0.0, -1.0, 1.0
                    push = (sep - dist) / 2.0 + 0.15
                    ux, uy = dx / dist, dy / dist
                    pts[i][1] -= ux * push
                    pts[i][2] -= uy * push
                    pts[j][1] += ux * push
                    pts[j][2] += uy * push
        for pt in pts:                      # spring back towards true place
            dx, dy = pt[3] - pt[1], pt[4] - pt[2]
            dist = (dx * dx + dy * dy) ** 0.5
            if dist > max_push:
                pt[1] = pt[3] - dx / dist * max_push
                pt[2] = pt[4] - dy / dist * max_push
            else:
                pt[1] += dx * 0.05
                pt[2] += dy * 0.05
            pt[1] = min(max(pt[1], x0 + rad + 1.2), x1 - rad - 1.2)
            pt[2] = min(max(pt[2], y0 + rad + 1.2), y1 - rad - 1.2)
    for n, px, py, ax, ay, color in pts:
        if abs(px - ax) + abs(py - ay) > 2.6:
            d.line([(ax, ay), (px, py)], fill=(132, 130, 118), width=1)
            d.ellipse([ax - 1.7, ay - 1.7, ax + 1.7, ay + 1.7], fill=color)
            d.ellipse([ax - 0.7, ay - 0.7, ax + 0.7, ay + 0.7], fill=WHITE)
        d.ellipse([px - rad - 1.1, py - rad - 1.1, px + rad + 1.1,
                   py + rad + 1.1], fill=WHITE)
        d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=color)
        put(d, px, py - 0.2, str(n), F("cond_b", 6.5 if n < 10 else 5.8),
            WHITE, anchor="mm")
    d.rectangle(box, outline=(204, 201, 186), width=1)


# ---------------------------------------------------------------- masthead
def masthead(img, d):
    d.rectangle([M, 8, M + CW, 9.4], fill=RULE)
    put(d, M, 13.6, "THE WORLD IN ONE DAY", F("sans_b", 6.9), RED, 1.15)
    right = ("31 STORIES  ·  9 REGIONS  ·  EVERY ONE DATED "
             "THURSDAY 26 NOVEMBER 2026 (UTC)")
    fr = F("sans_sb", 5.1)
    put(d, M + CW - tlen(d, right, fr, 0.5), 14.8, right, fr, INK, 0.5)
    y = 24
    date = "Thursday 26 November 2026"
    size = fit(d, date, "date", CW - 30, 86, tracking=-0.9)
    f = F("date", size)
    tw = tlen(d, date, f, -0.9)
    put(d, M + (CW - tw) / 2, y, date, f, INK, -0.9)
    bb = f.getbbox(date)
    y2 = y + bb[3] + 1
    deck = ("Hong Kong a year after its deadliest fire  ·  America at the "
            "Thanksgiving table  ·  India reads its Constitution aloud")
    fd = F("serif_i", 8.6)
    put(d, M + (CW - tlen(d, deck, fd, 0.1)) / 2, y2, deck, fd, RED, 0.1)
    return y2 + fd.getbbox(deck)[3] + 4


def utc_strip(img, d, y, h=46):
    d.rectangle([M, y, M + CW, y + h], fill=NAVY)
    lab_w = 108
    put(d, M + 7, y + 6.4, "THE DAY", F("cond_b", 7.2), GOLD, 0.95)
    put(d, M + 7, y + 16.0, "IN UTC", F("cond_b", 7.2), GOLD, 0.95)
    put(d, M + 7, y + 29.6, "00:00 – 24:00", F("cond_b", 5.4),
        (206, 200, 186), 0.2)
    n = len(UTC)
    cw = (CW - lab_w - 6) / n
    for i, (tm, ev) in enumerate(UTC):
        x = M + lab_w + i * cw
        if i:
            d.rectangle([x - 3.5, y + 8, x - 2.8, y + h - 8], fill=(74, 86, 102))
        put(d, x + 3.5, y + 6.0, tm, F("cond_b", 9.0), GOLD, 0.4)
        fs = 6.2
        while tlen(d, ev, F("sans", fs), 0.1) > cw - 8 and fs > 3.8:
            fs -= 0.2
        put(d, x + 3.5, y + 21.0, ev, F("sans", fs), (247, 245, 238), 0.1)
        put(d, x + 3.5, y + 31.0, "UTC", F("sans_b", 4.5), (150, 160, 176), 0.35)
    return y + h


def numbers_strip(img, d, y, h=54):
    d.rectangle([M, y, M + CW, y + h], fill=PAPER2)
    d.rectangle([M, y, M + CW, y + 1], fill=RULE)
    d.rectangle([M, y + h - 1, M + CW, y + h], fill=RULE)
    lab_w = 108
    put(d, M + 7, y + 7.5, "THE DAY", F("cond_b", 7.2), RED, 0.95)
    put(d, M + 7, y + 17.1, "IN NUMBERS", F("cond_b", 7.2), RED, 0.95)
    put(d, M + 7, y + 31.2, "as reported", F("sans_i", 4.9), INK3, 0.1)
    n = len(NUMBERS)
    cw = (CW - lab_w - 6) / n
    for i, (num, caps) in enumerate(NUMBERS):
        x = M + lab_w + i * cw
        if i:
            d.rectangle([x - 3.5, y + 10, x - 2.8, y + h - 10], fill=RULE_L)
        fs = fit(d, num, "num", cw - 14, 27.0)
        fb = F("num", fs)
        bb = fb.getbbox(num)
        put(d, x + 3.5, y + 5.4 - bb[1], num, fb, INK, -0.3)
        for j, cap in enumerate(caps):
            put(d, x + 3.5, y + 35.4 + j * 7.6, cap, F("sans", 5.3), INK2, 0.05)
    return y + h


def region_bar(img, d, y):
    counts = {}
    for s in LEADS + GRID + ALSO:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    x = M
    f = F("cond_b", 6.4)
    for reg in REGION_ORDER:
        label = f"{reg} {counts[reg]}"
        tw = tlen(d, label, f, 0.55)
        pw = tw + 9.5
        d.rectangle([x, y, x + 3.0, y + 13.4], fill=REGION[reg])
        d.rectangle([x + 3.0, y, x + pw - 1, y + 13.4], fill=(237, 232, 219))
        put(d, x + 5.8, y + 2.4, label, f, INK, 0.55)
        x += pw + 4.0
    put(d, x + 1, y + 3.4, "region · stories", F("sans_i", 4.9), INK3)
    return y + 14


def lead_block(img, d, y, lead, x0, cw, h_img):
    col = REGION[lead["region"]]
    art_box(img, (x0, y, x0 + cw, y + h_img), lead["ill"], radius=2)
    tmain, tstat = lead["tag"]
    ft = F("cond_black", 9.6)
    tw = tlen(d, tmain, ft, 0.4)
    d.rectangle([x0 + 4, y + 4, x0 + 4 + tw + 10, y + 21.4], fill=WHITE)
    put(d, x0 + 9, y + 7.8, tmain, ft, INK, 0.4)
    if tstat:
        fs = F("cond_black", 9.2)
        sw = tlen(d, tstat, fs, 0.3) + 11
        d.rectangle([x0 + cw - 4 - sw, y + h_img - 21.4, x0 + cw - 4,
                     y + h_img - 4], fill=WHITE)
        put(d, x0 + cw - 4 - sw + 5.5, y + h_img - 18.0, tstat, fs, RED, 0.3)
    yy = y + h_img + 5.4
    num_chip(d, x0, yy, lead["n"], col, r=6.8, fs=8.2)
    meta = f"{lead['place']}  ·  {lead['field']}".upper()
    fm = F("cond_b", 6.2)
    bw = badge_w(d, lead["cred"], 6.0) + 2
    while tlen(d, meta, fm, 0.5) > cw - bw - 20 and fm.size > 4.4:
        fm = F("cond_b", fm.size - 0.2)
    put(d, x0 + 16.5, yy + 1.0, meta, fm, INK2, 0.5)
    badge(d, x0 + cw - bw + 2, yy + 0.4, lead["cred"], fs=6.0, h=9.8)
    yy += 15
    fs = 18.0
    fh = F("serif_b", fs)
    rows = wrap(d, lead["head"], fh, cw)
    while len(rows) > 2 and fs > 13.0:
        fs -= 0.4
        fh = F("serif_b", fs)
        rows = wrap(d, lead["head"], fh, cw)
    rows = rows[:2]
    lh = fs * 1.02
    for i, row in enumerate(rows):
        put(d, x0, yy + i * lh, row, fh, INK)
    yy += lh * len(rows) + 3.6
    n = para(d, x0, yy, lead["body"], F("sans", 6.4), cw, 7.9, INK2, 0.04, 3)
    yy += n * 7.9 + 2.8
    put(d, x0, yy, lead["src"], F("sans_sb", 5.2), INK3, 0.1)
    return yy + 9


def card(img, d, x, y, w, h_img, s):
    col = REGION[s["region"]]
    art_box(img, (x, y, x + w, y + h_img), s["ill"], radius=1.6)
    tmain, tstat = s["tag"]
    ft = F("cond_black", 7.4)
    tw = tlen(d, tmain, ft, 0.35)
    d.rectangle([x + 3, y + 3, x + 3 + tw + 8.4, y + 16], fill=WHITE)
    put(d, x + 7.2, y + 5.5, tmain, ft, INK, 0.35)
    if tstat:
        fs = F("cond_black", 7.0)
        sw = tlen(d, tstat, fs, 0.25) + 9
        d.rectangle([x + w - 3 - sw, y + h_img - 16, x + w - 3, y + h_img - 3],
                    fill=WHITE)
        put(d, x + w - 3 - sw + 4.5, y + h_img - 13.4, tstat, fs, RED, 0.25)
    yy = y + h_img + 4.0
    num_chip(d, x, yy, s["n"], col, r=5.6, fs=7.0)
    fm = F("cond_b", 5.4)
    meta = f"{s['place']}  ·  {s['field']}".upper()
    bwd = badge_w(d, s["cred"], 4.6)
    while tlen(d, meta, fm, 0.4) > w - 24 - bwd and fm.size > 3.8:
        fm = F("cond_b", fm.size - 0.2)
    put(d, x + 13.4, yy + 0.8, meta, fm, INK2, 0.4)
    badge(d, x + w - bwd, yy + 1.4, s["cred"], fs=4.6, h=7.6)
    yy += 12.8
    fs = 12.4
    fh = F("serif_b", fs)
    rows = wrap(d, s["head"], fh, w)
    while len(rows) > 2 and fs > 9.0:
        fs -= 0.25
        fh = F("serif_b", fs)
        rows = wrap(d, s["head"], fh, w)
    rows = rows[:2]
    lh = fs * 1.05
    for i, row in enumerate(rows):
        put(d, x, yy + i * lh, row, fh, INK)
    yy += lh * len(rows) + 2.4
    n = para(d, x, yy, s["body"], F("sans", 5.4), w, 6.5, INK2, 0.02, 2)
    yy += n * 6.5 + 2.0
    put(d, x, yy, s["src"], F("sans_sb", 4.6), INK3, 0.06)
    return yy + 5


def also_block(img, d, box):
    x0, y0, x1, y1 = box
    head = "ALSO ON THURSDAY 26 NOVEMBER"
    fh = F("serif_b", 11.0)
    put(d, x0, y0, head, fh, INK)
    hw = tlen(d, head, fh)
    put(d, x0 + hw + 6, y0 + 2.2, "18 MORE STORIES", F("cond_b", 6.2), RED, 0.6)
    d.rectangle([x0, y0 + 14.0, x1, y0 + 15.0], fill=RULE)
    top = y0 + 19
    ncol, nrow = 3, 6
    gap = 12
    colw = (x1 - x0 - gap * (ncol - 1)) / ncol
    row_h = (y1 - top) / nrow
    fsrc = F("sans", 4.7)
    lh = 6.9
    for i, s in enumerate(ALSO):
        col = i // nrow
        row = i % nrow
        x = x0 + col * (colw + gap)
        y = top + row * row_h
        fm = F("sans", 5.8)
        hx = x + 14
        wmax = colw - 14
        lines = wrap(d, s["head"], fm, wmax)
        while len(lines) > 2 and fm.size > 4.6:
            fm = F("sans", fm.size - 0.15)
            lines = wrap(d, s["head"], fm, wmax)
        lines = lines[:2]
        block = len(lines) * lh + 5.6
        off = max(0.0, (row_h - block) / 2.0)
        d.rectangle([x, y + off + 0.6, x + 2.2, y + off + block - 5.2],
                    fill=REGION[s["region"]])
        put(d, x + 5.4, y + off, str(s["n"]), F("cond_b", 6.0), INK2, 0.1)
        for j, line in enumerate(lines):
            put(d, hx, y + off + j * lh, line, fm, INK, 0.02)
        put(d, x + colw - tlen(d, s["src"], fsrc),
            y + off + len(lines) * lh + 0.6, s["src"], fsrc, INK3, 0.02)
    return y1


def footer(img, d, y):
    x = M
    put(d, x, y, "HOW SURE", F("cond_b", 5.6), INK, 0.75)
    x += tlen(d, "HOW SURE", F("cond_b", 5.6), 0.75) + 6
    for cred, note in [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "on record"),
                       ("REPORTED", "one outlet")]:
        wdb = badge(d, x, y - 1.2, cred, fs=4.9, h=8.6)
        x += wdb + 3.2
        put(d, x, y, note, F("sans", 4.9), INK2, 0.04)
        x += tlen(d, note, F("sans", 4.9), 0.04) + 7
    srcs = ("Sources: AP · Reuters · AFP · BBC · AAA · PIB · FIFA · CNA · "
            "SCMP · Sky News · The Times · Guardian · ABC · Anadolu · UOL · "
            "FT · BSS · Daily Star · TBS · ANI · Senamhi · PowerOutage.us · "
            "NFL.com · USA Today")
    fs = F("sans", 4.6)
    put(d, M + CW - tlen(d, srcs, fs), y, srcs, fs, INK3, 0.02)
    return y + 12


def date_check(img, d, box):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y0 + 1.4], fill=RULE)
    d.rectangle([x0, y0 + 1.4, x1, y1], fill=(247, 237, 232))
    d.rectangle([x0, y0 + 1.4, x0 + 60, y1], fill=RED)
    put(d, x0 + 6.5, y0 + 7.0, "DATE", F("cond_black", 8.6), WHITE, 0.9)
    put(d, x0 + 6.5, y0 + 17.6, "CHECK", F("cond_black", 8.6), WHITE, 0.9)
    f = F("sans", 5.5)
    para(d, x0 + 68, y0 + 5.4, DATE_CHECK, f, x1 - x0 - 76, 7.1,
         (52, 26, 20), 0.0)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    y = masthead(img, d)
    y = utc_strip(img, d, y)
    y = numbers_strip(img, d, y + 4)
    y = region_bar(img, d, y + 5)
    y += 7

    gap = 9
    cw = (CW - 2 * gap) / 3.0
    h_img = 146
    ys = []
    for i, lead in enumerate(LEADS):
        x = M + i * (cw + gap)
        ys.append(lead_block(img, d, y, lead, x, cw, h_img))
    y = max(ys) + 5

    gap2 = 7
    cw2 = (CW - 4 * gap2) / 5.0
    h_img2 = 76
    row_y = y
    for r in range(2):
        ys = []
        for c in range(5):
            s = GRID[r * 5 + c]
            x = M + c * (cw2 + gap2)
            ys.append(card(img, d, x, row_y, cw2, h_img2, s))
        row_y = max(ys) + (9 if r == 0 else 7)
    y = row_y + 1

    TARGET = H - 4 - 48 - 14
    map_w = 337.0
    band_top = y + 17
    avail = TARGET - band_top
    map_h = map_w * 136.0 / 360.0          # keep the equirectangular scale
    if map_h > avail:
        map_h = avail
        map_w = map_h * 360.0 / 136.0
    map_top = band_top + (avail - map_h) / 2.0
    map_box = (M, map_top, M + map_w, map_top + map_h)
    put(d, M, y, "WHERE IT HAPPENED", F("serif_b", 11.0), INK)
    note = "PINS = STORY NUMBERS"
    put(d, M + map_w - tlen(d, note, F("cond_b", 4.9), 0.45), y + 3.4,
        note, F("cond_b", 4.9), INK3, 0.45)
    pins = [(n, ll, REGION[(LEADS + GRID)[n - 1]["region"]])
            for n, ll in sorted(PIN_LL.items())]
    draw_map(d, map_box, pins)

    also_box = (M + map_w + 16, y - 1, M + CW, TARGET)
    also_block(img, d, also_box)

    footer(img, d, TARGET + 6)
    date_check(img, d, (M, TARGET + 19, M + CW, H - 2))

    d.rectangle([0, 0, W - 1, H - 1], outline=(213, 205, 189), width=1)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {img.size[0]}x{img.size[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
