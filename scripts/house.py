"""One house on a rainy night, stacked floor by floor.

Every picture shares the same outer walls and the same pipe on the right, so
they join into a single tall house when they sit on top of each other. The
night outside is exactly GitHub's dark background.
"""

from world import *  # noqa: F403

PAGE = H("0d1117")
X0, X1 = 14, 258                    # inside of the house
PX = 270                            # the pipe on the outside wall
BAND = 50                           # floor beam that carries the story text
MUD, CLEAR, GOLD = ("6a4028", "a5683a", "d99a5c"), ("7d93a8", "b9cddb", "f4fbff"), ("d08a2a", "ffc940", "fff3a8")
WARM = (1.0, .74, .48)
PAPER = {"blue": ("34466e", "3d5280"), "green": ("35584f", "3f675b"), "red": ("6e3f4c", "7f4a56"), "ochre": ("7a5c3c", "8a6a45"),
         "plum": ("51426e", "5e4d7e"), "slate": ("3a4260", "444d6e"), "teal": ("2f5566", "386477"), "brick": ("6b4a48", "7a5652")}
TEXT, SOFT = CREAM[3], H("b9bfd8")


class Floor(World):
    def __init__(self, h, title=None, lines=(), paper="blue", wall=58, seed=1, liquid=GOLD, ambient=(.56, .50, .66)):
        self.h, self.seed, self.amb = h, seed, np.array(ambient, np.float32)
        self.R = np.random.RandomState(seed)
        self.g = np.zeros((h, W, 3), np.uint8); self.g[:] = PAGE
        self.shadow = np.zeros((h, W), bool); self.water = self.shadow.copy(); self.busy = self.shadow.copy()
        self.things, self.actors, self.lights, self.flows, self.pools, self.wires, self.fx = [], [], [], [], [], [], []
        self.clouds = False
        self.yy, self.xx = np.mgrid[0:h, 0:W]
        self.inside = np.zeros((h, W), bool)
        self.piped = np.zeros((h, W), bool)
        self.const = np.zeros((h, W), bool)                 # pixels that ignore the room light
        self.top = BAND + wall                              # where wall meets floor
        if title is not None:
            self.paper = [H(c) for c in PAPER[paper]]
            self._shell()
            self._room(paper, wall)
            self._band(title, lines)
        if liquid:
            self.pipe([(PX, -8), (PX, h + 8)], liquid)
        self.fx += [self._rain, self._shine]

    def pipe(self, pts, liquid, **k):
        before = self.g.copy()
        super().pipe(pts, liquid, **k)
        self.piped |= (before != self.g).any(2)
        return self

    def _shell(self):
        for x in range(X0 - 7, X0):
            self._bricks(x, 0, self.h)
        for x in range(X1, X1 + 7):
            self._bricks(x, 0, self.h)

    def _bricks(self, x, y0, y1):
        for y in range(y0, y1):
            r = y // 5
            edge = x in (X0 - 7, X1 + 6)
            c = H("3b2f45") if y % 5 == 4 or (x + r * 4) % 8 == 0 else H("7a4f55") if (x // 8 + r) % 3 else H("8c5d5e")
            self.g[y, x] = INK if edge else c
            self.inside[y, x] = True

    def _room(self, paper, wall):
        a, b = map(H, PAPER[paper])
        y0, y1 = BAND, self.top
        g = self.g
        g[y0:y1, X0:X1] = a
        for x in range(X0, X1):                             # striped wallpaper with small diamonds
            if (x - X0) // 7 % 2:
                g[y0:y1, x] = b
        for y in range(y0 + 9, y1 - 16, 12):
            for x in range(X0 + 10, X1 - 4, 14):
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    g[y + dy, x + dx] = tuple(min(255, v + 22) for v in b)
        g[y1 - 12:y1 - 4, X0:X1] = WOOD[1]; g[y1 - 12, X0:X1] = WOOD[3]; g[y1 - 11, X0:X1] = WOOD[0]
        for x in range(X0 + 4, X1, 12):
            g[y1 - 10:y1 - 4, x] = WOOD[0]; g[y1 - 10:y1 - 4, x + 1] = WOOD[2]
        g[y1 - 4:y1, X0:X1] = WOOD[2]; g[y1 - 4, X0:X1] = WOOD[4]; g[y1 - 1, X0:X1] = WOOD[0]
        g[y0:y0 + 4, X0:X1] = tuple(int(v * .6) for v in a)       # shade under the beam
        for y in range(y1, self.h):                         # floorboards
            r = (y - y1) // 7
            for x in range(X0, X1):
                c = WOOD[2] if (x * 3 + r * 5) // 90 % 2 else H("c08a5e")
                if (y - y1) % 7 == 6 or (x + r * 37) % 62 == 0:
                    c = WOOD[1]
                elif (y - y1) % 7 == 0:
                    c = H("cf9b69")
                g[y, x] = c
        g[y1:y1 + 3, X0:X1] = WOOD[1]
        self.inside[BAND:self.h, X0:X1] = True

    def slab(self, y=0):
        """The concrete floor between two storeys. It sticks out past the brick."""
        a, b = 2, 280
        r = np.random.RandomState(3)
        for k, c in enumerate(("e2e6ea", "bcc3cd", "b2b9c5", "aeb5c1", "a2a9b7", "7c8398", "2a2c45")):
            self.g[y + k, a:b] = H(c)
        for _ in range(60):
            x, k = r.randint(a + 1, b - 1), r.randint(1, 5)
            self.g[y + k, x] = H("949cab") if r.rand() < .6 else H("cbd1d8")
        for x in range(a + 46, b, 58):                         # casting joints
            self.g[y + 1:y + 6, x] = H("8a91a3")
        self.g[y:y + 7, a] = self.g[y:y + 7, b - 1] = INK
        self.inside[y:y + 7, a:b] = self.const[y:y + 7, a:b] = True
        for k in range(7, 10):                                 # its shadow on the wall below
            row = self.g[y + k, X0 - 7:X1 + 7]
            self.g[y + k, X0 - 7:X1 + 7] = (row * (.45 + .15 * (k - 7))).astype(np.uint8)
        return self

    def _band(self, title, lines):
        """The story, painted high on the wall of the room itself."""
        g = self.g
        tone = np.array(self.paper)
        for x in range(X0, X1):
            g[0:BAND, x] = (tone[(x - X0) // 7 % 2] * .42).astype(np.uint8)
        for y, c in ((BAND - 3, WOOD[3]), (BAND - 2, WOOD[1]), (BAND - 1, WOOD[0])):
            g[y, X0:X1] = c                                    # picture rail
        self.const[7:BAND - 3, X0:X1] = True
        self.inside[:BAND, X0:X1] = True
        self.slab()
        im = Image.fromarray(g)
        d = ImageDraw.Draw(im); d.fontmode = "1"
        assert tw(title, True) <= X1 - X0 - 14, title
        write(d, X0 + 9, 7, title, True, TEXT)
        for i, t in enumerate(lines):
            assert tw(t) <= X1 - X0 - 14, t
            write(d, X0 + 9, 24 + i * 10, t, False, H("d3d8ea"))
        g[:] = np.asarray(im)

    def _rain(self, f, em, t):
        r = np.random.RandomState(9)
        for i in range(self.h // 9):
            side = i % 2
            x = r.randint(0, X0 - 8) if side else r.randint(PX + 6, W)
            y = int((r.rand() + t * r.choice([3, 4])) % 1 * (self.h + 6)) - 6
            for k in range(4):
                if 0 <= y + k < self.h and not self.piped[y + k, x]:
                    em[y + k, x] = H("2b3a55") if k < 3 else H("4a6388")

    def _shine(self, f, em, t):
        for ys, xs, d, lq, sp in self.flows:                   # clean water glows in the dark
            if tuple(lq[1]) in (H(GOLD[1]), H("6cc6dc")):
                ok = self.z[ys, xs] == 0
                em[ys[ok], xs[ok]] = f[ys[ok], xs[ok]]

    def build(self):
        super().build()
        self.glow = 1.0
        out = ~self.inside & (self.z == 0) & ~self.piped
        self.emit[out] = self.g[out]
        c = self.const & (self.z == 0)
        self.emit[c] = self.g[c]
        self.lm = [(m * self.inside[..., None], *r) for m, *r in self.lm]      # light stays indoors
        for m in self.flows:                                   # the pipe carries its own light
            pass
        return self

    def frame(self, t):
        self._t = t
        return super().frame(t)

    # furniture helpers
    def hang(self, s, x, y):
        """Fix something to the wall by its top left corner."""
        self.things.append((self.top - 1, s, x, y))
        m = s.a[..., 3] > 0
        Y, X = np.nonzero(m)
        ok = (Y + y + 2 < self.h) & (X + x + 2 < X1)
        self.shadow[Y[ok] + y + 2, X[ok] + x + 2] = True
        return self

    def pendant(self, x, r=74, k=1.0, drop=9, col="teal"):
        p = ROOF[col]
        s = Spr(19, drop + 10)
        s.rect(9, 0, 1, drop, INK)
        for i in range(6):
            s.rect(8 - i, drop + i, 3 + 2 * i, 1, p[3] if i == 0 else p[2] if i < 4 else p[1])
        s.rect(6, drop + 6, 7, 2, LIT[2]); s.lit[drop + 6:drop + 8, 6:13] = LIT[2]
        self.things.append((998, s.outline(), x - 9, BAND))
        return self.light(x, BAND + drop + 26, r, WARM, k, .04)


def save_room(path, w, frames=40, ms=120):
    w.build()
    out = [Image.fromarray(w.frame(i / frames).astype(np.uint8)) for i in range(frames)]
    save(path, [im.resize((im.width * S, im.height * S), Image.NEAREST) for im in out], ms)


# ------------------------------------------------------------------ furniture
def rug(w, h, c="red"):
    p = ROOF[c]
    s = Spr(w, h)
    s.rect(0, 0, w, h, p[1]); s.rect(1, 1, w - 2, h - 2, p[3]); s.rect(2, 2, w - 4, h - 4, p[1]); s.rect(4, 4, w - 8, h - 8, p[2])
    for x in range(8, w - 7, 10):
        for k in range(3):
            s.rect(x - k, h // 2 - 2 + k, 2 * k + 1, 1, p[3]); s.rect(x - k, h // 2 + 2 - k, 2 * k + 1, 1, p[3])
    for y in range(0, h, 2):
        s.px(0, y, CREAM[2]); s.px(w - 1, y, CREAM[2])
    return s


def wall_window(w=26, h=28):
    s = Spr(w + 4, h + 5)
    s.rect(1, 1, w + 2, h + 1, WOOD[3]); s.rect(1, 1, w + 2, 1, WOOD[4]); s.rect(3, 3, w - 2, h - 3, H("182238"))
    s.lit[3:h, 3:w + 1] = H("1b2740")
    s.rect(w // 2 + 1, 3, 2, h - 3, WOOD[3]); s.rect(3, h // 2, w - 2, 2, WOOD[3])
    s.lit[3:h, w // 2 + 1:w // 2 + 3] = 0; s.lit[h // 2:h // 2 + 2, 3:w + 1] = 0
    r = np.random.RandomState(w)
    for _ in range(9):
        x, y = r.randint(4, w), r.randint(4, h - 4)
        if s.lit[y, x].any() and s.lit[y + 2, x].any():
            s.lit[y:y + 3, x] = H("4a6388")
    s.rect(0, h + 1, w + 4, 2, WOOD[4]); s.rect(0, h + 3, w + 4, 1, WOOD[1])
    for x in (3, w - 3):                                     # curtains
        for k in range(4):
            c = ROOF["red"][2 if k % 2 else 1]
            s.rect(x + k, 3, 1, h - 5, c); s.lit[3:h - 2, x + k] = 0
    return s.outline()


def plant(seed=0, tall=False):
    b = bush(6 if not tall else 8, "green", seed)
    s = Spr(b.w, b.h + 8)
    x = s.w // 2
    s.rect(x - 5, b.h - 1, 10, 2, ROOF["clay"][3]); s.rect(x - 4, b.h + 1, 8, 6, ROOF["clay"][2]); s.rect(x + 2, b.h + 1, 2, 6, ROOF["clay"][1])
    s.outline(); s.put(b, 0, 0)
    return s


def desk(w=62):
    s = Spr(w, 40)
    s.rect(1, 17, w - 2, 9, WOOD[3]); s.rect(1, 17, w - 2, 1, WOOD[4]); s.rect(1, 25, w - 2, 3, WOOD[1])
    s.rect(3, 28, 14, 11, WOOD[2]); s.rect(w - 6, 28, 3, 11, WOOD[1])
    for y in (29, 34):
        s.frame(4, y, 12, 4, WOOD[1], WOOD[3]); s.rect(9, y + 1, 2, 1, CREAM[3])
    s.rect(22, 1, 26, 16, STEEL[0]); s.rect(23, 2, 24, 13, H("142a38")); s.lit[2:15, 23:47] = H("16303f")
    r = np.random.RandomState(4)
    for i in range(5):                                       # code on the screen
        x = 25 + r.randint(0, 3) * 2
        for _ in range(3):
            n = r.randint(2, 6)
            if x + n < 46:
                c = [H("ffc940"), H("7cc0ab"), H("f09a86"), H("b9cddb")][r.randint(4)]
                s.rect(x, 4 + i * 2, n, 1, c); s.lit[4 + i * 2, x:x + n] = c
                x += n + 1
    s.rect(33, 17, 5, 2, STEEL[1]); s.rect(27, 21, 16, 3, STEEL[3]); s.rect(27, 23, 16, 1, STEEL[1])
    s.rect(52, 18, 4, 5, CREAM[3]); s.px(56, 19, CREAM[3]); s.px(56, 21, CREAM[3]); s.rect(52, 18, 4, 1, WOOD[0])
    s.rect(6, 15, 9, 2, ROOF["red"][2]); s.rect(5, 13, 9, 2, ROOF["teal"][2]); s.rect(7, 11, 8, 2, CREAM[2])
    return s.outline()


def shelf(w, rows=2, gap=15, style="neat", seed=0):
    h = rows * gap + 4
    s = Spr(w, h)
    old = style == "old"
    c = [WOOD[0], H("6b4a45"), H("84604f"), H("9a7560")] if old else [WOOD[0], WOOD[2], WOOD[3], WOOD[4]]
    s.rect(1, 1, w - 2, h - 2, H("2b2436")); s.rect(1, 1, 2, h - 2, c[2]); s.rect(w - 3, 1, 2, h - 2, c[1])
    r = np.random.RandomState(seed)
    for i in range(rows):
        y = 1 + (i + 1) * gap
        s.rect(1, y, w - 2, 2, c[2]); s.rect(1, y, w - 2, 1, c[3])
        x = 4
        while x < w - (6 if old else 9):
            if old:
                bw, bh = r.randint(3, 8), r.randint(4, 11)
                col = [H("8a7468"), H("6f6470"), H("9a8a70"), H("7a5a56")][r.randint(4)]
                if r.rand() < .3:
                    x += 4; continue
                tilt = r.randint(0, 2)
                s.rect(x, y - bh, bw, bh, col); s.rect(x, y - bh, bw, 1, tuple(min(255, v + 28) for v in col))
                x += bw + tilt
            else:
                k = (x // 9 + i) % 3
                col, hi = [(ROOF["teal"][2], ROOF["teal"][3]), (ROOF["clay"][2], ROOF["clay"][3]), (H("e0b45a"), H("fff3c4"))][k]
                s.rect(x, y - 10, 7, 10, col); s.rect(x, y - 10, 7, 1, hi); s.rect(x, y - 10, 1, 10, hi); s.rect(x + 2, y - 7, 3, 3, CREAM[3])
                x += 9
    s.rect(0, 0, w, 2, c[3])
    return s.outline() if False else _boxed(s)


def _boxed(s):
    o = Spr(s.w + 2, s.h + 2)
    o.a[1:-1, 1:-1], o.lit[1:-1, 1:-1] = s.a, s.lit
    return o.outline()


def parcel(name, size=22):
    """A delivered box, still sealed: logo sticker on the front, tape over the top."""
    w, top, front = 46, 13, 32
    s = Spr(w + 2, top + front + 2)
    c = [H("7a4f38"), H("a87850"), H("bf8f5e"), H("d9ae78")]
    s.rect(1, 1, w, top, c[3]); s.rect(1, 1, w, 1, H("eccb98")); s.rect(1, top + 1, w, front, c[2])
    s.rect(1, top + 1, w, 1, c[0]); s.rect(1, top + 2, w, 1, c[1]); s.rect(w - 1, top + 1, 2, front, c[1]); s.rect(1, top + front, w, 1, c[0])
    n, cx = size + 5, 1 + w // 2
    x0, y0 = cx - n // 2, top + 5
    s.rect(x0, y0, n, 25, CREAM[3]); s.rect(x0, y0 + 24, n, 1, CREAM[1]); s.rect(x0 + n - 1, y0, 1, 25, CREAM[1])
    lg = logo(name, size)
    s.put(lg, cx - lg.w // 2, y0 + 1 + (23 - lg.h) // 2)
    t = [H("7d7a72"), H("e4e0d2"), H("ffffff")]                # packing tape, one strip along and one across
    s.rect(1, 6, w, 5, t[1]); s.rect(1, 6, w, 1, t[2]); s.rect(1, 10, w, 1, t[0])
    s.rect(cx - 4, 1, 8, top + 3, t[1]); s.rect(cx - 4, 1, 1, top + 3, t[2]); s.rect(cx + 3, 1, 1, top + 3, t[0])
    for x in range(cx - 4, cx + 4):                            # torn end
        s.px(x, top + 4, t[1] if x % 2 else t[0])
    for y in range(2, 6):
        s.px(cx - 6 + y, y + 1, t[2])
    for x in range(4, 10, 2):                                  # a little "this way up" mark
        s.rect(x - 1, top + front - 6, 1, 4, c[0])
    s.rect(w - 7, top + front - 7, 1, 5, c[0]); s.rect(w - 8, top + front - 6, 3, 1, c[0])
    return s.outline()


def tile(name, size=26):
    """A logo plate hanging from a nail."""
    n = size + 8
    s = Spr(n + 2, n + 7)
    c = n // 2 + 1
    s.rect(c, 1, 1, 1, STEEL[4])
    for k in range(4):
        s.px(c - 1 - k, 2 + k, WOOD[4]); s.px(c + 1 + k, 2 + k, WOOD[4])
    s.rect(1, 6, n, n, WOOD[2]); s.rect(1, 6, n, 1, WOOD[4]); s.rect(1, 5 + n, n, 1, WOOD[0])
    s.rect(3, 8, n - 4, n - 4, CREAM[3]); s.rect(3, 8, n - 4, 1, CREAM[1])
    lg = logo(name, size)
    s.put(lg, 1 + (n - lg.w) // 2, 6 + (n - lg.h) // 2)
    return s.outline()


def plate(t, fg=None, bg=None):
    return label(t, fg, bg)


def big_label(t, fg, bg=None):
    s = Spr(int(tw(t, True)) + 6, 18)
    im = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); d.fontmode = "1"
    write(d, 3, 0, t, True, (*fg, 255))
    s.a[:] = np.asarray(im)
    m = s.a[..., 3] > 0
    s.lit[m] = fg
    return s


def chalkboard(w, h, items):
    """items: (x, y, text, big, colour)"""
    s = Spr(w, h)
    s.rect(1, 1, w - 2, h - 2, WOOD[2]); s.rect(1, 1, w - 2, 1, WOOD[4]); s.rect(3, 3, w - 6, h - 6, H("233b3a"))
    s.lit[3:h - 3, 3:w - 3] = H("28453f")
    for x, y, t, big, c in items:
        wd = tw(t, big)
        im = Image.new("L", (w, h + 10), 0)
        d = ImageDraw.Draw(im); d.fontmode = "1"
        write(d, round(x - wd / 2), y, t, big, 255)
        m = np.asarray(im)[:h] > 0
        s.mask(m, c); s.lit[m] = c
    return s.outline()


def arcade():
    s = Spr(28, 48)
    p = ROOF["plum"]
    s.rect(2, 1, 24, 46, p[1]); s.rect(2, 1, 2, 46, p[2]); s.rect(24, 1, 2, 46, p[0])
    s.rect(2, 2, 24, 9, H("ffd65c")); s.lit[2:11, 2:26] = H("ffd65c")
    for x, y in smallfont.points("PLAY", 3, 3):
        s.px(x, y, INK); s.lit[y, x] = INK
    s.rect(4, 11, 20, 17, INK); s.rect(5, 12, 18, 15, H("143226")); s.lit[12:27, 5:23] = H("173c2d")
    for x, y in [(8, 20), (9, 20), (10, 20), (11, 20), (11, 19), (11, 18), (12, 18), (13, 18), (14, 18)]:
        s.px(x, y, H("8dffb0")); s.lit[y, x] = H("8dffb0")
    s.rect(18, 16, 2, 2, H("ff6b6b")); s.lit[16:18, 18:20] = H("ff6b6b")
    s.rect(1, 29, 26, 5, p[2]); s.rect(1, 29, 26, 1, p[3]); s.rect(7, 27, 1, 4, STEEL[3]); s.rect(6, 26, 3, 2, H("e8604f")); s.rect(16, 30, 2, 2, H("ffd65c")); s.rect(20, 30, 2, 2, H("7cc0ab"))
    s.rect(9, 38, 10, 6, p[0]); s.rect(11, 39, 1, 3, H("ffd65c")); s.rect(16, 39, 1, 3, H("ffd65c"))
    return s.outline()


def stool():
    s = Spr(15, 13)
    s.rect(1, 1, 13, 4, ROOF["red"][2]); s.rect(1, 1, 13, 1, ROOF["red"][3]); s.rect(1, 4, 13, 1, ROOF["red"][0]); s.rect(3, 5, 2, 7, WOOD[1]); s.rect(10, 5, 2, 7, WOOD[1])
    return s.outline()


def bubble(lines, tail=0):
    w = max(int(tw(t)) for t in lines) + 10
    h = 8 + 10 * len(lines)
    s = Spr(w + 2, h + 6)
    s.rect(2, 1, w - 2, h, CREAM[3]); s.rect(1, 2, w, h - 2, CREAM[3])
    x = tail or w // 2
    for k in range(4):
        s.rect(x + k // 2, h + 1 + k, 4 - k, 1, CREAM[3])
    s.lit[s.a[..., 3] > 0] = CREAM[3]
    for i, t in enumerate(lines):
        for px, py in smallfont.points(t, 6, 5 + i * 10):
            s.px(px, py, INKT); s.lit[py, px] = INKT
    o = s.outline()
    e = (o.a[..., 3] > 0) & (o.lit.sum(2) == 0)
    o.lit[e] = INK
    return o


def big_plate(t, fg):
    b = big_label(t, fg)
    s = Spr(b.w + 4, 19)
    s.rect(0, 0, s.w, 19, INK); s.lit[:] = INK
    s.put(b, 2, 0)
    m = s.lit.sum(2) == 0
    s.lit[m] = INK
    s.a[[0, 0, -1, -1], [0, -1, 0, -1]] = 0
    return s


def lit(s, k=1.0):
    """Give every pixel of a sprite its own light, for things out in the night."""
    m = (s.a[..., 3] > 0) & (s.lit.sum(2) == 0)
    s.lit[m] = np.maximum((s.a[..., :3] * k).clip(0, 255), 1)[m]
    return s


def talk(title, lines, dots=False):
    """A big speech or thought bubble. Returns the sprite."""
    w = max(([int(tw(title, True))] if title else []) + [int(tw(t)) for t in lines]) + 18
    h = 10 + (17 if title else 0) + 10 * len(lines)
    s = Spr(w + 6, h + 6)
    if dots:                                                   # cloud edge for a thought
        nx, ny = max(2, round((w - 16) / 15)), max(2, round((h - 12) / 12))
        for k in range(nx + 1):
            x = 9 + (w - 17) * k / nx
            s.ell(x, 8, 8.5, 6.5, CREAM[3]); s.ell(x, h - 3, 8.5, 6.5, CREAM[3])
        for k in range(ny + 1):
            y = 9 + (h - 13) * k / ny
            s.ell(8, y, 6.5, 6.5, CREAM[3]); s.ell(w - 3, y, 6.5, 6.5, CREAM[3])
        s.rect(6, 6, w - 7, h - 7, CREAM[3])
    else:
        s.rect(3, 1, w - 4, h, CREAM[3]); s.rect(1, 3, w, h - 4, CREAM[3]); s.rect(2, 2, w - 2, h - 2, CREAM[3])
    s.outline()
    if title:
        im = Image.fromarray(s.a); d = ImageDraw.Draw(im); d.fontmode = "1"
        write(d, 9, 3, title, True, (*INKT, 255)); s.a[:] = np.asarray(im)
    for i, t in enumerate(lines):
        for x, y in smallfont.points(t, 9, (22 if title else 8) + i * 10):
            s.px(x, y, H("4a3c58"))
    return lit(s)
