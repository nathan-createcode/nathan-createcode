"""Hand-built pixel art for a small modern village, seen from above.

Every sprite is drawn here from a fixed palette, pixel by pixel. No image
files and no generated pictures. One art pixel is shown as 3x3 screen pixels.
"""

import os

import numpy as np

def H(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

INK = H("2a2c45")                                                      # outlines
GRASS = [H(c) for c in ("6fa35a", "8bbf65", "a6d172", "c3e283")]       # dark to light
LEAF = {"green": [H(c) for c in ("2d6250", "3f8558", "62a95b", "93cb62", "c6e57a")],
        "teal": [H(c) for c in ("234f5a", "2f7268", "4a9a78", "79c08a", "b0dea0")],
        "blossom": [H(c) for c in ("8a4a78", "bf6c93", "e79ab2", "f8c6cc", "ffe6e0")],
        "autumn": [H(c) for c in ("8a3f3a", "c0593c", "e58545", "f6b45c", "ffdd8a")]}
WATER = [H(c) for c in ("2f6f9f", "3f95bd", "5cb9d3", "93dbe3", "e2f8f2")]
STONE = [H(c) for c in ("4c5470", "6f7b93", "98a5b3", "c2cccc", "e6eae0")]
ROAD = [H(c) for c in ("5a5f75", "727990", "8a92a4")]
SAND = [H(c) for c in ("b58a62", "d6b07c", "ecd09a", "f8e6b8")]
WOOD = [H(c) for c in ("5f3d3f", "8a5a48", "b57f57", "d8a870", "f0cd92")]
STEEL = [H(c) for c in ("465068", "6d7c92", "9fb0bd", "d3dedd", "f6f8ee")]
CREAM = [H(c) for c in ("b7a58f", "dccbab", "f3e6c6", "fdf6e0")]
ROOF = {"teal": [H(c) for c in ("24505f", "33737a", "4d9a94", "7cc0ab")],
        "clay": [H(c) for c in ("83403f", "b3563f", "d97b4e", "f2a969")],
        "slate": [H(c) for c in ("3c4666", "56658a", "7888a9", "a2b3c8")],
        "red": [H(c) for c in ("7d3347", "ad4450", "d3655c", "ee9577")],
        "plum": [H(c) for c in ("513b63", "74527f", "9b739c", "c59cb8")]}
GLASS = [H(c) for c in ("3c5f86", "6ba3c0", "b4e0e4")]
LIT = [H(c) for c in ("f0a84e", "ffd678", "fff3bd")]


class Spr:
    """A small RGBA drawing. `lit` marks pixels that glow after dark."""

    def __init__(self, w, h):
        self.a = np.zeros((h, w, 4), np.uint8)
        self.lit = np.zeros((h, w, 3), np.uint8)
        self.w, self.h = w, h

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = (*c, 255)

    def rect(self, x, y, w, h, c):
        self.a[max(y, 0):max(y + h, 0), max(x, 0):max(x + w, 0)] = (*c, 255)

    def frame(self, x, y, w, h, c, fill=None):
        self.rect(x, y, w, h, c)
        if fill is not None:
            self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def mask(self, m, c):
        self.a[m] = (*c, 255)

    def ell(self, cx, cy, rx, ry, c):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.mask(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1, c)

    def put(self, o, x, y):
        for j in range(o.h):
            for i in range(o.w):
                if o.a[j, i, 3] and 0 <= x + i < self.w and 0 <= y + j < self.h:
                    self.a[y + j, x + i] = o.a[j, i]
                    self.lit[y + j, x + i] = o.lit[j, i]

    def outline(self, c=INK):
        s = self.a[..., 3] > 0
        n = np.zeros_like(s)
        n[1:] |= s[:-1]; n[:-1] |= s[1:]; n[:, 1:] |= s[:, :-1]; n[:, :-1] |= s[:, 1:]
        self.mask(n & ~s, c)
        return self

    def flip(self):
        o = Spr(self.w, self.h)
        o.a, o.lit = self.a[:, ::-1].copy(), self.lit[:, ::-1].copy()
        return o


def chars(rows, pal):
    s = Spr(max(map(len, rows)), len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal:
                s.px(x, y, pal[ch])
    return s


# ------------------------------------------------------------------ plants
def tree(r=13, kind="green", seed=0):
    """A round tree built from overlapping leaf clumps, lit from the upper left."""
    pal, R = LEAF[kind], np.random.RandomState(seed)
    w, h = 2 * r + 6, 2 * r + 12
    cx, cy = w // 2, r + 3
    s = Spr(w, h)
    for x, c in zip(range(cx - 3, cx + 3), (WOOD[1], WOOD[2], WOOD[2], WOOD[1], WOOD[1], WOOD[0])):
        s.rect(x, cy + r - 4, 1, 10, c)
    s.px(cx - 4, h - 4, WOOD[1]); s.px(cx + 3, h - 4, WOOD[0])
    s.ell(cx, cy, r, r * .94, pal[0])
    pts = []
    for i in range(r * r // 3):
        a, q = R.rand() * 6.283, R.rand() ** .5
        pts.append((cx + np.cos(a) * q * r * .84, cy + np.sin(a) * q * r * .8))
    pts.sort(key=lambda p: p[1])
    yy, xx = np.mgrid[0:h, 0:w]
    for x, y in pts:
        lum = -((x - cx) * .55 + (y - cy)) / r                 # upper left is brightest
        k = int(np.clip(round(1.75 + lum * 1.7 + R.uniform(-.35, .35)), 1, 3))
        rb = R.uniform(2.6, 4.0)
        d = np.hypot(xx - x, (yy - y) * 1.15)
        s.mask(d <= rb, pal[k - 1])
        s.mask(np.hypot(xx - x + .8, (yy - y + 1.2) * 1.15) <= rb - .9, pal[k])
        s.mask(np.hypot(xx - x + 1.5, (yy - y + 2.0) * 1.3) <= rb - 2.3, pal[k + 1])
    return s.outline(INK if kind != "blossom" else H("5a3560"))


def conifer(h=34, kind="teal", seed=0):
    pal, R = LEAF[kind], np.random.RandomState(seed)
    w = int(h * .62) // 2 * 2 + 3
    s, cx = Spr(w, h + 2), w // 2
    s.rect(cx - 1, h - 6, 3, 6, WOOD[1]); s.rect(cx + 1, h - 6, 1, 6, WOOD[0])
    n = 5
    for i in range(n - 1, -1, -1):
        top, bot = 1 + i * (h - 12) // n - (i > 0) * 2, 10 + i * (h - 12) // n
        for y in range(top, bot + 1):
            t = (y - top) / (bot - top)
            half = t * (3.2 + i * (w / 2 - 4.5) / (n - 1) )
            for x in range(int(cx - half), int(cx + half) + 1):
                u = (x - cx) / max(half, 1)
                k = 3 if u < -.35 else 2 if u < .3 else 1
                if t > .72 and (x + i) % 3 != 1:
                    k -= 1
                if t > .9 and (x + i) % 3 == 1:
                    continue
                s.px(x, y, pal[max(k, 0)])
        for x in range(int(cx - 3 - i), cx - 1, 3):
            s.px(x, bot - 4, pal[4])
    return s.outline()


def bush(r=6, kind="green", seed=0, berry=None):
    t = tree(r, kind, seed)
    s = Spr(t.w, 2 * r + 5)
    s.a = t.a[:2 * r + 5].copy()
    s.lit = np.zeros((s.h, s.w, 3), np.uint8)
    if berry:
        R = np.random.RandomState(seed + 5)
        for _ in range(r):
            x, y = R.randint(3, s.w - 3), R.randint(3, s.h - 5)
            if s.a[y, x, 3]:
                s.px(x, y, berry); s.px(x + 1, y, berry); s.px(x, y - 1, (255, 255, 240))
    s.a[s.h - 1] = 0
    return s


def flower(c, mid=H("ffd65c")):
    return chars([".a.", "aba", ".a.", ".g.", ], {"a": c, "b": mid, "g": GRASS[0]})


# ------------------------------------------------------------------ houses
def window(s, x, y, w, h, lit=True, curtain=None):
    s.frame(x - 1, y - 1, w + 2, h + 2, WOOD[0], GLASS[1])
    s.rect(x, y, w, h, GLASS[1])
    for i in range(w):                                        # one diagonal glint
        for j in range(h):
            if (i + j) % 7 in (2, 3):
                s.px(x + i, y + j, GLASS[2])
    s.rect(x, y, w, 1, GLASS[0])
    s.rect(x + w // 2, y, 1, h, CREAM[2]); s.rect(x - 1, y + h, w + 2, 1, CREAM[3])
    if curtain:
        s.rect(x, y, 2, h, curtain); s.rect(x + w - 2, y, 2, h, curtain)
    if lit:
        s.lit[y:y + h, x:x + w] = LIT[1]; s.lit[y + h // 2:y + h, x:x + w] = LIT[2]
        s.lit[y:y + h, x + w // 2] = LIT[0]


def door(s, x, y, w=9, h=15, c="red", lit=True):
    p = ROOF[c]
    s.frame(x - 1, y - 1, w + 2, h + 1, WOOD[0], p[1])
    s.rect(x, y, w, h, p[1]); s.rect(x, y, 1, h, p[2])
    s.frame(x + 2, y + 2, w - 4, 5, p[0], GLASS[1]); s.px(x + 3, y + 3, GLASS[2])
    if lit:
        s.lit[y + 3:y + 6, x + 3:x + w - 3] = LIT[1]
    s.rect(x + w - 3, y + 9, 1, 2, H("ffd65c"))
    s.rect(x - 1, y + h, w + 2, 2, STONE[3]); s.rect(x - 1, y + h + 1, w + 2, 1, STONE[1])


def house(w=64, rh=30, wh=24, roof="teal", wall="cream", solar=False, parts=(), ac=True, pipe=True, chimney=False):
    """Front view from above: a tiled roof slope over a wall. parts: (kind, x, ...)"""
    p = ROOF[roof]
    top = 9 if chimney else 1
    s = Spr(w + 4, rh + wh + top + 3)
    ox, y0 = 2, top
    wy = y0 + rh
    W = {"cream": CREAM, "wood": [WOOD[1], WOOD[2], WOOD[3], WOOD[4]], "white": [STEEL[1], STEEL[2], STEEL[3], STEEL[4]],
         "mint": [H("6f9a92"), H("9cc4b2"), H("c5e2cb"), H("e6f5df")]}[wall]
    s.rect(ox + 3, wy, w - 6, wh, W[2])                       # wall
    for y in range(wy + 5, wy + wh - 3, 4):
        s.rect(ox + 3, y, w - 6, 1, W[1])
    s.rect(ox + 3, wy, 1, wh, W[3]); s.rect(ox + w - 5, wy, 2, wh, W[1])
    s.rect(ox + 3, wy, w - 6, 3, W[0])                        # shade under the eaves
    for x in range(ox + 3, ox + w - 3):                       # stone footing
        s.rect(x, wy + wh - 3, 1, 3, STONE[2] if (x // 5) % 2 else STONE[3])
    s.rect(ox + 3, wy + wh - 1, w - 6, 1, STONE[1])
    for y in range(rh):                                       # roof tiles
        inset = max(0, 2 - y // 3)
        for x in range(inset, w - inset):
            row, col = y // 4, (x + (y // 4 % 2) * 3) % 6
            k = 2
            if y % 4 == 3:
                k = 0 if col in (0, 5) else 1
            elif col == 0:
                k = 1
            elif y % 4 == 0 and col in (2, 3):
                k = 3 if row < rh // 6 else 2
            if y < 2:
                k = 3
            if y == 2:
                k = 0
            s.px(ox + x, y0 + y, p[k])
    s.rect(ox, wy - 3, w, 2, p[3]); s.rect(ox, wy - 1, w, 1, p[0])
    s.rect(ox, wy - 3, w, 1, CREAM[3])
    if solar:
        for i in range(2):
            sx, sy = ox + 8 + i * 17, y0 + 7
            s.frame(sx, sy, 16, 14, STEEL[3], H("2f4a86"))
            for k in range(1, 3):
                s.rect(sx + k * 5, sy + 1, 1, 12, H("5a86c0"))
            s.rect(sx + 1, sy + 6, 14, 1, H("5a86c0"))
            for k in range(4):
                s.px(sx + 3 + k, sy + 5 - k, H("9fd0ea"))
    if chimney:
        s.frame(ox + w - 18, 1, 8, 15, INK, STONE[2]); s.rect(ox + w - 17, 2, 2, 13, STONE[3]); s.rect(ox + w - 19, 1, 10, 3, STONE[1])
    for part in parts:
        k, x = part[0], ox + part[1]
        if k == "door":
            door(s, x, wy + wh - 17, c=part[2])
        elif k == "win":
            window(s, x, wy + 7, part[2], 9, curtain=part[3] if len(part) > 3 else None)
        elif k == "shutter":                                  # roll-up garage door
            s.frame(x, wy + 5, part[2], wh - 6, WOOD[0], STEEL[2])
            for y in range(wy + 7, wy + wh - 2, 2):
                s.rect(x + 1, y, part[2] - 2, 1, STEEL[1])
        elif k == "open":                                     # open bay, light inside
            s.frame(x, wy + 5, part[2], wh - 5, WOOD[0], H("4b3a4a"))
            s.rect(x + 1, wy + 6, part[2] - 2, 4, STEEL[1])
            s.lit[wy + 10:wy + wh - 1, x + 1:x + part[2] - 1] = LIT[0]
            s.rect(x + 1, wy + 10, part[2] - 2, wh - 11, H("8a5f4c"))
            for r, yy in enumerate(range(wy + wh - 4, wy + 13, -7)):          # shelves with boxes
                s.rect(x + 1, yy + 1, part[2] - 2, 1, H("7a4a30")); s.lit[yy + 1, x + 1:x + part[2] - 1] = H("9a5a34")
                xx = x + 3 + r * 2
                while xx < x + part[2] - 6:
                    bw, bh = 4 + (xx * 7 + r) % 3, 3 + (xx * 5 + r) % 3
                    c1, c2 = [(H("d99a52"), H("ffd99a")), (H("b86a3c"), H("f0a868")), (H("5a8a8a"), H("a8d4c0"))][(xx + r) % 3]
                    s.rect(xx, yy + 1 - bh, bw, bh, c1); s.lit[yy + 1 - bh:yy + 1, xx:xx + bw] = c1
                    s.lit[yy + 1 - bh, xx:xx + bw] = c2
                    xx += bw + 2 + (xx + r) % 2
        elif k == "sign":
            s.frame(x, wy + 3, part[2], 7, WOOD[0], H("fff3bd")); s.rect(x + 2, wy + 6, part[2] - 4, 1, WOOD[2])
            s.lit[wy + 4:wy + 9, x + 1:x + part[2] - 1] = LIT[2]
        elif k == "awning":
            for i in range(part[2]):
                c = part[3] if (i // 4) % 2 else CREAM[3]
                s.rect(x + i, wy + 1, 1, 6, c); s.rect(x + i, wy + 6, 1, 1, tuple(int(v * .8) for v in c))
    if ac:
        x, y = ox + w - 15, wy + wh - 11
        s.frame(x, y, 10, 8, STEEL[1], STEEL[4]); s.ell(x + 4, y + 3.5, 2.4, 2.4, STEEL[2]); s.px(x + 4, y + 3, INK)
    if pipe:                                                  # rain pipe down the wall
        s.rect(ox + 5, wy, 2, wh, STEEL[2]); s.rect(ox + 5, wy, 1, wh, STEEL[4]); s.rect(ox + 4, wy + 6, 4, 1, STEEL[1])
        s.rect(ox + 4, wy + wh - 3, 4, 2, STEEL[1])
    return s.outline()


# ------------------------------------------------------------------ utilities
def pole(h=60):
    s = Spr(23, h)
    s.rect(10, 1, 3, h - 1, STONE[2]); s.rect(10, 1, 1, h - 1, STONE[4]); s.rect(12, 1, 1, h - 1, STONE[1])
    for y in (4, 10):
        s.rect(1, y, 21, 2, STONE[1]); s.rect(1, y, 21, 1, STONE[3])
        for x in (2, 6, 16, 20):
            s.rect(x, y - 3, 1, 3, CREAM[3])
    s.frame(14, 14, 7, 10, STEEL[0], STEEL[2]); s.rect(15, 15, 2, 8, STEEL[3])
    for y in range(22, h - 6, 4):
        s.px(9, y, STONE[0]); s.px(13, y + 2, STONE[0])
    s.rect(10, h - 11, 3, 5, H("ffd65c")); s.rect(10, h - 9, 3, 1, INK)
    return s.outline()


def lamp(h=30):
    s = Spr(13, h)
    s.rect(3, 5, 2, h - 5, STEEL[1]); s.rect(3, 5, 1, h - 5, STEEL[2]); s.rect(2, h - 3, 4, 2, STEEL[0])
    s.rect(3, 3, 7, 2, STEEL[1]); s.rect(7, 5, 5, 3, STEEL[0]); s.rect(7, 8, 5, 2, CREAM[3])
    s.lit[8:10, 7:12] = LIT[2]
    return s.outline()


def tank(w=52, h=17, metal=None):
    """An open round basin. Returns sprite and the liquid mask."""
    m = metal or STEEL
    ry = w * .27
    s = Spr(w + 4, int(2 * ry) + h + 4)
    cx, cy, rx = (w + 3) / 2, ry + 1.5, w / 2
    yy, xx = np.mgrid[0:s.h, 0:s.w]
    body = (np.abs(xx - cx) <= rx) & (yy >= cy) & (yy <= cy + h + ry * np.sqrt(np.clip(1 - ((xx - cx) / rx) ** 2, 0, 1)))
    u = (xx - cx) / rx
    for lo, hi, c in [(-1.1, -.86, m[1]), (-.86, -.62, m[2]), (-.62, -.3, m[4]), (-.3, .2, m[3]), (.2, .62, m[2]), (.62, .86, m[1]), (.86, 1.1, m[0])]:
        s.mask(body & (u > lo) & (u <= hi), c)
    edge = cy + ry * np.sqrt(np.clip(1 - u ** 2, 0, 1))
    for off in (h * .42, h * .9):
        s.mask(body & (np.abs(yy - edge - off) < .6), m[1])
    s.ell(cx, cy, rx, ry, m[4]); s.ell(cx, cy + .6, rx - 1.6, ry - 1.2, m[1]); s.ell(cx, cy + .8, rx - 3, ry - 2.2, INK)
    liq = ((xx - cx) / (rx - 3)) ** 2 + ((yy - cy - 1.6) / (ry - 2.6)) ** 2 <= 1
    return s.outline(), liq


def crate(w=13, h=12, tape=True, c=None):
    p = c or [H("8a5f45"), H("b98a5c"), H("dcb27a"), H("f3d6a0")]
    s = Spr(w + 2, h + 2)
    s.rect(1, 1, w, h, p[1]); s.rect(1, 1, w, h // 2, p[3]); s.rect(1, h // 2, w, 1, p[0]); s.rect(1, 1, 1, h, p[2])
    if tape:
        s.rect(1 + w // 2 - 1, 1, 3, h // 2, p[2]); s.rect(1 + w // 2 - 1, h // 2 + 1, 3, 2, p[2])
        s.rect(w - 4, h - 3, 3, 2, CREAM[3])
    return s.outline()


def van(body=None, stripe="teal", kind="van"):
    b, st = body or STEEL, ROOF[stripe]
    s = Spr(46, 30)
    if kind == "van":
        s.rect(3, 4, 38, 18, b[3]); s.rect(3, 4, 38, 6, b[4]); s.rect(3, 10, 38, 1, b[2])
        s.rect(41, 11, 2, 11, b[3]); s.rect(39, 6, 2, 4, b[3])
        s.rect(3, 17, 40, 2, st[2]); s.rect(3, 19, 40, 1, st[1]); s.rect(3, 20, 40, 2, b[2])
        s.rect(31, 11, 9, 5, GLASS[1]); s.rect(31, 11, 9, 1, GLASS[0]); s.px(34, 13, GLASS[2]); s.px(35, 12, GLASS[2]); s.rect(29, 11, 1, 10, b[1])
        s.rect(15, 12, 1, 9, b[2]); s.frame(18, 11, 9, 6, st[1], st[3])
    else:                                                     # small open truck
        s.rect(29, 4, 12, 18, b[4]); s.rect(29, 9, 14, 13, b[3]); s.rect(31, 10, 9, 6, GLASS[1]); s.rect(31, 10, 9, 1, GLASS[0]); s.px(34, 12, GLASS[2])
        s.rect(3, 13, 26, 9, b[3]); s.rect(3, 13, 26, 1, b[4]); s.rect(3, 17, 26, 1, b[1]); s.rect(3, 8, 26, 5, b[1])
    s.rect(42, 17, 1, 2, LIT[1]); s.lit[17:19, 42:43] = LIT[2]; s.rect(3, 17, 1, 2, H("e8604f"))
    for x in (11, 34):
        s.ell(x, 22.5, 4.3, 4.3, INK); s.ell(x, 22.5, 2, 2, STEEL[2]); s.px(x, 22, STEEL[4])
    return s.outline()


def mailbox():
    return chars([".rrrr.", "rRRRRr", "rRwwRr", "rRRRRr", "rrrrrr", "..kk..", "..kk..", "..kk..", "..kk..", "..kk.."],
                 {"r": ROOF["red"][1], "R": ROOF["red"][2], "w": CREAM[3], "k": STEEL[1]}).outline_pad()


def _pad(self):
    o = Spr(self.w + 2, self.h + 2)
    o.a[1:-1, 1:-1], o.lit[1:-1, 1:-1] = self.a, self.lit
    return o.outline()


Spr.outline_pad = _pad


def vending(c="red"):
    p = ROOF[c]
    s = Spr(15, 25)
    s.rect(1, 1, 13, 23, p[2]); s.rect(1, 1, 13, 2, p[3]); s.rect(12, 1, 2, 23, p[1])
    s.rect(2, 4, 9, 11, H("e8fbff"))
    s.lit[4:15, 2:11] = H("dffaff")
    for r in range(3):
        for i, k in enumerate((H("e8604f"), H("4aa3c8"), H("ffd65c"), H("62a95b"))):
            s.rect(3 + i * 2, 5 + r * 3 + 0, 1, 2, k)
            s.lit[5 + r * 3:7 + r * 3, 3 + i * 2] = k
    s.rect(2, 17, 9, 4, INK); s.rect(12, 7, 1, 3, STEEL[4])
    return s.outline()


def ballot():
    s = Spr(22, 27)
    s.rect(7, 1, 8, 9, CREAM[3]); s.rect(9, 3, 4, 1, STEEL[1]); s.rect(9, 5, 4, 1, STEEL[1])
    s.rect(2, 8, 18, 5, H("7fb3dc")); s.rect(5, 9, 12, 2, INK); s.rect(2, 13, 18, 12, H("4a86c0")); s.rect(2, 13, 1, 12, H("7fb3dc")); s.rect(18, 13, 2, 12, H("35608f"))
    s.rect(6, 15, 10, 8, CREAM[3])
    for x, y in ((8, 19), (9, 20), (10, 19), (11, 18), (12, 17), (13, 16)):
        s.px(x, y, H("3f8558")); s.px(x, y + 1, H("3f8558"))
    return s.outline()


def car(c="red"):
    p = ROOF[c]
    s = Spr(42, 24)
    s.rect(11, 2, 19, 8, p[2]); s.rect(11, 2, 19, 2, p[3]); s.rect(9, 5, 2, 5, p[2]); s.rect(30, 4, 3, 6, p[2])
    s.rect(13, 5, 7, 5, GLASS[1]); s.rect(22, 5, 9, 5, GLASS[1]); s.px(15, 6, GLASS[2]); s.px(14, 7, GLASS[2]); s.px(25, 6, GLASS[2]); s.px(24, 7, GLASS[2])
    s.rect(3, 10, 36, 7, p[2]); s.rect(3, 10, 36, 1, p[3]); s.rect(3, 15, 36, 2, p[1]); s.rect(20, 10, 1, 6, p[1]); s.rect(17, 12, 2, 1, CREAM[3])
    s.rect(37, 12, 2, 2, LIT[2]); s.lit[12:14, 37:39] = LIT[2]; s.rect(3, 12, 1, 2, LIT[0])
    for x in (10, 32):
        s.ell(x, 17.5, 4.3, 4.3, INK); s.ell(x, 17.5, 2, 2, STEEL[3])
    return s.outline()


def station():
    """A small weather sensor: mast, spinning cups, solar panel, green screen."""
    s = Spr(25, 42)
    s.rect(11, 5, 2, 36, STEEL[2]); s.rect(11, 5, 1, 36, STEEL[4])
    s.rect(4, 5, 16, 1, STEEL[1])
    for x in (3, 19):
        s.rect(x, 3, 3, 4, H("e8604f")); s.px(x, 3, H("ffb59c"))
    s.frame(2, 12, 11, 8, STEEL[4], H("2f4a86")); s.rect(3, 15, 9, 1, H("5a86c0")); s.rect(7, 13, 1, 6, H("5a86c0"))
    s.rect(6, 23, 14, 13, STEEL[3]); s.rect(6, 23, 14, 1, STEEL[4]); s.rect(18, 23, 2, 13, STEEL[1])
    s.rect(8, 25, 9, 6, H("1f5a4a")); s.lit[25:31, 8:17] = H("2f9a70")
    for x, y in ((8, 29), (9, 28), (10, 28), (11, 27), (12, 28), (13, 26), (14, 27), (15, 26), (16, 26)):
        s.px(x, y, H("8dffb0")); s.lit[y, x] = H("c8ffd0")
    s.rect(8, 33, 2, 1, H("e8604f")); s.rect(11, 33, 2, 1, H("ffd65c"))
    return s.outline()


def cone():
    return chars(["..oo..", "..oo..", ".wwww.", ".oooo.", "wwwwww", "oooooo", "dddddd"], {"o": H("f0824a"), "w": CREAM[3], "d": H("b3563f")}).outline_pad()


def barrier(w=34):
    s = Spr(w, 14)
    s.rect(1, 2, w - 2, 5, CREAM[3])
    for x in range(1, w - 1):
        for y in range(2, 7):
            if (x + y) // 4 % 2:
                s.px(x, y, H("f0a23c"))
    for x in (4, w - 7):
        s.rect(x, 7, 2, 6, STEEL[1])
    return s.outline()


def pipes(n=3, w=34):
    s = Spr(w, 6 * n - n + 6)
    for i in range(n):
        y = 1 + i * 5
        for k, c in enumerate((STEEL[3], STEEL[4], STEEL[2], STEEL[1], STEEL[0])):
            s.rect(1, y + k, w - 2, 1, c)
        s.ell(3, y + 2, 1.6, 2.2, INK)
    return s.outline()


def bench():
    s = Spr(28, 14)
    s.rect(1, 1, 26, 2, WOOD[4]); s.rect(1, 4, 26, 2, WOOD[3]); s.rect(1, 7, 26, 3, WOOD[3]); s.rect(1, 9, 26, 1, WOOD[1])
    for x in (3, 23):
        s.rect(x, 10, 2, 3, STEEL[1])
    return s.outline()


def fire(k=0):
    rows = [["....r....", "....o..r.", "..r.oo...", "..oroyo..", ".rooyyor.", ".royyyor.", ".royWyor.", "..rywyr.."],
            ["...r.....", ".r..o....", "...oo.r..", "..royoo..", ".rooyyor.", ".royyyor.", ".royWyor.", "..rywyr.."],
            [".....r...", "...ro....", ".r.oo.r..", "..ooyor..", ".royyoor.", ".royyyor.", ".royWyor.", "..rywyr.."]][k]
    pal = {"r": H("e2503f"), "o": H("f58a3c"), "y": H("ffd257"), "W": H("fff6c8"), "w": H("fff6c8")}
    f = chars(rows, pal)
    s = Spr(17, 17)
    for x, y in ((2, 12), (5, 13), (9, 13), (13, 12), (1, 10), (14, 10)):
        s.rect(x, y, 3, 3, STONE[2]); s.rect(x, y, 3, 1, STONE[4])
    s.rect(4, 11, 9, 2, WOOD[1])
    s.outline()
    s.put(f, 4, 4)
    m = f.a[..., 3] > 0
    s.lit[4:12, 4:13][m] = f.a[..., :3][m]
    return s


# ------------------------------------------------------------------ people
def person(hair=None, top=None, pants=None, skin=None, pack=None, facing="front", step=0, longhair=False, cap=None):
    """A chibi: big head, small body, two walking steps."""
    hr = hair or [H("23233a"), H("343650"), H("565a7c")]
    tp = top or [H("2c4470"), H("3f639c"), H("6b93c6")]
    pt = pants or [H("5b5368"), H("7b7288")]
    sk = skin or [H("c98563"), H("eeb48a"), H("fbd3a9")]
    P = {"o": INK, "h": hr[1], "d": hr[0], "H": hr[2], "s": sk[2], "S": sk[1], "e": H("2b2436"), "b": H("f09a86"),
         "J": tp[0], "j": tp[1], "l": tp[2], "w": CREAM[3], "t": pt[0], "T": pt[1], "k": H("f4efe2"), "K": H("a9a4b4"),
         "p": (pack or [H("9a5a3c"), H("c98350")])[0], "P": (pack or [H("9a5a3c"), H("c98350")])[1]}
    if facing == "front":
        head = ["....ooooooo....", "..oohhhhhhhoo..", ".ohhHHHhhhhhdo.", ".ohHHhhhhhhhdo.", "ohhhhhhhhhhhhdo", "ohhhhhhhhhhhhdo",
                "ohhshhsshhshhdo", "ohsssssssssssdo", "oosseosssoessoo", "oSsseosssoessSo", ".osbsssssssbso.", "..oSsssssssSo..", "...oooooooooo.."[:15]]
        head[12] = "...ooSSSSSoo..."
        body = ["..ojjwwwwwjjo..", ".olljjjjjjjJjo.", ".olojjjjjjJoJo.", ".osojjjjjjJoso.", "..oojjjjjJJoo.."]
        legs = [["...ottToTtto...", "...ottooottо..."[:15], "...okkoookko..."], ["...ottToTtto...", "...ottookko....", "...okko.oo....."], ["...ottToTtto...", "....okkootto...", ".....oo.okko..."]][step]
        legs = [r.replace("о", "o") for r in legs]
    elif facing == "back":
        head = ["....ooooooo....", "..oohhhhhhhoo..", ".ohhHHHhhhhhdo.", ".ohHHhhhhhhhdo.", "ohhhhhhhhhhhhdo", "ohhhhhhhhhhhhdo",
                "ohhhhhhhhhhhhdo", "ohhhhhhhhhhhddo", "ohhhhhhhhhhhddo", "oshhhhhhhhhddso", ".ohhhhhhhhhddo.", "..odhdhdhdhdo..", "...ooSSSSSoo..."]
        body = ["..ojpPPPPPpjo..", ".oljpPPPPPpJjo.", ".oljpppppppJJo.", ".osjpPPPPPpJso.", "..oopPPPPPpoo.."]
        legs = [["...ottToTtto...", "...ottoootto...", "...okkoookko..."], ["...ottToTtto...", "...ottookko....", "...okko.oo....."], ["...ottToTtto...", "....okkootto...", ".....oo.okko..."]][step]
    else:                                                     # side, looking right
        head = ["....ooooooo....", "..oohhhhhhhoo..", ".ohhHHHhhhhhho.", ".ohHHhhhhhhhho.", "odhhhhhhhhhhhho", "odhhhhhhhhhhhho",
                "odhhhhhhshhsso.", "oddhhhhsssssso.", "oddhSShsssesso.", ".odhSsssssesso.", ".oddhssssbbsso.", "..oodSsssssso..", "....ooSSSSoo..."]
        body = [".oppojjwwwjo...", ".oPPojjljjjo...", ".oPPojJljjjo...", ".oppojJSjjjo...", "..ooojjjjjJo..."]
        legs = [["....ottTTto....", ".....ottto.....", ".....okkkko...."], ["....ottTtto....", "...otto.otto...", "...okkoookkko.."], ["....ottTTto....", "....ottotto....", "....okkokkko..."]][step]
    rows = head + body + legs
    s = chars(rows, P)
    if longhair and facing == "front":
        for y in range(9, 15):
            s.px(0, y, INK); s.px(1, y, hr[1]); s.px(13, y, hr[0]); s.px(14, y, INK)
    if cap:
        for y in range(1, 5):
            for x in range(15):
                if tuple(s.a[y, x, :3]) in (hr[0], hr[1], hr[2]):
                    s.px(x, y, cap[2] if y < 3 else cap[1])
        s.rect(1 if facing != "side" else 5, 5, 13 if facing != "side" else 11, 1, cap[0])
    return s


def cat(c=None, tail=0):
    p = c or [H("c9743c"), H("eb9e56"), H("ffcb86")]
    rows = ["..a..a.....", ".aba.aba...", ".abbbbba...", ".aebbeba.t.", ".abwwwba.t.", "..aaaaabbt.", "..abbbbbba.", "..abwbbbba.", "..awawaawa."]
    if tail:
        rows[2], rows[3], rows[4] = ".abbbbba.t.", ".aebbeba.t.", ".abwwwba.t."[:9] + "..", 
        rows[4] = ".abwwwbat.."
    return chars(rows, {"a": p[0], "b": p[1], "w": CREAM[3], "e": INK, "t": p[1]}).outline_pad()


CROP = {0: None,
        1: chars([".....", ".g.g.", ".Ggg.", "..G..", "....."], {"g": LEAF["green"][3], "G": LEAF["green"][1]}),
        2: chars([".ggg.", "gllgg", "glwlG", "ggllG", ".GGG."], {"g": LEAF["green"][3], "l": LEAF["green"][4], "w": CREAM[3], "G": LEAF["green"][1]}),
        3: chars([".gGg.", "rrgrr", "rRrrd", "rrrrd", ".ddd."], {"g": LEAF["green"][3], "G": LEAF["green"][1], "r": H("e8604f"), "R": H("ffb59c"), "d": H("a93d46")}),
        4: chars(["..G..", ".yGy.", "yYyyo", "yYyyo", ".ooo."], {"G": LEAF["green"][1], "y": H("ffc94a"), "Y": H("fff0a6"), "o": H("d98a34")})}


# ------------------------------------------------------------------ logos
def logo(name, size=26, colors=7, folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "logos")):
    """The official logo, redrawn on a coarse grid with a few flat colours."""
    from PIL import Image
    im = Image.open(f"{folder}/{name}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    k = size / max(im.size)
    w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
    a = np.asarray(im).astype(np.float32)
    pm = np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]])
    ch = [np.asarray(Image.fromarray(pm[..., i]).resize((w, h), Image.BOX)) for i in range(4)]
    al = ch[3] / 255
    rgb = np.dstack([c / np.maximum(al, .02) for c in ch[:3]]).clip(0, 255)
    on = al > (.3 if name in ("microsoftsqlserver", "databricks") else .46)
    flat = Image.fromarray(np.where(on[..., None], rgb, rgb[on].mean(0)).astype(np.uint8)).quantize(colors, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
    s = Spr(w, h)
    s.a[..., :3], s.a[..., 3] = np.asarray(flat), on * 255
    return s


def board(name, size=26, folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "logos")):
    """A logo on an enamel sign with two short legs."""
    n = size + 10
    s = Spr(n + 2, n + 8)
    for x in (7, n - 8):
        s.rect(x, n - 1, 3, 8, WOOD[1]); s.rect(x, n - 1, 1, 8, WOOD[2])
    s.rect(1, 1, n, n, WOOD[2]); s.rect(1, 1, n, 1, WOOD[4]); s.rect(1, 1, 1, n, WOOD[3]); s.rect(1, n - 1, n, 2, WOOD[1])
    s.rect(3, 3, n - 4, n - 5, CREAM[3]); s.rect(3, 3, n - 4, 1, CREAM[1])
    for x, y in ((3, 3), (n - 2, 3), (3, n - 3), (n - 2, n - 3)):
        s.px(x, y, WOOD[2])
    lg = logo(name, size, folder=folder)
    s.put(lg, 1 + (n - lg.w) // 2, 1 + (n - 1 - lg.h) // 2)
    s.lit[3:n - 2, 3:n - 1] = 0
    return s.outline()
