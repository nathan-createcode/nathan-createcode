"""Wrap the Platane/snk contribution-snake SVG in a retro terminal window.

Usage: python3 frame_snake.py <input.svg> <output.svg> <github-username>

Standard library only, so it runs on a plain GitHub Actions runner.
"""

import datetime
import re
import sys

ACCENT = "#00e5ff"   # snake / cursor colour, keep in sync with snake.yml
GREEN = "#39d353"
DIM = "#8b949e"
TEXT = "#c9d1d9"
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def main(src: str, dst: str, user: str) -> None:
    raw = open(src, encoding="utf-8").read()

    open_tag = re.match(r"\s*<svg[^>]*>", raw)
    if not open_tag:
        sys.exit("input is not an SVG produced by snk")
    view_box = re.search(r'viewBox="([^"]+)"', open_tag.group(0)).group(1)
    vx, vy, vw, vh = (float(v) for v in view_box.split())
    inner = raw[open_tag.end(): raw.rfind("</svg>")]

    # Days with at least one contribution: snk gives those cells an extra class.
    active_days = len(re.findall(r'<rect class="c c[^"]*"', inner))
    # Length of one snake loop, so the status line runs in step with it.
    m = re.search(r"animation:none (\d+)ms", inner)
    loop_s = round(int(m.group(1)) / 1000, 2) if m else 60

    pad = 24
    bar_h = 36
    cmd_h = 44
    foot_h = 46
    W = vw + pad * 2
    H = bar_h + cmd_h - 18 + vh + foot_h
    graph_y = bar_h + cmd_h - 18
    foot_y = graph_y + vh + 6
    today = datetime.date.today().isoformat()

    command = f"python snake.py --source github --user {user} --mode stream"
    cmd_chars = len(command) + 2
    type_w = cmd_chars * 7.6  # rough width of the typed command at 12.5px

    phases = ["INGESTING", "TRANSFORMING", "SERVING"]
    phase_text = []
    for i, label in enumerate(phases):
        start = i / 3
        end = (i + 1) / 3
        # visible only during its third of the loop
        key_times = sorted({0, max(start - 0.0001, 0), start, end - 0.0001, end, 1})
        values = []
        for k in key_times:
            values.append("1" if start <= k < end else "0")
        phase_text.append(
            f'<text x="{pad + 74}" y="{foot_y + 26}" class="nx-phase" opacity="0">{label}'
            f'<animate attributeName="opacity" dur="{loop_s}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{";".join(f"{k:.4f}" for k in key_times)}" '
            f'values="{";".join(values)}"/></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Snake animation eating {user}'s GitHub contribution graph">
<title>{user} · contribution snake</title>
<defs>
  <linearGradient id="nx-bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#070a0f"/>
  </linearGradient>
  <linearGradient id="nx-edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{ACCENT}" stop-opacity=".55"/>
    <stop offset=".5" stop-color="#30363d"/>
    <stop offset="1" stop-color="{GREEN}" stop-opacity=".55"/>
  </linearGradient>
  <pattern id="nx-scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="2" fill="#ffffff" opacity=".025"/>
  </pattern>
  <radialGradient id="nx-vignette" cx=".5" cy=".5" r=".75">
    <stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/>
  </radialGradient>
  <filter id="nx-glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="nx-type"><rect x="{pad}" y="{bar_h + 8}" width="0" height="28">
    <animate attributeName="width" values="0;{type_w:.0f};{type_w:.0f}" keyTimes="0;.35;1" dur="6s" fill="freeze"/>
  </rect></clipPath>
</defs>
<style>
  .nx-t{{font-family:{FONT};}}
  .nx-title{{font-family:{FONT};font-size:12px;fill:{DIM};}}
  .nx-cmd{{font-family:{FONT};font-size:12.5px;fill:{TEXT};}}
  .nx-prompt{{fill:{GREEN};}}
  .nx-foot{{font-family:{FONT};font-size:11.5px;fill:{DIM};}}
  .nx-phase{{font-family:{FONT};font-size:11.5px;font-weight:700;fill:{ACCENT};letter-spacing:1px;}}
  .nx-val{{fill:{TEXT};font-weight:700;}}
</style>

<rect x=".5" y=".5" width="{W - 1:.0f}" height="{H - 1:.0f}" rx="12" fill="url(#nx-bg)" stroke="url(#nx-edge)"/>

<!-- title bar -->
<path d="M12.5 .5H{W - 12.5:.1f}a12 12 0 0 1 12 12V{bar_h}H.5V12.5a12 12 0 0 1 12-12z" fill="#161b22"/>
<line x1=".5" y1="{bar_h}" x2="{W - .5:.1f}" y2="{bar_h}" stroke="#30363d"/>
<circle cx="20" cy="18" r="6" fill="#ff5f56"/><circle cx="40" cy="18" r="6" fill="#ffbd2e"/><circle cx="60" cy="18" r="6" fill="#27c93f"/>
<text x="{W / 2:.0f}" y="22" text-anchor="middle" class="nx-title">{user}@pipeline: ~/contributions</text>

<!-- typed command -->
<g clip-path="url(#nx-type)">
  <text x="{pad}" y="{bar_h + 27}" class="nx-cmd"><tspan class="nx-prompt">$</tspan> {command}</text>
</g>
<rect x="{pad + type_w + 4:.0f}" y="{bar_h + 16}" width="8" height="15" fill="{ACCENT}" filter="url(#nx-glow)" opacity="0">
  <animate attributeName="opacity" values="0;0;1;0" keyTimes="0;.3;.31;1" dur="6s" fill="freeze"/>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" begin="2.1s" repeatCount="indefinite"/>
</rect>

<!-- the snk animation, unchanged, placed inside the window -->
<svg x="{pad}" y="{graph_y}" width="{vw:.0f}" height="{vh:.0f}" viewBox="{view_box}" overflow="visible">
{inner}
</svg>

<!-- status bar -->
<line x1="{pad}" y1="{foot_y + 4}" x2="{W - pad:.0f}" y2="{foot_y + 4}" stroke="#21262d"/>
<circle cx="{pad + 6}" cy="{foot_y + 22}" r="4" fill="{GREEN}" filter="url(#nx-glow)">
  <animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/>
</circle>
<text x="{pad + 16}" y="{foot_y + 26}" class="nx-phase" fill="{GREEN}" style="fill:{GREEN}">LIVE</text>
{"".join(phase_text)}
<text x="{pad + 210}" y="{foot_y + 26}" class="nx-foot">active days ingested: <tspan class="nx-val">{active_days}</tspan> <tspan opacity=".7">/ last 12 months</tspan></text>
<text x="{W - pad:.0f}" y="{foot_y + 26}" text-anchor="end" class="nx-foot">auto-refreshed daily · <tspan class="nx-val">{today}</tspan></text>

<rect width="{W:.0f}" height="{H:.0f}" rx="12" fill="url(#nx-scan)" pointer-events="none"/>
<rect width="{W:.0f}" height="{H:.0f}" rx="12" fill="url(#nx-vignette)" pointer-events="none"/>
</svg>
'''
    open(dst, "w", encoding="utf-8").write(svg)
    print(f"wrote {dst}: {W:.0f}x{H:.0f}, {active_days} active days, loop {loop_s}s")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
