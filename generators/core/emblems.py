"""Shared original iconography for CathedralRPG.

The faith's original emblem is the "Ember Crown": a small three-peaked crown
band from which rises a three-tongued flame, crowned by a four-point star,
often set inside a pointed vesica ring with rays.  It is used on banners, the
altar parament, the stained-glass rose, the standing idol and UI icons.
"""
from __future__ import annotations

import math

import artkit as ak
import palette as pal
from artkit import mix, rgb


def flame_points(cx, base_y, h, w, lean=0.0):
    """Teardrop flame outline, base at (cx, base_y), tip at base_y - h."""
    pts_n = [
        (0.0, 0.0), (0.72, -0.08), (1.0, -0.28), (0.86, -0.48), (0.52, -0.66),
        (0.20 + lean * 0.5, -0.86), (lean, -1.0),
        (-0.20 + lean * 0.5, -0.84), (-0.52, -0.64), (-0.84, -0.46), (-1.0, -0.27), (-0.72, -0.08),
    ]
    return [(cx + px * w, base_y + py * h) for px, py in pts_n]


def draw_flame(im, cx, base_y, h, w=None, ramp=pal.FLAME, outline_col=None, levels=3):
    """Layered pixel flame. Levels: 3 = outer + mid + pale core."""
    if w is None:
        w = h * 0.46
    size = im.size
    outer = ak.m_poly(size, flame_points(cx, base_y, h, w))

    def outer_t(x, y, t):
        lateral = 1.0 - abs((x + 0.5) - cx) / (w * 1.3)
        vertical = 1.0 - max(0.0, (base_y - (y + 0.5)) / h)
        return 0.52 * lateral + 0.48 * vertical - 0.06

    # outer: dark tips and rim, warmer body
    ak.shade(im, outer, ramp, fn=outer_t, lo=0.04, hi=0.68, dither=0.5, clamp_t=False)
    if levels >= 2:
        mid = ak.m_poly(size, flame_points(cx, base_y - h * 0.03, h * 0.66, w * 0.60, lean=0.05))
        ak.shade(im, mid, ramp, fn=lambda x, y, t: 0.45 * (1.0 - abs((x + 0.5) - cx) / (w * 0.85)) + 0.30 + 0.25 * (1.0 - max(0.0, (base_y - y) / h)), lo=0.25, hi=0.92, dither=0.4, clamp_t=False)
    if levels >= 3:
        core = ak.m_poly(size, flame_points(cx, base_y - h * 0.05, h * 0.36, w * 0.30, lean=0.08))
        ak.fill(im, core, ramp[len(ramp) - 2])
        core2 = ak.m_poly(size, flame_points(cx, base_y - h * 0.07, h * 0.20, w * 0.16))
        ak.fill(im, core2, ramp[len(ramp) - 1])
    if outline_col is not None:
        ring = ak.m_outline(outer, diag=True)
        ak.fill(im, ring, outline_col, only_empty=True)
    return outer


def star_points(cx, cy, R, r, points=4, rot=-90.0):
    pts = []
    for i in range(points * 2):
        ang = math.radians(rot + i * 180.0 / points)
        rad = R if i % 2 == 0 else r
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    return pts


def vesica_points(cx, cy, h, w, power=1.5, n=22, scale=1.0):
    """Pointed oval (top/bottom points). h and w are full sizes."""
    pts = []
    hh, hw = h * 0.5 * scale, w * 0.5 * scale
    for i in range(n + 1):
        th = math.pi * i / n
        pts.append((cx + hw * (math.sin(th) ** power), cy - hh * math.cos(th)))
    for i in range(n - 1, 0, -1):
        th = math.pi * i / n
        pts.append((cx - hw * (math.sin(th) ** power), cy - hh * math.cos(th)))
    return pts


def draw_vesica_ring(im, cx, cy, h, w, thickness, ramp=pal.GOLD, dither=0.5):
    size = im.size
    outer = ak.m_poly(size, vesica_points(cx, cy, h, w))
    inner = ak.m_poly(size, vesica_points(cx, cy, h - thickness * 2, w - thickness * 2, power=1.6))
    ring = ak.m_sub(outer, inner)
    ak.shade(im, ring, ramp, p0=(cx - w * 0.5, cy - h * 0.5), p1=(cx + w * 0.5, cy + h * 0.5), dither=dither, bias=-0.08)
    hl = ak.m_and(ak.m_sub(outer, ak.m_shift(outer, 2, 2)), ring)
    ak.fill(im, hl, ramp[-1])
    sh = ak.m_and(ak.m_sub(outer, ak.m_shift(outer, -2, -2)), ring)
    ak.fill(im, sh, ramp[1])
    return outer


