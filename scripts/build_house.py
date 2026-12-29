"""Draw every floor of the house into ../assets.

    pip install pillow numpy
    python3 scripts/build_house.py [floor ...]
"""

import json
import sys

from house import *  # noqa: F403

OUT = os.path.join(os.path.dirname(HERE), "assets")
PACK = [H("a5542f"), H("e08a4a")]


def me(facing="front", step=0):
    return person(facing=facing, step=step, pack=PACK)


def still(s, x, base):
    return lambda t: (s, x, base)


def kitty(x, base):
    a, b = cat(), cat(tail=1)
    return lambda t: (b if (t * 4) % 1 < .5 else a, x, base)


def pace(x0, x1, base, steps=10):
    a = [me("side", s) for s in (0, 1, 0, 2)]
    b = [s.flip() for s in a]
    def fn(t):
        u = t * 2
        go = u < 1
        x = x0 + (x1 - x0) * (u if go else 2 - u)
        return (a if go else b)[int(t * steps * 4) % 4], int(x), base
    return fn


def config():
    """Read house.json, the one file to edit when the toolbox changes."""
    c = json.load(open(f"{HERE}/house.json", encoding="utf-8"))
    have = sorted(f[:-4] for f in os.listdir(f"{HERE}/logos") if f.endswith(".png"))
    for part, most in (("tools", 15), ("next", 8)):
        if len(c[part]) > most:
            sys.exit(f"house.json: at most {most} items fit in '{part}'")
        for it in c[part]:
            if it["logo"] not in have:
                sys.exit(f"house.json: no logo called '{it['logo']}'. Add logos/{it['logo']}.png, or use one of: {', '.join(have)}")
    return c


