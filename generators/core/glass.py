"""Stained-glass generation for CathedralRPG (leaded mosaic + stone tracery).

Produces:
  main window composite 404x500   (glass + pointed-arch tracery + rose)
  window_frame_gothic   404x500   (tracery only, openings transparent)
  stained_glass_radial  200x200   (standalone rose medallion)
  stained_glass_lancet  104x300   (standalone lancet pane)
  stained_glass_side    116x312   (composite side lancet window)
"""
from __future__ import annotations

import math

import artkit as ak
import emblems as em
import palette as pal
from artkit import clamp, hashf, mix

LEAD = (10, 9, 16)
LEAD_HI = (44, 38, 54)


# ----------------------------------------------------------------------------
# geometry helpers
# ----------------------------------------------------------------------------
def arch_outline(x0, x1, apex_y, spring_y, bottom_y=None, n=14):
    """Closed polygon of a pointed gothic arch (two circle arcs + straight legs)."""
    half = (x1 - x0) / 2.0
    cx = (x0 + x1) / 2.0
    rise = spring_y - apex_y
    d = (3 * half * half + rise * rise) / (2 * rise)
    R = math.hypot(half, d)
    yc = apex_y + d
    th1 = math.atan2(apex_y - yc, cx - x1)
    th2 = math.atan2(spring_y - yc, x0 - x1)
    left = [(x1 + R * math.cos(th1 + (th2 - th1) * i / n), yc + R * math.sin(th1 + (th2 - th1) * i / n)) for i in range(n + 1)]
    # left[0] = apex, left[-1] = left springing
    pts = []
    if bottom_y is not None:
        pts += [(x0, bottom_y), (x0, spring_y)]
    pts += list(reversed(left))
    pts += [(2 * cx - px_, py_) for px_, py_ in left[1:]]
    if bottom_y is not None:
        pts += [(x1, spring_y), (x1, bottom_y)]
    return pts


def arch_line(x0, x1, apex_y, spring_y, n=14):
    pts = arch_outline(x0, x1, apex_y, spring_y, bottom_y=None, n=n)
    return pts


def annulus(size, cx, cy, r_in, r_out):
    return ak.m_sub(ak.m_ellipse(size, cx, cy, r_out, r_out), ak.m_ellipse(size, cx, cy, r_in, r_in))


def polar(cx, cy, r, ang_deg):
    a = math.radians(ang_deg)
    return (cx + math.cos(a) * r, cy + math.sin(a) * r)


def radial_lines(size, cx, cy, r0, r1, angles, width):
    segs = []
    for a in angles:
        segs.append([polar(cx, cy, r0, a), polar(cx, cy, r1, a)])
    return ak.m_lines(size, segs, width)


# ----------------------------------------------------------------------------
# rose glass (polar mosaic). Radii are fractions of R.
# ----------------------------------------------------------------------------
R_HUB, R_PET, R_A = 0.205, 0.605, 0.80


