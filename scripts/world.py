"""Turns sprites into a living scene: ground, depth, water, pipes, light, text."""

import os

import numpy as np
import smallfont
from PIL import Image, ImageDraw, ImageFont

from art import *  # noqa: F403

HERE = os.path.dirname(os.path.abspath(__file__))
S, W = 3, 282                      # 3 screen pixels per art pixel, 846 px wide in total
TAU = 2 * np.pi
SHADE = np.array([.66, .72, .86], np.float32)
DAY, GOLDEN = (1, 1, 1), (1.04, .93, .80)
DUSK, EVENING, NIGHT = (.80, .62, .70), (.50, .47, .72), (.34, .39, .66)
AMBER, WHITE = (1.0, .66, .42), (.80, .92, 1.0)


def noise(h, w, cell, seed):
    r = np.random.RandomState(seed)
    g = (r.rand(h // cell + 3, w // cell + 3) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(g).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC))[:h, :w] / 255


class World:
    def __init__(self, h, seed=1, ambient=DAY, clouds=False):
        self.h, self.seed, self.amb = h, seed, np.array(ambient, np.float32)
        self.R = np.random.RandomState(seed)
        self.g = np.zeros((h, W, 3), np.uint8)
        self.shadow = np.zeros((h, W), bool)
        self.water = np.zeros((h, W), bool)
        self.busy = np.zeros((h, W), bool)
        self.things, self.actors, self.lights, self.flows, self.pools, self.wires, self.fx = [], [], [], [], [], [], []
        self.clouds = clouds
        self.yy, self.xx = np.mgrid[0:h, 0:W]
        n = noise(h, W, 26, seed)
        self.g[:] = GRASS[2]
        self.g[n > .60] = tuple((np.array(GRASS[2]) * .62 + np.array(GRASS[3]) * .38).astype(int))
        self.g[n < .36] = tuple((np.array(GRASS[2]) * .55 + np.array(GRASS[1]) * .45).astype(int))

    # -------------------------------------------------------------- ground
    def _area(self, pts_or_rect, ragged):
        m = Image.new("L", (W, self.h), 0)
        d = ImageDraw.Draw(m)
        if len(pts_or_rect) == 4 and not isinstance(pts_or_rect[0], tuple):
            x, y, w, h = pts_or_rect
            d.rectangle([x, y, x + w - 1, y + h - 1], fill=1)
        else:
            d.polygon(pts_or_rect, fill=1)
        m = np.asarray(m) > 0
        if ragged:
            j = self.R.randint(-1, 2, (W,)).repeat(2)[:W]
            k = self.R.randint(-1, 2, (self.h,)).repeat(2)[:self.h]
            m = m[np.clip(self.yy + j[None, :], 0, self.h - 1), np.clip(self.xx + k[:, None], 0, W - 1)]
        return m

    @staticmethod
    def _sh(m, dx, dy):
        o = np.roll(np.roll(m, dy, 0), dx, 1)                     # shift, but keep the edge row instead of wrapping
        if dy > 0:
            o[:dy] = m[:dy]
        elif dy < 0:
            o[dy:] = m[dy:]
        if dx > 0:
            o[:, :dx] = m[:, :dx]
        elif dx < 0:
            o[:, dx:] = m[:, dx:]
        return o

    def path(self, area, pal=None):
        p = pal or SAND
        m = self._area(area, True) & ~self.busy
        self.g[m] = p[2]
        n = noise(self.h, W, 9, self.seed + 7)
        self.g[m & (n > .66)] = p[3]
        top, bot = m & ~self._sh(m, 0, 1), m & ~self._sh(m, 0, -1)
        side = m & (~self._sh(m, 1, 0) | ~self._sh(m, -1, 0))
        self.g[top | side] = p[1]; self.g[top] = p[0]; self.g[bot] = p[1]
        lip = ~m & self._sh(m, 0, -1) & ~self.busy
        self.g[lip] = GRASS[1]
        pts = np.argwhere(m & (self.R.rand(self.h, W) > .988))
        for y, x in pts:
            self.g[y, x:x + 2] = p[1]
        self.busy |= m
        return self

    def paving(self, x, y, w, h, pal=None):
        p = pal or STONE
        for j in range(y, min(y + h, self.h)):
            for i in range(max(x, 0), min(x + w, W)):
                r = (j - y) // 6
                c = p[3] if (((i - x + r * 5) // 10) * 7 + r * 3) % 5 else p[4]
                if (j - y) % 6 == 5 or (i - x + r * 5) % 10 == 9:
                    c = p[2]
                self.g[j, i] = c
        self.g[min(y + h, self.h - 1), max(x, 0):x + w] = p[0]; self.g[max(y - 1, 0), max(x, 0):x + w] = p[1]
        self.busy[max(y - 1, 0):y + h + 1, max(x, 0):x + w] = True
        return self

    def road(self, y, h=24, dash=True):
        g = self.g
        g[y:y + h] = ROAD[1]
        n = self.R.rand(h, W)
        g[y:y + h][n > .985] = ROAD[2]; g[y:y + h][n < .012] = ROAD[0]
        for yy, c in ((y - 4, STONE[1]), (y - 3, STONE[4]), (y - 2, STONE[3]), (y - 1, ROAD[0]), (y + h, STONE[4]), (y + h + 1, STONE[3]), (y + h + 2, STONE[2]), (y + h + 3, STONE[0])):
            g[yy] = c
        for x in range(0, W - 6, 14):
            g[y - 3:y - 1, x] = STONE[2]; g[y + h:y + h + 2, x + 6] = STONE[2]
        if dash:
            for x in range(4, W, 20):
                g[y + h // 2 - 1:y + h // 2 + 1, x:x + 10] = CREAM[3]
        self.busy[y - 5:y + h + 4] = True
        return self

    def crossing(self, x, y, h=24, w=20):
        for i in range(0, h, 6):
            self.g[y + i + 1:y + i + 4, x:x + w] = CREAM[3]
        return self

    def canal(self, area, wall=7, murky=False):
        m, orig = self._area(area, False), self._area(area, False)
        for y in range(self.h):
            for x in range(W):
                if orig[y, x] and not (y > 0 and orig[y - 1, x]):          # stone wall on the far bank
                    for k in range(wall):
                        if y + k < self.h and orig[y + k, x]:
                            c = STONE[2] if ((x + (k // 4) * 4) // 8 + k // 4) % 3 else STONE[3]
                            if k % 4 == 3 or (x + (k // 4) * 4) % 8 == 7:
                                c = STONE[1]
                            self.g[y + k, x] = c if k else STONE[4]
                            m[y + k, x] = False
        full = self._area(area, False)
        self.g[m] = WATER[1]
        self.g[m & ~self._sh(m, 0, 1)] = WATER[4]
        self.g[m & self._sh(~m, 0, 1) & False] = WATER[3]
        dark = m & (self._sh(~m, 0, 2) | self._sh(~m, 0, 3)) & self._sh(m, 0, 1)
        self.g[dark] = WATER[0]
        rim = ~full & (self._sh(full, 0, 1) | self._sh(full, 1, 0) | self._sh(full, -1, 0))
        self.g[rim] = STONE[3]
        self.g[~full & self._sh(full, 0, 2) & ~rim] = STONE[1]
        self.water |= m
        self.busy |= full | rim | self._sh(rim, 0, 1)
        return self

    def bridge(self, x, y, w, h):
        g = self.g
        for i in range(w):
            for j in range(h):
                c = WOOD[3] if (j // 4) % 2 else H("e2b67c")
                if j % 4 == 3:
                    c = WOOD[1]
                if j % 4 == 0:
                    c = WOOD[4]
                g[y + j, x + i] = c
        for xx in (x - 3, x + w):
            g[y - 3:y + h + 2, xx:xx + 3] = WOOD[2]; g[y - 3:y + h + 2, xx] = WOOD[4]; g[y - 3:y + h + 2, xx + 2] = WOOD[0]
            for j in range(y - 3, y + h, 8):
                g[j:j + 3, xx:xx + 3] = WOOD[4]
        self.water[y - 3:y + h + 2, x - 3:x + w + 3] = False
        self.busy[y - 3:y + h + 2, x - 3:x + w + 3] = True
        return self

    def field(self, x, y, cols, rows, cell=5, fence=False):
        """Tilled soil with ridges."""
        dark, mid, hi = H("7a4a42"), H("9a6450"), H("b98262")
        self.g[y - 2:y + rows * cell + 2, x - 2:x + cols * cell + 2] = H("5f3a3c")
        for r in range(rows):
            for c in range(cols):
                X, Y = x + c * cell, y + r * cell
                self.g[Y:Y + cell, X:X + cell] = mid
                self.g[Y, X:X + cell - 1] = hi; self.g[Y + cell - 1, X:X + cell] = dark; self.g[Y:Y + cell, X + cell - 1] = dark
        self.busy[y - 2:y + rows * cell + 2, x - 2:x + cols * cell + 2] = True
        return self

    def meadow(self, tufts=70, flowers=14):
        """Grass blades and flowers wherever the ground is still free."""
        for _ in range(tufts):
            x, y = self.R.randint(2, W - 4), self.R.randint(2, self.h - 3)
            if self.busy[y - 1:y + 2, x - 1:x + 4].any():
                continue
            a, b = (GRASS[1], GRASS[3]) if self.R.rand() < .7 else (GRASS[3], GRASS[1])
            self.g[y, x] = self.g[y - 1, x + 1] = self.g[y, x + 2] = a
            self.g[y, x + 1] = b if b is GRASS[3] else GRASS[2]
        for _ in range(flowers):
            x, y = self.R.randint(2, W - 5), self.R.randint(2, self.h - 6)
            if self.busy[y:y + 5, x:x + 4].any():
                continue
            f = flower([CREAM[3], H("f7a8b8"), H("ffd65c"), H("c9b6ff")][self.R.randint(4)])
            m = f.a[..., 3] > 0
            self.g[y:y + f.h, x:x + f.w][m] = f.a[..., :3][m]
        return self

    # -------------------------------------------------------------- things
    def put(self, s, x, base, shadow="round", z=None):
        """Place a sprite by its left edge and the ground line it stands on."""
        self.things.append((z if z is not None else base, s, x, base - s.h))
        cx = x + s.w / 2
        if shadow == "round":
            r = s.w * .46
            self.shadow |= ((self.xx - cx - 2) / r) ** 2 + ((self.yy - base + 2) / max(r * .38, 2)) ** 2 < 1
        elif shadow == "block":
            for k in range(7):
                self.shadow[max(base - 24 + k, 0):base + 1, x + s.w - 3 + k:x + s.w - 2 + k] = True
            self.shadow[base - 1:base + 2, x + 3:x + s.w + 3] = True
        for ly, lx in np.argwhere(s.lit.sum(2) > 0)[::1][:0]:
            pass
        return self

    def light(self, x, y, r, col=AMBER, k=1.0, wob=.08, bloom=1):
        self.lights.append((x, y, r, np.array(col, np.float32), k, wob, len(self.lights), bloom))
        return self

    def lamp(self, x, base, flip=False):
        s = lamp()
        self.put(s.flip() if flip else s, x, base)
        lx = x + (3 if flip else 9)
        return self.light(lx, base - 20, 15, AMBER, .8).light(lx, base - 2, 50, AMBER, 1.0)

    def pipe(self, pts, liquid, rings=True, speed=2):
        """A steel pipe with a glass channel, so you can see what flows inside."""
        lq = [H(c) if isinstance(c, str) else c for c in liquid]
        dist, d0 = {}, 0
        cells = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0))
            sx, sy = np.sign(x1 - x0), np.sign(y1 - y0)
            cells += [(x0 + sx * i, y0 + sy * i, sx, sy, d0 + i) for i in range(n + 1)]
            d0 += n
        prof = [INK, STEEL[4], STEEL[3], None, None, None, STEEL[1], STEEL[0], INK]
        for x, y, sx, sy, d in cells:
            for k in range(-4, 5):
                for off in ((x, y + k), (x + k, y)):
                    if (off[0] != x or k == 0 or sy) and (off[1] != y or k == 0 or sx):
                        self._shadow_px(off[0] + 1, off[1] + 5)
        for x, y, sx, sy, d in cells:                              # casing first, corners overlap cleanly
            for k in range(-4, 5):
                X, Y = (x, y + k) if sx else (x + k, y)
                if 0 <= X < W and 0 <= Y < self.h and prof[k + 4] is not None and (X, Y) not in dist:
                    if tuple(self.g[Y, X]) in (tuple(lq[1]),) and self.busy[Y, X]:
                        continue
                    self.g[Y, X] = prof[k + 4]; self.busy[Y, X] = True
        for x, y, sx, sy, d in cells:
            for k in (-1, 0, 1):
                X, Y = (x, y + k) if sx else (x + k, y)
                if 0 <= X < W and 0 <= Y < self.h:
                    dist[(X, Y)] = d
                    self.g[Y, X] = lq[1]
        if rings:
            for x, y, sx, sy, d in cells:
                if d % 22 in (9, 10, 11, 12) and d > 4 and d < d0 - 4:
                    for k in range(-5, 6):
                        X, Y = (x, y + k) if sx else (x + k, y)
                        if 0 <= X < W and 0 <= Y < self.h:
                            c = INK if abs(k) == 5 or d % 22 in (9, 12) and abs(k) == 4 else STEEL[4] if k < -2 else STEEL[2] if k < 2 else STEEL[1]
                            self.g[Y, X] = c; dist.pop((X, Y), None)
        if dist:
            k = list(dist)
            self.flows.append((np.array([p[1] for p in k]), np.array([p[0] for p in k]), np.array([dist[p] for p in k]), np.array(lq, np.uint8), speed))
        return self

    def _shadow_px(self, x, y):
        if 0 <= x < W and 0 <= y < self.h:
            self.shadow[y, x] = True

    def valve(self, x, y, c="red"):
        p = ROOF[c]
        s = Spr(13, 13)
        s.ell(6, 6, 5.4, 5.4, p[2]); s.ell(6, 6, 3.4, 3.4, STEEL[1])
        s.rect(1, 6, 11, 1, p[1]); s.rect(6, 1, 1, 11, p[3]); s.rect(5, 5, 3, 3, STEEL[4])
        return self.put(s.outline(), x - 6, y + 7, shadow="none", z=y + 7)

    def basin(self, x, base, liquid, w=52, metal=None, glow=None):
        s, liq = tank(w, metal=metal)
        lq = [H(c) for c in liquid]
        s.mask(liq, lq[1])
        ys, xs = np.nonzero(liq)
        top = liq & ~np.roll(liq, 2, 0)
        s.mask(top, lq[0])
        self.put(s, x, base)
        self.pools.append((ys + base - s.h, xs + x, np.array(lq, np.uint8), base, len(self.pools), top[ys, xs]))
        if glow:
            self.light(x + s.w // 2, base - s.h + 14, 60, glow, .7, .15)
        return self

    def wire(self, pts, sag=9):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            self.wires.append((x0, y0, x1, y1, sag))
        return self

    def actor(self, fn):
        """fn(t) -> (sprite, x, base) for t in 0..1, or None when off stage."""
        self.actors.append(fn)
        return self

    # -------------------------------------------------------------- render
    def build(self):
        img = self.g.astype(np.float32)
        img[self.shadow] *= SHADE
        self.z = np.zeros((self.h, W), np.int32)
        self.emit = np.zeros((self.h, W, 3), np.float32)
        for z, s, x, y in sorted(self.things, key=lambda t: t[0]):
            self._blit(img, s, x, y, z, True)
        for x0, y0, x1, y1, sag in self.wires:
            n = abs(x1 - x0) * 2
            for i in range(n + 1):
                u = i / n
                X, Y = int(round(x0 + (x1 - x0) * u)), int(round(y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)))
                if 0 <= X < W and 0 <= Y < self.h:
                    img[Y, X] = H("3a3d58"); self.z[Y, X] = 999; self.emit[Y, X] = 0
        self.base = img
        self.wv = self.water & (self.z == 0)
        r = np.random.RandomState(self.seed + 3)
        pts = np.argwhere(self.wv)
        self.rip = [(*pts[r.randint(len(pts))], r.randint(3, 8), r.rand(), r.choice([1, 2])) for _ in range(len(pts) // 60)] if len(pts) else []
        self.lm = [(np.clip(1 - np.hypot(self.xx - x, (self.yy - y) * 1.25) / rr, 0, 1)[..., None] ** 1.7, c, k, w, i, bl) for x, y, rr, c, k, w, i, bl in self.lights]
        if self.clouds:
            m = np.zeros((self.h, W))
            for cx, cy, q in ((80, .3, 1), (215, .85, .7)):
                for a, b, rr in ((0, 0, 34), (-32, 6, 23), (30, 8, 26), (8, -15, 23), (54, 12, 15), (-52, 11, 14)):
                    dx = (self.xx - cx - a * q + W // 2) % W - W // 2
                    m = np.maximum(m, 1 - np.hypot(dx, (self.yy - cy * self.h - b * q) * 1.5) / (rr * q))
            self.cl = m > 0
        night = 1 - self.amb.mean()
        self.glow = float(np.clip(night * 2.2, 0, 1))
        return self

    def _blit(self, img, s, x, y, z, static=False, emit=None):
        x, y = int(x), int(y)
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + s.w, W), min(y + s.h, self.h)
        if x0 >= x1 or y0 >= y1:
            return
        a = s.a[y0 - y:y1 - y, x0 - x:x1 - x]
        m = a[..., 3] > 0
        reg = self.z[y0:y1, x0:x1]
        if not static:
            m = m & (reg <= z)
        img[y0:y1, x0:x1][m] = a[..., :3][m]
        (self.emit if static else emit)[y0:y1, x0:x1][m] = s.lit[y0 - y:y1 - y, x0 - x:x1 - x][m]
        if static:
            reg[m] = z

    def frame(self, t):
        f = self.base.copy()
        em = self.emit.copy()
        for y, x, n, ph, c in self.rip:                             # ripples drift and fade
            k = (t * c + ph) % 1
            if k < .7:
                n2 = int(n * np.sin(k / .7 * np.pi)) + 1
                X = int(x + 8 * k)
                xs = np.arange(X, min(X + n2, W))
                ok = self.wv[y, xs]
                f[y, xs[ok]] = WATER[3] if .15 < k < .5 else WATER[2]
        for ys, xs, d, lq, sp in self.flows:
            ok = self.z[ys, xs] == 0
            u = (d - round(t * sp * 48)) % 12
            c = np.where((u < 3)[:, None], lq[2], np.where((u > 8)[:, None], lq[0], lq[1]))
            f[ys[ok], xs[ok]] = c[ok]
        for ys, xs, lq, z, i, top in self.pools:
            ok = (self.z[ys, xs] == z) & ~top
            u = np.sin((xs - xs.mean()) * .32 + np.sin(ys * .9 + i) * 1.6 + TAU * t) + np.sin(ys * 1.3 - xs * .12 - TAU * 2 * t + i)
            c = np.where((u > 1.35)[:, None], lq[2], np.where((u < -1.5)[:, None], lq[0], lq[1]))
            f[ys[ok], xs[ok]] = c[ok]
        for fn in self.actors:
            r = fn(t)
            if r:
                s, x, b = r[:3]
                if len(r) < 4:
                    m = (((self.xx - x - s.w / 2 - 1) / (s.w * .44)) ** 2 + ((self.yy - b + 1) / 2.6) ** 2 < 1) & (self.z == 0)
                    f[m] *= SHADE
                self._blit(f, s, x, b - s.h, b, emit=em)
        for fn in self.fx:
            fn(f, em, t)
        if self.clouds:
            f[np.roll(self.cl, int(round(t * W)), 1)] *= np.array([.85, .885, .95])
        L = np.ones_like(f) * self.amb
        for m, c, k, w, i, bl in self.lm:
            fl = 1 + w * np.round(4 * np.sin(TAU * t * (1 + i % 2) + i * 2.1)) / 4
            L += m * c * k * fl * (1.08 - self.amb) * 1.3
        out = f * np.minimum(L, 1.12)
        if self.lm and self.glow:
            for m, c, k, w, i, bl in self.lm:
                out += (m ** 2.2) * c * k * 22 * bl * self.glow
        lit = em.sum(2) > 0
        out[lit] = out[lit] * (1 - self.glow) + em[lit] * self.glow
        return out.clip(0, 255)


# ------------------------------------------------------------------ interface
def tw(t, big=False):
    return sum(_adv(c) for c in t) - 1 if big else smallfont.width(t)


_BIG = ImageFont.truetype(f"{HERE}/fonts/Jersey10.ttf", 20)


def _adv(c):
    if c == " ":
        return 6
    b = _BIG.getbbox(c)
    return b[2] - b[0] + 2


def write(d, x, y, t, big, fill):
    if not big:
        d.point(list(smallfont.points(t, x, y + 3)), fill=fill)
        return
    for c in t:                                                   # whole-pixel spacing keeps letters crisp
        d.text((x - (0 if c == ' ' else _BIG.getbbox(c)[0]), y), c, font=_BIG, fill=fill)
        x += _adv(c)


def label(t, fg=None, bg=None):
    """A name plate that stays readable at night."""
    fg, bg = fg or CREAM[3], bg or INK
    s = Spr(int(tw(t)) + 7, 13)
    s.rect(0, 0, s.w, 13, bg)
    s.lit[:] = bg
    for x, y in smallfont.points(t, 3, 3):
        s.px(x, y, fg); s.lit[y, x] = fg
    s.a[[0, 0, -1, -1], [0, -1, 0, -1]] = 0
    return s


def panel(h, items, portrait=None):
    """A dialogue box, like in a game. items: (x, y, text, big, colour, anchor)."""
    im = Image.new("RGB", (W, h), INK)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.rectangle([1, 1, W - 2, h - 2], fill=WOOD[2]); d.line([1, 1, W - 2, 1], fill=WOOD[4]); d.line([1, h - 2, W - 2, h - 2], fill=WOOD[1])
    d.rectangle([4, 4, W - 5, h - 5], fill=WOOD[0]); d.rectangle([5, 5, W - 6, h - 6], fill=CREAM[3])
    d.line([5, 5, W - 6, 5], fill=CREAM[1])
    for x, y in ((2, 2), (W - 4, 2), (2, h - 4), (W - 4, h - 4)):
        d.rectangle([x, y, x + 1, y + 1], fill=H("ffd65c"))
    if portrait:
        d.rectangle([10, 9, 35, h - 10], fill=WOOD[0]); d.rectangle([11, 10, 34, h - 11], fill=GLASS[2]); d.rectangle([11, h - 16, 34, h - 11], fill=GRASS[2])
        a = Image.fromarray(portrait.a)
        im.paste(a, (23 - portrait.w // 2, h - 12 - portrait.h), a)
    for x, y, t, big, c, an in items:
        w = tw(t, big)
        x = round(x - (w / 2 if an == "m" else w if an == "r" else 0))
        write(d, x, y, t, big, c)
    return np.asarray(im).astype(np.float32)


INKT, SUBT = H("3a2f45"), H("7a5a56")


def render(path, world, under=None, frames=60, ms=100):
    world.build()
    out = []
    for i in range(frames):
        f = world.frame(i / frames)
        if under is not None:
            f = np.concatenate([f, under])
        im = Image.fromarray(f.astype(np.uint8))
        out.append(im.resize((im.width * S, im.height * S), Image.NEAREST))
    save(path, out, ms)


def save(path, out, ms):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, lossless=True, quality=50, method=4, kmax=1000)
    print(f"{os.path.basename(path)}: {out[0].width}x{out[0].height}, {len(out)} frames, {os.path.getsize(path) / 1e6:.2f} MB")