def rows_of(items, most):
    """Split into even rows, the fuller row first."""
    if not items:
        return []
    n = -(-len(items) // most)
    size = -(-len(items) // n)
    return [items[i:i + size] for i in range(0, len(items), size)]


def click(w, text, y):
    l = plate(text, H("9fd0ff"), H("111a2c"))
    w.put(l, 136 - l.w // 2, y, "none", z=300)


# A compact bold alphabet, drawn by hand, just for the name on the roof
_NAME = {
    "N": ("##...##", "###..##", "###..##", "####.##", "##.#.##", "##.####", "##..###", "##..###", "##...##", "##...##"),
    "M": ("##.....##", "###...###", "####.####", "##.###.##", "##..#..##", "##.....##", "##.....##", "##.....##", "##.....##", "##.....##"),
    "A": (".#####.", "#######", "##...##", "##...##", "##...##", "#######", "#######", "##...##", "##...##", "##...##"),
    "a": ("", "", "", "#####.", "######", "....##", ".#####", "##..##", "##..##", ".#####"),
    "t": ("", ".##..", ".##..", "#####", "#####", ".##..", ".##..", ".##..", ".####", "..###"),
    "h": ("##....", "##....", "##....", "#####.", "######", "##..##", "##..##", "##..##", "##..##", "##..##"),
    "n": ("", "", "", "#####.", "######", "##..##", "##..##", "##..##", "##..##", "##..##"),
    "u": ("", "", "", "##..##", "##..##", "##..##", "##..##", "##..##", "######", ".#####"),
    "l": ("##",) * 10,
    "c": ("", "", "", ".#####", "######", "##....", "##....", "##....", "######", ".#####"),
    "m": ("", "", "", "#########.", "##########", "##..##..##", "##..##..##", "##..##..##", "##..##..##", "##..##..##"),
    "d": ("....##", "....##", "....##", ".#####", "######", "##..##", "##..##", "##..##", "######", ".#####"),
    "i": ("##", "##", "", "##", "##", "##", "##", "##", "##", "##"),
}


def name_points(t):
    out, x = [], 0
    for c in t:
        if c == " ":
            x += 5
            continue
        rows = _NAME[c]
        out += [(x + i, y) for y, row in enumerate(rows) for i, v in enumerate(row) if v == "#"]
        x += max(map(len, rows)) + 1
    return out, x - 1


def roof():
    h = 266
    w = Floor(h, liquid=None, seed=3, ambient=(.44, .47, .72))
    g = w.g
    r = np.random.RandomState(12)
    stars = [(r.randint(6, W - 6), r.randint(4, 108), r.rand(), r.choice([1, 2])) for _ in range(60)]
    mx, my = 236, 40
    m = np.hypot(w.xx - mx, w.yy - my)
    moon = m <= 13
    for cx, cy, s in ((40, 40, .8), (160, 18, .6), (240, 92, .6)):             # clouds stay clear of the picture edge
        c = np.zeros_like(w.shadow)
        for a, b, q in ((0, 0, 15), (-17, 5, 11), (16, 4, 12), (32, 8, 8), (-31, 9, 7)):
            c |= ((w.xx - cx - a * s) / (q * s * 1.25)) ** 2 + ((w.yy - cy - b * s) / (q * s * .8)) ** 2 < 1
        g[c] = H("1a2236"); g[c & ~np.roll(c, 2, 0)] = H("27324d")
    # the roof terrace: tiled floor, a low wall all round, a stair house you came up through
    L, R, back, front = 7, 265, 130, 248
    for y in range(back, front):
        for x in range(L, R):
            a, b = (x - L) % 14, (y - back) % 9
            k = ((x - L) // 14 * 5 + (y - back) // 9 * 3) % 7
            g[y, x] = H("4d5670") if a == 13 or b == 8 else H("7a86a0") if k in (1, 4) else H("717c97")
    for y in range(back - 14, back):                                            # back wall
        for x in range(L, R):
            q = (y - back) // 5
            g[y, x] = H("4b3548") if (y - back) % 5 == 4 or (x + q * 4) % 8 == 0 else H("8c5d5e") if (x // 8 + q) % 3 else H("a0706c")
    g[back - 18:back - 14, L - 3:R + 3] = STONE[3]; g[back - 18, L - 3:R + 3] = STONE[4]; g[back - 14, L - 3:R + 3] = STONE[0]; g[back:back + 3, L:R] = H("59627c")
    for x0 in (L - 3, R - 4):                                                   # side walls
        g[back - 18:h - 14, x0:x0 + 7] = STONE[3]; g[back - 18:h - 14, x0] = STONE[4]; g[back - 18:h - 14, x0 + 6] = STONE[1]
    for y in range(front, h):                                                   # front wall, flush with the house below
        for x in range(L, R):
            q = (y - front) // 5
            g[y, x] = H("3b2f45") if (y - front) % 5 == 4 or (x + q * 4) % 8 == 0 else H("7a4f55") if (x // 8 + q) % 3 else H("8c5d5e")
    g[front - 2:front + 3, L - 3:R + 3] = STONE[3]; g[front - 2, L - 3:R + 3] = STONE[4]; g[front + 2, L - 3:R + 3] = STONE[1]; g[front + 3, L:R] = INK
    w.inside[back - 18:front + 3, L - 3:R + 3] = True; w.inside[front + 3:h, L:R] = True
    w.shadow[back + 1:back + 6, L + 4:R - 4] = True
    for x, y in ((40, 206), (150, 243), (228, 176)):                # puddles
        e = ((w.xx - x) / 11.) ** 2 + ((w.yy - y) / 2.6) ** 2 < 1
        g[e] = H("55708f"); g[e & ~np.roll(e, 1, 0)] = H("8fb0c8")
    hw, hh = 54, 68                                                             # stair house
    hut = Spr(hw, hh)
    for y in range(18, hh - 2):
        for x in range(2, 52):
            q = y // 5
            hut.px(x, y, H("5a3f4c") if y % 5 == 4 or (x + q * 4) % 8 == 0 else H("8c5d5e") if (x // 8 + q) % 3 else H("a0706c"))
    p = ROOF["slate"]
    for y in range(1, 19):
        for x in range(1, 53):
            hut.px(x, y, p[0] if y % 5 == 0 else p[1] if (x + y // 5 * 3) % 7 == 0 else p[3] if y < 3 else p[2])
    hut.rect(1, 18, 52, 2, CREAM[2]); hut.rect(1, 20, 52, 1, INK)
    ox, oy, ow, oh = 6, 28, 42, 38                                              # the open doorway
    hut.rect(ox - 2, oy - 2, ow + 4, oh + 2, WOOD[1]); hut.rect(ox - 2, oy - 2, ow + 4, 1, WOOD[3])
    # seen from the side: a landing on the left, steps falling away to the right behind a concrete rail
    im = Image.new("RGB", (ow, oh)); d = ImageDraw.Draw(im)
    dim = lambda c, k: tuple(int(v * k) for v in (H(c) if isinstance(c, str) else c))
    for y in range(oh):                                                         # far wall, darker the deeper it goes
        for x in range(ow):
            k = 1 - .8 * min(max(y - 8, 0) / 26., 1)
            k += .28 * max(0, 1 - np.hypot(x - 31, y - 7) / 15.)
            q = y // 5
            c = "8a5640" if y % 5 == 4 or (x + q * 4) % 9 == 0 else "cf9464"
            im.putpixel((x, y), dim(c, min(round(k * 8) / 8, 1.1)))
    d.rectangle((0, 0, ow, 1), fill=H("4a2c30"))
    floor = 13                                                                  # where the landing meets the far wall
    for i in range(4):                                                          # each step one lower and one further right
        x, y, k = 9 + 6 * i, floor + 1 + 6 * i, 1 - .12 * i
        d.rectangle((x, y, x + 5, oh), fill=dim("dda268", k))
        d.rectangle((x, y, x + 5, y), fill=dim("ffd79a", k))
        d.rectangle((x + 5, y, x + 5, oh), fill=dim("fff0c8", k))               # worn edge
        d.rectangle((x, y, x, oh), fill=dim("5a3436", k)); d.rectangle((x + 1, y + 1, x + 1, oh), fill=dim("9a6248", k))
    d.rectangle((0, floor, 8, oh), fill=H("dda268")); d.rectangle((0, floor, 8, floor), fill=H("7a4a3e")); d.rectangle((8, floor, 8, oh), fill=H("fff0c8"))
    for y in (20, 27):
        d.line((0, y, 7, y), fill=H("b98058"))
    for x in range(9, 40):                                                      # wooden handrail on the far wall
        y = x - 5
        if y < oh:
            d.line((x, y, x, y + 1), fill=dim("a8583c", 1 - .012 * x)); d.point((x, y), fill=dim("f0b070", 1 - .012 * x)); d.point((x, y + 2), fill=dim("4a2830", 1 - .012 * x))
    d.rectangle((29, 4, 33, 5), fill=H("b04a48")); d.rectangle((30, 6, 32, 7), fill=H("fff3c8"))   # wall lamp
    for x in range(9, 27):                                                      # solid concrete rail on our side
        y = 18 + max(0, x - 11)
        d.line((x, y, x, 33), fill=H("8f8a92")); d.line((x, y, x, y + 2), fill=H("d5d0cc")); d.point((x, y), fill=H("fff6e4")); d.point((x, y + 3), fill=H("6a6473"))
    d.rectangle((8, 16, 11, 33), fill=H("b9b3b2")); d.rectangle((7, 15, 12, 16), fill=H("fff6e4")); d.line((11, 18, 11, 33), fill=H("7d7785")); d.line((8, 17, 11, 17), fill=H("6a6473"))
    d.rectangle((0, 33, ow, oh), fill=H("d9a06c")); d.line((0, 33, ow, 33), fill=H("ffdca4"))      # floor on this side of the stairs
    for x in range(4, ow, 9):
        d.line((x, 34, x, oh), fill=H("b98058"))
    well = np.asarray(im).astype(np.float32).copy()
    hut.a[oy:oy + oh, ox:ox + ow, :3] = well.clip(1, 255); hut.a[oy:oy + oh, ox:ox + ow, 3] = 255
    hut.lit[oy:oy + oh, ox:ox + ow] = well.clip(1, 255)
    hut.rect(ox - 3, oy + oh - 1, ow + 6, 2, STONE[3]); hut.rect(ox - 3, oy + oh - 1, ow + 6, 1, STONE[4])   # threshold
    w.put(hut.outline(), 9, 176, "block")
    w.light(36, 186, 58, WARM, .8, .04)
    cs = Spr(63, 15)                                                            # shop sign over the door
    cs.rect(1, 1, 61, 13, WOOD[1]); cs.rect(1, 1, 61, 1, WOOD[4]); cs.rect(2, 3, 59, 10, H("4a3038"))
    for x, y in smallfont.points("Come on in", 32 - smallfont.width("Come on in") // 2, 4):
        cs.px(x, y, H("ffcf7a"))
    w.put(lit(cs.outline(), .95), 5, 132, "none", z=935)
    w.pipe([(226, 216), (PX, 216), (PX, h + 8)], MUD)
    for x in (174, 220):
        w.put(crate(7, 5, False, STONE[1:5]), x, 243, "none", z=225)
    w.basin(166, 238, MUD, 70)
    q = plate("Rain tank", H("f0a868")); w.put(q, 202 - q.w // 2, 236, "none", z=300)
    # a dry spot for two
    um = Spr(67, 58)
    for y in range(23):
        half = int(32 * np.sqrt(max(0, 1 - ((22 - y) / 22.5) ** 2))) + (1 if y else 0)
        for x in range(33 - half, 34 + half):
            seg = int((x - 33 + half) / (2 * half + 1) * 7)
            um.px(x, y + 1, ROOF["red"][1] if y > 20 else ROOF["red"][2 if seg % 2 else 3])
    um.rect(33, 24, 2, 33, STEEL[3]); um.rect(34, 24, 1, 33, STEEL[1])
    um.rect(27, 54, 15, 3, STONE[2]); um.rect(28, 53, 13, 1, STONE[4]); um.rect(27, 56, 15, 1, STONE[0])   # a heavy foot, so the wind cannot take it
    um = um.outline()
    w.put(um, 77, 232, "none", z=219)
    w.shadow |= ((w.xx - 112) / 34.) ** 2 + ((w.yy - 224) / 9.) ** 2 < 1
    ln = Spr(9, 12)
    ln.rect(2, 3, 5, 7, LIT[1]); ln.lit[3:10, 2:7] = LIT[1]; ln.lit[5:9, 3:6] = LIT[2]; ln.rect(1, 1, 7, 2, STEEL[1]); ln.rect(1, 9, 7, 2, STEEL[0])
    ln.rect(4, 0, 1, 1, STEEL[3]); w.put(ln.outline(), 113, 211, "none", z=221); w.light(117, 216, 74, WARM, 1.35, .08)
    w.put(plant(8), 236, 158).put(plant(3), 14, 238)
    w.actor(still(me(), 92, 225)).actor(kitty(117, 225))
    dry = (np.abs(w.xx - 111) < 34) & (w.yy > 178) & (w.yy < 236) | (w.xx > 8) & (w.xx < 64) & (w.yy > 126) & (w.yy < 178)

    def sky(f, em, t):
        for x, y, ph, k in stars:
            if tuple(g[y, x]) == PAGE:
                b = .5 + .5 * np.sin(TAU * (k * t + ph))
                if w.z[y, x] == 0:
                    em[y, x] = tuple(int(PAGE[i] + (c - PAGE[i]) * (.25 + .75 * b)) for i, c in enumerate(H("dfe7ff")))
        hz = (halo > 0) & (w.z == 0) & (em.sum(2) == 0) & ~w.inside
        em[hz] = g[hz] + np.array((104, 70, 30)) * (halo[hz] ** 1.5 * (.94 + .06 * np.sin(TAU * t * 2)))[:, None]
        em[moon] = H("f6efcf"); em[moon & (np.hypot(w.xx - mx + 4, w.yy - my + 3) > 13)] = H("d9cfa8")
        for a, b, q in ((3, 2, 2.4), (-5, 5, 1.7), (5, -5, 1.4)):
            em[np.hypot(w.xx - mx - a, w.yy - my - b) < q] = H("d9cfa8")
        rr = np.random.RandomState(5)
        for _ in range(90):
            x = rr.randint(0, W); y = int((rr.rand() + t * rr.choice([3, 4])) % 1 * (h + 6)) - 6
            for q in range(4):
                Y = y + q
                if 0 <= Y < front and not dry[Y, x] and w.z[Y, x] < 900 and not moon[Y, x]:
                    em[Y, x] = H("33456a") if q < 3 else H("6d8ab8")
        for i in range(26):                                                     # splashes on the tiles
            x, y = rr.randint(L + 8, R - 8), rr.randint(back + 8, front - 5)
            u = (t * 4 + rr.rand()) % 1
            if u < .3 and not dry[y, x] and w.z[y, x] == 0:
                k = 1 + int(u * 7)
                for X, Y in ((x - k, y), (x + k, y), (x, y - k // 2)):
                    em[Y, X] = H("9db8d8")
    def drops(f, em, t):                                        # rings where rain lands in the tank
        rr = np.random.RandomState(8)
        for i in range(9):
            x, y, u = 202 + rr.randint(-24, 25), tank_y + rr.randint(-5, 6), (t * 3 + rr.rand()) % 1
            if u < .5:
                k = 1 + int(u * 8)
                for X, Y in ((x - k, y), (x + k, y), (x - k + 1, y - 1), (x + k - 1, y - 1), (x, y + 1)):
                    f[Y, X] = H("f0c08a")
    tank_y = 202
    w.fx += [sky, drops]
    # the name, on a rooftop sign with its feet on the back wall
    pts, nw = name_points("Nathan Maulana Achmadi")
    bw, bh, sy, lamps = nw + 18, 25, 56, (92, 136, 180)
    bx = 136 - bw // 2
    sg = Spr(bw, bh)
    sg.rect(1, 1, bw - 2, bh - 2, WOOD[2]); sg.rect(1, 1, bw - 2, 1, WOOD[4]); sg.rect(1, bh - 3, bw - 2, 2, WOOD[0])
    sg.rect(4, 4, bw - 8, bh - 8, H("33506a"))
    for y in range(8, bh - 5, 5):
        sg.rect(4, y, bw - 8, 1, H("29435b"))
    yy, xx = np.mgrid[0:bh, 0:bw]
    beam = np.zeros((bh, bw), np.float32)
    for x in lamps:                                            # each lamp throws a cone down the board
        q = np.abs(xx + bx - x) / (9 + yy * .95)
        beam = np.maximum(beam, np.where(q < .55, 1, np.where(q < 1, .6, 0)) * (1 - yy / 48.))
    body = sg.a[..., :3].astype(np.float32) * (.62 + .3 * beam)[..., None] + np.array(H("ffb050")) * (.27 * beam)[..., None]
    sg.lit[:] = body.clip(1, 255); sg.lit[sg.a[..., 3] == 0] = 0
    for x, y in pts:
        sg.a[8 + y, 9 + x, :3] = TEXT; sg.lit[8 + y, 9 + x] = TEXT
    for x, y in pts:                                           # a thin shadow keeps the letters crisp in the light
        if tuple(sg.lit[9 + y, 9 + x]) != tuple(TEXT):
            sg.lit[9 + y, 9 + x] = H("1d2c40")
    sg.outline(); sg.lit[(sg.a[..., 3] > 0) & (sg.lit.sum(2) == 0)] = INK
    for x in (73, 199):                                        # steel legs bolted to concrete feet on the roof
        p2 = Spr(7, 56)
        p2.rect(1, 0, 5, 55, STEEL[1]); p2.rect(1, 0, 2, 55, STEEL[2]); p2.rect(5, 0, 1, 55, STEEL[0])
        w.put(lit(p2.outline(), .75), x - 3, 135, "none", z=910)
        ft = Spr(21, 22)
        for k in range(5):                                     # welded gussets
            ft.rect(6 - k, 2 + k, k + 1, 1, STEEL[2]); ft.rect(14, 2 + k, k + 1, 1, STEEL[1])
        ft.rect(3, 7, 15, 2, STEEL[3]); ft.rect(3, 8, 15, 1, STEEL[1])
        ft.rect(3, 6, 2, 1, STEEL[4]); ft.rect(16, 6, 2, 1, STEEL[4])
        ft.rect(1, 9, 19, 4, H("c3cad4")); ft.rect(1, 9, 19, 1, H("dfe4ea")); ft.rect(1, 13, 19, 7, H("929bac")); ft.rect(1, 19, 19, 1, H("6b7388"))
        for a_, b_ in ((5, 15), (12, 17), (16, 14), (9, 11)):
            ft.px(a_, b_, H("7f889b"))
        w.put(lit(ft.outline(), .66), x - 10, 150, "none", z=911)
        w.shadow[148:153, x - 9:x + 16] = True
    w.put(sg, bx, sy + bh, "none", z=930)
    halo = np.zeros((h, W), np.float32)
    for x in lamps:                                            # goosenecks holding a lit lamp in front of the board
        lp = Spr(17, 17)
        lp.rect(8, 2, 1, 4, STEEL[3])
        lp.rect(6, 5, 5, 1, ROOF["red"][3]); lp.rect(4, 6, 9, 2, ROOF["red"][3]); lp.rect(3, 8, 11, 1, ROOF["red"][1])
        lit(lp.outline(), 1)
        for y0, a_, b_, c in ((9, 4, 13, H("ffe08a")), (10, 5, 12, (255, 252, 232)), (11, 6, 11, H("ffe08a"))):
            lp.rect(a_, y0, b_ - a_, 1, c); lp.lit[y0, a_:b_] = c
        w.put(lp, x - 8, sy + 7, "none", z=931)
        halo = np.maximum(halo, 1 - np.hypot(w.xx - x, (w.yy - sy + 1) * 1.15) / 25.)
    halo = np.ceil(halo.clip(0, 1) * 4) / 4                    # soft steps, so it stays pixel art
    role = Spr(int(tw("Aspiring data engineer")) + 18, 24)
    for x in (12, role.w - 13):                                # chains
        for y in range(0, 7):
            role.px(x, y, STEEL[3] if y % 2 else STEEL[1])
    role.rect(1, 7, role.w - 2, 15, WOOD[1]); role.rect(1, 7, role.w - 2, 1, WOOD[4]); role.rect(3, 9, role.w - 6, 11, H("4a3038"))
    for x, y in smallfont.points("Aspiring data engineer", 9, 11):
        role.px(x, y, H("ffcf7a"))
    w.put(lit(role.outline(), .95), 136 - role.w // 2, sy + bh + 23, "none", z=929)
    # what I am thinking under the umbrella
    b = talk(None, ["All this rain, falling", "like raw data. What if", "I could turn it into", "something useful?"], True)
    w.put(b, 136 - b.w // 2, 172, "none", z=940)
    for x, y, q in ((86, 204, 1.5), (79, 197, 2.3), (74, 188, 3.2), (77, 176, 4.3)):
        dt_ = Spr(11, 11); dt_.ell(5, 5, q, q, CREAM[3]); w.put(lit(dt_.outline()), x - 5, y + 6, "none", z=941)
    save_room(f"{OUT}/1-roof.webp", w, 48, 110)


def water():
    w = Floor(220, "The water room", ("The rain arrives muddy and leaves ready to use.", "That is all a data pipeline does."), "teal", 64, 5, None)
    w.pipe([(PX, -8), (PX, 62), (28, 62), (28, 124)], MUD)
    w.pipe([(PX, 146), (PX, 228)], GOLD).pipe([(236, 146), (PX, 146)], GOLD)
    w.pipe([(76, 146), (104, 146)], MUD).pipe([(158, 146), (184, 146)], CLEAR)
    wood = [H("6a4638"), H("9a6748"), H("c48d5e"), H("e8b984"), H("ffe0ae")]
    gold = [H("8a6030"), H("b98a3e"), H("e0b45a"), H("f8d98a"), H("fff3c4")]
    for x, n, lq, m, c, a, b1, b2 in ((20, "Bronze", MUD, wood, H("f0a868"), "1. Collect", "Every drop,", "just as it fell"),
                                      (100, "Silver", CLEAR, None, H("d5e4f0"), "2. Clean", "Mud and leaves", "taken out"),
                                      (180, "Gold", GOLD, gold, H("ffd65c"), "3. Prepare", "Sorted, tested,", "ready to use")):
        w.basin(x, 164, lq, 58, m)
        q = plate(a, c); w.hang(q, x + (36 if x == 20 else 31) - q.w // 2, 84)
        q = big_plate(n, c); w.put(q, x + 31 - q.w // 2, 186, "none", z=300)
        for i, t in enumerate((b1, b2)):
            q = plate(t); w.put(q, x + 31 - q.w // 2, 200 + i * 11, "none", z=300 + i)
    w.valve(90, 146).valve(171, 146, "teal")
    w.pendant(90, 74, 1.0).pendant(172, 74, 1.0).light(212, 128, 60, (1, .8, .4), .8, .1)
    w.actor(still(me("back"), 126, 134)).actor(kitty(162, 134))
    save_room(f"{OUT}/2-water.webp", w, 40, 120)


def workshop():
    rows = rows_of(config()["tools"], 5)
    wall = 24 + 56 * len(rows)
    w = Floor(BAND + wall + 54, "The workshop", ("To build pipes like that you need tools. These are", "mine, and the next two floors show their work."), "brick", wall, 7)
    peg = w.g[BAND + 6:BAND + wall - 16, X0 + 4:X1 - 4]        # pegboard
    peg[:] = H("a98560"); peg[::6, ::6] = H("7a5a44"); peg[0] = peg[-1] = WOOD[0]; peg[1] = WOOD[4]; peg[:, 0] = peg[:, -1] = WOOD[0]
    for r, row in enumerate(rows):
        pitch = min(56, 234 / len(row))
        for c, it in enumerate(row):
            x = int(136 + (c - (len(row) - 1) / 2) * pitch)
            s = tile(it["logo"]); w.hang(s, x - s.w // 2, BAND + 10 + r * 56)
            l = plate(it["name"]); w.things.append((w.top, l, x - l.w // 2, BAND + 50 + r * 56))
        for x in (52, 136, 220):
            w.light(x, BAND + 30 + r * 56, 82, WARM, .6, .02, 0)
    f = w.top
    w.put(rug(92, 26, "teal"), 90, f + 40, "none", z=1)
    w.put(desk(), 104, f + 26).put(plant(4, True), 20, f + 26).put(shelf(40, 2, 14), 200, f + 28)
    w.light(138, f + 4, 46, (.6, .9, 1.0), .7, .06)
    w.actor(still(me("back"), 130, f + 36)).actor(kitty(170, f + 40))
    save_room(f"{OUT}/3-workshop.webp", w, 36, 130)


def boxes():
    rows = rows_of(config()["next"], 4)
    text = ("The next project needs bigger pipes. These tools", "just arrived and are still sealed.") if rows else ("Every box is open and every tool is on the wall.", "Time to pick the next project.")
    top = 52
    w = Floor(BAND + top + (18 if len(rows) > 1 else 34) + 70 * max(len(rows), 1), "Still in the box", text, "plum", top, 9)
    w.hang(wall_window(), 30, BAND + 8); w.hang(wall_window(), 208, BAND + 8)
    spot = (126, w.top + 24)
    for r, row in enumerate(rows):
        base = w.top + (68 if len(rows) > 1 else 84) + r * 70
        for c, it in enumerate(row):
            x = X0 + 32 + c * 60 + (0 if r else (4 - len(row)) * 30)
            s = parcel(it["logo"]); w.put(s, x - s.w // 2, base)
            l = plate(it["name"]); w.put(l, x - l.w // 2, base + 15, "none", z=base + 1)
            w.light(x, base - 34, 48, WARM, .5, .02, 0)
        if r and len(row) < 4:
            spot = (X0 + 32 + 3 * 60 - 14, base + 2)
    w.pendant(88, 96, .9, col="red").pendant(186, 96, .9, col="red")
    w.actor(still(me(), *spot)).actor(kitty(spot[0] + 18, spot[1] + 1))
    save_room(f"{OUT}/6-boxes.webp", w, 32, 130)


def mailroom():
    w = Floor(224, "Project 1: late parcels", ("The first job for those tools. Why do some orders", "from an online shop arrive late?"), "green", 88, 11)
    c1, c2 = H("ffcf7a"), H("cfe0d8")
    it = []
    for x, n, a, b in ((44, "96,476", "real orders", "checked"), (112, "6.8%", "of them", "came late"), (186, "72%", "of the late ones", "left on time")):
        it += [(x, 3, n, True, c1), (x, 20, a, False, c2), (x, 30, b, False, c2)]
    w.hang(chalkboard(232, 62, it + [(116, 45, "So most of the delay happens on the road.", False, c1)]), 20, BAND + 8)
    for x, b, s in ((20, 170, (17, 15)), (39, 171, (14, 12)), (24, 157, (14, 11)), (41, 160, (11, 9)), (22, 186, (13, 11)),
                    (208, 170, (13, 12)), (224, 170, (13, 12)), (240, 170, (13, 12)), (208, 157, (13, 12)), (224, 157, (13, 12)), (240, 157, (13, 12))):
        w.put(crate(*s), x, b)
    w.put(crate(13, 12, c=[H("7d3347"), H("ad4450"), H("d3655c"), H("ee9577")]), 232, 190)
    belt = Spr(172, 24)
    belt.rect(1, 1, 170, 11, STEEL[0]); belt.rect(1, 1, 170, 1, STEEL[3]); belt.rect(1, 12, 170, 4, STEEL[2]); belt.rect(1, 15, 170, 1, STEEL[1])
    for x in range(6, 170, 31):
        belt.rect(x, 16, 3, 7, STEEL[1])
    w.put(belt.outline(), 48, 204, "none", z=180)
    gate = Spr(34, 38)                                         # every parcel passes the checks
    gate.rect(1, 1, 32, 11, STEEL[1]); gate.rect(1, 1, 32, 2, STEEL[3]); gate.rect(1, 12, 5, 25, STEEL[2]); gate.rect(28, 12, 5, 25, STEEL[1]); gate.rect(1, 12, 1, 25, STEEL[4])
    gate.rect(13, 5, 8, 4, H("4fd07a")); gate.lit[5:9, 13:21] = H("8dffb0")
    w.put(gate.outline(), 118, 199, "none", z=250)
    w.light(135, 186, 34, (.55, 1, .7), .8, .08)
    a, late = crate(13, 11), crate(12, 10, c=[H("7d3347"), H("ad4450"), H("d3655c"), H("ee9577")])
    for i in range(5):
        def ride(t, i=i):
            u = (t + i / 5) % 1
            return (late if i == 1 else a), int(50 + 154 * u), 191, 1
        w.actor(ride)
    q = plate("105 checks", H("8dffb0")); w.put(q, 135 - q.w // 2, 161, "none", z=251)
    w.light(70, 112, 100, WARM, 1.0, .03).light(204, 112, 100, WARM, 1.0, .03).light(134, 190, 70, WARM, .5, .03)
    w.actor(still(me(), 84, 172)).actor(kitty(180, 173))
    click(w, "Click to see the Olist project", 220)
    save_room(f"{OUT}/4-parcels.webp", w, 50, 110)


def archive():
    w = Floor(210, "Project 2: the archive", ("The second job: tidy one company's sample records.", "I did it once, then again with better tools."), "ochre", 74, 13)
    w.hang(shelf(92, 3, 17, "old", 3), 20, BAND + 10); w.hang(shelf(92, 3, 17), 158, BAND + 10)
    web = Spr(12, 12)
    for k in range(12):
        web.px(k, 0, STEEL[2]); web.px(0, k, STEEL[2]); web.px(k, k, STEEL[2])
        if k < 8:
            web.px(k, 7 - k, STEEL[2])
    w.hang(web, 16, BAND + 5)
    for x, t, a, b, c in ((66, "First try", "SQL Server, T-SQL", None, H("d9b8a0")), (200, "Second try", "Python, dbt, PostgreSQL", None, H("ffd65c"))):
        l = plate(t, c); w.put(l, x - l.w // 2, 144, "none", z=300); l = plate(a); w.put(l, x - l.w // 2, 158, "none", z=300)
    im = Spr(26, 11)
    for y in range(11):
        k = 5 - abs(y - 5)
        im.rect(14, y, 2 * k + 1, 1, LIT[1])
    im.rect(1, 3, 14, 5, LIT[1]); im.lit[im.a[..., 3] > 0] = LIT[1]
    w.hang(im.outline(), 122, BAND + 30)
    w.put(rug(80, 22, "plum"), 96, 188, "none", z=1)
    for x, b, s in ((22, 180, (15, 13)), (39, 183, (12, 10)), (26, 168, (12, 9)), (226, 182, (15, 13)), (210, 184, (13, 11))):
        w.put(crate(*s), x, b)
    w.pendant(66, 70, .55, 5, "slate").pendant(204, 88, 1.25, 5, "clay")
    w.actor(pace(96, 164, 180, 9)).actor(kitty(190, 186))
    click(w, "Click to see the warehouse project", 206)
    save_room(f"{OUT}/5-archive.webp", w, 48, 110)


def hobby():
    """One wide shelf, cut into four pictures so each object links to its own repo."""
    w = Floor(154, "The hobby shelf", ("Not everything I build is a pipe. I made these", "while finding out what I liked. Click one."), "red", 78, 15)
    y = BAND + 58
    w.g[y:y + 5, X0 + 3:X1 - 3] = WOOD[3]; w.g[y, X0 + 3:X1 - 3] = WOOD[4]; w.g[y + 4, X0 + 3:X1 - 3] = WOOD[0]
    w.shadow[y + 5:y + 9, X0 + 5:X1 - 1] = True
    coin = Spr(24, 26)
    coin.ell(12, 15, 10, 8, H("e79ab2")); coin.ell(10, 12, 6, 4, H("f8c6cc")); coin.rect(5, 21, 3, 4, H("bf6c93")); coin.rect(16, 21, 3, 4, H("bf6c93")); coin.rect(20, 13, 3, 4, H("bf6c93"))
    coin.rect(9, 7, 6, 1, INK); coin.px(17, 12, INK); coin.rect(6, 5, 3, 3, H("bf6c93")); coin.ell(12, 3, 2.4, 2.4, H("ffd65c")); coin.px(11, 2, LIT[2])
    toy = car()
    for x, s, n in ((41, ballot(), "E-voting"), (105, toy, "Car prices"), (170, coin.outline(), "Expenses"), (233, station(), "IoT sensor")):
        w.things.append((w.top, s, x - s.w // 2, y - s.h + 1))
        l = plate(n); w.things.append((w.top + 1, l, x - l.w // 2, y + 7))
    w.pendant(73, 84, 1.05, 4).pendant(202, 84, 1.05, 4)
    w.put(rug(110, 20, "slate"), 80, 152, "none", z=1)
    w.actor(still(me("back"), 128, 150)).actor(kitty(150, 150))
    w.build()
    fr = [Image.fromarray(w.frame(i / 32).astype(np.uint8)) for i in range(32)]
    big = [f.resize((W * S, w.h * S), Image.NEAREST) for f in fr]
    cut = [0, 70, 141, 211, W]
    save(f"{OUT}/7a-shelf.webp", [f.crop((0, 0, W * S, BAND * S)) for f in big[:1]] * 2, 1000)
    for i in range(4):
        save(f"{OUT}/7{'bcde'[i]}-shelf.webp", [f.crop((cut[i] * S, BAND * S, cut[i + 1] * S, w.h * S)) for f in big], 130)
    big[8].save("/tmp/hobby.png")


def helper(hair, top, facing="front", **k):
    return person([H(c) for c in hair], [H(c) for c in top], facing=facing, **k)


def taps():
    """One clean supply. It stays gold all the way; only the use changes."""
    w = Floor(232, "Everyone gets a tap", ("The gold water is clean and ready to use.", "Each team uses it for its own kind of work."), "blue", 78, 19, None)
    G0, G1, G2 = (H(c) for c in GOLD)
    xs = (44, 105, 166, 227)
    w.pipe([(PX, -8), (PX, 62), (24, 62)], GOLD)
    cap = Spr(8, 15)                                           # the main ends in a bolted cap, not an open mouth
    cap.rect(1, 1, 4, 13, STEEL[2]); cap.rect(1, 1, 4, 3, STEEL[4]); cap.rect(1, 11, 4, 3, STEEL[1])
    cap.rect(5, 2, 2, 11, STEEL[3]); cap.rect(5, 10, 2, 3, STEEL[1])
    cap.px(2, 5, STEEL[0]); cap.px(2, 9, STEEL[0])
    w.put(cap.outline(), 19, 70, "none")
    for x in xs:
        w.pipe([(x, 67), (x, 108)], GOLD, rings=False).valve(x, 78, "red")
    base = 150
    def fill(s, x, y, w_, h_):                                 # gold water behind glass
        s.rect(x, y, w_, h_, G1); s.rect(x, y, w_, 1, G2); s.rect(x + w_ - 1, y, 1, h_, G0)
    # 1. training: the same water, and each plant has learned to grow a little more
    q = Spr(50, 48)
    LEAF = [H(c) for c in ("1f5a3c", "2f8a4e", "57b85e", "a6e07a")]
    def leaf(x, y, r):
        q.ell(x, y, r, r - .4, LEAF[0]); q.ell(x - .5, y - .7, r - .8, r - 1.2, LEAF[1]); q.ell(x - 1, y - 1.3, max(r - 2.2, .8), max(r - 2.6, .7), LEAF[2])
    q.rect(5, 27, 1, 5, LEAF[1]); q.rect(2, 26, 3, 2, LEAF[2]); q.rect(6, 25, 3, 2, LEAF[3])                       # a sprout
    q.rect(15, 21, 2, 11, H("6b8a3c")); leaf(13, 24, 3); leaf(19, 23, 2.8); leaf(16, 18, 4)                         # a young plant
    q.rect(39, 18, 3, 14, WOOD[1]); q.rect(39, 18, 1, 14, WOOD[3]); leaf(35, 16, 5); leaf(45, 16, 4.4); leaf(40, 9, 7.4)   # a small tree
    for x, y in ((36, 9), (43, 12), (41, 5), (33, 17), (46, 17)):
        q.rect(x, y, 2, 2, H("f0625a")); q.px(x, y, H("ffc0a8"))
    q.rect(1, 31, 48, 4, H("4e3230")); q.rect(1, 31, 48, 1, H("7a4a42")); q.rect(20, 31, 11, 2, G1); q.rect(22, 31, 6, 1, G2)
    q.rect(1, 34, 48, 13, H("b8654a")); q.rect(1, 34, 48, 2, H("e09068")); q.rect(1, 45, 48, 2, H("7d3f38"))
    w.put(q.outline(), xs[0] - 25, base)
    # 2. finance: measured out, so the water draws its own bar chart
    def books(t):                                               # no two months alike: every tube goes its own way
        t = t + .46                                             # start on an uneven month
        lv = []
        for a_, b_, c_, p1, p2, p3 in ((13, 6, 3, .10, .55, .20), (16, 5, 5, .62, .15, .70), (15, 7, 4, .35, .80, .05), (18, 5, 4, .85, .40, .50)):
            v = a_ + b_ * np.sin(TAU * (t + p1)) + c_ * np.sin(TAU * (2 * t + p2)) + 2 * np.sin(TAU * (3 * t + p3))
            lv.append(int(np.clip(round(v), 3, 28)))
        return lv
    def tubes(t):
      k = Spr(50, 47)
      k.rect(3, 1, 44, 5, STEEL[2]); k.rect(3, 1, 44, 1, STEEL[4]); k.rect(3, 5, 44, 1, STEEL[0]); k.rect(5, 3, 40, 1, G1)   # shares the water out
      for i, lv in enumerate(books(t)):
          x = 4 + i * 11
          k.rect(x + 3, 6, 3, 2, STEEL[1])
          k.rect(x, 9, 9, 31, H("33415e")); k.rect(x, 9, 9, 1, GLASS[2]); k.rect(x, 9, 1, 31, GLASS[2]); k.rect(x + 8, 9, 1, 31, GLASS[1])
          fill(k, x + 1, 40 - lv, 7, lv)
          for y in range(9, 40 - lv):                             # a thread of water keeps coming in
              k.rect(x + 4, y, 1, 1, G2 if (y - int(round(t * 56)) * 2) % 8 < 5 else G1)
          for y in range(14, 40, 5):
              k.rect(x + 5, y, 3, 1, CREAM[3])
          k.rect(x + 2, 11, 1, 26, (255, 255, 255) if i == 3 else H("dfe8f4"))
      k.rect(1, 40, 48, 3, WOOD[4]); k.rect(1, 42, 48, 2, WOOD[1]); k.rect(4, 44, 4, 3, WOOD[2]); k.rect(42, 44, 4, 3, WOOD[2])
      return k.outline(), xs[1] - 25, base
    w.actor(tubes)
    w.shadow |= ((w.xx - xs[1] - 2) / 25.) ** 2 + ((w.yy - base + 1) / 6.) ** 2 < 1
    # 3. operations: water climbs, passes the red line, the lamp comes on, it drains, again
    def level(t):
        ease = lambda v: v * v * (3 - 2 * v)
        return int(round(5 + 22 * (ease(t / .62) if t < .62 else 1 if t < .84 else 1 - ease((t - .84) / .16))))
    def watch(t):
        lv = level(t)
        b = Spr(50, 52)
        b.rect(5, 12, 30, 34, H("33415e")); fill(b, 7, 45 - lv, 26, lv)
        b.rect(5, 12, 2, 34, GLASS[2]); b.rect(33, 12, 2, 34, GLASS[1]); b.rect(9, 15, 2, 26, H("dfe8f4")); b.rect(4, 10, 32, 2, STEEL[3]); b.rect(17, 9, 6, 3, STEEL[1])
        for x in range(7, 33, 4):
            b.rect(x, 24, 3, 2, H("ff5a4e")); b.lit[24:26, x:x + 3] = H("ff5a4e")
        b.rect(3, 45, 34, 4, STEEL[2]); b.rect(3, 45, 34, 1, STEEL[4]); b.rect(5, 49, 4, 2, STEEL[0]); b.rect(31, 49, 4, 2, STEEL[0])
        b.rect(41, 21, 2, 28, STEEL[3]); b.rect(38, 48, 8, 3, STEEL[1]); b.rect(35, 24, 6, 2, STEEL[2])                 # lamp post, wired to the line
        b.rect(38, 18, 8, 3, STEEL[1]); on, rays = lv > 21, int(round(t * 56)) % 6 < 4
        b.rect(39, 11, 6, 7, H("ff5a4e") if on else H("7d3038")); b.rect(40, 10, 4, 1, H("ff8a78") if on else H("7d3038")); b.rect(40, 12, 1, 3, H("ffe0d0") if on else H("b05a58"))
        b.outline()
        if on:
            b.lit[10:18, 39:45] = b.a[10:18, 39:45, :3]
            for x0, y0, w_, h_ in () if not rays else ((35, 13, 2, 1), (47, 13, 2, 1), (41, 6, 1, 2), (37, 8, 1, 1), (46, 8, 1, 1)):
                b.rect(x0, y0, w_, h_, H("ff9a80")); b.lit[y0:y0 + h_, x0:x0 + w_] = H("ff9a80")
        return b, xs[2] - 20, base
    w.actor(watch)
    w.shadow |= ((w.xx - xs[2] - 4) / 24.) ** 2 + ((w.yy - base + 1) / 6.) ** 2 < 1
    # 4. marketing: an advert everybody knows, with glass letters that fill with gold
    SALE = (("..########", ".#########", "###.......", "###.......", "###.......", "#########.", "##########", ".#########", ".......###", ".......###", ".......###", "#########.", "########.."),
            ("...####...", "..######..", ".###..###.", "###....###", "###....###", "###....###", "##########", "##########", "###....###", "###....###", "###....###", "###....###", "###....###"),
            ("###......", "###......", "###......", "###......", "###......", "###......", "###......", "###......", "###......", "###......", "#########", "#########", "#########"),
            ("#########", "#########", "###......", "###......", "###......", "########.", "########.", "###......", "###......", "###......", "#########", "#########", "#########"))
    tube = [(x + dx, y) for dx, rows in zip((0, 12, 24, 35), SALE) for y, row in enumerate(rows) for x, v in enumerate(row) if v == "#"]
    def advert(t):
        q = Spr(56, 47)
        for x in (9, 43):                                       # legs
            q.rect(x, 32, 4, 13, WOOD[2]); q.rect(x, 32, 1, 13, WOOD[4]); q.rect(x - 2, 44, 8, 2, WOOD[1])
        q.rect(1, 5, 54, 29, WOOD[3]); q.rect(1, 5, 54, 1, WOOD[4]); q.rect(1, 32, 54, 2, WOOD[1])
        q.rect(3, 7, 50, 25, H("b23a48")); q.rect(3, 7, 50, 2, H("8c2b3c")); q.rect(4, 8, 48, 1, H("d9606a"))
        q.rect(16, 1, 24, 4, STEEL[2]); q.rect(16, 1, 24, 1, STEEL[4]); q.rect(18, 3, 20, 1, G1)      # shares the water out
        u = 1 if t < .45 else 1 - (t - .45) / .1 * .8 if t < .55 else .2 + (t - .55) / .4 * .8 if t < .95 else 1
        top = 13 - int(round(13 * u))
        pts = {(x + 6, y + 14) for x, y in tube}
        for x, y in pts:                                        # clear glass round every letter
            for X, Y in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (X, Y) not in pts:
                    q.px(X, Y, H("f4dfe0"))
        for x, y in pts:
            k = y - 14
            q.px(x, y, H("5c2036") if k < top else G2 if k == top or (x, y - 1) not in pts else G0 if (x, y + 1) not in pts else G1)
        return q.outline(), xs[3] - 28, base
    w.actor(advert)
    w.shadow |= ((w.xx - xs[3] - 2) / 27.) ** 2 + ((w.yy - base + 1) / 5.) ** 2 < 1
    people = (helper(("23233a", "3a3450", "5c5478"), ("e0dcd0", "fdf6e0", "ffffff"), "back"), helper(("6b3a33", "9a5a44", "c98a62"), ("a8455a", "e07a80", "f8b0a8"), "back"),
              helper(("8a5a24", "d09a48", "f4cf86"), ("3f7a6a", "5fae94", "9ad8bc"), "back"), helper(("2c2233", "46344e", "6a5078"), ("7a5a1c", "c99a34", "f0cf70"), "back"))
    for x, s, team, use in zip(xs, people, ("ML/AI engineer", "Finance", "Operations", "Marketing"), ("training data", "reports", "alerts", "campaigns")):
        w.actor(still(s, x - 7, 178))
        l = plate(team, H("ffd98a")); w.put(l, max(X0 + 1, x - l.w // 2) + 4 * (x == xs[1]), 196, "none", z=300)
        l = plate(use); w.put(l, x - l.w // 2 + {xs[0]: 6, xs[1]: 4}.get(x, 0), 207, "none", z=301)
        w.light(x, 128, 58, WARM, .95, .03, .6)
    w.actor(still(me(), 120, 230)).actor(kitty(140, 230))

    def stream(f, em, t):                                       # gold keeps running into every use
        if level(t) > 21:                                       # red light on the wall round the lamp
            m = np.clip(1 - np.hypot(w.xx - xs[2] - 22, w.yy - base + 38) / 24., 0, 1) * ((w.z == 0) | (w.z == base))
            f[:] = np.clip(f + (np.ceil(m * 5) / 5)[..., None] * np.array((78, 14, 12)), 0, 255)
        for x, y1 in zip(xs, (base - 17, 106, base - 7 - level(t), 106)):
            for y in range(109, y1):
                if w.z[y, x] == 0 or x in (xs[0], xs[2], xs[3]):
                    f[y, x - 1:x + 2] = G2 if (y - int(round(t * 56)) * 2) % 8 < 5 else G1
        r = np.random.RandomState(4)
        for i in range(6):                                      # drops landing on the soil
            v = (t * 4 + r.rand()) % 1
            if v < .5:
                f[base - 17 - int(v * 6), xs[0] + r.choice([-1, 1]) * (2 + int(v * 8))] = G2
    w.fx.append(stream)
    save_room(f"{OUT}/9-taps.webp", w, 56, 120)


def door():
    h = 236
    w = Floor(h, wall=60, seed=17, liquid=None, ambient=(.42, .44, .68))
    w.inside[0:, X0:X1] = False
    g = w.g
    wy = 142                                                  # outside wall of the ground floor
    for y in range(0, wy):
        for x in range(X0 - 7, X1 + 7):
            r = (y - 0) // 5
            g[y, x] = H("4b3548") if (y - 0) % 5 == 4 or (x + r * 5) % 11 == 0 else H("8c5d5e") if (x // 11 + r) % 3 else H("9c6a66")
    g[wy - 5:wy, X0 - 7:X1 + 7] = STONE[2]; g[wy - 5, X0 - 7:X1 + 7] = STONE[4]; g[wy - 1, X0 - 7:X1 + 7] = STONE[0]
    n = noise(h, W, 22, 4)
    grass = [H("22372f"), H("2a4437"), H("335441")]
    ys = np.clip((w.yy - wy), 0, 99)
    lawn = (w.yy >= wy) & (w.yy < h - 0)
    base = np.where((n > .6)[..., None], grass[2], np.where((n < .35)[..., None], grass[0], grass[1])).astype(np.uint8)
    g[lawn] = np.asarray(base)[lawn]
    k = np.clip((h - w.yy) / 26., 0, 1)[..., None]              # the garden melts into the page
    ek = np.clip(np.minimum(w.xx, W - 1 - w.xx) / 14., 0, 1)[..., None]
    w.fade = np.where(lawn[..., None], k * ek, 1.0)
    w.inside[0:] = True
    w.inside[:wy, :X0 - 7] = w.inside[:wy, X1 + 7:] = False
    w.busy[0:] = True
    for y in range(wy + 22, 212):                                  # stepping stones to the door
        for x in range(118, 142):
            if (y - wy) % 9 < 7 and 1 < x - 118 - ((y - wy) // 9 % 2) * 2 < 20:
                g[y, x] = STONE[3] if (y - wy) % 9 else STONE[4]
                if (y - wy) % 9 == 6:
                    g[y, x] = STONE[1]
    d = Spr(33, 47)
    d.rect(1, 1, 31, 45, WOOD[1]); d.rect(1, 1, 31, 2, WOOD[4]); d.rect(4, 4, 25, 42, ROOF["red"][1]); d.rect(4, 4, 1, 42, ROOF["red"][3])
    d.rect(8, 8, 17, 13, GLASS[0]); d.lit[8:21, 8:25] = LIT[1]; d.rect(16, 8, 1, 13, WOOD[1]); d.lit[8:21, 16] = 0; d.rect(8, 14, 17, 1, WOOD[1]); d.lit[14, 8:25] = 0
    d.rect(8, 26, 17, 14, ROOF["red"][0]); d.rect(9, 27, 15, 12, ROOF["red"][2]); d.rect(25, 24, 2, 3, H("ffd65c"))
    w.put(d.outline(), 113, wy, "none")
    for x in (24, 59, 188, 223):
        s = Spr(28, 34)
        window(s, 2, 2, 24, 28)
        for k in (2, 3, 4, 22, 23, 24, 25):
            s.rect(k, 2, 1, 27, ROOF["teal"][2 if k % 2 else 3]); s.lit[2:29, k] = tuple(int(v * .8) for v in ROOF["teal"][2 if k % 2 else 3])
        w.put(s.outline(), x, wy - 12, "none")
        w.light(x + 14, wy - 2, 40, WARM, .8, .02)
    for x in (102, 151):
        s = Spr(9, 13); s.rect(2, 3, 5, 7, LIT[1]); s.lit[3:10, 2:7] = LIT[2]; s.rect(1, 1, 7, 2, STEEL[1]); s.rect(1, 10, 7, 2, STEEL[1])
        w.put(s.outline(), x, wy - 24, "none"); w.light(x + 4, wy - 26, 48, WARM, 1.0, .06)
    w.light(130, wy + 8, 66, WARM, 1.0, .04)
    for x, s in ((22, 2), (40, 5), (236, 8), (84, 11)):
        w.put(bush(7, "green", s, H("f7a8b8") if s % 2 else None), x, wy + 8)
    # the letterbox, with LinkedIn where the name plate would be
    mb = Spr(38, 50)
    mb.rect(16, 30, 6, 19, WOOD[2]); mb.rect(16, 30, 2, 19, WOOD[3])
    mb.rect(2, 5, 34, 26, H("0a4f94")); mb.rect(2, 5, 34, 24, H("0a66c2")); mb.rect(3, 3, 32, 3, H("4a96dc")); mb.rect(2, 6, 34, 1, H("4a96dc"))
    lg = logo("linkedin", 18); mb.put(lg, 5, 9)
    mb.rect(25, 12, 9, 2, INK); mb.rect(26, 9, 7, 4, CREAM[3]); mb.px(29, 11, H("e8604f"))
    mb.rect(35, 6, 2, 10, H("e8604f")); mb.rect(33, 3, 4, 4, H("ee9577"))
    w.put(mb.outline(), 52, 192)
    w.light(72, 166, 56, (1, .9, .74), 1.1, .03, .4)
    l = plate("linkedin.com/in/nathanmaulanaachmadi", H("9fd0ff"), H("111a2c"))
    w.put(l, 18, 210, "none", z=300)
    aw = Spr(74, 20)                                           # porch roof: both of us stay dry
    for x in range(1, 73):
        for y in range(1, 14):
            if x >= 5 - y // 3 and x < 69 + y // 3:
                aw.px(x, y, ROOF["teal"][2] if (x // 6) % 2 else CREAM[3] if y < 11 else CREAM[1])
        if (x // 3) % 2:
            aw.px(x, 14, ROOF["teal"][1])
    aw.rect(1, 13, 72, 2, ROOF["teal"][1])
    w.put(aw.outline(), 93, wy - 32, "none", z=280)
    for x in (95, 163):
        post = Spr(5, 58); post.rect(1, 1, 3, 56, WOOD[2]); post.rect(1, 1, 1, 56, WOOD[4]); w.put(post.outline(), x, wy + 16, "none", z=279)
    for y in range(wy, wy + 18):
        for x in range(94, 169):
            g[y, x] = WOOD[1] if (x - 94) % 9 == 8 else WOOD[4] if y == wy else WOOD[3]
    g[wy + 18:wy + 21, 94:169] = WOOD[1]; g[wy + 21, 94:169] = INK
    w.actor(still(me(), 144, wy + 14)).actor(kitty(106, wy + 14))
    b = talk("That is the whole tour", ["Rain on the roof, clean water at every tap.", "If your team needs a pipe, leave me a letter."])
    bx, by = 136 - b.w // 2, 72
    w.put(b, bx, by, "none", z=299)
    tl = Spr(30, 62)                                           # the tail runs down beside the porch to me
    for y in range(58):
        c, half = 21 - 12 * (y / 57) ** 1.5, 5 * (1 - y / 60) + .6
        tl.rect(int(round(c - half)), y, max(1, int(round(2 * half))), 1, CREAM[3])
    tl.outline(); tl.a[0:3][tl.a[0:3, :, 0] == INK[0]] = 0
    w.put(lit(tl), 160, by + 53, "none", z=300)
    w.slab()
    for x, y in ((190, 180), (226, 198), (200, 210)):
        e = ((w.xx - x) / 12.) ** 2 + ((w.yy - y) / 3.) ** 2 < 1
        g[e] = H("3d5f80"); g[e & ~np.roll(e, 1, 0)] = H("7fa8c4")

    def wet(f, em, t):
        rr = np.random.RandomState(6)
        for _ in range(60):
            x = rr.randint(16, W - 16); y = int((rr.rand() + t * rr.choice([3, 4])) % 1 * (h + 6)) - 6
            for q in range(4):
                Y = y + q
                if 0 <= Y < 212 and not (90 < x < 172 and Y > wy - 52) and w.z[Y, x] == 0:
                    em[Y, x] = H("4a6088") if q < 3 else H("7f9cc8")
    w.fx.append(wet)

    def dark(f, em, t):
        pass
    w.fx.append(dark)
    old = w.frame

    def frame(t):
        f = old(t)
        keep = (w.z == 300)[..., None]
        return np.where(keep, f, f * w.fade + np.array(PAGE, np.float32) * (1 - w.fade))
    w.frame = frame
    save_room(f"{OUT}/10-door.webp", w, 40, 120)


ALL = {"roof": roof, "water": water, "workshop": workshop, "parcels": mailroom, "archive": archive, "boxes": boxes, "hobby": hobby, "taps": taps, "door": door}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
