"""Generate the halftone dune strip used at the top of the README.

Usage: python3 scripts/generate.py assets
"""
import math
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
W, H = 1200, 200
SPACING = 10
COLOR = "#c8a27a"

# Back-to-front ridges: (baseline, [(amplitude, frequency, phase), ...], strength)
RIDGES = [
    (92, [(22, 0.0031, 3.6), (8, 0.0092, 0.9)], 0.45),
    (128, [(26, 0.0040, 0.4), (10, 0.0110, 2.2)], 0.75),
    (166, [(18, 0.0052, 1.7), (7, 0.0150, 0.3)], 1.0),
]


def ridge(x, base, waves):
    return base + sum(a * math.sin(x * f + p) for a, f, p in waves)


def slope(x, waves):
    return sum(a * f * math.cos(x * f + p) for a, f, p in waves)


def intensity(x, y):
    # The front-most ridge the point sits below decides its tone.
    for base, waves, strength in reversed(RIDGES):
        top = ridge(x, base, waves)
        if y >= top:
            lit = 0.5 + 0.5 * math.tanh(-slope(x, waves) * 4)
            crest = max(0.0, 1 - (y - top) / 14)
            fade = 1 - (y - top) / (H - top + 1) * 0.5
            return strength * (0.15 + 0.6 * lit + 0.25 * crest) * fade
    return 0.0


circles = []
for row in range(int(H / (SPACING * 0.866)) + 1):
    y = SPACING / 2 + row * SPACING * 0.866
    offset = SPACING / 2 if row % 2 else 0
    for col in range(int(W / SPACING) + 1):
        x = offset + col * SPACING
        edge = min(1.0, x / 160, (W - x) / 160)  # soft fade at both ends
        r = SPACING * 0.45 * max(0.0, intensity(x, y) * edge) ** 0.6
        if r > 0.5:
            circles.append(f'<circle cx="{x:g}" cy="{y:.1f}" r="{r:.1f}"/>')

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "dunes.svg"), "w") as f:
    f.write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}"><g fill="{COLOR}">{"".join(circles)}</g></svg>'
    )
print(f"wrote {len(circles)} dots")
