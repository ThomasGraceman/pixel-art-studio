"""Code-authored 256x256 isometric building (original design).

Uses pixelforge: OKLCH hue-shifted ramps, 2:1 dimetric projection, stacked
volumes with protruding ledges, lit/unlit windows with reflections and grime
drips, speckled wall/roof weathering, neon billboard and blade sign, banner,
rooftop tank, dish, antennas and cables, ivy, planters, puddle and street
props, selective near-black silhouette outline.

Run from this folder:  python generate_iso_building.py
Writes source.json next to this file.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import pixelforge as pf  # noqa: E402

S = 2                      # pixel scale (1 = 128px draft, 2 = 256px final)
W = H = 128 * S
rng = random.Random(20261223)

# ---- palette (hue-shifted ramps) ------------------------------------------
INK = pf.hex_rgb("#17130f")
CONC = pf.ramp("#847f75", 7, span=0.46, low_hue=-14, high_hue=8)
C_DEEP, C_DARK, C_RIGHT, C_LEFT, C_TOP, C_LIGHT, C_HI = CONC
RUST = pf.ramp("#8f4b35", 5, span=0.38, low_hue=-12, high_hue=10)
GLASS = pf.ramp("#34425b", 4, span=0.34, low_hue=-10, high_hue=16)
GLOW = pf.ramp("#f2a94c", 4, span=0.34, low_hue=-10, high_hue=8)
STEEL = pf.ramp("#8c9199", 5, span=0.40, low_hue=-12, high_hue=8)
REDB = pf.ramp("#8f2f2f", 5, span=0.38, low_hue=-10, high_hue=10)
GOLD = pf.ramp("#e0a83c", 3, span=0.25)
ASPH = pf.ramp("#45484c", 4, span=0.30)
WOOD = pf.ramp("#7a5a3a", 4, span=0.36)
DIRT = pf.ramp("#5e5446", 4, span=0.34, low_hue=-12, high_hue=10)
LEAF = pf.ramp("#4f8040", 5, span=0.46, low_hue=-18, high_hue=16)
PUDDLE = pf.ramp("#3e5468", 5, span=0.52, low_hue=-10, high_hue=8)
G_DEEP = pf.lch(GLASS[0], dl=-0.06, dc=0.9)
CYAN = pf.hex_rgb("#57d7e2")
MAG = pf.hex_rgb("#e055c8")
WHITE = pf.hex_rgb("#ffe9b0")
NAVY = pf.hex_rgb("#1c2230")
RED_LIGHT = pf.hex_rgb("#e0503c")
CREAM = pf.hex_rgb("#d8cfb8")
PINK_HI = pf.hex_rgb("#ff8fe0")
CYAN_HI = pf.hex_rgb("#b8f6fa")
PAPER = pf.hex_rgb("#e6dfd3")

c = pf.Canvas(W, H)
iso = pf.Iso(c, 141, 157, tw=16.0 * S, th=8.0 * S, hz=10.0 * S)


# ---- texture helpers -------------------------------------------------------
def _put(kind, plane, a, b, color):
    if kind == "l":
        sx, sy = iso.pt(a, plane, b)
    elif kind == "r":
        sx, sy = iso.pt(plane, a, b)
    else:
        sx, sy = iso.pt(a, b, plane)
    c.set(int(math.floor(sx)), int(math.floor(sy)), color)


def scatter(kind, plane, a0, a1, b0, b1, tones, weights=None, density=0.06, seed=0, margin=0.03):
    """Speckle texture over a projected quad. kind: 'l' (y=plane), 'r' (x=plane), 'top' (z=plane)."""
    r = random.Random(seed)
    unit = iso.tw * iso.hz / 2.0 if kind in ("l", "r") else iso.tw * iso.th / 2.0
    n = int(density * abs(a1 - a0) * abs(b1 - b0) * unit)
    for _ in range(n):
        a = r.uniform(a0 + margin, a1 - margin)
        b = r.uniform(b0 + margin, b1 - margin)
        tone = r.choices(tones, weights)[0] if weights else r.choice(tones)
        _put(kind, plane, a, b, tone)


def blob(kind, plane, a, b, ra, rb, tones, weights=None, density=0.5, seed=0):
    """Soft blotch (grime / damp patch) inside an ellipse in face coordinates."""
    r = random.Random(seed)
    unit = iso.tw * iso.hz / 2.0 if kind in ("l", "r") else iso.tw * iso.th / 2.0
    n = int(density * math.pi * ra * rb * unit)
    for _ in range(n):
        ang = r.uniform(0.0, math.tau)
        rad = math.sqrt(r.random())
        aa = a + math.cos(ang) * rad * ra
        bb = b + math.sin(ang) * rad * rb
        tone = r.choices(tones, weights)[0] if weights else r.choice(tones)
        _put(kind, plane, aa, bb, tone)


def streak(kind, plane, a, ztop, length, color):
    """1-px vertical drip on a wall face."""
    n = max(1, int(length * iso.hz))
    for k in range(n):
        z = ztop - k / iso.hz
        _put(kind, plane, a, z, color)


def tex_left(y, x0, x1, z0, z1, seed, density=0.07):
    scatter("l", y, x0, x1, z0, z1, [C_TOP, C_RIGHT, C_LIGHT, DIRT[2], C_LEFT], [22, 38, 14, 12, 14], density, seed)


def tex_right(x, y0, y1, z0, z1, seed, density=0.07):
    scatter("r", x, y0, y1, z0, z1, [C_DARK, C_LEFT, C_DEEP, DIRT[1], C_RIGHT], [36, 16, 18, 18, 12], density, seed)


def tex_top(x0, y0, x1, y1, z, seed, density=0.08):
    scatter("top", z, x0, x1, y0, y1, [C_HI, C_LIGHT, C_LEFT, C_RIGHT, C_TOP], [16, 26, 28, 16, 14], density, seed)


# ---- detail helpers --------------------------------------------------------
def lwin(y, x0, x1, z0, z1, lit=None):
    """Window on a left face (y = const), with lintel, sill, reflection and drips."""
    iso.lface(y, x0 - 0.04, x1 + 0.04, z1, z1 + 0.045, C_LIGHT)
    iso.lface(y, x0 - 0.06, x1 + 0.06, z0 - 0.06, z0, C_HI)
    iso.lface(y, x0, x1, z0, z1, INK)
    wx0, wx1, wz0, wz1 = x0 + 0.055, x1 - 0.055, z0 + 0.06, z1 - 0.06
    if lit is not None:
        idx = GLOW.index(lit)
        iso.lface(y, wx0, wx1, wz0, wz1, lit)
        iso.lface(y, wx0, wx1, wz1 - 0.10, wz1, GLOW[min(3, idx + 1)])
        iso.lface(y, wx0, wx1, wz0, wz0 + 0.07, GLOW[max(0, idx - 1)])
    else:
        iso.lface(y, wx0, wx1, wz0, wz1, GLASS[1])
        iso.lface(y, wx0, wx1, wz0, wz0 + 0.05, GLASS[0])
        iso.lface(y, wx0 + 0.03, wx0 + 0.11, wz1 - 0.26, wz1 - 0.06, GLASS[2])
        iso.lface(y, wx0 + 0.13, wx0 + 0.16, wz1 - 0.32, wz1 - 0.18, GLASS[3])
    xm = (x0 + x1) / 2
    iso.line3((xm, y, z0), (xm, y, z1), INK)
    for _ in range(rng.randint(1, 3)):
        streak("l", y, rng.uniform(x0, x1), z0 - 0.07, rng.uniform(0.06, 0.34),
               rng.choice((C_RIGHT, C_RIGHT, DIRT[2], C_DARK)))


def rwin(x, y0, y1, z0, z1, lit=None):
    """Window on a right face (x = const), with lintel, sill, reflection and drips."""
    iso.rface(x, y0 - 0.04, y1 + 0.04, z1, z1 + 0.045, C_LEFT)
    iso.rface(x, y0 - 0.06, y1 + 0.06, z0 - 0.06, z0, C_LIGHT)
    iso.rface(x, y0, y1, z0, z1, INK)
    wy0, wy1, wz0, wz1 = y0 + 0.055, y1 - 0.055, z0 + 0.06, z1 - 0.06
    if lit is not None:
        idx = GLOW.index(lit)
        iso.rface(x, wy0, wy1, wz0, wz1, lit)
        iso.rface(x, wy0, wy1, wz1 - 0.10, wz1, GLOW[min(3, idx + 1)])
        iso.rface(x, wy0, wy1, wz0, wz0 + 0.07, GLOW[max(0, idx - 1)])
    else:
        iso.rface(x, wy0, wy1, wz0, wz1, GLASS[0])
        iso.rface(x, wy0, wy1, wz0, wz0 + 0.05, G_DEEP)
        iso.rface(x, wy0 + 0.03, wy0 + 0.11, wz1 - 0.24, wz1 - 0.06, GLASS[2])
        iso.rface(x, wy0 + 0.13, wy0 + 0.16, wz1 - 0.30, wz1 - 0.18, GLASS[1])
    ym = (y0 + y1) / 2
    iso.line3((x, ym, z0), (x, ym, z1), INK)
    for _ in range(rng.randint(1, 3)):
        streak("r", x, rng.uniform(y0, y1), z0 - 0.07, rng.uniform(0.06, 0.34),
               rng.choice((C_DEEP, C_DARK, DIRT[1])))


def lit():
    r = rng.random()
    if r < 0.20:
        return GLOW[2]
    if r < 0.36:
        return GLOW[1]
    return None


def ledge(x0, y0, x1, y1, z, thick=0.10, over=0.06):
    iso.ledge(x0, y0, x1, y1, z, thick, over, top=C_HI, left=C_LIGHT, right=C_DARK, ink=INK)


def ivy_l(y, x, z0, z1, seed=1):
    """Leaf clusters climbing a left-face wall."""
    r = random.Random(seed)
    cx, z = x, z0
    while z < z1:
        sx, sy = iso.pt(cx, y, z)
        rx, ry = r.choice(((6, 4), (7, 4), (5, 4), (6, 5), (4, 3)))
        c.ellipse(sx, sy, rx, ry, r.choice((LEAF[1], LEAF[2], LEAF[0])))
        c.ellipse(sx - 1, sy - 1, rx * 0.55, ry * 0.55, r.choice((LEAF[2], LEAF[3])))
        if r.random() < 0.55:
            c.set(int(sx - 1), int(sy - 2), LEAF[4])
        z += 0.065
        cx = max(-1.28, min(-0.98, cx + r.uniform(-0.09, 0.09)))


def foliage_clump(bx, by, w, n_dark, n_light, r, dark_r=(3.0, 5.0), light_r=(2.0, 3.4), spread=(0.8, 1.0)):
    for _ in range(n_dark):
        ox_ = r.uniform(-w * spread[0], w * spread[0])
        oy_ = r.uniform(-4.0, 2.0)
        rad = r.uniform(*dark_r)
        c.ellipse(bx + ox_, by + oy_ + 2, rad, rad * 0.74, r.choice((LEAF[0], LEAF[1], LEAF[1], LEAF[2])))
    for _ in range(n_light):
        ox_ = r.uniform(-w * spread[1] * 0.85, w * spread[1] * 0.85)
        oy_ = r.uniform(-5.0, 0.5)
        rad = r.uniform(*light_r)
        c.ellipse(bx + ox_, by + oy_ + 1, rad, rad * 0.72, r.choice((LEAF[2], LEAF[3], LEAF[3], LEAF[4])))


def flower_box(y, x0, x1, z, seed):
    """Window planter box with foliage and small flowers on a left-face window sill."""
    r = random.Random(seed)
    iso.box(x0 - 0.01, y, z - 0.14, x1 + 0.01, y + 0.13, z, DIRT[0], WOOD[2], WOOD[1], ink=INK, edges=True)
    bx, by = iso.pt((x0 + x1) / 2, y + 0.07, z + 0.05)
    w = (x1 - x0) * 8 + 3
    foliage_clump(bx, by, w, 6, 5, r, (2.6, 4.0), (1.8, 2.8))
    for _ in range(5):
        fx = int(bx + r.uniform(-w * 0.8, w * 0.8))
        fy = int(by + r.uniform(-6, 0))
        c.set(fx, fy, r.choice((GOLD[2], RED_LIGHT, PINK_HI, WHITE)))
        c.set(fx, fy - 1, LEAF[4])


def planter(x0, y0, x1, y1, seed):
    """Sidewalk planter box with a shrub and flowers."""
    r = random.Random(seed)
    iso.box(x0, y0, 0.06, x1, y1, 0.44, DIRT[0], WOOD[2], WOOD[1], ink=INK, edges=True)
    iso.top(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, 0.441, DIRT[0])
    bx, by = iso.pt((x0 + x1) / 2, (y0 + y1) / 2, 0.46)
    w = (x1 - x0) * 8 + 4
    foliage_clump(bx, by, w, 8, 7, r, (4.0, 6.2), (2.4, 3.8))
    for _ in range(6):
        fx = int(bx + r.uniform(-w * 0.8, w * 0.8))
        fy = int(by + r.uniform(-7, 1))
        c.set(fx, fy, r.choice((GOLD[2], RED_LIGHT, PINK_HI, WHITE)))
        if r.random() < 0.6:
            c.set(fx + 1, fy, LEAF[4])


def bollard(x, y):
    iso.box(x - 0.05, y - 0.05, 0.06, x + 0.05, y + 0.05, 0.40, STEEL[3], STEEL[2], STEEL[0], ink=INK, edges=True)
    iso.top(x - 0.05, y - 0.05, x + 0.05, y + 0.05, 0.405, STEEL[4])
    iso.lface(y + 0.05, x - 0.05, x + 0.05, 0.30, 0.36, REDB[3])


def cable(p0, p1, sag, color, steps=44):
    prev = None
    for i in range(steps + 1):
        t = i / steps
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)
        p = iso.pt(x, y, z)
        if prev is not None:
            c.line(prev[0], prev[1], p[0], p[1], color)
        prev = p


# ============================================================================
# 1. ground plate + sidewalk
# ============================================================================
iso.box(-1.7, -0.1, -0.16, 4.7, 4.7, 0.0, ASPH[2], ASPH[1], ASPH[0], ink=INK, edges=True)
iso.box(-1.5, 0.0, 0.0, 4.5, 4.5, 0.06, C_RIGHT, C_DARK, C_DEEP)
# asphalt speckle on the visible border ring
scatter("top", 0.0, 4.5, 4.7, 0.0, 4.7, [ASPH[3], ASPH[1], ASPH[0]], [30, 35, 35], 0.10, 5)
scatter("top", 0.0, -1.7, 4.5, 4.5, 4.7, [ASPH[3], ASPH[1], ASPH[0]], [30, 35, 35], 0.10, 6)
for tx in (-1.1, -0.5, 0.1, 0.7, 1.3, 1.9, 2.5, 3.1, 3.7, 4.3):
    iso.top(tx, 0.0, tx + 0.03, 4.5, 0.06, C_DEEP)
for ty in (0.6, 1.2, 1.8, 2.4, 3.0, 3.6, 4.2):
    iso.top(-1.5, ty, 4.5, ty + 0.03, 0.06, C_DEEP)
# sidewalk weathering: speckle, stain patches, cracks
tex_top(-1.5, 0.0, 4.5, 4.5, 0.06, 7, density=0.035)
blob("top", 0.061, 0.2, 3.5, 0.6, 0.25, [C_DARK, DIRT[2], C_LEFT], [45, 25, 30], 0.4, 8)
blob("top", 0.061, 3.7, 4.1, 0.5, 0.22, [C_DARK, DIRT[2], C_LEFT], [45, 25, 30], 0.4, 9)
iso.top(4.2, 0.5, 4.62, 2.75, 0.065, ASPH[0])        # contact shadow, south wing
iso.top(-1.45, 2.7, 0.05, 3.05, 0.065, ASPH[0])      # contact shadow, west wing
iso.line3((0.55, 3.55, 0.066), (1.05, 3.4, 0.066), C_DEEP)    # pavement cracks
iso.line3((1.05, 3.4, 0.066), (1.3, 3.5, 0.066), C_DEEP)
iso.line3((3.1, 3.1, 0.066), (3.45, 3.25, 0.066), C_DEEP)
# curb highlight along the front edge
iso.line3((-1.5, 4.5, 0.06), (4.5, 4.5, 0.06), C_HI)

# ============================================================================
# 2. west (back-left) wing
# ============================================================================
WX0, WX1, WY0, WY1, WZ1 = -1.3, 0.0, 0.3, 2.7, 2.7
iso.box(WX0, WY0, 0.0, WX1, WY1, WZ1, C_TOP, C_LEFT, C_RIGHT, ink=INK, edges=True)
tex_left(WY1, WX0, WX1, 0.0, WZ1, 11, 0.10)
tex_right(WX1, WY0, WY1, 0.0, WZ1, 15, 0.08)
tex_top(WX0, WY0, WX1, WY1, WZ1, 12, 0.10)
blob("l", WY1, -1.05, 0.28, 0.5, 0.24, [C_RIGHT, C_RIGHT, DIRT[2]], [50, 25, 25], 0.5, 13)
blob("top", WZ1, -0.8, 2.0, 0.4, 0.5, [C_LEFT, C_RIGHT], [60, 40], 0.3, 16)
ivy_l(WY1, -1.24, 0.12, WZ1 - 0.15, seed=14)
ledge(WX0, WY0, WX1, WY1, WZ1, thick=0.12, over=0.06)
# hanging ivy strands over the west wing cornice
for k, (ix, ilen) in enumerate(((-1.23, 0.34), (-1.12, 0.5), (-1.01, 0.26), (-0.9, 0.18))):
    r2 = random.Random(140 + k)
    streak("l", WY1 + 0.07, ix, WZ1 - 0.12, ilen, LEAF[0])
    n_st = max(2, int(ilen * 18))
    for j in range(n_st):
        sx, sy = iso.pt(ix, WY1 + 0.07, WZ1 - 0.14 - j * (ilen / n_st))
        c.ellipse(sx + r2.uniform(-1.5, 1.5), sy, r2.uniform(2.2, 3.4), r2.uniform(1.8, 2.6),
                  r2.choice((LEAF[1], LEAF[2], LEAF[3])))
for col_x in ((-1.08, -0.68), (-0.5, -0.1)):
    for (z0, z1) in ((0.5, 1.1), (1.55, 2.15)):
        lwin(WY1, col_x[0], col_x[1], z0, z1, lit())
iso.box(-0.95, 0.8, WZ1, -0.4, 1.35, WZ1 + 0.25, STEEL[3], STEEL[2], STEEL[1], ink=INK, edges=True)
iso.vline(-0.2, 1.0, WZ1, WZ1 + 0.6, INK)
iso.top(-0.27, 0.93, -0.13, 1.07, WZ1 + 0.62, STEEL[3])

# ============================================================================
# 3. main block A
# ============================================================================
AX0, AX1, AY0, AY1, AZ1 = 0.0, 3.0, 0.0, 3.0, 3.6
iso.box(AX0, AY0, 0.0, AX1, AY1, AZ1, C_TOP, C_LEFT, C_RIGHT, ink=INK, edges=True)
tex_left(AY1, AX0, AX1, 0.0, AZ1, 21, 0.09)
tex_right(AX1, AY0, AY1, 0.0, AZ1, 22, 0.09)
tex_top(AX0, AY0, AX1, AY1, AZ1, 23, 0.10)
blob("l", AY1, 0.55, 0.32, 0.45, 0.24, [C_RIGHT, DIRT[2], C_RIGHT], [50, 20, 30], 0.45, 24)
blob("l", AY1, 2.55, 0.3, 0.38, 0.22, [C_RIGHT, C_DARK], [65, 35], 0.45, 25)
blob("r", AX1, 2.8, 1.2, 0.17, 1.0, [C_DARK, C_DEEP], [55, 45], 0.35, 26)
blob("top", AZ1, 1.25, 0.4, 0.85, 0.24, [C_LIGHT, C_LEFT], [55, 45], 0.3, 27)
blob("top", AZ1, 1.05, 2.6, 0.8, 0.24, [C_LEFT, C_RIGHT], [55, 45], 0.25, 28)
blob("top", AZ1, 2.5, 2.2, 0.35, 0.55, [C_LEFT, C_RIGHT, DIRT[2]], [40, 35, 25], 0.3, 29)
ledge(-0.07, -0.07, 3.07, 3.07, AZ1, thick=0.14, over=0.07)
ledge(-0.05, -0.05, 3.05, 3.05, 2.28, thick=0.10, over=0.05)
ledge(-0.05, -0.05, 3.05, 3.05, 1.37, thick=0.10, over=0.05)
# grime drips under the ledges on the left face
for gx, glen in ((0.1, 0.2), (0.36, 0.32), (0.72, 0.16), (1.02, 0.26), (1.36, 0.14), (1.72, 0.3), (2.02, 0.18), (2.44, 0.34), (2.7, 0.22)):
    streak("l", AY1, gx, 2.27, glen, C_RIGHT)
for gx, glen in ((0.18, 0.2), (0.6, 0.3), (0.95, 0.16), (1.42, 0.28), (1.84, 0.2), (2.3, 0.34), (2.66, 0.18)):
    streak("l", AY1, gx, 1.36, glen, C_RIGHT)
for gy, glen in ((0.15, 0.26), (0.62, 0.16), (1.1, 0.3), (1.55, 0.2), (1.98, 0.34), (2.42, 0.18), (2.78, 0.28)):
    streak("r", AX1, gy, 2.27, glen, C_DEEP)

# ---- left face (y = 3.0) ---------------------------------------------------
iso.lface(AY1, 0.2, 1.58, 0.18, 1.0, INK)
iso.lface(AY1, 0.27, 1.51, 0.25, 0.93, GLOW[1])
iso.lface(AY1, 0.27, 1.51, 0.76, 0.93, GLOW[2])
iso.lface(AY1, 0.27, 1.51, 0.25, 0.36, GLOW[0])
iso.line3((0.68, AY1, 0.2), (0.68, AY1, 1.0), INK)
iso.line3((1.09, AY1, 0.2), (1.09, AY1, 1.0), INK)
# silhouettes in the shop window: shelf line, a vase and a lamp
iso.lface(AY1, 0.3, 0.6, 0.52, 0.56, GLOW[0])
iso.lface(AY1, 0.74, 1.0, 0.52, 0.56, GLOW[0])
iso.lface(AY1, 0.38, 0.5, 0.56, 0.74, GLOW[0])
iso.lface(AY1, 0.8, 0.9, 0.56, 0.68, GLOW[0])
iso.lface(AY1, 1.18, 1.34, 0.62, 0.84, GLOW[0])
iso.lface(AY1, 1.22, 1.3, 0.5, 0.62, GLOW[0])
iso.line3((0.2, AY1, 1.0), (1.58, AY1, 1.0), INK)
for i in range(6):                                   # striped awning
    xa = 0.14 + i * 0.25
    iso.lface(AY1, xa, xa + 0.25, 1.04, 1.18, REDB[3] if i % 2 == 0 else CREAM)
    iso.lface(AY1, xa, xa + 0.25, 1.04, 1.08, REDB[1] if i % 2 == 0 else DIRT[2])
iso.line3((0.12, AY1, 1.04), (1.64, AY1, 1.04), INK)
iso.line3((0.12, AY1, 1.18), (1.64, AY1, 1.18), INK)
lwin(AY1, 1.78, 2.16, 0.42, 1.0, lit())
lwin(AY1, 2.3, 2.68, 0.42, 1.0, lit())
COLS = ((0.24, 0.66), (0.86, 1.28), (1.5, 1.92), (2.14, 2.54))
ROWS = ((1.5, 2.06), (2.44, 3.0), (3.12, 3.4))
for ci, (cx0, cx1) in enumerate(COLS):
    for ri, (z0, z1) in enumerate(ROWS):
        if ri == 2 and ci in (0, 1):
            continue
        lwin(AY1, cx0, cx1, z0, z1, lit())
# flower boxes on two first-floor windows
flower_box(AY1, COLS[0][0], COLS[0][1], 1.47, 31)
flower_box(AY1, COLS[2][0], COLS[2][1], 1.47, 32)
# AC box at the top floor + grille lines
iso.box(0.86, 2.86, 3.1, 1.28, 3.0, 3.42, STEEL[3], STEEL[2], STEEL[1], ink=INK, edges=True)
for gz in (3.2, 3.27, 3.34):
    iso.line3((0.9, 3.0, gz), (1.24, 3.0, gz), INK)
# red vertical banner with gold emblem (column 4 top)
iso.lface(AY1, 2.16, 2.54, 2.44, 3.42, REDB[2])
iso.lface(AY1, 2.16, 2.2, 2.44, 3.42, REDB[0])
iso.lface(AY1, 2.24, 2.54, 3.3, 3.42, REDB[3])
iso.line3((2.16, AY1, 3.42), (2.54, AY1, 3.42), INK)
iso.line3((2.16, AY1, 2.44), (2.54, AY1, 2.44), INK)
iso.lface(AY1, 2.28, 2.42, 3.06, 3.2, GOLD[1])
iso.lface(AY1, 2.33, 2.37, 3.0, 3.26, GOLD[2])
iso.lface(AY1, 2.25, 2.45, 2.88, 2.96, GOLD[0])
iso.lface(AY1, 2.42, 2.46, 2.7, 2.82, GOLD[0])       # tassel
iso.lface(AY1, 2.5, 2.54, 2.44, 3.42, REDB[3])
# drain pipe on the left face
iso.line3((2.82, AY1, 0.1), (2.82, AY1, 3.45), RUST[2])
iso.line3((2.86, AY1, 0.1), (2.86, AY1, 3.45), RUST[0])
for bz in (0.5, 1.3, 2.1, 2.9):
    iso.top(2.78, AY1 - 0.03, 2.86, AY1 + 0.03, bz, INK)

# ---- right face (x = 3.0) --------------------------------------------------
iso.rface(AX1, 0.35, 2.65, 2.4, 3.38, INK)
iso.rface(AX1, 0.42, 2.58, 2.47, 3.31, NAVY)
iso.rface(AX1, 0.5, 0.92, 2.78, 3.22, MAG)
iso.rface(AX1, 0.54, 0.88, 3.02, 3.18, PINK_HI)
iso.rface(AX1, 1.0, 1.42, 2.88, 3.22, CYAN)
iso.rface(AX1, 1.04, 1.38, 3.08, 3.18, CYAN_HI)
iso.rface(AX1, 1.5, 2.46, 3.08, 3.17, WHITE)
iso.rface(AX1, 1.5, 2.2, 2.88, 2.96, CYAN)
iso.rface(AX1, 1.5, 1.95, 2.68, 2.76, MAG)
iso.rface(AX1, 2.1, 2.46, 2.68, 2.76, GOLD[1])
iso.rface(AX1, 2.22, 2.4, 2.47, 3.31, GLASS[1])      # small painted figure
iso.rface(AX1, 2.26, 2.36, 2.86, 2.98, GLASS[2])
iso.rface(AX1, 0.7, 0.9, 3.4, 3.48, STEEL[2])
iso.rface(AX1, 2.0, 2.2, 3.4, 3.48, STEEL[2])
iso.line3((AX1, 2.7, 2.28), (AX1, 2.7, 3.42), RUST[1])

# ============================================================================
# 4. south wing (front-right)
# ============================================================================
SX0, SX1, SY0, SY1, SZ1 = 3.0, 4.2, 0.5, 2.6, 2.2
iso.box(SX0, SY0, 0.0, SX1, SY1, SZ1, C_TOP, C_LEFT, C_RIGHT, ink=INK, edges=True)
tex_left(SY1, SX0, SX1, 0.0, SZ1, 41, 0.09)
tex_right(SX1, SY0, SY1, 0.0, SZ1, 42, 0.09)
tex_top(SX0, SY0, SX1, SY1, SZ1, 43, 0.10)
blob("l", SY1, 3.62, 0.22, 0.5, 0.2, [C_RIGHT, DIRT[2]], [65, 35], 0.4, 44)
blob("r", SX1, 0.85, 0.3, 0.3, 0.22, [C_DEEP, DIRT[1]], [60, 40], 0.4, 45)
blob("top", SZ1, 3.75, 1.9, 0.35, 0.45, [C_LEFT, C_RIGHT, DIRT[2]], [40, 35, 25], 0.3, 46)
ledge(SX0, SY0, SX1, SY1, SZ1, thick=0.10, over=0.06)
for gx, glen in ((3.12, 0.2), (3.7, 0.26), (3.98, 0.16)):
    streak("l", SY1, gx, 1.37, glen, C_RIGHT)
# left face: warm doorway, striped awning, windows
iso.lface(SY1, 3.2, 3.64, 0.06, 0.82, INK)
iso.lface(SY1, 3.26, 3.58, 0.1, 0.76, GLOW[2])
iso.lface(SY1, 3.26, 3.58, 0.5, 0.76, GLOW[3])
iso.lface(SY1, 3.26, 3.58, 0.1, 0.2, GLOW[0])
iso.lface(SY1, 3.4, 3.44, 0.1, 0.76, INK)
iso.lface(SY1, 3.6, 3.64, 0.58, 0.68, GOLD[2])
for i in range(2):
    xa = 3.12 + i * 0.31
    iso.lface(SY1, xa, xa + 0.31, 0.88, 1.0, REDB[3] if i == 0 else CREAM)
    iso.lface(SY1, xa, xa + 0.31, 0.88, 0.91, REDB[1] if i == 0 else DIRT[2])
iso.line3((3.1, SY1, 0.88), (3.74, SY1, 0.88), INK)
iso.line3((3.1, SY1, 1.0), (3.74, SY1, 1.0), INK)
lwin(SY1, 3.82, 4.1, 0.38, 0.98, lit())
lwin(SY1, 3.24, 3.62, 1.22, 1.82, lit())
lwin(SY1, 3.76, 4.08, 1.22, 1.82, lit())
# right face: 3 x 2 windows
for wy in ((0.64, 1.0), (1.16, 1.52), (1.68, 2.04)):
    for wz in ((0.42, 0.98), (1.36, 1.92)):
        rwin(SX1, wy[0], wy[1], wz[0], wz[1], lit())
# wall lamp between the window rows
iso.rface(SX1, 2.16, 2.26, 1.92, 2.02, INK)
iso.rface(SX1, 2.18, 2.24, 1.86, 1.94, GLOW[2])
iso.rface(SX1, 2.2, 2.22, 1.9, 1.92, WHITE)
# vending machine glowing against the right face
iso.box(4.2, 2.12, 0.06, 4.42, 2.5, 0.66, STEEL[4], STEEL[3], STEEL[1], ink=INK, edges=True)
iso.lface(2.5, 4.24, 4.38, 0.3, 0.58, CYAN)
iso.lface(2.5, 4.24, 4.38, 0.5, 0.58, WHITE)
iso.lface(2.5, 4.24, 4.38, 0.14, 0.24, GLASS[1])
# roof clutter
iso.box(3.12, 0.62, SZ1, 3.46, 0.96, SZ1 + 0.2, STEEL[3], STEEL[2], STEEL[1], ink=INK, edges=True)
iso.box(3.6, 1.0, SZ1, 3.95, 1.4, SZ1 + 0.26, RUST[3], RUST[2], RUST[1], ink=INK, edges=True)
iso.line3((3.1, 2.35, SZ1), (3.1, 2.35, SZ1 + 0.5), INK)
iso.vline(3.22, 2.2, SZ1, SZ1 + 0.4, RUST[1])
iso.vline(3.34, 2.05, SZ1, SZ1 + 0.4, RUST[1])
iso.line3((3.1, 2.2, SZ1 + 0.42), (3.38, 2.2, SZ1 + 0.42), INK)
# puddle on the south wing roof
blob("top", SZ1 + 0.002, 3.55, 2.05, 0.3, 0.28, [PUDDLE[1], PUDDLE[0], PUDDLE[2]], [50, 30, 20], 0.9, 47)
iso.top(3.42, 1.98, 3.6, 2.02, SZ1 + 0.004, PUDDLE[3])

# projecting neon blade sign above the vending machine (far right corner)
iso.box(4.2, 2.36, 0.78, 4.58, 2.56, 2.02, STEEL[2], STEEL[1], GLASS[0], ink=INK, edges=True)
iso.lface(2.56, 4.24, 4.54, 0.84, 1.96, NAVY)
for k, col in enumerate((CYAN, GOLD[1], RED_LIGHT, CYAN, MAG, GOLD[1])):
    z0_ = 0.9 + k * 0.172
    iso.lface(2.56, 4.27, 4.51, z0_, z0_ + 0.1, col)
    iso.lface(2.56, 4.29, 4.49, z0_ + 0.035, z0_ + 0.065, WHITE)
iso.rface(4.58, 2.4, 2.52, 0.86, 1.94, INK)
iso.rface(4.58, 2.42, 2.5, 0.9, 1.9, GLASS[1])

# ============================================================================
# 5. penthouse P on the main roof
# ============================================================================
PX0, PX1, PY0, PY1, PZ0, PZ1 = 0.55, 2.05, 0.55, 2.05, 3.6, 4.75
iso.box(PX0, PY0, PZ0, PX1, PY1, PZ1, C_TOP, C_LEFT, C_RIGHT, ink=INK, edges=True)
tex_left(PY1, PX0, PX1, PZ0, PZ1, 51, 0.09)
tex_right(PX1, PY0, PY1, PZ0, PZ1, 52, 0.09)
tex_top(PX0, PY0, PX1, PY1, PZ1, 53, 0.10)
ledge(PX0, PY0, PX1, PY1, PZ1, thick=0.10, over=0.05)
lwin(PY1, 0.74, 1.1, 4.02, 4.56, GLOW[2])
iso.lface(PY1, 1.42, 1.9, 4.14, 4.5, GLASS[0])
for gz in (4.2, 4.28, 4.36, 4.44):
    iso.line3((1.45, PY1, gz), (1.87, PY1, gz), INK)
rwin(PX1, 0.8, 1.2, 4.06, 4.5, GLOW[1])
iso.line3((PX1, 1.66, PZ0), (PX1, 1.66, PZ1), RUST[1])
for gx, glen in ((0.62, 0.2), (1.24, 0.26), (1.98, 0.16)):
    streak("l", PY1, gx, 4.02, glen, C_RIGHT)

# ============================================================================
# 6. rooftop: tank, AC units, duct, dish, antenna masts, cables, hatch, railing
# ============================================================================
TX, TY, TR = 2.45, 0.8, 0.3
iso.lface(TY + TR, TX - TR, TX + TR, 3.95, 4.62, RUST[2])
iso.rface(TX + TR, TY - TR, TY + TR, 3.95, 4.62, RUST[1])
for k in range(3):                                   # tank staves
    xx = TX - TR + 0.12 + k * 0.12
    iso.line3((xx, TY + TR, 3.95), (xx, TY + TR, 4.62), RUST[0])
for k in range(2):
    yy = TY - TR + 0.17 + k * 0.13
    iso.line3((TX + TR, yy, 3.95), (TX + TR, yy, 4.62), RUST[0])
ctr = iso.pt(TX, TY, 4.62)
c.ellipse(ctr[0], ctr[1], TR * (iso.tw / 2) * 0.82, TR * (iso.th / 2) * 0.82, RUST[3])
c.ellipse(ctr[0] - 2, ctr[1] - 1, TR * (iso.tw / 2) * 0.4, TR * (iso.th / 2) * 0.36, RUST[4])
for hz in (4.12, 4.42):
    iso.line3((TX - TR, TY + TR, hz), (TX + TR, TY + TR, hz), RUST[0])
    iso.line3((TX + TR, TY - TR, hz), (TX + TR, TY + TR, hz), RUST[0])
for lx, ly in ((TX - TR + 0.04, TY + TR - 0.04), (TX + TR - 0.04, TY + TR - 0.04), (TX + TR - 0.04, TY - TR + 0.04)):
    iso.vline(lx, ly, 3.6, 3.95, INK)

# ducting from the penthouse right face across the roof
iso.box(2.05, 1.5, 3.68, 2.62, 1.74, 3.86, STEEL[3], STEEL[2], STEEL[1], ink=INK, edges=True)
iso.box(2.62, 1.48, 3.6, 2.84, 1.76, 3.98, STEEL[4], STEEL[2], STEEL[1], ink=INK, edges=True)
iso.top(2.66, 1.52, 2.8, 1.72, 3.985, STEEL[1])
for dx_ in (2.2, 2.38):
    iso.lface(1.74, dx_, dx_ + 0.04, 3.68, 3.86, STEEL[0])

# AC units on the penthouse roof
iso.box(0.64, 0.64, PZ1, 0.98, 0.98, PZ1 + 0.27, STEEL[4], STEEL[2], STEEL[1], ink=INK, edges=True)
for gz in (PZ1 + 0.1, PZ1 + 0.17, PZ1 + 0.24):
    iso.line3((0.67, 0.98, gz), (0.95, 0.98, gz), INK)
iso.box(1.08, 0.66, PZ1, 1.34, 0.92, PZ1 + 0.2, STEEL[3], STEEL[2], STEEL[1], ink=INK, edges=True)
ctr2 = iso.pt(1.21, 0.79, PZ1 + 0.2)
c.ellipse(ctr2[0], ctr2[1], 1.8 * S, 0.9 * S, INK)
c.ellipse(ctr2[0], ctr2[1], 1.0 * S, 0.5 * S, STEEL[2])
iso.box(1.5, 1.56, PZ1, 1.86, 1.9, PZ1 + 0.24, STEEL[3], STEEL[2], STEEL[1], ink=INK, edges=True)
for gz in (PZ1 + 0.08, PZ1 + 0.15, PZ1 + 0.21):
    iso.line3((1.54, 1.9, gz), (1.82, 1.9, gz), INK)

iso.vline(1.82, 0.74, PZ1, PZ1 + 0.6, INK)
vx, vy = iso.pt(1.82, 0.74, PZ1 + 0.62)
c.rect(vx, vy, vx + S, vy + S, STEEL[3])

# satellite dish
iso.vline(1.86, 1.86, PZ1, PZ1 + 0.3, INK)
dx, dy = iso.pt(1.86, 1.86, PZ1 + 0.42)
c.ellipse(dx, dy, 4.2 * S, 5.2 * S, STEEL[2])
c.ellipse(dx, dy, 3.2 * S, 4.0 * S, STEEL[4])
c.ellipse(dx, dy, 1.6 * S, 2.0 * S, STEEL[1])
c.ellipse(dx, dy + 1.0 * S, 0.9 * S, 1.1 * S, STEEL[3])

# antenna masts
mx, my = 1.3, 0.44
iso.vline(mx, my, PZ1, 7.25, INK)
for zz, half in ((6.05, 0.34), (6.5, 0.26), (6.9, 0.18)):
    iso.line3((mx - half, my, zz), (mx + half, my, zz), INK)
for ex, ez in ((0.96, 6.05), (1.56, 6.05), (1.1, 6.5), (1.52, 6.5), (1.18, 6.9)):
    iso.vline(ex, my, ez - 0.07, ez + 0.02, INK)
tip = iso.pt(mx, my, 7.3)
c.rect(tip[0] - S, tip[1] - S, tip[0] + S, tip[1] + S, RED_LIGHT)
c.rect(tip[0], tip[1] - 1, tip[0] + S - 1, tip[1] + S - 2, WHITE)
sx, sy = 0.34, 1.42
iso.vline(sx, sy, 3.6, 5.95, INK)
for zz, half in ((5.25, 0.26), (5.6, 0.18)):
    iso.line3((sx - half, sy, zz), (sx + half, sy, zz), INK)
st = iso.pt(sx, sy, 6.0)
c.rect(st[0] - 1, st[1] - S, st[0] + S - 1, st[1] + S - 1, RED_LIGHT)
# sagging cables between the masts and the penthouse roof
cable((mx, my, 6.0), (2.05, 2.05, 4.86), 0.55, INK)
cable((mx, my, 5.6), (sx, sy, 5.4), 0.42, INK)
cable((mx, my, 5.2), (PX1, PY1, 4.86), 0.5, INK)

# roof access hatch near the back-left corner of A
iso.box(0.1, 2.38, AZ1, 0.5, 2.82, AZ1 + 0.26, RUST[3], RUST[2], RUST[1], ink=INK, edges=True)
iso.top(0.16, 2.44, 0.44, 2.76, AZ1 + 0.265, RUST[0])
iso.lface(2.82, 0.34, 0.38, AZ1 + 0.02, AZ1 + 0.2, GOLD[2])

# railing along the front-left roof edge of A
for i in range(5):
    iso.vline(2.12 + i * 0.22, AY1, 3.62, 3.98, INK)
iso.line3((2.08, AY1, 3.98), (3.0, AY1, 3.98), INK)
iso.line3((2.08, AY1, 3.8), (3.0, AY1, 3.8), INK)

# ============================================================================
# 7. street props: puddle, planters, bollards, bin, lamps, crates, hydrant
# ============================================================================
# puddle on the sidewalk
blob("top", 0.065, 2.05, 3.62, 0.62, 0.3, [PUDDLE[0], PUDDLE[1]], [45, 55], 0.92, 70)
blob("top", 0.066, 2.05, 3.62, 0.48, 0.2, [PUDDLE[1], PUDDLE[2], PUDDLE[3]], [45, 38, 17], 0.95, 71)
iso.top(1.78, 3.52, 2.06, 3.56, 0.067, PUDDLE[4])
iso.top(2.2, 3.66, 2.34, 3.69, 0.067, PUDDLE[3])

planter(-0.95, 3.9, -0.25, 4.3, 72)
planter(0.35, 3.72, 1.0, 4.08, 73)
bollard(1.28, 4.36)
bollard(2.0, 4.36)
bollard(2.52, 4.36)
# recycling bin
iso.box(2.7, 4.08, 0.06, 3.0, 4.38, 0.54, STEEL[2], STEEL[3], STEEL[1], ink=INK, edges=True)
iso.top(2.66, 4.04, 3.04, 4.42, 0.58, RUST[2])
iso.lface(4.38, 2.76, 2.92, 0.3, 0.44, CYAN)
iso.lface(4.38, 2.8, 2.88, 0.34, 0.4, CYAN_HI)
iso.rface(3.0, 4.14, 4.32, 0.3, 0.44, GLASS[1])
# litter scraps and leaves on the pavement
for sx_, sy_, col in ((0.72, 3.32, PAPER), (1.32, 4.28, PAPER), (3.14, 3.62, DIRT[2]), (1.72, 3.28, LEAF[2]), (3.92, 3.9, LEAF[1])):
    iso.top(sx_, sy_, sx_ + 0.07, sy_ + 0.06, 0.066, col)


def lamp(x, y, arm_to_x):
    iso.vline(x, y, 0.06, 1.95, INK)
    iso.line3((x, y, 1.95), (arm_to_x, y, 1.95), INK)
    iso.vline(x, y, 0.06, 0.3, RUST[2])
    hx, hy = iso.pt(arm_to_x, y, 1.9)
    c.rect(hx - S, hy - S, hx + S, hy, GLOW[2])
    c.rect(hx - 1, hy - S, hx, hy - S + 1, WHITE)
    c.set(int(hx), int(hy), GLOW[3])


lamp(4.55, 4.25, 4.24)
lamp(-1.52, 3.86, -1.24)

iso.box(3.3, 4.12, 0.06, 3.56, 4.38, 0.34, WOOD[3], WOOD[2], WOOD[1], ink=INK, edges=True)
iso.line3((3.33, 4.38, 0.3), (3.53, 4.38, 0.3), WOOD[0])
iso.line3((3.3, 4.15, 0.3), (3.3, 4.35, 0.3), WOOD[0])
iso.box(3.62, 4.24, 0.06, 3.84, 4.46, 0.26, WOOD[2], WOOD[1], WOOD[0], ink=INK, edges=True)
iso.box(4.32, 3.4, 0.06, 4.44, 3.52, 0.26, REDB[3], REDB[2], REDB[1], ink=INK, edges=True)
iso.top(4.33, 3.41, 4.43, 3.51, 0.265, GOLD[1])

# ============================================================================
# 8. selective silhouette outline
# ============================================================================
c.outline(INK)

out = c.save_grid(HERE / "source.json", "iso-block")
b = c.bounds()
print(f"wrote {out}  bounds={b}  colors={len(c.to_grid('x')['palette'])}")
