"""Gothic structural modules for CathedralRPG (piers, pilasters, arches, railings, panels).

All functions return RGBA images (binary alpha). Sizes (w x h):
  column_tall 150x560 | column_alt 96x430 | pilaster 80x470 | wall_panel_ornate 128x228
  balcony_railing 236x84 | arcade_gallery 232x142 | gothic_arch 620x250
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

_CORE = Path(__file__).resolve().parent.parent / "core"
if str(_CORE) not in sys.path:
    sys.path.insert(0, str(_CORE))

import artkit as ak  # noqa: E402
import emblems as em  # noqa: E402
import glass as gl  # noqa: E402
import palette as pal  # noqa: E402
from artkit import clamp, hashf, mix  # noqa: E402


# ----------------------------------------------------------------------------
# shading helpers
# ----------------------------------------------------------------------------
def cyl_t(nx, light=-0.24, bounce=0.20, power=1.35):
    """Cylinder lighting term for nx in [-1, 1]; |nx|=1 at the silhouettes."""
    base = 1.0 - ((nx - light) / 1.30) ** 2
    base = clamp(base) ** power
    if nx > 0.40:
        base = max(base, bounce * math.exp(-((nx - 0.88) / 0.16) ** 2))
    return base


def shade_cyl(im, mask, ramp, cx, half, seed=1, lo=0.03, hi=0.95, dither=0.42, y_grad=None, noise=0.07, bounce=0.20):
    """Fill *mask* with a cylinder-lit ramp. y_grad(y) -> additive tone offset."""
    px = im.load()
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    cols = [ak.rgb(c) for c in ramp]
    n = len(cols)
    for y in range(bbox[1], bbox[3]):
        row = ak.BAYER4[y & 3]
        yg = y_grad(y) if y_grad else 0.0
        for x in range(bbox[0], bbox[2]):
            if not mp[x, y]:
                continue
            nx = clamp((x + 0.5 - cx) / max(1.0, half), -1.0, 1.0)
            t = cyl_t(nx, bounce=bounce)
            t = lo + (hi - lo) * t + yg + (hashf(x // 2, y // 2, seed) - 0.5) * noise + (hashf(x, y, seed + 3) - 0.5) * noise * 0.6
            b = (row[x & 3] + 0.5) / 16.0 - 0.5
            idx = int(clamp(t) * (n - 1) + b * dither + 0.5)
            idx = 0 if idx < 0 else n - 1 if idx >= n else idx
            c = cols[idx]
            px[x, y] = (c[0], c[1], c[2], 255)


def shade_flat(im, mask, ramp, fn, seed=1, dither=0.42, noise=0.06):
    """Fill mask with a ramp using fn(x, y, t)->t (t in 0..1)."""
    px = im.load()
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    cols = [ak.rgb(c) for c in ramp]
    n = len(cols)
    for y in range(bbox[1], bbox[3]):
        row = ak.BAYER4[y & 3]
        for x in range(bbox[0], bbox[2]):
            if not mp[x, y]:
                continue
            t = fn(x, y) + (hashf(x // 2, y // 2, seed) - 0.5) * noise + (hashf(x, y, seed + 5) - 0.5) * noise * 0.5
            b = (row[x & 3] + 0.5) / 16.0 - 0.5
            idx = int(clamp(t) * (n - 1) + b * dither + 0.5)
            idx = 0 if idx < 0 else n - 1 if idx >= n else idx
            c = cols[idx]
            px[x, y] = (c[0], c[1], c[2], 255)


def mask_rows(size, rows):
    """Mask from a list of (y, x0, x1) spans."""
    m = ak.blank_mask(size)
    d = ak.ImageDraw.Draw(m) if hasattr(ak, "ImageDraw") else None
    from PIL import ImageDraw
    d = ImageDraw.Draw(m)
    for y, x0, x1 in rows:
        d.rectangle([int(round(x0)), int(y), int(round(x1)), int(y)], fill=255)
    return m


def taper_rows(size, y0, y1, top_half, bot_half, cx):
    """Rows of a linearly tapering vertical member: returns (mask, half_at_y fn)."""
    rows = []
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1.0, (y1 - y0))
        hw = top_half + (bot_half - top_half) * t
        rows.append((y, cx - hw, cx + hw))
    return mask_rows(size, rows)


def leaf_lobes(im, mask, lobes, ramp, lit=0.66):
    """Carved leaf lobes (ellipses) clipped to mask, shaded with a small radial gradient."""
    size = im.size
    for (lx, ly, rx, ry) in lobes:
        m = ak.m_and(ak.m_ellipse(size, lx, ly, rx, ry), mask)
        shade_flat(im, m, ramp, lambda x, y, lx=lx, ly=ly, rx=rx, ry=ry: lit - 0.42 * clamp(((x - lx) / max(rx, 1)) ** 2 * 0.55 + ((y - ly) / max(ry, 1)) ** 2 * 0.75 + 0.18 * max(0.0, (y - ly) / max(ry, 1))), seed=int(lx * 7 + ly), dither=0.3, noise=0.04)
        # crisp lit top-left rim
        rim = ak.m_and(m, ak.m_sub(m, ak.m_shift(m, 1, 1)))
        ak.fill(im, rim, ramp[min(len(ramp) - 1, int(lit * (len(ramp) - 1)) + 1)])


def gold_boss(im, cx, cy, r, seed=0, diamond=False):
    size = im.size
    if diamond:
        m = ak.m_poly(size, [(cx, cy - r), (cx + r * 0.82, cy), (cx, cy + r), (cx - r * 0.82, cy)])
    else:
        m = ak.m_ellipse(size, cx, cy, r, r)
    ak.shade_radial(im, m, [pal.GOLD[2], pal.GOLD[4], pal.GOLD[6], pal.GOLD[8], pal.GOLD[9]], cx - r * 0.32, cy - r * 0.36, r * 1.55, dither=0.25)
    ink = ak.m_and(m, ak.m_sub(m, ak.m_shift(m, 1, 1)))
    ak.fill(im, ink, pal.GOLD[1])
    ak.put(im, cx - r * 0.3, cy - r * 0.35, "#fffbe6")


# ----------------------------------------------------------------------------
# massive compound pier 150 x 560
# ----------------------------------------------------------------------------
def column_tall():
    W, H = 150, 560
    im = ak.new_rgba(W, H)
    S = (W, H)
    R = pal.STONE_LIT
    # --- plinth (bottom) ---
    p1 = ak.m_rect(S, 12, 532, 138, 560)
    shade_flat(im, p1, R, lambda x, y: 0.34 + 0.14 * (1 - (x - 12) / 126.0) - 0.10 * ((y - 532) / 28.0), seed=11)
    p2 = ak.m_rrect(S, 20, 514, 130, 534, 3)
    shade_flat(im, p2, R, lambda x, y: 0.48 + 0.14 * (1 - (x - 20) / 110.0) - 0.16 * ((y - 514) / 20.0), seed=12)
    torus = ak.m_rrect(S, 28, 498, 122, 516, 8)
    shade_cyl(im, torus, R, 75, 50, seed=13, hi=0.90, bounce=0.26)
    # --- colonnettes (side shafts) ---
    for cx_, top, bot, half, sd in ((37, 122, 500, 11.5, 21), (113, 122, 500, 11.5, 22)):
        m = taper_rows(S, top, bot, half - 1.0, half, cx_)
        shade_cyl(im, m, R, cx_, half, seed=sd, lo=0.03, hi=0.80, bounce=0.20, y_grad=lambda y: 0.05 - 0.10 * (y / H))
        # necking rings
        for yy in (top + 2, bot - 7):
            r = ak.m_rect(S, cx_ - half - 1.5, yy, cx_ + half + 1.5, yy + 4)
            shade_cyl(im, r, R, cx_, half + 2, seed=sd + 1, lo=0.20, hi=0.96)
    # --- main shaft ---
    shaft = taper_rows(S, 100, 500, 26.5, 29.0, 75)
    shade_cyl(im, shaft, R, 75, 29, seed=31, lo=0.02, hi=0.88, bounce=0.22, y_grad=lambda y: 0.06 - 0.10 * (y / H))
    # fine flute grooves on the main shaft
    for fx in (60, 72, 84, 90):
        ak.fill(im, ak.m_and(ak.m_rect(S, fx, 112, fx, 498), shaft), pal.STONE[3])
        ak.fill(im, ak.m_and(ak.m_rect(S, fx + 1, 112, fx + 1, 498), shaft), pal.STONE_LIT[7] if fx in (60, 72) else pal.STONE_LIT[5])
    # necking ring at the shaft top
    ring = ak.m_rect(S, 46, 98, 104, 108)
    shade_cyl(im, ring, R, 75, 30, seed=33, lo=0.22, hi=0.97)
    ak.fill(im, ak.m_rect(S, 47, 106, 103, 108), pal.STONE[2])
    # contact shadows where colonnettes meet the shaft
    for xx in (49, 99):
        ak.fill(im, ak.m_and(ak.m_rect(S, xx, 120, xx + 1, 498), ak.m_or(shaft, S and ak.m_rect(S, 0, 0, 0, 0))), pal.STONE[1])
    # --- capital ---
    bell_rows = []
    for y in range(44, 98):
        t = (y - 44) / 53.0
        hw = 42 + 18 * t
        bell_rows.append((y, 75 - hw, 75 + hw))
    bell = mask_rows(S, bell_rows)
    shade_flat(im, bell, R, lambda x, y: 0.42 + 0.26 * (1 - abs(x - 66) / 50.0) - 0.14 * ((y - 44) / 54.0), seed=41)
    # two tiers of carved leaves
    lo1 = [(50, 88, 9, 13), (66, 90, 10, 14), (82, 90, 10, 14), (98, 88, 9, 13), (40, 80, 7, 10), (110, 80, 7, 10)]
    lo2 = [(42, 68, 8, 12), (58, 64, 9, 14), (75, 62, 9, 14), (92, 64, 9, 14), (108, 68, 8, 12)]
    leaf_lobes(im, bell, lo1, R, lit=0.56)
    leaf_lobes(im, bell, lo2, R, lit=0.72)
    # volute curls at the corners of the bell
    for cx_, sgn in ((37, -1), (113, 1)):
        m = ak.m_ellipse(S, cx_, 52, 9, 8)
        shade_cyl(im, ak.m_and(m, bell), R, cx_, 9, seed=44, lo=0.2, hi=0.95)
        ak.fill(im, ak.m_and(ak.m_ring(S, cx_, 52, 5, 4.5, 2.0), bell), pal.STONE[2])
    # abacus
    ab1 = ak.m_rrect(S, 14, 32, 136, 46, 2)
    shade_flat(im, ab1, R, lambda x, y: 0.62 + 0.22 * (1 - abs(x - 75) / 62.0) - 0.30 * ((y - 32) / 14.0), seed=45)
    ak.fill(im, ak.m_rect(S, 14, 32, 136, 34), R[8])
    ak.fill(im, ak.m_rect(S, 14, 44, 136, 46), pal.STONE[1])
    ab2 = ak.m_rect(S, 22, 22, 128, 32)
    shade_flat(im, ab2, R, lambda x, y: 0.44 + 0.16 * (1 - abs(x - 75) / 54.0), seed=46)
    # crockets poking out at the sides of the abacus
    for cy_ in (26, 38):
        for bx in (8, 142):
            m = ak.m_ellipse(S, bx, cy_, 7, 5.5)
            shade_cyl(im, m, R, bx - 1, 7, seed=47 + cy_, lo=0.1, hi=0.9)
    # upper block (carries the arcade above)
    top = ak.m_rect(S, 26, 0, 124, 22)
    shade_flat(im, top, R, lambda x, y: 0.30 + 0.14 * (1 - abs(x - 75) / 50.0) - 0.10 * (y / 22.0), seed=48)
    # --- weathered details: chips, soot, moss at the base, warm candle bounce ---
    px = im.load()
    am = ak.alpha_mask(im).load()
    for y in range(520, 560):
        for x in range(12, 139):
            if am[x, y] and hashf(x // 3, y // 3, 77) > 0.80:
                p = px[x, y]
                px[x, y] = (*mix(p, ak.rgb(pal.OLIVE[3]), 0.5), 255)
    # candle-warm rim at the right edge (facing the dais, +x side)
    edge = []
    for y in range(40, 540):
        # rightmost opaque pixel on this row
        for x in range(W - 1, 0, -1):
            if am[x, y]:
                edge.append((x, y))
                break
    for x, y in edge:
        w = clamp((y - 300) / 240.0) * 0.55
        if w > 0.05 and y < 524:
            p = px[x, y]
            px[x, y] = (*mix(p, ak.rgb(pal.STONE_W[5]), w), 255)
            if x - 1 >= 0 and am[x - 1, y]:
                p = px[x - 1, y]
                px[x - 1, y] = (*mix(p, ak.rgb(pal.STONE_W[4]), w * 0.5), 255)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# slimmer altar column 96 x 430
# ----------------------------------------------------------------------------
def column_alt():
    W, H = 96, 430
    im = ak.new_rgba(W, H)
    S = (W, H)
    R = pal.STONE_LIT
    cx = 48
    # base
    shade_flat(im, ak.m_rect(S, 8, 404, 88, 430), R, lambda x, y: 0.36 + 0.14 * (1 - (x - 8) / 80.0) - 0.10 * ((y - 404) / 26.0), seed=61)
    shade_flat(im, ak.m_rrect(S, 14, 390, 82, 406, 2), R, lambda x, y: 0.50 + 0.14 * (1 - (x - 14) / 68.0) - 0.16 * ((y - 390) / 16.0), seed=62)
    shade_cyl(im, ak.m_rrect(S, 20, 376, 76, 392, 7), R, cx, 28, seed=63, hi=0.92, bounce=0.24)
    # side colonnettes
    for cx_, half, sd in ((25, 7.5, 64), (71, 7.5, 65)):
        m = taper_rows(S, 108, 378, half - 0.8, half, cx_)
        shade_cyl(im, m, R, cx_, half, seed=sd, lo=0.04, hi=0.86, bounce=0.20)
        for yy in (108, 371):
            shade_cyl(im, ak.m_rect(S, cx_ - half - 1, yy, cx_ + half + 1, yy + 4), R, cx_, half + 1.5, seed=sd + 1, lo=0.2, hi=0.96)
    # main shaft
    shaft = taper_rows(S, 92, 378, 16.5, 18.5, cx)
    shade_cyl(im, shaft, R, cx, 18.5, seed=66, lo=0.02, hi=0.88, bounce=0.22, y_grad=lambda y: 0.06 - 0.10 * (y / H))
    for fx in (40, 48, 56):
        ak.fill(im, ak.m_and(ak.m_rect(S, fx, 102, fx, 376), shaft), pal.STONE[3])
        ak.fill(im, ak.m_and(ak.m_rect(S, fx + 1, 102, fx + 1, 376), shaft), pal.STONE_LIT[7] if fx < 50 else pal.STONE_LIT[5])
    # decorative bands on the shaft
    for yy in (176, 300):
        band = ak.m_and(ak.m_rect(S, 30, yy, 66, yy + 8), shaft)
        shade_cyl(im, band, pal.GOLD, cx, 19, seed=67 + yy, lo=0.30, hi=0.88, dither=0.35, bounce=0.12)
        for bx in range(34, 66, 8):
            ak.fill(im, ak.m_and(ak.m_ellipse(S, bx + 2, yy + 4, 1.6, 1.6), shaft), pal.BURG[5])
    # necking ring
    shade_cyl(im, ak.m_rect(S, 28, 86, 68, 94), R, cx, 20, seed=68, lo=0.22, hi=0.97)
    ak.fill(im, ak.m_rect(S, 29, 92, 67, 94), pal.STONE[2])
    # capital
    bell_rows = []
    for y in range(46, 86):
        t = (y - 46) / 39.0
        hw = 27 + 12 * t
        bell_rows.append((y, cx - hw, cx + hw))
    bell = mask_rows(S, bell_rows)
    shade_flat(im, bell, R, lambda x, y: 0.42 + 0.26 * (1 - abs(x - 42) / 34.0) - 0.14 * ((y - 46) / 40.0), seed=69)
    leaf_lobes(im, bell, [(30, 76, 6.5, 10), (41, 78, 7, 11), (53, 78, 7, 11), (65, 76, 6.5, 10)], R, lit=0.56)
    leaf_lobes(im, bell, [(34, 60, 6, 10), (48, 56, 6.5, 11), (61, 60, 6, 10)], R, lit=0.74)
    ab = ak.m_rrect(S, 6, 34, 90, 47, 2)
    shade_flat(im, ab, R, lambda x, y: 0.62 + 0.22 * (1 - abs(x - cx) / 42.0) - 0.30 * ((y - 34) / 13.0), seed=70)
    ak.fill(im, ak.m_rect(S, 6, 34, 90, 36), R[8])
    ak.fill(im, ak.m_rect(S, 6, 45, 90, 47), pal.STONE[1])
    shade_flat(im, ak.m_rect(S, 14, 24, 82, 34), R, lambda x, y: 0.46 + 0.16 * (1 - abs(x - cx) / 34.0), seed=71)
    for bx in (2, 94):
        shade_cyl(im, ak.m_ellipse(S, bx, 30, 5.5, 5), R, bx - 1, 5.5, seed=72 + bx, lo=0.1, hi=0.9)
    shade_flat(im, ak.m_rect(S, 18, 0, 78, 24), R, lambda x, y: 0.30 + 0.14 * (1 - abs(x - cx) / 30.0) - 0.10 * (y / 24.0), seed=73)
    # warm rim on the right edge lower half
    am = ak.alpha_mask(im).load()
    px = im.load()
    for y in range(240, 420):
        for x in range(W - 1, 0, -1):
            if am[x, y]:
                w = 0.5 * clamp((y - 240) / 180.0)
                px[x, y] = (*mix(px[x, y], ak.rgb(pal.STONE_W[5]), w), 255)
                if am[x - 1, y]:
                    px[x - 1, y] = (*mix(px[x - 1, y], ak.rgb(pal.STONE_W[4]), w * 0.5), 255)
                break
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# engaged wall pilaster 80 x 470
# ----------------------------------------------------------------------------
def pilaster():
    W, H = 80, 470
    im = ak.new_rgba(W, H)
    S = (W, H)
    R = pal.STONE_LIT
    cx = 40
    # shaft (flat, three flutes)
    shaft = ak.m_rect(S, 10, 60, 70, 440)
    def shaft_fn(x, y):
        u = (x - 10) / 60.0
        base = 0.62 - 0.30 * u + 0.10 * (1.0 - y / 470.0)
        if 21 <= x <= 28 or 37 <= x <= 43 or 51 <= x <= 58:
            base -= 0.30
        if x in (20, 36, 50):
            base += 0.26
        if x in (29, 44, 59):
            base -= 0.08
        return base
    shade_flat(im, shaft, R, shaft_fn, seed=81, noise=0.05)
    # carved gold Ember Crown bosses on the shaft
    for by, bh in ((150, 46), (322, 46)):
        lay = em.ember_crown_layer(S, cx, by, bh, outline=pal.INK, ring=True, ring_w=1.25)
        # aged gold: darken by 12% and warm slightly
        lp = lay.load()
        for y in range(by - bh, by + bh):
            for x in range(cx - bh, cx + bh):
                if 0 <= x < W and 0 <= y < H:
                    p = lp[x, y]
                    if p[3] and p[:3] != ak.rgb(pal.INK):
                        lp[x, y] = (*mix(mix(p, ak.rgb(pal.GOLD[4]), 0.18), ak.rgb(pal.AMBER[5]), 0.10), 255)
        ak.blit(im, lay, 0, 0)
    # small quatrefoil piercings between bosses
    for qy in (236, 404):
        for dx, dy in ((-6, 0), (6, 0), (0, -6), (0, 6)):
            m = ak.m_ellipse(S, cx + dx, qy + dy, 4.2, 4.2)
            shade_radial_dark(im, m, S, cx + dx, qy + dy)
        ak.fill(im, ak.m_ellipse(S, cx, qy, 2.2, 2.2), pal.GOLD[4])
    # capital & cornice
    cap = ak.m_rect(S, 6, 24, 74, 60)
    shade_flat(im, cap, R, lambda x, y: 0.44 + 0.26 * (1 - abs(x - 34) / 38.0) - 0.12 * ((y - 24) / 36.0), seed=83)
    leaf_lobes(im, cap, [(18, 46, 7, 11), (30, 42, 8, 13), (40, 40, 8, 13), (50, 42, 8, 13), (62, 46, 7, 11)], R, lit=0.62)
    leaf_lobes(im, cap, [(24, 56, 6, 9), (40, 54, 7, 10), (56, 56, 6, 9)], R, lit=0.52)
    ab = ak.m_rect(S, 0, 8, 80, 24)
    shade_flat(im, ab, R, lambda x, y: 0.68 + 0.20 * (1 - abs(x - 34) / 44.0) - 0.34 * ((y - 8) / 16.0), seed=84)
    ak.fill(im, ak.m_rect(S, 0, 8, 80, 10), R[8])
    ak.fill(im, ak.m_rect(S, 0, 22, 80, 24), pal.STONE[1])
    shade_flat(im, ak.m_rect(S, 8, 0, 72, 8), R, lambda x, y: 0.42 + 0.14 * (1 - abs(x - cx) / 32.0), seed=85)
    # base
    shade_cyl(im, ak.m_rrect(S, 4, 436, 76, 450, 4), R, cx, 36, seed=86, hi=0.9)
    shade_flat(im, ak.m_rect(S, 2, 450, 78, 470), R, lambda x, y: 0.34 + 0.14 * (1 - (x - 2) / 76.0) - 0.12 * ((y - 450) / 20.0), seed=87)
    # warm bottom light on the right side
    am = ak.alpha_mask(im).load()
    px = im.load()
    for y in range(300, 468):
        for x in range(W - 1, 0, -1):
            if am[x, y]:
                w = 0.42 * clamp((y - 300) / 170.0)
                px[x, y] = (*mix(px[x, y], ak.rgb(pal.STONE_W[5]), w), 255)
                break
    ak.outline(im, pal.INK)
    return im


def shade_radial_dark(im, m, S, cx, cy):
    """Recessed dark quatrefoil lobe with a lit lower-right lip."""
    ak.shade_radial(im, m, [pal.STONE[0], pal.STONE[1], pal.STONE[2], pal.STONE[3]], cx + 1.5, cy + 2.0, 6.5, dither=0.25)
    lip = ak.m_and(m, ak.m_sub(m, ak.m_shift(m, -1, -1)))
    ak.fill(im, lip, pal.STONE_LIT[6])


# ----------------------------------------------------------------------------
# ornate carved wall panel 128 x 228
# ----------------------------------------------------------------------------
def wall_panel_ornate():
    W, H = 128, 228
    im = ak.new_rgba(W, H)
    S = (W, H)
    R = pal.STONE_LIT
    outer = ak.m_rect(S, 2, 2, 126, 226)
    recess = ak.m_poly(S, gl.arch_outline(22, 106, 34, 92, 200))
    frame = ak.m_sub(outer, recess)
    # frame body: lit from top-left, shadowed bottom-right
    shade_flat(im, frame, R, lambda x, y: 0.72 - 0.30 * (x / 128.0) * 0.6 - 0.34 * (y / 228.0) + 0.10 * (1 - abs(x - 64) / 64.0), seed=91, noise=0.07)
    # moulding lines on the frame
    for inset, col in ((6, R[8]), (7, R[6]), (10, pal.STONE[2]), (11, R[5])):
        m = ak.m_and(ak.m_sub(outer, ak.m_rect(S, inset, inset, 128 - inset, 228 - inset)), frame)
        ak.fill(im, m, col)
    # bevel highlight on the outer top/left edge and shade on the bottom/right
    tl = ak.m_and(ak.m_sub(outer, ak.m_shift(outer, 1, 1)), frame)
    ak.fill(im, tl, R[8])
    br = ak.m_and(ak.m_sub(outer, ak.m_shift(outer, -1, -1)), frame)
    ak.fill(im, br, pal.STONE[1])
    # recess interior: very dark with a faint cool gradient from above and candle warmth at the bottom
    shade_flat(im, recess, [pal.STONE[0], "#0d0f18", pal.STONE[1], pal.STONE[2]], lambda x, y: 0.10 + 0.55 * clamp((y - 120) / 90.0) - 0.08 * abs(x - 64) / 40.0, seed=92, noise=0.10, dither=0.5)
    # trefoil tracery in the head of the niche
    for cx_, cy_, r_ in ((52, 78, 13.5), (76, 78, 13.5), (64, 58, 13.5)):
        ring_ = ak.m_ring(S, cx_, cy_, r_, r_, 3.0)
        shade_flat(im, ak.m_and(ring_, recess), R, lambda x, y: 0.62 - 0.30 * (x / 128.0) - 0.20 * (y / 228.0), seed=93, noise=0.04)
    ak.fill(im, ak.m_and(ak.m_poly(S, [(64, 66), (70, 78), (64, 90), (58, 78)]), recess), R[7])
    # inner rim of the arch: lit from the left, shadowed on the right
    arch_rim = ak.m_and(recess, ak.m_grow(ak.m_sub(outer, recess), 1))
    am = ak.alpha_mask(im).load()
    px = im.load()
    rim = ak.m_and(arch_rim, ak.m_sub(arch_rim, ak.m_shift(arch_rim, 1, 1)))
    ak.fill_where_alpha(im, rim, R[7])
    # Ember Crown relief in gold inside the niche
    lay = em.ember_crown_layer(S, 64, 134, 82, outline=pal.INK, ring=True, ring_w=1.3)
    lp = lay.load()
    for y in range(50, 214):
        for x in range(20, 108):
            p = lp[x, y]
            if p[3] and p[:3] != ak.rgb(pal.INK):
                lp[x, y] = (*mix(mix(p, ak.rgb(pal.GOLD[4]), 0.22), ak.rgb(pal.AMBER[4]), 0.10), 255)
    ak.blit(im, lay, 0, 0)
    # glow halo behind the relief (dithered, clipped to recess)
    mask_halo = ak.m_and(ak.m_sub(recess, ak.alpha_mask(lay)), ak.m_ellipse(S, 64, 128, 44, 52))
    px = im.load()
    bbox = mask_halo.getbbox()
    if bbox:
        mp = mask_halo.load()
        for y in range(bbox[1], bbox[3]):
            for x in range(bbox[0], bbox[2]):
                if mp[x, y] and px[x, y][3]:
                    d = math.hypot(x - 64, y - 128) / 48.0
                    f = clamp(1.0 - d) ** 2 * 0.42
                    f = round(clamp(f + (ak.bayer(x, y) - 0.5) * 0.12) * 6) / 6
                    if f > 0.02:
                        px[x, y] = (*mix(px[x, y], ak.rgb(pal.AMBER[5]), f), 255)
    # quatrefoil + gold stud in the bottom frame rail
    for dx, dy in ((-7, 0), (7, 0), (0, -7), (0, 7)):
        shade_radial_dark(im, ak.m_ellipse(S, 64 + dx, 214 + dy, 4.6, 4.6), S, 65 + dx, 214 + dy)
    gold_boss(im, 64, 214, 3.4)
    for bx, by in ((10, 10), (118, 10), (10, 218), (118, 218)):
        gold_boss(im, bx, by, 2.6)
    # small pointed finial ornaments on the outer top corners
    for fx in (14, 114):
        shade_flat(im, ak.m_poly(S, [(fx, -1), (fx + 7, 6), (fx, 13), (fx - 7, 6)]), R, lambda x, y: 0.6 - 0.03 * y, seed=95)
    # soot darkening near the bottom
    px = im.load()
    for y in range(190, 226):
        for x in range(0, W):
            p = px[x, y]
            if p[3]:
                f = clamp((y - 190) / 46.0) * 0.30
                px[x, y] = (*mix(p, ak.rgb(pal.STONE[0]), f + (ak.bayer(x, y) - 0.5) * 0.06), 255)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# stone balcony railing with quatrefoil roundels 236 x 84
# ----------------------------------------------------------------------------
def balcony_railing():
    W, H = 236, 84
    im = ak.new_rgba(W, H)
    S = (W, H)
    R = pal.STONE_LIT
    # transparent background; build opaque stone parts
    # posts
    for x0, x1 in ((0, 20), (216, 236)):
        shade_flat(im, ak.m_rect(S, x0, 8, x1, 84), R, lambda x, y: 0.40 + 0.26 * (1 - abs(x - 10 - (28 if x0 else 0)) / 12.0) - 0.14 * (y / 84.0), seed=101, noise=0.05)
        shade_flat(im, ak.m_rrect(S, x0 - 2 if x0 else 0, 0, x1 + 2 if x1 < 236 else 236, 12, 2), R, lambda x, y: 0.66 - 0.26 * (y / 12.0), seed=102)
        gold_boss(im, (x0 + x1) / 2.0, 2.5, 3.2)
    # top & bottom rails
    shade_flat(im, ak.m_rect(S, 16, 14, 220, 28), R, lambda x, y: 0.74 - 0.44 * ((y - 14) / 14.0) + 0.06 * math.sin(x * 0.05), seed=103, noise=0.04)
    ak.fill(im, ak.m_rect(S, 16, 14, 220, 16), R[8])
    ak.fill(im, ak.m_rect(S, 16, 27, 220, 28), pal.STONE[1])
    shade_flat(im, ak.m_rect(S, 16, 72, 220, 84), R, lambda x, y: 0.50 - 0.28 * ((y - 72) / 12.0), seed=104)
    # quatrefoil roundels
    for cx_ in (48, 95, 142, 189):
        cy_ = 50.0
        disc = ak.m_ellipse(S, cx_, cy_, 21, 21)
        # stone disc with slight radial lighting (top-left lit)
        ak.shade_radial(im, disc, [pal.STONE[2], R[3], R[5], R[6], R[7], R[8]], cx_ - 5, cy_ - 7, 27, dither=0.35)
        ring_ = ak.m_ring(S, cx_, cy_, 20.5, 20.5, 2.2)
        ak.fill(im, ak.m_and(ring_, ak.m_sub(disc, ak.m_shift(disc, 1, 1))), R[8])
        ak.fill(im, ak.m_and(ring_, ak.m_sub(disc, ak.m_shift(disc, -1, -1))), pal.STONE[1])
        # four quatrefoil lobes (dark pierced openings) + centre diamond
        for dx, dy in ((-7.5, 0), (7.5, 0), (0, -7.5), (0, 7.5)):
            lob = ak.m_ellipse(S, cx_ + dx, cy_ + dy, 6.4, 6.4)
            ak.erase(im, lob)
            lip = ak.m_and(ak.m_sub(lob, ak.m_shift(lob, -1, -1)), disc)
            # (lip lies outside the lobe; draw a thin shadow ring inside the disc around the lobe)
            ring2 = ak.m_sub(ak.m_grow(lob, 1), lob)
            px = im.load()
            bb = ring2.getbbox()
            if bb:
                mp = ring2.load()
                for y in range(bb[1], bb[3]):
                    for x in range(bb[0], bb[2]):
                        if mp[x, y] and px[x, y][3] and y > cy_ - 1:
                            px[x, y] = (*ak.rgb(R[2]), 255)
        core = ak.m_and(ak.m_ellipse(S, cx_, cy_, 5.2, 5.2), ak.m_not(ak.m_or(*[ak.m_ellipse(S, cx_ + dx, cy_ + dy, 6.0, 6.0) for dx, dy in ((-7.5, 0), (-7.5, 0))])))
        diamond = ak.m_poly(S, [(cx_, cy_ - 4.5), (cx_ + 4, cy_), (cx_, cy_ + 4.5), (cx_ - 4, cy_)])
        ak.fill(im, diamond, R[7])
        ak.put(im, cx_ - 1, cy_ - 1, R[8])
    # small balusters between roundels
    for cx_ in (25, 71.5, 118.5, 165.5, 212):
        m = ak.m_rect(S, cx_ - 2.5, 28, cx_ + 2.5, 72)
        shade_cyl(im, m, R, cx_, 3.2, seed=106, lo=0.15, hi=0.9, bounce=0.15)
        ak.fill(im, ak.m_rect(S, cx_ - 4.5, 34, cx_ + 4.5, 38), R[6])
        ak.fill(im, ak.m_rect(S, cx_ - 4.5, 62, cx_ + 4.5, 66), R[5])
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# two-bay gallery arcade 232 x 142
# ----------------------------------------------------------------------------
def arcade_gallery():
    W, H = 232, 142
    im = ak.new_rgba(W, H)
    S = (W, H)
    R = pal.STONE_LIT
    openings = [(22, 108), (124, 210)]
    arch_masks = [ak.m_poly(S, gl.arch_outline(a, b, 30, 86, 114)) for a, b in openings]
    wall = ak.m_rect(S, 2, 8, 230, 142)
    hole = ak.m_or(*arch_masks)
    # ---- interior seen through the arches (painted first) ----
    inner = ak.m_sub(ak.m_rect(S, 2, 8, 230, 116), ak.m_rect(S, 0, 0, 0, 0))
    px = im.load()
    for y in range(8, 116):
        for x in range(2, 231):
            if not hole.getpixel((x, y)):
                pass
    # fill arch openings with dark interior
    for am in arch_masks:
        bb = am.getbbox()
        mp = am.load()
        for y in range(bb[1], bb[3]):
            for x in range(bb[0], bb[2]):
                if not mp[x, y]:
                    continue
                v = (y - 30) / 84.0
                t = 0.06 + 0.30 * v + (hashf(x // 3, y // 3, 7) - 0.5) * 0.10
                t = round(clamp(t + (ak.bayer(x, y) - 0.5) * 0.06) * 16) / 16
                px[x, y] = (*mix(ak.rgb("#08070d"), ak.rgb(pal.STONE[1]), clamp(t * 1.6)), 255)
    # distant glints: a sliver of stained glass + tiny candles inside each niche
    def glint(cx_, cy_, w_, h_, col, seed):
        for y in range(cy_, cy_ + h_):
            for x in range(cx_, cx_ + w_):
                if 0 <= x < W and hashf(x // 2, y // 2, seed) > 0.42 and hole.getpixel((x, y)):
                    px[x, y] = (*mix(ak.rgb(col), ak.rgb(pal.STONE[0]), 0.35 + 0.3 * (y - cy_) / max(1, h_)), 255)
    glint(48, 50, 26, 26, pal.GLASS_BLUE[5], 5)
    glint(56, 54, 10, 14, pal.AMBER[6], 6)
    glint(150, 50, 26, 26, pal.BURG[5], 7)
    glint(158, 54, 10, 14, pal.CYAN[5], 8)
    # two tiny candle flames on a sill in each niche
    for cx_, cy_ in ((36, 104), (92, 104), (138, 104), (194, 104)):
        for dx, dy, col in ((0, 0, pal.FLAME[5]), (0, -1, pal.FLAME[6]), (0, -2, pal.FLAME[4]), (-1, 0, pal.AMBER[4]), (1, 0, pal.AMBER[4]), (-2, 0, pal.AMBER[2]), (2, 0, pal.AMBER[2]), (0, 1, pal.WAX[4])):
            if 0 <= cx_ + dx < W and 0 <= cy_ + dy < H and hole.getpixel((cx_ + dx, cy_ + dy)):
                px[cx_ + dx, cy_ + dy] = (*ak.rgb(col), 255)
        # candle body
        for yy in range(cy_ + 2, cy_ + 8):
            if hole.getpixel((cx_, yy)):
                px[cx_, yy] = (*ak.rgb(pal.WAX[5] if yy < cy_ + 5 else pal.WAX[3]), 255)
    # ---- stone work ----
    stone = ak.m_or(ak.m_rect(S, 2, 10, 230, 114), ak.m_rect(S, 2, 8, 108, 22), ak.m_rect(S, 124, 8, 230, 22), ak.m_rect(S, 108, 8, 124, 142), ak.m_rect(S, 2, 8, 22, 142), ak.m_rect(S, 210, 8, 230, 142))
    stone = ak.m_and(stone, ak.m_not(hole))
    # rail across the bottom of the openings
    rail = ak.m_rect(S, 2, 112, 230, 124)
    stone = ak.m_or(stone, rail)
    # balusters under the rail
    bal_cols = [(30, 38), (52, 60), (74, 82), (96, 102), (132, 140), (154, 162), (176, 184), (196, 202)]
    bals = ak.blank_mask(S)
    for x0, x1 in bal_cols:
        cx_ = (x0 + x1) / 2.0
        for y in range(124, 142):
            t = (y - 124) / 17.0
            hw = 2.0 + 2.4 * math.sin(math.pi * clamp(t * 0.9 + 0.05)) + 1.2 * math.exp(-((t - 0.45) / 0.2) ** 2)
            hw = min(hw, (x1 - x0) / 2.0)
            for x in range(int(cx_ - hw), int(cx_ + hw) + 1):
                if 2 <= x <= 230:
                    bals.putpixel((x, y), 255)
    stone = ak.m_or(stone, bals)
    # shade the stone: lit from above/centre, darkening down and outward
    def stone_fn(x, y):
        centre = 1.0 - abs(x - 116) / 118.0
        return 0.30 + 0.52 * (1.0 - y / 142.0) + 0.14 * centre - 0.10 * (abs(x - 116) / 116.0)
    shade_flat(im, stone, R, stone_fn, seed=111, noise=0.06, dither=0.45)
    # cornice highlight lines
    ak.fill(im, ak.m_and(stone, ak.m_rect(S, 2, 8, 230, 11)), R[8])
    ak.fill(im, ak.m_and(stone, ak.m_rect(S, 2, 20, 230, 22)), pal.STONE[2])
    ak.fill(im, ak.m_and(stone, ak.m_rect(S, 108, 22, 124, 142)), R[6])
    # arch moulding: follow the arch edges with a lighter inner ring
    for am in arch_masks:
        ring_ = ak.m_and(ak.m_sub(ak.m_grow(am, 2), am), stone)
        ak.fill(im, ak.m_and(ring_, ak.m_sub(ring_, ak.m_shift(ring_, 2, 2))), R[7])
        ak.fill(im, ak.m_and(ring_, ak.m_sub(ring_, ak.m_shift(ring_, -1, -1))), pal.STONE[2])
        # small trefoil cut inside the arch head
        bb = am.getbbox()
        cx_ = (bb[0] + bb[2]) / 2.0
        for cx2, cy2, r2 in ((cx_ - 6, 56, 4.5), (cx_ + 6, 56, 4.5), (cx_, 48, 4.5)):
            m = ak.m_ellipse(S, cx2, cy2, r2, r2)
            ak.fill(im, ak.m_and(m, stone), pal.STONE[1])
            lip = ak.m_and(m, ak.m_sub(m, ak.m_shift(m, 1, 1)))
            ak.fill(im, lip, pal.STONE[0])
    # keystone gold diamonds above each arch
    for cx_ in (65, 167):
        gold_boss(im, cx_, 25, 4.6, diamond=True)
    # small gold rosette on the central pier
    gold_boss(im, 116, 76, 5.2)
    # rail top highlight
    ak.fill(im, ak.m_and(stone, ak.m_rect(S, 2, 112, 230, 114)), R[8])
    ak.fill(im, ak.m_and(stone, ak.m_rect(S, 2, 123, 230, 125)), pal.STONE[1])
    # balusters darker
    shade_cyl(im, bals, R, 116, 120, seed=113, lo=0.10, hi=0.50, bounce=0.10)
    # warm bounce along the rail near the centre column
    px = im.load()
    am_ = ak.alpha_mask(im).load()
    for y in range(114, 142):
        for x in range(2, 231):
            if am_[x, y] and abs(x - 116) < 30:
                f = (1 - abs(x - 116) / 30.0) * 0.30
                px[x, y] = (*mix(px[x, y], ak.rgb(pal.STONE_W[5]), f), 255)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# monumental pointed framing arch 620 x 250 (opening transparent)
# ----------------------------------------------------------------------------
def gothic_arch():
    W, H = 620, 250
    im = ak.new_rgba(W, H)
    S = (W, H)
    R = pal.STONE_LIT
    outer_m = ak.m_poly(S, gl.arch_outline(8, 612, 0, 186, 250))
    inner_m = ak.m_poly(S, gl.arch_outline(86, 534, 36, 186, 250))
    frame = ak.m_sub(outer_m, inner_m)
    order2 = ak.m_sub(frame, ak.m_poly(S, gl.arch_outline(72, 548, 27, 186, 250)))   # outer archivolt band
    # lit from above-centre, darkening toward the springers; warm near the inner glass edge
    def fn(x, y):
        d = abs(x - 310) / 310.0
        return 0.26 + 0.56 * (1.0 - y / 250.0) + 0.22 * (1.0 - d) - 0.10 * d + 0.10 * math.exp(-((y - 150) / 70.0) ** 2) * (1.0 - d)
    shade_flat(im, frame, R, fn, seed=121, noise=0.07, dither=0.45)
    # the outer order is slightly darker/recessed
    shade_flat(im, order2, R, lambda x, y: fn(x, y) - 0.14, seed=122, noise=0.05, dither=0.4)
    # crisp edge highlights: top-left faces lit, bottom-right faces dark
    tl = ak.m_and(frame, ak.m_sub(outer_m, ak.m_shift(outer_m, 2, 2)))
    ak.fill(im, tl, R[8])
    br = ak.m_and(frame, ak.m_sub(outer_m, ak.m_shift(outer_m, -1, -1)))
    ak.fill(im, br, pal.STONE[1])
    # inner edge next to the opening: stone lip lit by the window above, cool/amber mix
    ring_ = ak.m_and(frame, ak.m_sub(frame, ak.m_shift(frame, 2, 2)))
    inner_lip = ak.m_and(ring_, ak.m_grow(inner_m, 2))
    pk = im.load()
    bb = inner_lip.getbbox()
    if bb:
        mp = inner_lip.load()
        for y in range(bb[1], bb[3]):
            for x in range(bb[0], bb[2]):
                if mp[x, y]:
                    p = pk[x, y]
                    warm = clamp(1.0 - abs(x - 310) / 230.0)
                    pk[x, y] = (*mix(p, mix(ak.rgb(pal.STONE_LIT[8]), ak.rgb(pal.GOLD[8]), warm * 0.55), 0.55), 255)
    # shadow line on the inner lip's opposite side
    sh = ak.m_and(frame, ak.m_sub(frame, ak.m_shift(inner_m, 3, 3)))
    sh = ak.m_and(sh, ak.m_grow(inner_m, 4))
    ak.fill(im, ak.m_sub(sh, ak.m_grow(inner_m, 2)), pal.STONE[2])
    # vertical moulding grooves on the legs
    for gx in (30, 44, 58, 562, 576, 590):
        ak.fill(im, ak.m_and(ak.m_rect(S, gx, 186, gx + 1, 250), frame), pal.STONE[2] if gx < 310 else R[6])
    # imposts / springer blocks with gold bosses
    for x0, x1 in ((8, 86), (534, 612)):
        imp = ak.m_rect(S, x0, 180, x1, 192)
        shade_flat(im, imp, R, lambda x, y: 0.78 - 0.40 * ((y - 180) / 12.0), seed=124)
        ak.fill(im, ak.m_rect(S, x0, 180, x1, 182), R[8])
        gold_boss(im, (x0 + x1) / 2.0, 200, 9.0)
    # crockets: curled leaves along the outer curve (skip the very apex to leave room for the finial)
    left_arc = gl.arch_outline(8, 612, 0, 186, None, n=18)   # apex -> left springer ... right springer
    pts = left_arc
    step = max(1, len(pts) // 22)
    for i in range(2, len(pts) - 2, 2):
        px_, py_ = pts[i]
        if abs(px_ - 310) < 30:
            continue
        # outward normal: away from the arch centre (310, 186) blended with up
        vx, vy = px_ - 310.0, py_ - 120.0
        ln = math.hypot(vx, vy) or 1.0
        ox, oy = vx / ln, vy / ln
        bx, by = px_ + ox * 5.5, py_ + oy * 5.5
        m = ak.m_ellipse(S, bx, by, 6.0, 5.0)
        shade_cyl(im, m, R, bx - 1.5, 6.0, seed=125 + i, lo=0.22, hi=0.95, bounce=0.12)
        # curl hole
        ak.fill(im, ak.m_and(ak.m_ellipse(S, bx + ox * 1.2, by + oy * 1.2, 2.2, 2.0), m), pal.STONE[2])
    # apex finial: gold Ember Crown over a painted keystone
    key = ak.m_poly(S, [(310, 0), (332, 22), (322, 44), (298, 44), (288, 22)])
    shade_flat(im, key, R, lambda x, y: 0.72 - 0.012 * y + 0.10 * (1 - abs(x - 310) / 24.0), seed=126)
    em.draw_ember_crown(im, 310, 40, 40, ring=False, star=True)
    gold_boss(im, 310, 56, 4.0, diamond=True)
    # gentle grime toward the bottom
    am_ = ak.alpha_mask(im).load()
    pk = im.load()
    for y in range(210, 250):
        for x in range(W):
            if am_[x, y] and hashf(x // 4, y // 4, 131) > 0.35:
                pk[x, y] = (*mix(pk[x, y], ak.rgb(pal.STONE[0]), 0.20 + (y - 210) / 220.0), 255)
    ak.outline(im, pal.INK)
    return im
