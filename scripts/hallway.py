"""My real GitHub year as a wall of lamps in the hallway of the house.

    pip install pillow numpy
    python3 scripts/hallway.py <github-user> <out.webp>          (needs GITHUB_TOKEN)
    python3 scripts/hallway.py <github-user> <out.webp> --demo   (made-up data, for testing)

Every lamp is a day. It glows brighter the busier that day was.
"""

import datetime as dt
import json
import random
import re
import sys
import urllib.request

from house import *  # noqa: F403

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
ROWS = 7


def fetch_graphql(user, token):
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
          weeks{contributionDays{weekday contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": q, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "pipeline-snake"})
    weeks = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(x, d["weekday"], d["contributionCount"], LEVELS.get(d["contributionLevel"], 0))
            for x, w in enumerate(weeks) for d in w["contributionDays"]]


def fetch_html(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": "pipeline-snake"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    counts = {i: 0 if n == "No" else int(n)
              for i, n in re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>(\d+|No) contribution', html)}
    cells = []
    for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        i, lv = re.search(r'id="(contribution-day-component-(\d+)-(\d+))"', td), re.search(r'data-level="(\d)"', td)
        if i and lv:
            cells.append((int(i[3]), int(i[2]), counts.get(i[1], int(lv[1])), int(lv[1])))
    if not cells:
        raise RuntimeError("could not read the contribution calendar")
    return cells


def demo():
    r = random.Random(9)
    out = []
    for x in range(53):
        for y in range(ROWS):
            n = r.choice([1, 1, 2, 3, 4, 7, 12]) if x in (9, 10, 18, 26, 38, 40, 42, 46, 48, 49, 50, 51, 52) and r.random() < .33 else 0
            out.append((x, y, n, 0 if n == 0 else 1 if n < 3 else 2 if n < 5 else 3 if n < 10 else 4))
    return out


def lights_on(cells, out):
    """The year as a wall of lamps: two half-year rows, big enough to read."""
    cols = max(c[0] for c in cells) + 1
    half = (cols + 1) // 2
    total, days = sum(c[2] for c in cells), sum(c[3] > 0 for c in cells)
    w = Floor(296, "The hallway lights", ("Is anyone home? One lamp for each day of my year", "on GitHub. The busier the day, the brighter."), "slate" if "slate" in PAPER else "blue", 168, 23)
    LV = [H("262b40"), H("8a5a2c"), H("c98330"), H("ffb52e"), H("fff0a0")]
    HI = [H("323852"), H("b07a3e"), H("eaa850"), H("ffdf7a"), H("ffffe6")]
    C, x0, tops = 8, 37, (BAND + 21, BAND + 95)
    g = w.g
    g[BAND + 6:BAND + 158, X0 + 3:X1 - 3] = H("141828")
    g[BAND + 6, X0 + 3:X1 - 3] = WOOD[4]; g[BAND + 157, X0 + 3:X1 - 3] = WOOD[0]; g[BAND + 6:BAND + 158, X0 + 3] = WOOD[2]; g[BAND + 6:BAND + 158, X1 - 4] = WOOD[2]
    w.const[BAND + 7:BAND + 157, X0 + 4:X1 - 4] = True
    im = Image.fromarray(g); d = ImageDraw.Draw(im); d.fontmode = "1"
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    today = dt.date.today()
    first = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 7 * (cols - 1))     # the Sunday of column 0
    last = (None, -9)
    for c in range(cols):
        m = (first + dt.timedelta(days=7 * c + 6)).month
        r, i = divmod(c, half)
        if m != last[0] or i == 0:
            if i <= half - 3 and (i - last[1] >= 3 or i == 0) and not (i == 0 and c + 1 < cols and (first + dt.timedelta(days=7 * c + 13)).month != m):
                write(d, x0 + i * C, tops[r] - 14, months[m - 1], False, SOFT)
                last = (m, i)
    for r in (0, 1):
        for k, n in enumerate(("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")):
            write(d, x0 - 3 - int(tw(n)), tops[r] + k * C - 3, n, False, SOFT if k % 2 else H("7f88a8"))
    g[:] = np.asarray(im)
    where = {}
    for x, y, n, lv in cells:
        r, i = divmod(x, half)
        where[(x, y)] = (x0 + i * C, tops[r] + y * C, lv)
    w.put(arcade(), 196, 278).put(stool(), 226, 288)
    w.light(210, 252, 52, (.55, 1, .7), .9, .08).light(80, 252, 80, WARM, .9, .04).light(150, 266, 60, WARM, .5, .04)
    w.put(rug(96, 24, "clay"), 50, 286, "none", z=1)
    w.actor(lambda t: (person(facing="back", pack=[H("a5542f"), H("e08a4a")]), 92, 278)).actor(lambda t: (cat(tail=int(t * 8) % 2), 114, 280))
    q = plate(f"{total} contributions", H("ffd65c")); w.put(q, 24, 243, "none", z=300)
    q = plate(f"on {days} days"); w.put(q, 24, 257, "none", z=300)
    b = bubble(["Click to play!"], 50); w.put(b, 126, 252, "none", z=299)
    N = 60

    def lamps(f, em, t):
        k = round(t * N)
        for (x, y), (X, Y, lv) in where.items():
            on = True
            if k >= 38:                                       # lights go out, then return week by week
                on = x < (k - 40) / (N - 41) * cols
            c, hi = (LV[lv], HI[lv]) if on else (LV[0], HI[0])
            tw_ = lv and on and (x * 7 + y * 3 + k) % 40 == 0
            em[Y:Y + 7, X:X + 7] = hi if tw_ else c
            em[Y, X:X + 6] = hi; em[Y:Y + 6, X] = hi
            for a, b in ((0, 0), (0, 6), (6, 0), (6, 6)):
                em[Y + a, X + b] = H("141828")
    w.fx.append(lamps)

    build = w.build
    def soft():
        build()
        glow = np.zeros((w.h, W), np.float32)
        for X, Y, lv in where.values():
            if lv:
                glow = np.maximum(glow, np.clip(1 - np.hypot(w.xx - X - 3, w.yy - Y - 3) / (6 + 3 * lv), 0, 1) ** 1.6 * (.25 + .16 * lv))
        w.bloom = glow[..., None]
        old = w.frame
        def frame(t):
            f = old(t); k = round(t * N)
            a = 1.0 if k < 38 else np.clip((k - 40) / (N - 41), 0, 1) if k >= 40 else 0
            lampish = np.zeros((w.h, W, 1), bool)
            for X, Y, lv in where.values():
                lampish[Y:Y + 7, X:X + 7] = True
            return np.where(lampish, f, (f + w.bloom * a * np.array([255, 170, 70]) * .55).clip(0, 255))
        w.frame = frame
        return w
    w.build = soft
    save_room(out, w, N, 110)
    print(f"{total} contributions on {days} days")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    if "--demo" in sys.argv:
        data = demo()
    else:
        try:
            data = fetch_graphql(args[0], os.environ["GITHUB_TOKEN"])
        except Exception as e:
            print(f"GraphQL failed ({e!r}); trying the public contributions page")
            data = fetch_html(args[0])
    lights_on(data, args[1])
