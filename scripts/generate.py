"""Generate halftone Arrakis-style SVGs for a GitHub profile README."""
import math, sys, os

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

BG = (20, 13, 8)
PAL = {
    "sky_lo": (74, 28, 14), "sky_hi": (190, 84, 34),
    "sun": (246, 196, 120), "glow": (226, 120, 48),
    "far": (150, 70, 36), "mid": (196, 116, 58), "near": (240, 190, 124),
    "shadow": (96, 40, 20), "worm": (60, 24, 12),
}

def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def q(c, step=18):
    return "#%02x%02x%02x" % tuple(min(255, int(round(v / step) * step)) for v in c)

def ridge(x, base, amps):
    return base + sum(a * math.sin(x * f + p) for a, f, p in amps)

def dslope(x, base, amps):
    return sum(a * f * math.cos(x * f + p) for a, f, p in amps)

DUNES = [  # front-to-back
    ("near", 388, [(28, 0.0042, 0.3), (12, 0.011, 1.9), (5, 0.027, 0.4)]),
    ("mid", 345, [(30, 0.0036, 2.1), (14, 0.009, 0.2), (6, 0.021, 2.8)]),
    ("far", 312, [(18, 0.0029, 4.0), (9, 0.008, 1.1), (4, 0.019, 0.7)]),
]

def banner(W, H, sun, spacing, title=True):
    groups = {}
    sx, sy, sr = sun
    row = 0
    y = spacing / 2
    while y < H:
        off = (spacing / 2) if row % 2 else 0
        x = off
        while x < W:
            color, inten = None, 0.0
            for name, base, amps in DUNES:
                b = base * H / 420
                ry = ridge(x, b, [(a * H / 420, f, p) for a, f, p in amps])
                if y >= ry:
                    s = dslope(x, b, amps)
                    lit = 0.5 + 0.5 * math.tanh(-s * 3)  # sun on the right lights left-facing slopes
                    depth = (y - ry) / (H - ry + 1)
                    inten = 0.18 + 0.7 * lit - 0.3 * depth
                    near_ridge = max(0.0, 1 - (y - ry) / 10)
                    inten = min(1.0, inten + 0.25 * near_ridge)
                    color = lerp(PAL["shadow"], PAL[name], 0.35 + 0.65 * lit)
                    break
            if color is None:
                d = math.hypot(x - sx, y - sy)
                if d < sr:
                    inten = 0.95 - 0.25 * (d / sr) ** 2
                    color = PAL["sun"]
                else:
                    g = max(0.0, 1 - (d - sr) / (sr * 2.2))
                    horizon = y / (H * 0.7)
                    inten = 0.04 + 0.3 * horizon ** 3 + 0.55 * g ** 2
                    color = lerp(lerp(PAL["sky_lo"], PAL["sky_hi"], horizon), PAL["glow"], g)
                if title:  # soft elliptical quiet zone behind the title
                    e = math.hypot((x - 340) / 520, (y - 150) / 170)
                    inten *= 0.4 + 0.6 * min(1.0, max(0.0, (e - 0.7) / 0.6)) ** 2
            r = spacing * 0.47 * max(0.0, inten) ** 0.75
            if r > 0.45:
                groups.setdefault(q(color), []).append(
                    '<circle cx="%g" cy="%g" r="%.1f"/>' % (round(x, 1), round(y, 1), r))
            x += spacing
        y += spacing * 0.866
        row += 1
    return "".join('<g fill="%s">%s</g>' % (c, "".join(v)) for c, v in groups.items())

FONT = "'Futura','Avenir Next','Century Gothic','Trebuchet MS',sans-serif"
MONO = "'SF Mono','JetBrains Mono',Menlo,Consolas,monospace"

# --- hero banner ---
W, H = 1200, 420
dots = banner(W, H, (950, 190, 95), 8)
hero = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
.t{{font-family:{FONT};fill:#f4dcb4;letter-spacing:22px;font-weight:600}}
.s{{font-family:{MONO};fill:#e0975a;letter-spacing:3px}}
.k{{font-family:{MONO};fill:#9c5a32;letter-spacing:4px}}
.h{{animation:h 6s ease-in-out infinite}}
@keyframes h{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
.c{{animation:c 1.1s steps(1) infinite}}@keyframes c{{50%{{opacity:0}}}}
</style>
<rect width="{W}" height="{H}" fill="#{''.join('%02x' % v for v in BG)}"/>
{dots}
<text class="k" x="64" y="74" font-size="13">HOUSE · LGSURITH  —  ARRAKIS, 10191 A.G.</text>
<text class="t" x="60" y="160" font-size="76">SURITH</text>
<rect x="64" y="182" width="120" height="2" fill="#d9762b"/>
<text class="s" x="64" y="218" font-size="17">building memory layers &amp; agentic orchestration</text>
<text class="s h" x="64" y="244" font-size="14" fill="#b8703f">&gt; the spice is context. it must flow.<tspan class="c">_</tspan></text>
</svg>'''
open(f"{OUT}/hero.svg", "w").write(hero)

# --- section divider: a single halftone dune ridge ---
def divider(W=1200, H=48, spacing=6):
    out = []
    for i in range(int(W / spacing)):
        x = i * spacing + spacing / 2
        ry = H * 0.5 + 9 * math.sin(x * 0.006 + 1) + 4 * math.sin(x * 0.019)
        for j in range(int(H / spacing)):
            y = j * spacing + spacing / 2
            if y < ry:
                continue
            edge = max(0.0, 1 - abs(x - W / 2) / (W / 2)) ** 0.7
            inten = edge * (1 - (y - ry) / (H - ry + 1)) ** 0.8
            r = spacing * 0.5 * math.sqrt(inten)
            if r > 0.35:
                out.append('<circle cx="%g" cy="%g" r="%.1f"/>' % (x, y, r))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><g fill="#d9762b">{"".join(out)}</g></svg>'
open(f"{OUT}/divider.svg", "w").write(divider())

# --- footer: low dunes + a sandworm ripple ---
W2, H2 = 1200, 160
DUNES[:] = [(n, b * 0.5 + 60, a) for n, b, a in DUNES]
foot = banner(W2, H2 * 2, (180, 190, 50), 7, title=False)
footer = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 {H2 * 0.75} {W2} {H2}">
<style>.w{{animation:w 9s linear infinite}}@keyframes w{{from{{transform:translateX(-200px)}}to{{transform:translateX(1400px)}}}}
.f{{font-family:{MONO};fill:#f4dcb4;letter-spacing:6px}}</style>
<rect y="{H2 * 0.75}" width="{W2}" height="{H2}" fill="#140d08"/>
{foot}
<g class="w"><path d="M0 {H2*1.6} q30 -14 60 0 t60 0 t60 0" stroke="#3c180c" stroke-width="6" fill="none" stroke-dasharray="2 5" stroke-linecap="round"/></g>
<text class="f" x="600" y="{H2 * 0.75 + 30}" font-size="13" text-anchor="middle">WALK WITHOUT RHYTHM  ·  THANKS FOR VISITING</text>
</svg>'''
open(f"{OUT}/footer.svg", "w").write(footer)
print({f: os.path.getsize(f"{OUT}/{f}") for f in os.listdir(OUT)})