def rose_glass_pixel(x, y, cx, cy, R):
    dx = x + 0.5 - cx
    dy = y + 0.5 - cy
    dist = math.hypot(dx, dy)
    rn = dist / R
    if rn >= 1.0:
        return None
    th = math.degrees(math.atan2(dy, dx)) % 360.0
    if rn < R_HUB:
        f = 1.0 - rn / R_HUB
        c = mix(pal.AMBER[6], "#fffbe8", clamp(0.20 + f * 1.0))
        a = ((th + 22.5) % 45.0) - 22.5
        if rn > 0.075 and abs(a) < 3.6:
            c = mix(c, pal.GOLD[4], 0.72)
        return c
    if rn < R_PET:
        fr = (rn - R_HUB) / (R_PET - R_HUB)
        sector = th / 30.0
        k = int(sector) % 12
        local = sector - int(sector) - 0.5
        halfw = 0.455 * (math.sin(math.pi * clamp(fr * 0.90 + 0.05)) ** 0.65)
        if abs(local) > halfw - 0.050 or fr < 0.025 or fr > 0.965:
            return LEAD
        hl = 1.0 - abs(local) / max(halfw, 1e-3)
        if k % 2 == 0:
            c = mix(pal.AMBER[4], pal.GOLD[8], clamp(0.18 + 0.52 * hl + 0.32 * (1.0 - fr)))
            if abs(local) < 0.040:
                c = mix(c, "#fff6d8", 0.55)
            if abs(abs(local) - halfw * 0.62) < 0.030:
                c = mix(c, pal.AMBER[2], 0.45)
        else:
            c = mix(pal.BURG[3], pal.BURG[8], clamp(0.16 + 0.55 * hl + 0.34 * (1.0 - fr)))
            if abs(local) < 0.040:
                c = mix(c, pal.BURG[9], 0.62)
            if abs(abs(local) - halfw * 0.62) < 0.030:
                c = mix(c, pal.BURG[2], 0.5)
        return c
    if rn < R_A:
        seg = th / 15.0
        k = int(seg) % 24
        local = seg - int(seg) - 0.5
        fr = (rn - R_PET) / (R_A - R_PET)
        if abs(local) > 0.41 or fr < 0.07 or fr > 0.93:
            return LEAD
        if k % 2 == 0:
            return mix(pal.CYAN[4], pal.CYAN[8], clamp(0.34 + 0.55 * (1.0 - fr)))
        return mix(pal.GOLD[4], pal.GOLD[8], clamp(0.30 + 0.55 * (1.0 - fr)))
    seg = (th + 7.5) / 15.0
    k = int(seg) % 24
    local = seg - int(seg) - 0.5
    fr = (rn - R_A) / (1.0 - R_A)
    if abs(local) > 0.41 or fr < 0.10:
        return LEAD
    if k % 2 == 0:
        return mix(pal.BURG[4], pal.BURG[8], clamp(0.58 - 0.36 * fr))
    return mix(pal.AMBER[4], pal.GOLD[7], clamp(0.58 - 0.36 * fr))


