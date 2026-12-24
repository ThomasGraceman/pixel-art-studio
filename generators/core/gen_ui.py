"""Generate CathedralRPG UI icon assets (pixel art, binary alpha).

Run:  python tools/gen_ui.py
Outputs: assets/ui/icons/*.png, assets/ui/panels/*.png
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import artkit as ak  # noqa: E402
import emblems as em  # noqa: E402
import palette as pal  # noqa: E402

ROOT = HERE.parent
UI = ROOT / "assets" / "ui"


# ----------------------------------------------------------------------------
# shared helpers
# ----------------------------------------------------------------------------
def gold_stroke(layer, pts, w=2, ramp=pal.GOLD):
    size = layer.size
    base = ak.m_line(size, pts, w)
    ak.fill(layer, base, ramp[5])
    if w >= 2:
        hi = ak.m_and(ak.m_line(size, [(x - 0.7, y - 0.7) for x, y in pts], w - 1), base)
        ak.fill(layer, hi, ramp[8])
        lo = ak.m_and(ak.m_line(size, [(x + 1.0, y + 1.0) for x, y in pts], 1), base)
        ak.fill(layer, lo, ramp[2])
    else:
        hi = ak.m_and(ak.m_line(size, [(x - 0.5, y - 0.5) for x, y in pts], 1), base)
        ak.fill(layer, hi, ramp[8])


def finish_symbol(layer, outline=pal.INK, diag=False):
    if outline is not None:
        ak.outline(layer, outline, diag=diag)
    return layer


def button_plate(size=72):
    w = h = size
    im = ak.new_rgba(w, h)
    outer = ak.m_rrect((w, h), 2, 2, 69, 67, 11)
    ak.shade(im, outer, pal.GOLD, p0=(6, 4), p1=(68, 68), dither=0.35, lo=0.12, hi=0.78)
    # bottom lip: the plate is thicker at the bottom (embossed bezel)
    lip = ak.m_and(outer, ak.m_rect((w, h), 0, 64, 72, 72))
    ak.shade(im, lip, [pal.GOLD[2], pal.GOLD[4], pal.GOLD[6], pal.GOLD[3]], p0=(4, 64), p1=(68, 70), dither=0.25)
    # top-left bezel specular
    hi = ak.m_and(ak.m_sub(outer, ak.m_shift(outer, 2, 2)), ak.m_rect((w, h), 0, 0, 72, 63))
    ak.fill(im, hi, pal.GOLD[9])
    # inner well
    inner = ak.m_rrect((w, h), 6, 6, 65, 62, 8)
    ak.shade(im, inner, [pal.CHAR[1], pal.CHAR[2], pal.CHAR[3], pal.STONE[3], pal.STONE[4]], p0=(62, 62), p1=(8, 8), dither=0.55)
    # burgundy pool of light in the middle of the well
    ak.glow(im, 36, 38, 30, 27, "#6e2034", strength=0.34, power=1.5, mode="mix", only_mask=inner, levels=5)
    # top-left inner bevel highlight & bottom inner shade
    inner_hi = ak.m_and(ak.m_sub(inner, ak.m_shift(inner, 1, 1)), inner)
    ak.fill(im, inner_hi, pal.STONE[7])
    inner_lo = ak.m_and(ak.m_sub(inner, ak.m_shift(inner, -1, -1)), inner)
    ak.fill(im, inner_lo, pal.CHAR[0])
    # thin gold inlay line just inside the bezel
    inlay = ak.m_sub(ak.m_rrect((w, h), 8, 8, 63, 60, 7), ak.m_rrect((w, h), 9, 9, 62, 59, 6))
    ak.fill(im, inlay, pal.GOLD[4])
    top_inlay = ak.m_and(inlay, ak.m_rect((w, h), 0, 0, 72, 40))
    ak.fill(im, top_inlay, pal.GOLD[8])
    # rivets
    for rx, ry in ((11, 11), (60, 11), (11, 56), (60, 56)):
        ak.put(im, rx, ry, pal.GOLD[9])
        ak.put(im, rx, ry + 1, pal.GOLD[3])
    return im, outer


# ----------------------------------------------------------------------------
# toolbar symbols (drawn on their own layer, outlined, blitted on the plate)
# ----------------------------------------------------------------------------
def sym_management(layer):
    S = layer.size
    # keep wall & tower
    tower = ak.m_poly(S, [(27, 28), (45, 28), (47, 57), (25, 57)])
    ak.shade(layer, tower, pal.STONE_LIT, p0=(47, 56), p1=(27, 28), dither=0.55, lo=0.05, hi=0.82)
    # right side shade
    side = ak.m_poly(S, [(38, 28), (45, 28), (47, 57), (40, 57)])
    ak.shade(layer, side, pal.STONE, p0=(47, 30), p1=(38, 57), dither=0.35, lo=0.1, hi=0.55)
    # battlements
    for x0, x1, y0 in ((25, 30, 22), (32, 38, 20), (40, 45, 22)):
        m = ak.m_rect(S, x0, y0, x1, 29)
        ak.shade(layer, m, pal.STONE_LIT, p0=(x1 + 4, 30), p1=(x0, y0), dither=0.35, lo=0.1, hi=0.86)
        ak.fill(layer, ak.m_rect(S, x1, y0, x1, 29), pal.STONE[2])
    # stone joints
    for yy, xs in ((35, (28, 42)), (42, (30, 40)), (49, (28, 43))):
        ak.line(layer, [(27, yy), (46, yy)], pal.STONE[3], 1, mask=tower)
        for xx in xs:
            ak.line(layer, [(xx, yy - 5), (xx, yy)], pal.STONE[3], 1, mask=tower)
    ak.lines(layer, [[(29, 30), (29, 34)], [(41, 30), (41, 34)], [(31, 36), (31, 41)], [(43, 36), (43, 41)]], pal.STONE[7], 1, mask=tower)
    # gate arch
    gate = ak.m_or(ak.m_rect(S, 31, 43, 40, 57), ak.m_ellipse(S, 35.5, 43, 4.5, 4.5))
    ak.fill(layer, gate, pal.INK_SOFT)
    inner_gate = ak.m_or(ak.m_rect(S, 33, 46, 38, 57), ak.m_ellipse(S, 35.5, 46, 2.5, 2.5))
    ak.shade(layer, inner_gate, [pal.AMBER[1], pal.AMBER[2], pal.AMBER[3]], p0=(35, 57), p1=(35, 43), dither=0.3)
    ak.line(layer, [(35, 44), (35, 57)], pal.GOLD[3], 1, mask=gate)
    ak.line(layer, [(32, 50), (39, 50)], pal.GOLD[3], 1, mask=gate)
    # gold trim at the base
    base = ak.m_rect(S, 25, 55, 47, 57)
    ak.shade(layer, base, pal.GOLD, p0=(46, 57), p1=(26, 55), dither=0.2, lo=0.2, hi=0.8)
    # slit windows
    for wx in (30, 41):
        ak.put(layer, wx, 31, pal.AMBER[5])
        ak.put(layer, wx, 32, pal.AMBER[4])
        ak.put(layer, wx, 33, pal.AMBER[2])
    # pennant pole + burgundy flag
    ak.line(layer, [(36, 20), (36, 9)], pal.GOLD[6], 2)
    flag_pts = [(37, 10), (54, 13), (50, 17), (54, 21), (37, 20)]
    flag = ak.m_poly(S, flag_pts)
    ak.shade(layer, flag, pal.BURG, p0=(54, 14), p1=(37, 18), dither=0.5, lo=0.25, hi=0.85)
    ak.line(layer, [(44, 11), (42, 20)], pal.BURG[2], 1, mask=flag)
    ak.line(layer, [(37, 12), (53, 14)], pal.BURG[9], 1, mask=flag)
    ak.put(layer, 36, 8, pal.GOLD[9])
    # small ember dot on the flag
    ak.fill(layer, ak.m_ellipse(S, 42, 15.5, 1.6, 1.6), pal.GOLD[8])
    finish_symbol(layer, pal.INK)


def sym_journal(layer):
    S = layer.size
    # leather cover
    cover = ak.m_rrect(S, 11, 23, 61, 57, 3)
    ak.shade(layer, cover, pal.LEATHER_RED, p0=(58, 56), p1=(13, 24), dither=0.5, lo=0.15, hi=0.85)
    # gold corner caps
    for cx, cy in ((12, 24), (60, 24), (12, 56), (60, 56)):
        ak.fill(layer, ak.m_ellipse(S, cx, cy, 2.6, 2.6), pal.GOLD[6])
        ak.put(layer, cx - 1, cy - 1, pal.GOLD[9])
    # page blocks
    left = ak.m_poly(S, [(15, 21), (34, 24.5), (34, 53), (15, 49.5)])
    right = ak.m_poly(S, [(38, 24.5), (57, 21), (57, 49.5), (38, 53)])
    ak.shade(layer, left, pal.IVORY, p0=(34, 53), p1=(15, 21), dither=0.4, lo=0.35, hi=0.98)
    ak.shade(layer, right, pal.IVORY, p0=(57, 53), p1=(38, 21), dither=0.4, lo=0.30, hi=0.92)
    # outer page edges / curve shading
    ak.line(layer, [(15, 49), (34, 52)], pal.IVORY[3], 1, mask=left)
    ak.line(layer, [(38, 52), (57, 49)], pal.IVORY[3], 1, mask=right)
    ak.line(layer, [(33, 25), (33, 52)], pal.IVORY[4], 1, mask=left)
    ak.line(layer, [(39, 25), (39, 52)], pal.IVORY[5], 1, mask=right)
    # text lines
    for i, yy in enumerate((29, 34, 39, 44)):
        ak.line(layer, [(19, yy - 1.5), (30, yy + 0.6)], pal.STONE[4] if i != 1 else pal.BURG[5], 1, mask=left)
        ak.line(layer, [(42, yy + 0.6), (53, yy - 1.5)], pal.STONE[4] if i != 2 else pal.BURG[5], 1, mask=right)
    # spine
    ak.fill(layer, ak.m_rect(S, 34, 24, 37, 53), pal.LEATHER_RED[2])
    ak.line(layer, [(35, 25), (35, 52)], pal.BURG[7], 1)
    # ribbon bookmark with swallow tail
    rib = ak.m_poly(S, [(39, 52), (43, 52), (44, 63), (41, 60), (38, 63)])
    ak.shade(layer, rib, pal.BURG, p0=(43, 52), p1=(39, 63), dither=0.3, lo=0.35, hi=0.9)
    ak.line(layer, [(41, 53), (41, 60)], pal.BURG[9], 1, mask=rib)
    # clasp
    ak.fill(layer, ak.m_rect(S, 58, 35, 62, 40), pal.GOLD[6])
    ak.put(layer, 59, 36, pal.GOLD[9])
    ak.put(layer, 60, 39, pal.GOLD[2])
    finish_symbol(layer, pal.INK)


def sym_divinity(layer):
    S = layer.size
    cx, cy = 36, 35
    disc = ak.m_ellipse(S, cx, cy, 23, 23)
    ak.shade_radial(layer, disc, [pal.BURG_DARK[1], pal.BURG[3], pal.BURG[5], pal.BURG[7], pal.BURG[8]], cx - 6, cy - 7, 27, dither=0.5)
    ring = ak.m_sub(ak.m_ellipse(S, cx, cy, 24, 24), ak.m_ellipse(S, cx, cy, 21, 21))
    ak.shade(layer, ring, pal.GOLD, p0=(cx - 24, cy - 24), p1=(cx + 24, cy + 24), dither=0.3, lo=0.25, hi=0.95)
    # tiny cardinal diamonds on the ring
    for ang in (0, 90, 180, 270):
        a = math.radians(ang - 90)
        px_, py_ = cx + math.cos(a) * 22.5, cy + math.sin(a) * 22.5
        ak.fill(layer, ak.m_ellipse(S, px_, py_, 2.4, 2.4), pal.GOLD[9])
        ak.fill(layer, ak.m_ellipse(S, px_, py_, 1.0, 1.0), pal.BURG[6])
    em.draw_ember_crown(layer, cx, cy + 3, 35, ring=False, rays=False, star=True, outline_col=None)
    finish_symbol(layer, pal.INK)


def _hooded_figure(layer, cx, top, base, half_w, ramp, skin, face=True, inner_trim=None):
    """Bust silhouette: pointed hood + shoulders, optional shadowed face."""
    S = layer.size
    burn = ak.m_or(ak.m_poly(S, [(cx - half_w * 0.92, base), (cx - half_w * 0.92, base - (base - top) * 0.34),
                                  (cx - half_w * 0.62, base - (base - top) * 0.62), (cx - half_w * 0.30, base - (base - top) * 0.80),
                                  (cx, top), (cx + half_w * 0.30, base - (base - top) * 0.80), (cx + half_w * 0.62, base - (base - top) * 0.62),
                                  (cx + half_w * 0.92, base - (base - top) * 0.34), (cx + half_w * 0.92, base)]),
                 ak.m_ellipse(S, cx, base - (base - top) * 0.52, half_w * 0.86, (base - top) * 0.42))
    ak.shade(layer, burn, ramp, p0=(cx + half_w, base), p1=(cx - half_w * 0.8, top), dither=0.5, lo=0.12, hi=0.9)
    if inner_trim is not None:
        trim = ak.m_and(ak.m_sub(burn, ak.m_shift(burn, 2, 2)), burn)
        ak.fill(layer, trim, inner_trim)
        ak.fill(layer, ak.m_and(ak.m_sub(burn, ak.m_shift(burn, -2, -2)), burn), ramp[2])
    # drape folds
    for fx in (-0.55, 0.0, 0.55):
        ak.line(layer, [(cx + half_w * fx, base - (base - top) * 0.30), (cx + half_w * fx * 0.85, base)], ramp[1], 1, mask=burn)
        ak.line(layer, [(cx + half_w * fx + 1.5, base - (base - top) * 0.30), (cx + half_w * fx * 0.85 + 1.5, base)], ramp[-1] if len(ramp) > 6 else ramp[-1], 1, mask=burn)
    if face:
        fy = top + (base - top) * 0.52
        opening = ak.m_ellipse(S, cx, fy, half_w * 0.50, (base - top) * 0.21)
        ak.fill(layer, opening, pal.INK_SOFT)
        chin = ak.m_and(ak.m_ellipse(S, cx + half_w * 0.04, fy + (base - top) * 0.05, half_w * 0.40, (base - top) * 0.13), opening)
        ak.shade(layer, chin, skin, p0=(cx + half_w * 0.5, fy + (base - top) * 0.16), p1=(cx - half_w * 0.4, fy - (base - top) * 0.02), dither=0.3, lo=0.15, hi=0.75)
        # brow shadow + eye glints
        ak.fill(layer, ak.m_and(ak.m_rect(S, cx - half_w, fy - 2, cx + half_w, fy - 0.5), opening), ramp[1])
        if half_w >= 8:
            ak.put(layer, cx - 2, fy + 0.5, pal.INK)
            ak.put(layer, cx + 2, fy + 0.5, pal.INK)


def sym_followers(layer):
    S = layer.size
    # halo behind the central preacher
    halo = ak.m_sub(ak.m_ellipse(S, 36, 31, 15, 15), ak.m_ellipse(S, 36, 31, 12.6, 12.6))
    ak.shade(layer, halo, pal.GOLD, p0=(22, 16), p1=(50, 46), dither=0.3, lo=0.45, hi=1.0)
    # side figures (behind)
    _hooded_figure(layer, 21, 24, 58, 10.5, pal.BURG[:8], pal.SKIN_TAN, face=False)
    _hooded_figure(layer, 51, 24, 58, 10.5, pal.BLUE[:9], pal.SKIN_FAIR, face=False)
    # side faces peeking toward the centre
    for fx, skin, ramp in ((24.0, pal.SKIN_TAN, pal.BURG), (48.0, pal.SKIN_FAIR, pal.BLUE)):
        op = ak.m_ellipse(S, fx, 38, 5.0, 6.2)
        ak.fill(layer, op, pal.INK_SOFT)
        ch = ak.m_and(ak.m_ellipse(S, fx, 40.5, 4.0, 4.2), op)
        ak.shade(layer, ch, skin, p0=(fx + 5, 45), p1=(fx - 4, 36), dither=0.3, lo=0.2, hi=0.8)
        ak.put(layer, int(fx - 1.5), 39, pal.INK)
        ak.put(layer, int(fx + 2), 39, pal.INK)
    # central priest: ivory hood with gold trim
    _hooded_figure(layer, 36, 19, 60, 13.5, pal.IVORY[:10], pal.SKIN_FAIR, face=False, inner_trim=pal.GOLD[6])
    fy = 19 + (60 - 19) * 0.52
    op = ak.m_ellipse(S, 36, fy + 1, 6.8, 8.6)
    ak.fill(layer, op, pal.INK_SOFT)
    face_m = ak.m_and(ak.m_ellipse(S, 36, fy + 5.5, 5.6, 6.0), op)
    ak.shade(layer, face_m, pal.SKIN_FAIR, p0=(42, fy + 11), p1=(31, fy + 1), dither=0.3, lo=0.2, hi=0.88)
    # brow shadow, eyes, mouth
    ak.fill(layer, ak.m_and(ak.m_rect(S, 28, fy - 1, 44, fy + 1.5), op), pal.IVORY[2])
    ak.put(layer, 33, fy + 3, pal.INK)
    ak.put(layer, 34, fy + 3, pal.INK)
    ak.put(layer, 38, fy + 3, pal.INK)
    ak.put(layer, 39, fy + 3, pal.INK)
    ak.line(layer, [(34, fy + 7), (38, fy + 7)], pal.BURG[3], 1, mask=face_m)
    # gold stole V over the chest
    ak.line(layer, [(31, 47), (36, 56)], pal.GOLD[6], 2)
    ak.line(layer, [(41, 47), (36, 56)], pal.GOLD[6], 2)
    ak.line(layer, [(31, 47), (36, 56)], pal.GOLD[9], 1, mask=ak.alpha_mask(layer))
    finish_symbol(layer, pal.INK)


def sym_settings(layer):
    S = layer.size
    cx, cy = 35.5, 35.5
    n = 8
    pts = []
    for k in range(n):
        base = k * 360.0 / n - 90.0
        for ang, rad in ((base - 7.5, 20.5), (base + 7.5, 20.5), (base + 12.0, 15.0), (base + 33.0, 15.0)):
            a = math.radians(ang)
            pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    gear = ak.m_poly(S, pts)
    ak.shade(layer, gear, pal.GOLD, p0=(cx + 20, cy + 20), p1=(cx - 18, cy - 18), dither=0.5, lo=0.12, hi=0.86)
    # bevel ring
    ring = ak.m_sub(ak.m_ellipse(S, cx, cy, 14.5, 14.5), ak.m_ellipse(S, cx, cy, 12.0, 12.0))
    ak.fill(layer, ring, pal.GOLD[8])
    ring2 = ak.m_sub(ak.m_ellipse(S, cx, cy, 12.6, 12.6), ak.m_ellipse(S, cx, cy, 11.2, 11.2))
    ak.fill(layer, ring2, pal.GOLD[2])
    # recessed well
    well = ak.m_ellipse(S, cx, cy, 10.6, 10.6)
    ak.shade_radial(layer, well, [pal.CHAR[0], pal.CHAR[2], pal.BURG[2], pal.BURG[4]], cx - 3, cy - 3, 13, dither=0.4)
    # bolts
    for k in range(4):
        a = math.radians(45 + k * 90)
        bx, by = cx + math.cos(a) * 8.6, cy + math.sin(a) * 8.6
        ak.fill(layer, ak.m_ellipse(S, bx, by, 1.3, 1.3), pal.GOLD[8])
    # gem boss
    gem = ak.m_ellipse(S, cx, cy, 5.6, 5.6)
    ak.shade_radial(layer, gem, [pal.BURG[2], pal.BURG[4], pal.BURG[6], pal.BURG[8], pal.BURG[9]], cx - 2, cy - 2, 8, dither=0.25)
    ak.put(layer, cx - 2, cy - 3, "#ffe2d2")
    ak.put(layer, cx - 3, cy - 2, "#f3a898")
    finish_symbol(layer, pal.INK)


def toolbar_icon(draw_fn):
    plate, outer = button_plate(72)
    layer = ak.new_rgba(72, 72)
    draw_fn(layer)
    ak.blit(plate, layer, 0, 0)
    return plate


# ----------------------------------------------------------------------------
# small stat icons + objective diamond + ornaments
# ----------------------------------------------------------------------------
def stat_piety():
    S = (28, 28)
    layer = ak.new_rgba(*S)
    cx, cy = 14, 14
    # rays
    for k in range(8):
        a = math.radians(k * 45 - 90)
        r0, r1 = 8.4, (13.2 if k % 2 == 0 else 11.6)
        hw = 0.19
        tip = (cx + math.cos(a) * r1, cy + math.sin(a) * r1)
        p1 = (cx + math.cos(a) * r0 - math.sin(a) * (r1 * hw), cy + math.sin(a) * r0 + math.cos(a) * (r1 * hw))
        p2 = (cx + math.cos(a) * r0 + math.sin(a) * (r1 * hw), cy + math.sin(a) * r0 - math.cos(a) * (r1 * hw))
        m = ak.m_poly(S, [p1, tip, p2])
        ak.shade(layer, m, pal.GOLD, p0=(cx, cy + 8), p1=tip, dither=0.2, lo=0.35, hi=0.98)
    disc = ak.m_ellipse(S, cx, cy, 7.2, 7.2)
    ak.shade_radial(layer, disc, [pal.AMBER[3], pal.AMBER[5], pal.GOLD[6], pal.GOLD[8], pal.GOLD[9], "#fffbe0"], cx - 2.2, cy - 2.4, 10.5, dither=0.3)
    inner = ak.m_sub(ak.m_ellipse(S, cx, cy, 4.6, 4.6), ak.m_ellipse(S, cx, cy, 3.6, 3.6))
    ak.fill(layer, inner, pal.AMBER[3])
    ak.fill(layer, ak.m_ellipse(S, cx - 1.6, cy - 1.8, 1.6, 1.6), "#fffbe6")
    # tiny flame spark in the middle
    m = ak.m_poly(S, em.flame_points(cx, cy + 3.2, 5.6, 2.2))
    ak.fill(layer, m, pal.BURG[6])
    finish_symbol(layer, pal.INK, diag=False)
    return layer


def stat_faith():
    S = (28, 28)
    layer = ak.new_rgba(*S)
    # warm halo behind the flame
    halo = ak.m_ellipse(S, 14, 8.5, 6.8, 6.8)
    ak.fill(layer, halo, pal.AMBER[2])
    ak.fill(layer, ak.m_ellipse(S, 14, 8.5, 4.6, 4.6), pal.AMBER[4])
    # candle
    body = ak.m_rrect(S, 9, 12, 19, 23, 2)
    ak.shade(layer, body, pal.WAX, p0=(19, 23), p1=(9, 12), dither=0.45, lo=0.25, hi=0.98)
    ak.line(layer, [(16, 13), (16, 22)], pal.WAX[4], 1, mask=body)
    ak.line(layer, [(11, 13), (11, 22)], pal.WAX[7], 1, mask=body)
    # wax drips
    for dx, dy, rr in ((9, 15, 2.0), (19, 17, 1.8), (13, 13, 1.6)):
        ak.fill(layer, ak.m_ellipse(S, dx, dy, rr, rr * 1.4), pal.WAX[7] if dx < 14 else pal.WAX[6])
        ak.put(layer, dx, dy - 1, "#fff6e8")
    # wick
    ak.line(layer, [(14, 12), (14, 10)], pal.INK, 1)
    # flame
    em.draw_flame(layer, 14, 11.5, 9.0, 3.3, levels=3)
    # brass holder dish
    dish = ak.m_or(ak.m_ellipse(S, 14, 24, 9.5, 2.6), ak.m_rect(S, 4.5, 22, 23.5, 24))
    ak.shade(layer, dish, pal.GOLD, p0=(24, 25), p1=(5, 22), dither=0.3, lo=0.25, hi=0.95)
    ak.fill(layer, ak.m_and(dish, ak.m_rect(S, 5, 25, 23, 25)), pal.GOLD[2])
    finish_symbol(layer, pal.INK)
    return layer


def stat_influence():
    S = (28, 28)
    layer = ak.new_rgba(*S)
    pts = [(4, 21.5), (3.6, 8.5), (8.8, 14.5), (14, 6.2), (19.2, 14.5), (24.4, 8.5), (24, 21.5), (23, 24.5), (5, 24.5)]
    crown = ak.m_poly(S, pts)
    ak.shade(layer, crown, pal.GOLD, p0=(25, 21), p1=(4, 8), dither=0.5, lo=0.10, hi=0.86)
    # band groove + rim
    ak.fill(layer, ak.m_and(crown, ak.m_rect(S, 0, 18, 28, 19)), pal.GOLD[2])
    ak.fill(layer, ak.m_and(crown, ak.m_rect(S, 0, 19.5, 28, 20.5)), pal.GOLD[8])
    ak.fill(layer, ak.m_and(crown, ak.m_rect(S, 0, 23, 28, 24)), pal.GOLD[3])
    # pearls
    for px_, py_ in ((4.2, 7.5), (14, 5.2), (23.8, 7.5)):
        ak.fill(layer, ak.m_ellipse(S, px_, py_, 1.9, 1.9), pal.GOLD[4])
        ak.fill(layer, ak.m_ellipse(S, px_ - 0.3, py_ - 0.4, 1.2, 1.2), pal.IVORY[9])
    # gems on the band
    for gx, ramp in ((8, pal.BURG), (14, pal.CYAN), (20, pal.BURG)):
        gm = ak.m_ellipse(S, gx, 21.6, 1.7, 1.7)
        ak.shade_radial(layer, gm, [ramp[2], ramp[5], ramp[8], ramp[9]], gx - 0.5, 21.0, 2.6, dither=0.15)
        ak.put(layer, gx - 1, 21, "#fff2dc")
    finish_symbol(layer, pal.INK)
    return layer


def icon_objective_diamond():
    S = (30, 30)
    layer = ak.new_rgba(*S)
    outer = ak.m_poly(S, [(15, 2), (27, 15), (15, 28), (3, 15)])
    ak.shade(layer, outer, pal.GOLD, p0=(22, 25), p1=(7, 6), dither=0.25, lo=0.2, hi=0.98)
    # facets
    ak.fill(layer, ak.m_poly(S, [(15, 2), (27, 15), (15, 15)]), pal.GOLD[8])
    ak.fill(layer, ak.m_poly(S, [(15, 2), (3, 15), (15, 15)]), pal.GOLD[6])
    ak.fill(layer, ak.m_poly(S, [(15, 28), (27, 15), (15, 15)]), pal.GOLD[4])
    ak.fill(layer, ak.m_poly(S, [(15, 28), (3, 15), (15, 15)]), pal.GOLD[5])
    ak.lines(layer, [[(15, 2), (15, 28)], [(3, 15), (27, 15)]], pal.GOLD[2], 1)
    ak.lines(layer, [[(6, 14), (15, 4)], [(5, 16), (13, 26)]], pal.GOLD[4], 1)
    # inner burgundy gem rhombus
    inner = ak.m_poly(S, [(15, 8), (22, 15), (15, 22), (8, 15)])
    ak.shade(layer, inner, [pal.BURG[2], pal.BURG[4], pal.BURG[6], pal.BURG[8], pal.BURG[9]], p0=(20, 20), p1=(9, 9), dither=0.3)
    ak.fill(layer, ak.m_poly(S, [(15, 8), (22, 15), (15, 15)]), pal.BURG[8])
    ak.put(layer, 12, 11, "#ffe6da")
    ak.put(layer, 13, 11, "#ffc2b4")
    ak.put(layer, 12, 12, "#ffc2b4")
    # sparkle
    ak.put(layer, 5, 5, "#fffbe6")
    ak.put(layer, 6, 4, "#fffbe6")
    ak.put(layer, 4, 5, "#fff3c8")
    ak.put(layer, 25, 25, pal.GOLD[9])
    finish_symbol(layer, pal.INK, diag=True)
    return layer


def ornament_corner():
    S = (32, 32)
    layer = ak.new_rgba(*S)
    gold_stroke(layer, [(3, 3), (23, 3)], 2)
    gold_stroke(layer, [(3, 3), (3, 23)], 2)
    # scroll curls
    gold_stroke(layer, [(23, 3), (27, 4), (28, 7), (26, 10), (22.5, 10), (20.5, 8), (21.5, 6), (23.5, 6.5)], 2)
    gold_stroke(layer, [(3, 23), (4, 27), (7, 28), (10, 26), (10, 22.5), (8, 20.5), (6, 21.5), (6.5, 23.5)], 2)
    # inner leaf diamond + accents
    dia = ak.m_poly(S, [(8, 8), (11.5, 11.5), (8, 15), (4.5, 11.5)])
    ak.shade(layer, dia, pal.GOLD, p0=(12, 14), p1=(5, 6), dither=0.25, lo=0.3, hi=0.98)
    ak.fill(layer, ak.m_ellipse(S, 8, 11.5, 1.6, 1.6), pal.BURG[6])
    for x, y in ((16, 6.5), (6.5, 16), (28, 13), (13, 28)):
        ak.fill(layer, ak.m_ellipse(S, x, y, 1.3, 1.3), pal.GOLD[8])
    finish_symbol(layer, pal.INK, diag=False)
    return layer


def ornament_divider():
    S = (180, 12)
    layer = ak.new_rgba(*S)
    cy = 6
    # main tapered line: fat in the middle, thin to the ends
    for x0, x1, w in ((6, 74, 1), (74, 82, 2), (98, 106, 2), (106, 174, 1)):
        gold_stroke(layer, [(x0, cy), (x1, cy)], w)
        if w == 2:
            pass
    # end dots & diamonds
    for x in (4, 176):
        ak.fill(layer, ak.m_poly(S, [(x, cy - 3), (x + 3, cy), (x, cy + 3), (x - 3, cy)]), pal.GOLD[6])
        ak.put(layer, x - 1, cy - 1, pal.GOLD[9])
    for x in (86, 94):
        ak.fill(layer, ak.m_poly(S, [(x, cy - 2.5), (x + 2.5, cy), (x, cy + 2.5), (x - 2.5, cy)]), pal.GOLD[7])
        ak.put(layer, x - 1, cy - 1, pal.GOLD[9])
    # centre diamond with burgundy gem
    c = ak.m_poly(S, [(90, cy - 5.5), (96, cy), (90, cy + 5.5), (84, cy)])
    ak.shade(layer, c, pal.GOLD, p0=(95, cy + 5), p1=(86, cy - 5), dither=0.2, lo=0.3, hi=0.99)
    g = ak.m_poly(S, [(90, cy - 2.6), (92.8, cy), (90, cy + 2.6), (87.2, cy)])
    ak.fill(layer, g, pal.BURG[7])
    ak.put(layer, 89, cy - 1, "#ffe2d2")
    finish_symbol(layer, pal.INK, diag=False)
    return layer


# ----------------------------------------------------------------------------
# portrait frame (ornate gilded frame with an opening for the portrait)
# ----------------------------------------------------------------------------
FRAME_SIZE = (228, 258)
FRAME_OPENING = (26, 26, 198, 226)      # left, top, right, bottom (exclusive) -> 172 x 200
FRAME_PLATE = (14, 232, 214, 256)       # name plate plaque


def portrait_frame():
    W, H = FRAME_SIZE
    im = ak.new_rgba(W, H)
    x0, y0, x1, y1 = FRAME_OPENING
    # ---- outer molded frame body ------------------------------------------
    outer = ak.m_rrect((W, H), 4, 4, W - 5, 228, 14)
    ak.shade(im, outer, pal.GOLD, p0=(10, 8), p1=(W - 8, 226), dither=0.35, lo=0.10, hi=0.80)
    # inner rebate (recessed dark groove right around the opening)
    rebate = ak.m_rrect((W, H), x0 - 7, y0 - 7, x1 + 6, y1 + 6, 6)
    ak.shade(im, rebate, [pal.GOLD[1], pal.GOLD[3], pal.GOLD[4], pal.GOLD[7]], p0=(x0, y0), p1=(x1, y1), dither=0.3)
    # bevel highlights on outer molding: lit top & left, shadow bottom & right
    hi = ak.m_and(ak.m_sub(outer, ak.m_shift(outer, 2, 2)), ak.m_rrect((W, H), 4, 4, W - 5, 228, 14))
    ak.fill(im, hi, pal.GOLD[9])
    lo = ak.m_and(ak.m_sub(outer, ak.m_shift(outer, -2, -2)), outer)
    ak.fill(im, lo, pal.GOLD[2])
    # second inner step highlight
    step = ak.m_sub(ak.m_rrect((W, H), 10, 10, W - 11, 223, 10), ak.m_rrect((W, H), 12, 12, W - 13, 221, 8))
    ak.fill(im, ak.m_and(step, ak.m_rect((W, H), 0, 0, W, 130)), pal.GOLD[8])
    ak.fill(im, ak.m_and(step, ak.m_rect((W, H), 0, 130, W, H)), pal.GOLD[3])
    # carved leaf pattern: repeating C-scrolls along the four sides
    motif = pal.GOLD[2]
    hl = pal.GOLD[8]
    for k in range(11):
        mx = 24 + k * 18
        # top & bottom rosettes
        for my, flip in ((15, 1), (218, -1)):
            ak.fill(im, ak.m_ellipse((W, H), mx, my, 3.4, 2.6), motif)
            ak.fill(im, ak.m_ellipse((W, H), mx - 0.6, my - 0.7, 2.2, 1.6), pal.GOLD[6])
            ak.put(im, mx - 1, my - 1, hl)
        # side diamonds skip near corners
    for k in range(12):
        my = 36 + k * 16
        for mx in (15, W - 16):
            ak.fill(im, ak.m_poly((W, H), [(mx, my - 4), (mx + 3.5, my), (mx, my + 4), (mx - 3.5, my)]), motif)
            ak.fill(im, ak.m_poly((W, H), [(mx, my - 2.2), (mx + 2, my), (mx, my + 2.2), (mx - 2, my)]), pal.GOLD[7])
            ak.put(im, mx - 1, my - 1, hl)
    # corner bosses: burgundy enamel in gold quatrefoil
    for cx, cy in ((20, 20), (W - 21, 20), (20, 214), (W - 21, 214)):
        q = ak.m_or(ak.m_ellipse((W, H), cx, cy - 3, 5.2, 5.2), ak.m_ellipse((W, H), cx, cy + 3, 5.2, 5.2),
                    ak.m_ellipse((W, H), cx - 3, cy, 5.2, 5.2), ak.m_ellipse((W, H), cx + 3, cy, 5.2, 5.2))
        ak.shade(im, q, pal.GOLD, p0=(cx + 8, cy + 8), p1=(cx - 8, cy - 8), dither=0.3, lo=0.4, hi=0.99)
        gem = ak.m_ellipse((W, H), cx, cy, 5.4, 5.4)
        ak.shade_radial(im, gem, [pal.BURG[2], pal.BURG[4], pal.BURG[6], pal.BURG[8], pal.BURG[9]], cx - 2, cy - 2, 8, dither=0.25)
        ak.put(im, cx - 2, cy - 2, "#ffe6d6")
        ak.put(im, cx - 1, cy - 3, "#ffd0c0")
    # mid-side ornaments (left/right) bigger leaf rosettes
    for cx in (13, W - 14):
        for cy in (24, 214):
            pass
    # ---- crest: Ember Crown on top ------------------------------------------
    crest_plate = ak.m_or(ak.m_ellipse((W, H), W // 2, 20, 34, 20), ak.m_rect((W, H), W // 2 - 34, 20, W // 2 + 34, 30))
    ak.shade(im, crest_plate, pal.GOLD, p0=(W // 2 - 30, 6), p1=(W // 2 + 30, 36), dither=0.3, lo=0.14, hi=0.9)
    rim_hi = ak.m_and(ak.m_sub(crest_plate, ak.m_shift(crest_plate, 2, 2)), crest_plate)
    ak.fill(im, rim_hi, pal.GOLD[9])
    inner_disc = ak.m_ellipse((W, H), W // 2, 19, 25, 14.5)
    ak.shade_radial(im, inner_disc, [pal.BURG_DARK[0], pal.BURG[2], pal.BURG[4], pal.BURG[6]], W // 2 - 6, 15, 30, dither=0.4)
    em.draw_ember_crown(im, W // 2, 21, 34, ring=False, rays=False, star=True)
    # small gold finials at the crest sides
    for dx in (-38, 38):
        ak.fill(im, ak.m_poly((W, H), [(W // 2 + dx, 12), (W // 2 + dx + 5, 20), (W // 2 + dx, 28), (W // 2 + dx - 5, 20)]), pal.GOLD[6])
        ak.put(im, W // 2 + dx - 1, 18, pal.GOLD[9])
        ak.put(im, W // 2 + dx, 24, pal.GOLD[3])
    # ---- opening: cut transparent window + inner shadow line ----------------
    win = ak.m_rrect((W, H), x0, y0, x1 - 1, y1 - 1, 4)
    ak.erase(im, win)
    # inner shadow on the top-left of the opening edge (draw on frame, outside win)
    rim_in = ak.m_sub(ak.m_rrect((W, H), x0 - 4, y0 - 4, x1 + 3, y1 + 3, 5), win)
    top_left = ak.m_and(rim_in, ak.m_rect((W, H), 0, 0, x0 + 30, y1))
    ak.fill(im, top_left, pal.GOLD[9])
    bottom_right = ak.m_and(rim_in, ak.m_not(top_left))
    ak.fill(im, bottom_right, pal.GOLD[1])
    # ---- name plate plaque (opaque, labels are overlaid natively in Godot) --
    px0, py0, px1, py1 = FRAME_PLATE
    plaque = ak.m_rrect((W, H), px0, py0, px1, py1, 6)
    ak.shade(im, plaque, pal.GOLD, p0=(px0 + 4, py0 + 4), p1=(px1 - 4, py1 - 4), dither=0.3, lo=0.15, hi=0.82)
    pl_in = ak.m_rrect((W, H), px0 + 3, py0 + 3, px1 - 3, py1 - 3, 4)
    ak.shade(im, pl_in, [pal.CHAR[0], pal.CHAR[1], pal.BURG_DARK[2], pal.BURG_DARK[4]], p0=(px0 + 10, py0 + 4), p1=(px1 - 10, py1 - 4), dither=0.45)
    ak.line(im, [(px0 + 14, py1 - 4), (px1 - 14, py1 - 4)], pal.GOLD[3], 1)
    # join plaque to frame with two gold scroll brackets
    for sx in (px0 + 16, px1 - 16):
        ak.fill(im, ak.m_ellipse((W, H), sx, py0 + 1, 6, 3.2), pal.GOLD[7])
        ak.put(im, sx - 2, py0, pal.GOLD[9])
    ak.outline(im, pal.INK, diag=False, only_empty=True)
    return im


# ----------------------------------------------------------------------------
def build(out_root=None):
    """Generate all UI artwork beneath out_root/assets/ui (default: this folder's parent)."""
    global UI
    root = Path(out_root) if out_root else ROOT
    UI = root / "assets" / "ui"
    icons = UI / "icons"
    panels = UI / "panels"
    out = []
    mapping = {
        "icon_management.png": sym_management,
        "icon_journal.png": sym_journal,
        "icon_divinity.png": sym_divinity,
        "icon_followers.png": sym_followers,
        "icon_settings.png": sym_settings,
    }
    for name, fn in mapping.items():
        im = toolbar_icon(fn)
        out.append(ak.save(im, icons / name))
    out.append(ak.save(stat_piety(), icons / "icon_piety.png"))
    out.append(ak.save(stat_faith(), icons / "icon_faith.png"))
    out.append(ak.save(stat_influence(), icons / "icon_influence.png"))
    out.append(ak.save(icon_objective_diamond(), icons / "icon_objective_diamond.png"))
    out.append(ak.save(ornament_corner(), panels / "ornament_corner.png"))
    out.append(ak.save(ornament_divider(), panels / "ornament_divider.png"))
    out.append(ak.save(portrait_frame(), UI / "portraits" / "portrait_frame_ornate.png"))
    return out


if __name__ == "__main__":
    import sys
    files = build(sys.argv[1] if len(sys.argv) > 1 else None)
    print("gen_ui: wrote", len(files), "files")
    for f in files:
        print("  ", f)