def draw_ember_crown(im, cx, cy, h, *, ring=True, rays=False, outline_col=None, gem=None,
                     gold=pal.GOLD, flame_ramp=pal.FLAME, ring_w=1.55, level=1.0, star=True,
                     inner_glow=False):
    """Draw the Ember Crown emblem. h = full emblem height (star tip .. crown base).

    Geometry is expressed in h units around (cx, cy); the content spans roughly
    cy-0.63h .. cy+0.37h.  Draws onto im directly (use a temp layer if you need
    to outline the combined symbol).
    """
    if gem is None:
        gem = pal.BURG[7]
    size = im.size

    def P(u, v):
        return (cx + u * h, cy + v * h)

    if inner_glow:
        ak.glow(im, cx, cy - h * 0.10, h * 0.62, h * 0.62, "#ffb45a", strength=0.35, mode="add", only_mask=ak.alpha_mask(im), levels=5)

    if rays:
        for i in range(8):
            ang = math.radians(i * 45.0 + 22.5)
            r0, r1 = h * 0.64, h * (0.80 if i % 2 == 0 else 0.72)
            half = 0.045 * h
            tip = (cx + math.cos(ang) * r1, cy - h * 0.08 + math.sin(ang) * r1)
            a = (cx + math.cos(ang) * r0 - math.sin(ang) * half, cy - h * 0.08 + math.sin(ang) * r0 + math.cos(ang) * half)
            b = (cx + math.cos(ang) * r0 + math.sin(ang) * half, cy - h * 0.08 + math.sin(ang) * r0 - math.cos(ang) * half)
            m = ak.m_poly(size, [a, tip, b])
            ak.shade(im, m, gold, p0=(cx, cy), p1=tip, lo=0.35, hi=0.95, dither=0.3)

    if ring:
        rw = h * (0.50 if level >= 1 else 0.52)
        rh = h * (0.52 * (ring_w if level >= 1 else 1.08))
        rcx, rcy = cx, cy - h * 0.08
        ox = rw
        oy = rh
        ring_mask = ak.m_sub(ak.m_poly(size, vesica_points(rcx, rcy, oy * 2, ox * 2, power=1.35)),
                             ak.m_poly(size, vesica_points(rcx, rcy, oy * 2 - h * 0.075, ox * 2 - h * 0.075, power=1.4)))
        ak.shade(im, ring_mask, gold, p0=(rcx - ox, rcy - oy), p1=(rcx + ox, rcy + oy), dither=0.45, bias=-0.05)
        hl = ak.m_and(ak.m_sub(ring_mask, ak.m_shift(ring_mask, 1, 2)), ring_mask)
        ak.fill(im, hl, gold[-1])
        sh = ak.m_and(ak.m_sub(ring_mask, ak.m_shift(ring_mask, -1, -2)), ring_mask)
        ak.fill(im, sh, gold[1])

    # crown: three peaks + band
    crown_pts = [P(-0.31, 0.36), P(0.31, 0.36), P(0.345, 0.20), P(0.27, 0.015), P(0.135, 0.185),
                 P(0.0, -0.035), P(-0.135, 0.185), P(-0.27, 0.015), P(-0.345, 0.20)]
    crown = ak.m_poly(size, crown_pts)
    ak.shade(im, crown, gold, p0=(cx - 0.36 * h, cy + 0.02 * h), p1=(cx + 0.34 * h, cy + 0.36 * h), dither=0.5, bias=-0.03)
    # band groove & highlight
    ak.fill(im, ak.m_and(crown, ak.m_rect(size, cx - 0.36 * h, cy + 0.245 * h, cx + 0.36 * h, cy + 0.265 * h)), gold[2])
    ak.fill(im, ak.m_and(crown, ak.m_rect(size, cx - 0.36 * h, cy + 0.275 * h, cx + 0.36 * h, cy + 0.29 * h)), gold[8])
    # peak highlights
    for u, v in ((-0.27, 0.02), (0.27, 0.02), (0.0, -0.035)):
        px_, py_ = P(u, v)
        ak.fill(im, ak.m_ellipse(size, px_ + h * 0.012, py_ + h * 0.03, max(1.0, h * 0.022), max(1.0, h * 0.03)), gold[9])
    # gems on the band
    for u in (-0.20, 0.0, 0.20):
        gx, gy = P(u, 0.315)
        gr = max(1.4, h * 0.036)
        gm = ak.m_ellipse(size, gx, gy, gr, gr)
        ak.shade_radial(im, gm, [pal.BURG[3], pal.BURG[5], pal.BURG[7], pal.BURG[9]], gx - gr * 0.3, gy - gr * 0.35, gr * 1.5, dither=0.2)
        ak.put(im, gx - gr * 0.35, gy - gr * 0.4, "#ffd9c8")
    # flame rising from the band
    fh = 0.60 * h
    fw = 0.155 * h
    fb = cy + 0.235 * h
    draw_flame(im, cx, fb, fh, fw, ramp=flame_ramp, levels=3)
    # star above
    if star:
        sy = cy - 0.505 * h
        st = ak.m_poly(size, star_points(cx, sy, 0.125 * h, 0.038 * h, 4))
        ak.shade_radial(im, st, [gold[4], gold[6], gold[8], gold[9], "#fffbe6"], cx - h * 0.02, sy - h * 0.04, h * 0.17, dither=0.2)
        ak.put(im, cx - h * 0.03, sy - h * 0.035, "#fffbe6")

    if outline_col is not None:
        whole = ak.alpha_mask(im)
        # only outline pixels that changed since the call is impractical; caller
        # should draw onto a temp layer when an outline is wanted.
    return crown


def ember_crown_layer(size, cx, cy, h, *, outline=pal.INK, **kw):
    """Return an RGBA layer containing the emblem with a silhouette outline."""
    layer = ak.new_rgba(*size)
    draw_ember_crown(layer, cx, cy, h, **kw)
    if outline is not None:
        ak.outline(layer, outline)
    return layer