# ----------------------------------------------------------------------------
# voronoi leaded mosaic
# ----------------------------------------------------------------------------
def paint_voronoi(im, region, cell, seed, seed_color_fn, lead=1.7, bright_fn=None, skip_fn=None):
    W, H = im.size
    nx = W // cell + 3
    ny = H // cell + 3
    seeds = {}
    for gy in range(ny):
        for gx in range(nx):
            bx = (gx - 1) * cell + cell * 0.5
            by = (gy - 1) * cell + cell * 0.5
            seeds[(gx, gy)] = (bx + (hashf(gx, gy, seed) - 0.5) * cell * 0.74,
                               by + (hashf(gx, gy, seed + 7) - 0.5) * cell * 0.74)
    colors = {key: seed_color_fn(*pos) for key, pos in seeds.items()}
    bbox = region.getbbox()
    if not bbox:
        return
    rp = region.load()
    px = im.load()
    for y in range(bbox[1], bbox[3]):
        gy = int((y + 0.5) // cell) + 1
        for x in range(bbox[0], bbox[2]):
            if not rp[x, y]:
                continue
            if skip_fn is not None and skip_fn(x, y):
                continue
            gx = int((x + 0.5) // cell) + 1
            d1 = d2 = 1e12
            k1 = None
            for j in range(gy - 1, gy + 2):
                for i in range(gx - 1, gx + 2):
                    sp = seeds.get((i, j))
                    if sp is None:
                        continue
                    dd = (sp[0] - x - 0.5) ** 2 + (sp[1] - y - 0.5) ** 2
                    if dd < d1:
                        d2 = d1
                        d1 = dd
                        k1 = (i, j)
                    elif dd < d2:
                        d2 = dd
            if k1 is None:
                continue
            dist1 = math.sqrt(d1)
            dist2 = math.sqrt(d2)
            if dist2 - dist1 < lead:
                px[x, y] = LEAD + (255,)
                continue
            c = colors[k1]
            if bright_fn is not None:
                c = bright_fn(c, x, y, dist1)
            px[x, y] = (c[0], c[1], c[2], 255)


def apply_glow_bright(c, x, y, dist1, centers, base=0.86, gain=0.55):
    """Mottled glass luminance: brighter near luminous centres, darker in corners."""
    glow = 0.0
    for gx, gy, sig, wt in centers:
        glow += wt * math.exp(-(((x - gx) ** 2 + (y - gy) ** 2) / (2.0 * sig * sig)))
    mott = (hashf(x, y, 91) - 0.5) * 0.16 + (hashf(x // 2, y // 2, 5) - 0.5) * 0.10
    f = base + gain * glow + mott
    if f >= 1.0:
        return mix(c, "#fff3d6", clamp((f - 1.0) * 1.25))
    return mix(c, "#0b0a12", clamp((1.0 - f) * 0.95))


# ----------------------------------------------------------------------------
# main window
# ----------------------------------------------------------------------------
MAIN_W, MAIN_H = 404, 500
ROSE_C = (202, 142)
ROSE_R = 104.0
INTERIOR = (22, 382, 30, 200, 478)   # x0, x1, apex_y, spring_y, bottom_y

STAR_SPOTS = [(52, 56, 9), (352, 56, 9), (30, 140, 7), (374, 140, 7), (84, 222, 8), (320, 222, 8), (202, 258, 0), (150, 44, 6), (254, 44, 6)]


def _main_glass_colors():
    W, H = MAIN_W, MAIN_H
    rcx, rcy = ROSE_C
    R = ROSE_R
    diamond_y = [292, 342, 392, 438, 474]
    bays = [(22, 136, 79.0), (148, 256, 202.0), (268, 382, 325.0)]
    star_seeds = [(sx, sy, sr) for sx, sy, sr in STAR_SPOTS if sr > 0 and math.hypot(sx - rcx, sy - rcy) > R + 6]

    def seed_color(sx, sy):
        h = hashf(int(sx), int(sy), 44)
        if sy < 240:
            # spandrels: deep blue / cyan field with lighter mottled cells
            palette = [pal.GLASS_BLUE[2], pal.GLASS_BLUE[3], pal.CYAN[3], pal.GLASS_BLUE[4], pal.CYAN[4], pal.GLASS_BLUE[2], pal.PLUM[2]]
            c = palette[int(h * len(palette)) % len(palette)]
            for stx, sty, sr in star_seeds:
                if abs(sx - stx) + abs(sy - sty) < sr + 6:
                    return mix(pal.GOLD[5], pal.GOLD[8], clamp(0.2 + h * 0.7))
            return c
        # lancet bays
        bay = 0 if sx < 142 else (1 if sx < 262 else 2)
        bx0, bx1, bcx = bays[bay]
        # central diamond column (gold + ivory alternation, ruby border)
        for i, dy in enumerate(diamond_y):
            dd = abs(sx - bcx) + abs(sy - dy) * 0.85
            if dd < 13.5:
                if i % 2 == 0:
                    return mix(pal.GOLD[6], pal.GOLD[9], 0.25 + h * 0.6)
                return mix(pal.IVORY[6], pal.IVORY[9], 0.2 + h * 0.6)
            if dd < 19.0:
                return mix(pal.BURG[3], pal.BURG[6], 0.2 + h * 0.5)
        # side fields: vertical bands per bay (cool at top -> plum -> amber/gold at bottom)
        band = sy / H
        side = (sx - bcx) / max(1.0, (bx1 - bx0) * 0.5)  # -1..1
        if band < 0.52:
            pal_ = [pal.GLASS_BLUE[3], pal.CYAN[3], pal.GLASS_BLUE[4], pal.CYAN[4], pal.BLUE[3], pal.PLUM[2]]
            if bay == 1:
                pal_ = [pal.GLASS_BLUE[3], pal.CYAN[4], pal.BLUE[4], pal.PLUM[3], pal.CYAN[3], pal.GLASS_BLUE[4]]
            return pal_[int(h * len(pal_)) % len(pal_)]
        if band < 0.70:
            pal_ = [pal.PLUM[2], pal.PLUM[3], pal.BURG[3], pal.BURG[4], pal.BLUE[3], pal.PLUM[4], pal.BURG[2]]
            return pal_[int(h * len(pal_)) % len(pal_)]
        if band < 0.86:
            pal_ = [pal.BURG[4], pal.RED[4], pal.AMBER[3], pal.BURG[5], pal.AMBER[4], pal.PLUM[3]]
            if bay == 1:
                pal_ = [pal.AMBER[4], pal.GOLD[4], pal.BURG[4], pal.AMBER[5], pal.RED[4], pal.AMBER[3]]
            return pal_[int(h * len(pal_)) % len(pal_)]
        pal_ = [pal.AMBER[4], pal.GOLD[5], pal.AMBER[5], pal.GOLD[6], pal.RUST[5], pal.AMBER[3]]
        return pal_[int(h * len(pal_)) % len(pal_)]

    return seed_color, (rcx, rcy, R)


def paint_main_glass(im):
    """Paint the full glass field (inside the arch) onto im."""
    W, H = im.size
    size = im.size
    x0, x1, apex, spring, bottom = INTERIOR
    interior = ak.m_poly(size, arch_outline(x0, x1, apex, spring, bottom))
    rcx, rcy = ROSE_C
    R = ROSE_R
    seed_color, _ = _main_glass_colors()

    # 1. voronoi mosaic outside the rose
    def skip(x, y):
        return math.hypot(x + 0.5 - rcx, y + 0.5 - rcy) < R

    centers = [(rcx, rcy, 150.0, 1.0), (202, 400, 140.0, 0.35), (202, 40, 90.0, 0.35)]

    def bright(c, x, y, d1):
        return apply_glow_bright(c, x, y, d1, centers, base=0.88, gain=0.50)

    paint_voronoi(im, interior, 17, 1234, seed_color, lead=1.8, bright_fn=bright, skip_fn=skip)

    # 2. rose polar mosaic
    rp = ak.alpha_mask(im).load()
    px = im.load()
    y0 = max(0, int(rcy - R - 1))
    y1 = min(H, int(rcy + R + 2))
    x0p = max(0, int(rcx - R - 1))
    x1p = min(W, int(rcx + R + 2))
    for y in range(y0, y1):
        for x in range(x0p, x1p):
            c = rose_glass_pixel(x, y, rcx, rcy, R)
            if c is None:
                continue
            # overall glow: brighter toward the rose centre and slightly upper-left
            d = math.hypot(x + 0.5 - rcx, y + 0.5 - rcy) / R
            if c != LEAD:
                lumf = 0.95 + 0.30 * (1.0 - d) + (hashf(x, y, 31) - 0.5) * 0.10
                if lumf >= 1.0:
                    c = mix(c, "#fff6dc", clamp((lumf - 1.0) * 1.1))
                else:
                    c = mix(c, "#0d0b12", clamp((1.0 - lumf) * 0.8))
            px[x, y] = (c[0], c[1], c[2], 255)

    # 3. crisp four-point gold stars in the spandrels
    for sx, sy, sr in STAR_SPOTS:
        if sr <= 0 or math.hypot(sx - rcx, sy - rcy) <= R + 8:
            continue
        pts = em.star_points(sx, sy, sr, sr * 0.30, 4)
        ak.fill(im, ak.m_poly(size, pts), pal.GOLD[8])
        core = em.star_points(sx, sy, sr * 0.52, sr * 0.16, 4)
        ak.fill(im, ak.m_poly(size, core), "#fff6d4")
        for dx, dy in ((sr + 3, 0), (-sr - 3, 0), (0, sr + 3), (0, -sr - 3)):
            ak.put(im, sx + dx, sy + dy, pal.GOLD[6])
    # 4. sparkle pixels (glass shine)
    for sx, sy in ((168, 126), (172, 122), (236, 118), (178, 176), (230, 170), (84, 300), (330, 318), (202, 300), (110, 430), (292, 440)):
        if 0 <= sx < W and 0 <= sy < H and rp[sx, sy]:
            ak.put(im, sx, sy, "#fffbe9")
    return interior


def main_tracery_mask(size):
    W, H = size
    fo = ak.m_poly(size, arch_outline(6, 398, 8, 198, 496))
    fi = ak.m_poly(size, arch_outline(22, 382, 30, 200, 478))
    frame = ak.m_sub(fo, fi)
    mull = ak.m_or(ak.m_rect(size, 136, 250, 148, 478), ak.m_rect(size, 256, 250, 268, 478))
    transom = ak.m_rect(size, 22, 238, 382, 250)
    cusps = ak.blank_mask(size)
    for bx0, bx1 in ((22, 136), (148, 256), (268, 382)):
        outer = ak.m_poly(size, arch_outline(bx0 + 2, bx1 - 2, 192, 240, 252))
        inner = ak.m_poly(size, arch_outline(bx0 + 9, bx1 - 9, 206, 240, 252))
        cusps = ak.m_or(cusps, ak.m_sub(outer, inner))
    rcx, rcy = ROSE_C
    rose = ak.m_or(annulus(size, rcx, rcy, 93, 104), annulus(size, rcx, rcy, 60, 68), annulus(size, rcx, rcy, 19.5, 27))
    inner_spokes = radial_lines(size, rcx, rcy, 26, 61, [k * 30.0 for k in range(12)], 5)
    outer_spokes = radial_lines(size, rcx, rcy, 67, 94, [15.0 + k * 30.0 for k in range(12)], 5)
    rose = ak.m_or(rose, inner_spokes, outer_spokes)
    return ak.m_or(frame, mull, transom, cusps, rose), fo


def paint_tracery(im, tracery, outer_arch_mask, glass_mask=None):
    size = im.size
    W, H = size
    rcx, rcy = ROSE_C
    # stone body: cool blue-grey with top light and warm bounce from the glass
    ak.shade(im, tracery, pal.STONE_LIT,
             fn=lambda x, y, t: 0.06 + 0.34 * (1.0 - abs(x - W / 2) / (W / 2)) + 0.26 * (1.0 - y / H) + 0.30 * math.exp(-(((x - rcx) ** 2 + (y - rcy) ** 2) / (2 * 150.0 ** 2))) + (hashf(x, y, 77) - 0.5) * 0.10,
             dither=0.55, lo=0.0, hi=1.0, clamp_t=False)
    # bevel: top-left edges lit, bottom-right edges darkened
    tl = ak.m_and(ak.m_sub(tracery, ak.m_shift(tracery, 1, 1)), tracery)
    ak.fill(im, tl, pal.STONE_LIT[8])
    br = ak.m_and(ak.m_sub(tracery, ak.m_shift(tracery, -1, -1)), tracery)
    ak.fill(im, br, pal.STONE[2])
    # inner rim facing the glass: tinted by glass glow (warm near the rose, cool lower)
    rim_in = ak.m_and(ak.m_sub(tracery, ak.m_shift(tracery, 2, 0)), tracery)
    rim_in2 = ak.m_and(ak.m_sub(tracery, ak.m_shift(tracery, -2, 0)), tracery)
    for m in (rim_in, rim_in2):
        if glass_mask is not None:
            m = ak.m_and(m, ak.m_grow(glass_mask, 4))
        px = im.load()
        bbox = m.getbbox()
        if not bbox:
            continue
        mp = m.load()
        for y in range(bbox[1], bbox[3]):
            for x in range(bbox[0], bbox[2]):
                if not mp[x, y]:
                    continue
                p = px[x, y]
                if p[3] == 0:
                    continue
                dr = math.hypot(x - rcx, y - rcy)
                warm = clamp(1.0 - (dr - 90.0) / 170.0)
                tintc = mix(pal.CYAN[6], pal.GOLD[8], warm)
                px[x, y] = mix(p, tintc, 0.42) + (255,)
    # gold inlay bosses on the rose rings (antique gold accents)
    for k in range(12):
        a = k * 30.0
        bx, by = polar(rcx, rcy, 64.0, a)
        dia = ak.m_poly(size, [(bx, by - 3.4), (bx + 3.0, by), (bx, by + 3.4), (bx - 3.0, by)])
        ak.fill(im, dia, pal.GOLD[7])
        ak.put(im, bx - 1, by - 1, pal.GOLD[9])
        ak.put(im, bx, by + 1, pal.GOLD[3])
    for k in range(4):
        a = 45.0 + k * 90.0
        bx, by = polar(rcx, rcy, 98.5, a)
        ak.fill(im, ak.m_ellipse(size, bx, by, 3.0, 3.0), pal.GOLD[4])
        ak.fill(im, ak.m_ellipse(size, bx - 0.5, by - 0.6, 1.8, 1.8), pal.GOLD[8])
    # keystone diamond at the apex
    kx, ky = (W / 2), 22
    ks = ak.m_poly(size, [(kx, ky - 13), (kx + 11, ky), (kx, ky + 15), (kx - 11, ky)])
    ak.fill(im, ks, pal.GOLD[5])
    ak.fill(im, ak.m_poly(size, [(kx, ky - 9), (kx + 7, ky), (kx, ky + 11), (kx - 7, ky)]), pal.GOLD[7])
    ak.fill(im, ak.m_ellipse(size, kx, ky, 3.2, 3.2), pal.BURG[6])
    ak.put(im, kx - 1, ky - 2, "#ffe6d6")


def build_main_window(with_glass=True, with_frame=True, outline=True):
    size = (MAIN_W, MAIN_H)
    im = ak.new_rgba(*size)
    glass_mask = None
    if with_glass:
        interior = paint_main_glass(im)
        tracery, outer = main_tracery_mask(size)
        glass_mask = ak.m_sub(interior, tracery)
        # luminous add pass on the glass only
        ak.glow(im, ROSE_C[0], ROSE_C[1], 120, 120, "#ffd27a", strength=0.16, power=2.0, mode="add", only_mask=glass_mask, levels=5)
    else:
        tracery, outer = main_tracery_mask(size)
    if with_frame:
        paint_tracery(im, tracery, outer, glass_mask)
    if outline:
        ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# standalone rose medallion
# ----------------------------------------------------------------------------
def build_radial(size=200):
    S = (size, size)
    im = ak.new_rgba(*S)
    cx = cy = size / 2.0
    R = size * 0.45            # glass radius
    px = im.load()
    rp = ak.m_ellipse(S, cx, cy, R + 1, R + 1).load()
    for y in range(size):
        for x in range(size):
            if not rp[x, y]:
                continue
            c = rose_glass_pixel(x, y, cx, cy, R)
            if c is None:
                continue
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / R
            if c != LEAD:
                lumf = 0.99 + 0.26 * (1.0 - d) + (hashf(x, y, 31) - 0.5) * 0.10
                if lumf >= 1.0:
                    c = mix(c, "#fff6dc", clamp((lumf - 1.0) * 1.1))
                else:
                    c = mix(c, "#0d0b12", clamp((1.0 - lumf) * 0.8))
            px[x, y] = (c[0], c[1], c[2], 255)
    # stone ring with gold rivets
    ring = annulus(S, cx, cy, R, R + 8.5)
    ak.shade(im, ring, pal.GOLD, p0=(cx - R, cy - R), p1=(cx + R, cy + R), dither=0.35, lo=0.12, hi=0.82)
    hi = ak.m_and(ak.m_sub(ring, ak.m_shift(ring, 1, 2)), ring)
    ak.fill(im, hi, pal.GOLD[9])
    ak.fill(im, ak.m_and(ak.m_sub(ring, ak.m_shift(ring, -1, -2)), ring), pal.GOLD[2])
    for k in range(12):
        bx, by = polar(cx, cy, R + 4.2, k * 30.0 + 15.0)
        ak.fill(im, ak.m_ellipse(S, bx, by, 2.6, 2.6), pal.GOLD[3])
        ak.fill(im, ak.m_ellipse(S, bx - 0.5, by - 0.6, 1.6, 1.6), pal.GOLD[9])
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# generic lancet glass pane (voronoi mosaic with a central diamond column)
# ----------------------------------------------------------------------------
def paint_lancet_glass(im, bounds, cell, seed, diamond_ys, bay_cx, ember_diamond=True):
    """bounds = (x0, x1, apex_y, spring_y, bottom_y)."""
    size = im.size
    x0, x1, apex, spring, bottom = bounds
    region = ak.m_poly(size, arch_outline(x0, x1, apex, spring, bottom))
    H = size[1]
    palette_top = [pal.GLASS_BLUE[3], pal.CYAN[3], pal.GLASS_BLUE[4], pal.CYAN[4], pal.BLUE[3], pal.PLUM[2], pal.CYAN[5]]
    palette_mid = [pal.PLUM[2], pal.PLUM[3], pal.BURG[3], pal.BLUE[3], pal.PLUM[4], pal.BURG[4]]
    palette_low = [pal.BURG[4], pal.AMBER[3], pal.RED[4], pal.AMBER[4], pal.BURG[5], pal.RUST[5]]
    palette_bot = [pal.AMBER[4], pal.GOLD[5], pal.AMBER[5], pal.GOLD[6], pal.RUST[5], pal.AMBER[6]]

    def seed_color(sx, sy):
        h = hashf(int(sx), int(sy), seed)
        frac = (sy - apex) / max(1.0, (bottom - apex))
        for i, dy in enumerate(diamond_ys):
            dd = abs(sx - bay_cx) + abs(sy - dy) * 0.85
            if dd < 11.0:
                if ember_diamond and i == 1:
                    return mix(pal.GOLD[6], "#fff1c4", 0.3 + h * 0.5)
                return mix(pal.GOLD[6], pal.GOLD[9], 0.25 + h * 0.55) if i % 2 == 0 else mix(pal.IVORY[6], pal.IVORY[9], 0.2 + h * 0.55)
            if dd < 15.5:
                return mix(pal.BURG[3], pal.BURG[6], 0.2 + h * 0.5)
        if frac < 0.38:
            p = palette_top
        elif frac < 0.60:
            p = palette_mid
        elif frac < 0.82:
            p = palette_low
        else:
            p = palette_bot
        return p[int(h * len(p)) % len(p)]

    centers = [(bay_cx, apex + (spring - apex) * 0.9, 60.0, 0.8), (bay_cx, bottom - 40, 60.0, 0.45), (bay_cx, H * 0.5, H * 0.45, 0.35)]

    def bright(c, x, y, d1):
        return apply_glow_bright(c, x, y, d1, centers, base=0.90, gain=0.42)

    paint_voronoi(im, region, cell, seed, seed_color, lead=1.6, bright_fn=bright)
    # faint sparkle pixels
    rp = ak.alpha_mask(im).load()
    n = 0
    for y in range(apex, bottom, 7):
        for x in range(x0, x1, 5):
            if 0 <= x < size[0] and rp[x, y] and hashf(x, y, seed + 3) > 0.965 and n < 16:
                ak.put(im, x, y, "#fffbe9")
                n += 1
    return region


def stone_frame(layer, outer_poly, inner_poly, p0, p1, gold_bosses=False):
    size = layer.size
    outer = ak.m_poly(size, outer_poly)
    inner = ak.m_poly(size, inner_poly)
    frame = ak.m_sub(outer, inner)
    h = size[1]
    ak.shade(layer, frame, pal.STONE_LIT,
             fn=lambda x, y, t: 0.10 + 0.30 * (1.0 - y / h) + 0.26 * (1.0 - abs(x - size[0] / 2) / (size[0] / 2)) + (hashf(x, y, 19) - 0.5) * 0.10,
             dither=0.5, lo=0.0, hi=0.95, clamp_t=False)
    tl = ak.m_and(ak.m_sub(frame, ak.m_shift(frame, 1, 1)), frame)
    ak.fill(layer, tl, pal.STONE_LIT[8])
    br = ak.m_and(ak.m_sub(frame, ak.m_shift(frame, -1, -1)), frame)
    ak.fill(layer, br, pal.STONE[2])
    # warm inner rim near the glass
    rim = ak.m_and(frame, ak.m_grow(inner, 3))
    rim = ak.m_sub(rim, ak.m_grow(ak.m_sub(outer, frame), 0))
    ak.fill(layer, ak.m_and(rim, inner), pal.STONE_LIT[6])
    return outer, frame


def build_lancet(with_glass=True):
    S = (104, 300)
    im = ak.new_rgba(*S)
    if with_glass:
        region = paint_lancet_glass(im, (4, 100, 6, 62, 296), 13, 4321, [128, 170, 212, 252], 52.0)
        glass_mask = ak.alpha_mask(im)
        ak.glow(im, 52, 120, 70, 120, "#ffd27a", strength=0.12, power=2.0, mode="add", only_mask=glass_mask, levels=4)
    ak.outline(im, pal.INK)
    return im


def build_side_window():
    S = (116, 312)
    im = ak.new_rgba(*S)
    # glass first
    region = paint_lancet_glass(im, (16, 100, 22, 122, 294), 12, 777, [186, 224, 262], 58.0)
    glass_mask = ak.alpha_mask(im)
    ak.glow(im, 58, 110, 70, 130, "#ffd27a", strength=0.12, power=2.0, mode="add", only_mask=glass_mask, levels=4)
    # stone frame + transom + sill
    outer_poly = arch_outline(5, 111, 8, 120, 302)
    inner_poly = arch_outline(16, 100, 22, 122, 294)
    outer = ak.m_poly(S, outer_poly)
    inner = ak.m_poly(S, inner_poly)
    frame = ak.m_sub(outer, inner)
    transom = ak.m_and(ak.m_rect(S, 14, 148, 102, 158), ak.m_not(inner))
    mull = ak.m_and(ak.m_rect(S, 55, 158, 61, 294), ak.m_not(inner))
    tracery = ak.m_or(frame, transom, mull)
    W, H = S
    ak.shade(im, tracery, pal.STONE_LIT,
             fn=lambda x, y, t: 0.08 + 0.34 * (1.0 - y / H) + 0.24 * (1.0 - abs(x - W / 2) / (W / 2)) + (hashf(x, y, 23) - 0.5) * 0.10,
             dither=0.5, lo=0.0, hi=0.92, clamp_t=False)
    tl = ak.m_and(ak.m_sub(tracery, ak.m_shift(tracery, 1, 1)), tracery)
    ak.fill(im, tl, pal.STONE_LIT[8])
    br = ak.m_and(ak.m_sub(tracery, ak.m_shift(tracery, -1, -1)), tracery)
    ak.fill(im, br, pal.STONE[2])
    # glass glow tint on the inner rim
    gm = ak.m_sub(glass_mask, tracery)
    rim = ak.m_and(tracery, ak.m_grow(gm, 2))
    px = im.load()
    bbox = rim.getbbox()
    if bbox:
        mp = rim.load()
        for y in range(bbox[1], bbox[3]):
            for x in range(bbox[0], bbox[2]):
                if mp[x, y]:
                    p = px[x, y]
                    if p[3]:
                        px[x, y] = mix(p, mix(pal.CYAN[7], pal.GOLD[8], clamp(1.0 - y / H)), 0.45) + (255,)
    # sill
    sill = ak.m_rect(S, 1, 296, 114, 309)
    ak.shade(im, sill, pal.STONE_LIT, p0=(6, 300), p1=(110, 310), dither=0.35, lo=0.15, hi=0.85)
    ak.fill(im, ak.m_and(sill, ak.m_rect(S, 0, 296, 116, 299)), pal.STONE_LIT[8])
    ak.fill(im, ak.m_and(sill, ak.m_rect(S, 0, 306, 116, 309)), pal.STONE[2])
    # gold boss at the transom centre
    ak.fill(im, ak.m_ellipse(S, 58, 153, 4.2, 4.2), pal.GOLD[4])
    ak.fill(im, ak.m_ellipse(S, 57.5, 152.5, 2.8, 2.8), pal.GOLD[8])
    ak.put(im, 57, 151, pal.GOLD[9])
    ak.outline(im, pal.INK)
    return im



def build_window_frame():
    """Tracery-only overlay (openings transparent) for the great window."""
    size = (MAIN_W, MAIN_H)
    im = ak.new_rgba(*size)
    tracery, outer = main_tracery_mask(size)
    paint_tracery(im, tracery, outer, None)
    ak.outline(im, pal.INK)
    return im


if __name__ == "__main__":
    out = ak.save(build_main_window(), "debug_window.png")
    print("wrote", out)
