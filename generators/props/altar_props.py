"""Hero props: altars, pedestal, lectern, standing symbol, banners, flowers, plants."""
from __future__ import annotations

import math
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CORE = _HERE.parent / "core"
for _p in (str(_CORE), str(_HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import artkit as ak  # noqa: E402
import emblems as em  # noqa: E402
import palette as pal  # noqa: E402
import prop_helpers as ph  # noqa: E402
from artkit import clamp, hashf, mix  # noqa: E402
from prop_helpers import BURG, BURGD, GOLD, INK, IVORY, LEAF, LEAFW, LINEN, ST, STD  # noqa: E402


# ----------------------------------------------------------------------------
# main altar 420x220
# ----------------------------------------------------------------------------
def altar_main():
    W, H = 420, 220
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 210.0
    # stone base / plinth under the cloth
    ph.rect(im, 2, 202, 418, 218, STD, lambda x, y: 0.44 - 0.26 * ((y - 202) / 16.0) + 0.12 * (1 - abs(x - cx) / 208.0), seed=1)
    ak.fill(im, ak.m_rect(S, 2, 202, 418, 204), ST[4])
    # burgundy frontal cloth
    cloth = ak.m_poly(S, [(8, 64), (412, 64), (414, 204), (6, 204)])
    def cloth_fn(x, y):
        u = (x - cx) / 200.0
        fold = 0.50 + 0.16 * math.sin(u * 21.0 + 0.6 * math.sin(y * 0.045)) + 0.10 * math.sin(u * 47.0 + 1.3)
        fold += 0.20 * (1.0 - (y - 64) / 140.0) ** 1.5 - 0.10 * (y - 64) / 140.0
        fold -= 0.16 * abs(u) ** 2.2
        return fold
    ph.shade(im, cloth, BURG, cloth_fn, seed=3, dither=0.42, noise=0.06)
    # gold border & fringe
    inner = ak.m_poly(S, [(17, 73), (403, 73), (405, 193), (15, 193)])
    border = ak.m_sub(cloth, inner)
    ph.shade(im, border, GOLD, lambda x, y: 0.40 + 0.34 * (1.0 - (y - 64) / 140.0) + 0.14 * math.sin((x + y) * 0.11), seed=5, dither=0.35)
    for x in range(8, 413, 4):
        ak.put(im, x, 204, pal.GOLD[6])
        ak.put(im, x + 1, 205, pal.GOLD[4])
        ak.put(im, x + 2, 206, pal.GOLD[3])
        ak.put(im, x + 2, 207, pal.GOLD[5])
    # inner gold pin-line
    pl = ak.m_poly(S, [(24, 80), (396, 80), (398, 186), (22, 186)])
    ak.fill(im, ak.m_and(ak.m_sub(pl, ak.m_poly(S, [(26, 82), (394, 82), (396, 184), (24, 184)])), cloth), pal.GOLD[6])
    # side orphrey bands with diamonds
    for bx in (64, 356):
        band = ak.m_poly(S, [(bx - 9, 69), (bx + 9, 69), (bx + 9, 197), (bx - 9, 197)])
        ph.shade(im, band, GOLD, lambda x, y, bx=bx: 0.30 + 0.42 * (1 - abs(x - bx) / 10.0) + 0.10 * (1 - (y - 69) / 130.0), seed=7 + bx, dither=0.3)
        for yy in range(96, 190, 26):
            ph.clover(im, bx, yy, 5.5, pal.BURG[5], seed=bx + yy)
            ph.clover(im, bx, yy, 3.0, pal.GOLD[9], seed=bx + yy + 1)
    # central gold orphrey
    cband = ak.m_poly(S, [(186, 66), (234, 66), (234, 202), (186, 202)])
    ph.shade(im, cband, GOLD, lambda x, y: 0.26 + 0.40 * (1 - abs(x - cx) / 26.0) ** 1.2 + 0.12 * (1 - (y - 66) / 136.0), seed=11, dither=0.35)
    ak.fill(im, ak.m_and(cband, ak.m_rect(S, 187, 66, 189, 202)), pal.GOLD[8])
    ak.fill(im, ak.m_and(cband, ak.m_rect(S, 231, 66, 233, 202)), pal.GOLD[2])
    # Ember Crown embroidery on the centre band
    lay = em.ember_crown_layer(S, cx, 136, 104, outline=pal.INK, ring=True, ring_w=1.35)
    ak.blit(im, lay, 0, 0)
    # top slab (stone/ivory marble seen slightly from above)
    top = ak.m_poly(S, [(22, 6), (398, 6), (418, 62), (2, 62)])
    def top_fn(x, y):
        v = (y - 6) / 56.0
        u = (x - cx) / (188.0 + 30.0 * v)
        base = 0.72 + 0.14 * (1 - abs(u)) - 0.10 * v
        vein = math.sin(u * 9.0 + v * 5.0 + math.sin(u * 23.0) * 0.6)
        if abs(vein) < 0.06:
            base -= 0.16
        if abs(math.sin(u * 17.0 - v * 3.0)) < 0.035:
            base -= 0.10
        return base
    ph.shade(im, top, ST, top_fn, seed=13, dither=0.38, noise=0.05)
    # linen runner lying across the table top
    runner = ak.m_poly(S, [(170, 6), (250, 6), (258, 62), (162, 62)])
    ph.shade(im, runner, LINEN, lambda x, y: 0.60 + 0.26 * (1 - abs(x - cx) / 50.0) - 0.12 * (y / 62.0) + 0.06 * math.sin(x * 0.5), seed=15, dither=0.35)
    for lx in (166, 252):
        ak.line(im, [(lx + (1 if lx > 210 else -1) * 0, 8), (lx + (3 if lx > 210 else -3), 60)], pal.GOLD[6], 2)
    # slab front lip
    lip = ak.m_rect(S, 2, 62, 418, 70)
    ph.shade(im, lip, ST, lambda x, y: 0.84 - 0.52 * ((y - 62) / 8.0) + 0.08 * (1 - abs(x - cx) / 210.0), seed=17, dither=0.3)
    ak.fill(im, ak.m_rect(S, 2, 62, 418, 63), ST[-2])
    ak.fill(im, ak.m_rect(S, 2, 69, 418, 70), STD[1])
    ph.ell(im, 30, 66, 5.5, 3.4, GOLD, seed=19, dither=0.25)
    ph.ell(im, 390, 66, 5.5, 3.4, GOLD, seed=20, dither=0.25)
    for gx in range(60, 380, 34):
        if abs(gx - cx) > 34:
            ph.clover(im, gx, 66, 2.6, pal.GOLD[6])
    # candle-warm bounce on the top edge of the cloth
    px = im.load()
    for y in range(70, 130):
        for x in range(10, 412):
            p = px[x, y]
            if p[3] and (p[0] > p[2] + 20) and hashf(x // 3, y // 3, 44) > 0.5:
                f = clamp(1.0 - (y - 70) / 60.0) * 0.22
                px[x, y] = (*mix(p, ak.rgb(pal.AMBER[7]), f), 255)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# small side altar 180x120
# ----------------------------------------------------------------------------
def altar_small():
    W, H = 180, 116
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 90.0
    ph.rect(im, 2, 104, 178, 114, STD, lambda x, y: 0.42 - 0.26 * ((y - 104) / 10.0), seed=1)
    cloth = ak.m_poly(S, [(5, 30), (175, 30), (176, 106), (4, 106)])
    ph.shade(im, cloth, BURG, lambda x, y: 0.46 + 0.14 * math.sin((x - cx) / 22.0 + 0.5 * math.sin(y * 0.08)) + 0.10 * (1 - (y - 30) / 76.0) - 0.12 * abs((x - cx) / 86.0) ** 2.4, seed=3, dither=0.4)
    inner = ak.m_poly(S, [(11, 36), (169, 36), (170, 100), (10, 100)])
    ph.shade(im, ak.m_sub(cloth, inner), GOLD, lambda x, y: 0.42 + 0.30 * (1 - (y - 30) / 76.0), seed=5, dither=0.3)
    for x in range(5, 176, 4):
        ak.put(im, x, 106, pal.GOLD[6])
        ak.put(im, x + 1, 107, pal.GOLD[4])
        ak.put(im, x + 2, 108, pal.GOLD[3])
    cb = ak.m_rect(S, 76, 31, 104, 106)
    ph.shade(im, cb, GOLD, lambda x, y: 0.28 + 0.40 * (1 - abs(x - cx) / 15.0) + 0.10 * (1 - (y - 31) / 75.0), seed=7, dither=0.3)
    lay = em.ember_crown_layer(S, cx, 68, 54, outline=pal.INK, ring=True, ring_w=1.3)
    ak.blit(im, lay, 0, 0)
    top = ak.m_poly(S, [(13, 2), (167, 2), (178, 30), (2, 30)])
    ph.shade(im, top, ST, lambda x, y: 0.74 + 0.14 * (1 - abs((x - cx) / 80.0)) - 0.10 * ((y - 2) / 28.0), seed=9, dither=0.35)
    lip = ak.m_rect(S, 2, 30, 178, 36)
    ph.shade(im, lip, ST, lambda x, y: 0.82 - 0.50 * ((y - 30) / 6.0), seed=10, dither=0.3)
    ak.fill(im, ak.m_rect(S, 2, 35, 178, 36), STD[1])
    # small ivory runner on top
    runner = ak.m_poly(S, [(68, 2), (112, 2), (116, 30), (64, 30)])
    ph.shade(im, runner, LINEN, lambda x, y: 0.64 + 0.22 * (1 - abs(x - cx) / 26.0) - 0.08 * (y / 30.0), seed=11, dither=0.3)
    for lx in (67, 113):
        ak.line(im, [(lx, 4), (lx + (2 if lx > 90 else -2), 29)], pal.GOLD[6], 1)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# pedestal 96x110
# ----------------------------------------------------------------------------
def pedestal():
    W, H = 96, 110
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 48.0
    ph.rect(im, 4, 92, 92, 108, ST, lambda x, y: 0.42 + 0.20 * (1 - abs(x - cx) / 48.0) - 0.26 * ((y - 92) / 16.0), seed=1)
    ak.fill(im, ak.m_rect(S, 4, 92, 92, 94), ST[5])
    ph.rect(im, 10, 84, 86, 92, ST, lambda x, y: 0.66 - 0.30 * ((y - 84) / 8.0) + 0.10 * (1 - abs(x - cx) / 42.0), seed=2)
    body = ak.m_poly(S, [(14, 20), (82, 20), (78, 84), (18, 84)])
    ph.shade(im, body, ST, lambda x, y: 0.40 + 0.34 * (1 - abs(x - 40) / 42.0) - 0.18 * (y / 110.0), seed=3, dither=0.4)
    # recessed panel
    panel = ak.m_poly(S, [(26, 30), (70, 30), (67, 74), (29, 74)])
    ph.shade(im, panel, ST, lambda x, y: 0.24 + 0.20 * (y / 110.0) + 0.10 * (1 - abs(x - cx) / 24.0), seed=4, dither=0.35)
    ak.fill(im, ak.m_and(ak.m_sub(panel, ak.m_shift(panel, 1, 1)), panel), ST[6])
    lay = em.ember_crown_layer(S, cx, 52, 36, outline=pal.INK, ring=False, star=True)
    ak.blit(im, lay, 0, 0)
    # top slab
    top = ak.m_poly(S, [(6, 6), (90, 6), (88, 20), (8, 20)])
    ph.shade(im, top, ST, lambda x, y: 0.86 + 0.10 * (1 - abs(x - cx) / 46.0) - 0.20 * ((y - 6) / 14.0), seed=5, dither=0.3)
    ak.fill(im, ak.m_rect(S, 8, 19, 88, 21), STD[1])
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# lectern 96x146
# ----------------------------------------------------------------------------
def lectern():
    W, H = 96, 146
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 48.0
    # foot
    ph.poly(im, [(8, 138), (88, 138), (84, 130), (62, 126), (56, 116), (40, 116), (34, 126), (12, 130)], ph.WOOD, lambda x, y: 0.48 + 0.26 * (1 - abs(x - cx) / 42.0) - 0.22 * ((y - 116) / 24.0), seed=1)
    # turned column
    ph.cyl(im, cx, 5.5, 64, 118, ph.WOOD, seed=2, hi=0.82, lo=0.08, bounce=0.2)
    ph.ell(im, cx, 96, 11, 6, ph.WOOD, seed=3, lo=0.12, hi=0.9)
    ph.ell(im, cx, 78, 9, 5, ph.WOOD, seed=4, lo=0.12, hi=0.9)
    ph.ell(im, cx, 116, 12, 5, ph.WOOD, seed=5, lo=0.1, hi=0.85)
    # desk slope with gold edge
    desk = ak.m_poly(S, [(8, 38), (88, 24), (92, 54), (12, 68)])
    ph.shade(im, desk, ph.WOOD, lambda x, y: 0.34 + 0.44 * (1 - abs(x - cx) / 44.0) - 0.10 * ((y - 24) / 44.0), seed=6, dither=0.38)
    # lit top lip and front rail
    ak.line(im, [(8, 38), (88, 24)], pal.GOLD[6], 3)
    ak.line(im, [(10, 42), (89, 28)], pal.WOOD[8], 1)
    rail = ak.m_poly(S, [(12, 66), (92, 52), (92, 58), (12, 72)])
    ph.shade(im, rail, GOLD, lambda x, y: 0.40 + 0.30 * (1 - abs(x - cx) / 44.0) - 0.20 * ((y - 52) / 20.0), seed=7, dither=0.3)
    for gx in range(20, 92, 12):
        ak.put(im, gx, int(68 - (gx - 12) * 0.175), pal.GOLD[9])
    # desk side panel
    side = ak.m_poly(S, [(12, 66), (22, 64), (22, 78), (12, 80)])
    ph.shade(im, side, ph.WOOD, lambda x, y: 0.24 + 0.2 * (1 - (x - 12) / 10.0), seed=8, dither=0.3)
    # gold finial (stylised flame/wing ornament)
    fin = ak.m_poly(S, [(48, 20), (40, 12), (24, 10), (34, 18), (28, 22), (42, 22), (48, 26), (54, 22), (68, 22), (62, 18), (72, 10), (56, 12)])
    ph.shade(im, fin, GOLD, lambda x, y: 0.62 - 0.02 * abs(x - cx) + 0.16 * (1 - (y - 10) / 16.0), seed=9, dither=0.3)
    ph.ell(im, cx, 14, 4.5, 5.5, GOLD, seed=10, dither=0.25)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# standing Ember Crown standard on a pole 104x224
# ----------------------------------------------------------------------------
def standing_symbol():
    W, H = 104, 224
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 52.0
    # plinth
    ph.rect(im, 12, 204, 92, 222, ST, lambda x, y: 0.42 + 0.20 * (1 - abs(x - cx) / 40.0) - 0.24 * ((y - 204) / 18.0), seed=1)
    ph.rect(im, 22, 192, 82, 204, ST, lambda x, y: 0.66 - 0.30 * ((y - 192) / 12.0) + 0.10 * (1 - abs(x - cx) / 30.0), seed=2)
    # pole
    ph.cyl(im, cx, 3.6, 104, 192, GOLD, seed=3, hi=0.86, lo=0.14, bounce=0.2)
    ph.ell(im, cx, 186, 8, 5, GOLD, seed=4, lo=0.14, hi=0.94)
    ph.ell(im, cx, 152, 6.5, 4.5, GOLD, seed=5, lo=0.14, hi=0.94)
    # rays behind the emblem
    for k in range(12):
        a = math.radians(k * 30.0 + 15.0)
        r0, r1 = 34.0, (52.0 if k % 2 == 0 else 44.0)
        half = math.radians(3.2)
        px_, py_ = cx, 60.0
        tri = [(px_ + math.cos(a) * r0, py_ + math.sin(a) * r0),
               (px_ + math.cos(a - half) * r1, py_ + math.sin(a - half) * r1),
               (px_ + math.cos(a + half) * r1, py_ + math.sin(a + half) * r1)]
        ph.poly(im, tri, GOLD, lambda x, y: 0.62 + 0.24 * clamp(1 - math.hypot(x - cx, y - 58) / 54.0), seed=30 + k, dither=0.3)
    # Ember Crown emblem inside a ring
    lay = em.ember_crown_layer(S, cx, 62, 94, outline=pal.INK, ring=True, ring_w=1.55, star=True)
    ak.blit(im, lay, 0, 0)
    # baked golden glow over the emblem
    ak.glow(im, cx, 52, 48, 52, "#ffb45a", strength=0.22, power=2.0, mode="screen", levels=5)
    # ribbon bow under the emblem
    ph.poly(im, [(36, 116), (50, 110), (50, 122)], BURG, lambda x, y: 0.5 + 0.02 * (y - 110), seed=40, dither=0.3)
    ph.poly(im, [(68, 116), (54, 110), (54, 122)], BURG, lambda x, y: 0.56 + 0.02 * (y - 110), seed=41, dither=0.3)
    ph.ell(im, cx, 116, 5, 4.5, GOLD, seed=42, dither=0.25)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# hanging banner with the Ember Crown 136x340
# ----------------------------------------------------------------------------
def banner_ember_crown():
    W, H = 136, 340
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 68.0
    # rod
    ph.cyl(im, cx, 62, 8, 16, ph.WOOD, seed=1, hi=0.8, lo=0.1, bounce=0.15)
    for ex in (6, 130):
        ph.ell(im, ex, 12, 5.5, 6.5, GOLD, seed=2 + ex, dither=0.25)
    # cloth
    outer = [(22, 22), (114, 22), (114, 310), (68, 282), (22, 310)]
    inner = [(29, 29), (107, 29), (107, 298), (68, 270), (29, 298)]
    cloth = ak.m_poly(S, outer)
    def fn(x, y):
        u = (x - cx) / 46.0
        v = (y - 22) / 288.0
        fold = 0.50 + 0.16 * math.sin(u * 9.5 + 0.5 * math.sin(v * 7.0)) + 0.08 * math.sin(u * 21.0)
        fold += 0.16 * (1 - v) ** 1.6 - 0.10 * v - 0.14 * abs(u) ** 2.4
        return fold
    ph.shade(im, cloth, BURG, fn, seed=3, dither=0.42, noise=0.06)
    border = ak.m_sub(cloth, ak.m_poly(S, inner))
    ph.shade(im, border, GOLD, lambda x, y: 0.38 + 0.34 * (1 - (y - 22) / 288.0) + 0.12 * math.sin((x + y) * 0.13), seed=4, dither=0.35)
    # inner pin line
    inner2 = ak.m_poly(S, [(33, 33), (103, 33), (103, 292), (68, 265), (33, 292)])
    pin = ak.m_sub(ak.m_poly(S, inner), inner2)
    ak.fill(im, pin, pal.GOLD[6])
    # gold stars scattered on the field
    for sx, sy, sr in ((38, 62, 2.6), (98, 60, 2.6), (38, 232, 2.6), (98, 236, 2.6), (68, 48, 3.0), (50, 238, 2.0), (86, 240, 2.0)):
        ak.fill(im, ak.m_poly(S, em.star_points(sx, sy, sr * 2.0, sr * 0.6, 4)), pal.GOLD[7])
    # Ember Crown emblem
    lay = em.ember_crown_layer(S, cx, 136, 112, outline=pal.INK, ring=True, ring_w=1.4, star=True)
    # lighten the emblem toward ivory-gold so it reads against burgundy
    lp = lay.load()
    for y in range(30, 250):
        for x in range(10, 126):
            p = lp[x, y]
            if p[3] and p[:3] != INK:
                base = mix(p, ak.rgb(pal.GOLD[8]), 0.28)
                if base[0] > base[2] + 30 and base[1] > 150:
                    base = mix(base, ak.rgb(pal.IVORY[9]), 0.30)
                lp[x, y] = (*base, 255)
    ak.blit(im, lay, 0, 0)
    # tassel hanging at the swallowtail notch
    ak.line(im, [(68, 284), (68, 300)], pal.GOLD[6], 2)
    ph.ell(im, cx, 303, 4.5, 4.0, GOLD, seed=9, dither=0.25)
    for dx in (-3, -1, 1, 3):
        ak.line(im, [(cx + dx, 306), (cx + dx * 1.4, 318)], pal.GOLD[5] if dx < 0 else pal.GOLD[4], 1)
    ak.line(im, [(68, 282), (68, 284)], INK, 1)
    # hanging loops
    for lx in (38, 98):
        ak.line(im, [(lx, 18), (lx, 25)], pal.WOOD[4], 3)
        ak.fill(im, ak.m_rect(S, lx - 2, 22, lx + 2, 24), INK)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# long narrow banner 86x420
# ----------------------------------------------------------------------------
def banner_long():
    W, H = 86, 420
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 43.0
    ph.cyl(im, cx, 38, 6, 13, ph.WOOD, seed=1, hi=0.8, lo=0.1, bounce=0.15)
    for ex in (5, 80):
        ph.ell(im, ex, 9.5, 4.5, 5.5, GOLD, seed=2 + ex, dither=0.25)
    outer = [(14, 18), (72, 18), (72, 374), (43, 404), (14, 374)]
    inner = [(19, 24), (67, 24), (67, 366), (43, 393), (19, 366)]
    cloth = ak.m_poly(S, outer)
    def fn(x, y):
        u = (x - cx) / 29.0
        v = (y - 18) / 386.0
        return 0.46 + 0.15 * math.sin(u * 6.0 + 0.5 * math.sin(v * 7.0)) + 0.07 * math.sin(u * 15.0) + 0.14 * (1 - v) ** 1.6 - 0.10 * v - 0.13 * abs(u) ** 2.4
    ph.shade(im, cloth, BURG, fn, seed=3, dither=0.42, noise=0.06)
    border = ak.m_sub(cloth, ak.m_poly(S, inner))
    ph.shade(im, border, GOLD, lambda x, y: 0.36 + 0.32 * (1 - (y - 18) / 386.0) + 0.10 * math.sin((x + y) * 0.15), seed=4, dither=0.35)
    # emblem: vesica ring with flame
    em.draw_vesica_ring(im, cx, 86, 86, 54, 4.0, ramp=pal.GOLD, dither=0.3)
    ph.ell(im, cx, 90, 11, 11, [ak.rgb(pal.BURG[3]), ak.rgb(pal.BURG[5]), ak.rgb(pal.BURG[7])], seed=5, dither=0.25)
    em.draw_flame(im, cx, 98, 30, 13, ramp=pal.FLAME, levels=3)
    # three diamonds + rays down the field
    for i, yy in enumerate((160, 214, 268)):
        for k in range(8):
            a = math.radians(k * 45.0)
            ph.poly(im, [(cx + math.cos(a) * 8, yy + math.sin(a) * 8), (cx + math.cos(a + 0.32) * 16, yy + math.sin(a + 0.32) * 16), (cx + math.cos(a - 0.32) * 16, yy + math.sin(a - 0.32) * 16)], GOLD, lambda x, y: 0.55, seed=20 + k + i * 8, dither=0.25)
        ph.clover(im, cx, yy, 7.0, [ak.rgb(c) for c in [pal.BURG[5]]][0])
        ph.clover(im, cx, yy, 4.2, pal.GOLD[8])
    # gold band above the tails and tassel at the tip
    ak.fill(im, ak.m_and(cloth, ak.m_rect(S, 14, 344, 72, 347)), pal.GOLD[6])
    ak.line(im, [(43, 396), (43, 410)], pal.GOLD[6], 2)
    ph.ell(im, cx, 412, 4.0, 3.6, GOLD, seed=9, dither=0.25)
    for lx in (27, 59):
        ak.line(im, [(lx, 13), (lx, 20)], pal.WOOD[4], 3)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# stone urn with lilies & roses 104x176
# ----------------------------------------------------------------------------
def _urn(im, cx, top, bot, half_top, half_belly, half_foot, cols=ST, seed=1):
    S = im.size
    # foot block
    ph.rect(im, cx - half_foot - 6, bot - 6, cx + half_foot + 6, bot, cols, lambda x, y: 0.44 + 0.22 * (1 - abs(x - cx) / (half_foot + 7)) - 0.20 * ((y - (bot - 6)) / 6.0), seed=seed)
    # belly profile
    y_rim = top + 8
    hh = bot - 6 - y_rim
    left, right = [], []
    for i in range(19):
        t = i / 18.0
        yy = y_rim + hh * t
        # urn silhouette: narrow at rim, belly at t=0.42, narrow at foot
        if t < 0.42:
            k = t / 0.42
            hw = half_top + (half_belly - half_top) * math.sin(clamp(k) * math.pi * 0.5) ** 0.8
        else:
            k = (t - 0.42) / 0.58
            hw = half_foot + (half_belly - half_foot) * (max(0.0, math.cos(clamp(k) * math.pi * 0.5)) ** 0.85)
        left.append((cx - hw, yy))
        right.append((cx + hw, yy))
    body = ak.m_poly(S, left + list(reversed(right)))
    ph.shade(im, body, cols, lambda x, y: 0.30 + 0.56 * clamp(1.0 - abs((x + 0.5 - (cx - half_belly * 0.25)) / (half_belly * 1.25))) ** 1.2 * (0.75 + 0.25 * (1 - (y - y_rim) / max(1, hh))) + 0.10 * (1 - (y - y_rim) / max(1, hh)), seed=seed + 1, dither=0.4)
    # fluting lines
    for fx in (-0.62, -0.32, 0.0, 0.32, 0.62):
        pts = [(cx + fx * half_belly * (0.55 + 0.45 * math.sin(math.pi * clamp(i / 8.0))), y_rim + 6 + (hh - 14) * i / 8.0) for i in range(9)]
        ak.line(im, pts, pal.STONE[1], 1, mask=body)
    # rim
    rim = ak.m_rrect(S, cx - half_top - 3, top, cx + half_top + 3, top + 10, 3)
    ph.shade(im, rim, cols, lambda x, y: 0.80 - 0.46 * ((y - top) / 10.0) + 0.10 * (1 - abs(x - cx) / (half_top + 4)), seed=seed + 2, dither=0.3)
    # gold band under the rim
    band = ak.m_and(ak.m_rect(S, cx - half_top - 1, top + 12, cx + half_top + 1, top + 16), body)
    ph.shade(im, band, GOLD, lambda x, y: 0.56 - 0.02 * abs(x - cx), seed=seed + 3, dither=0.25)


def flower_vase_tall():
    W, H = 104, 176
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 52.0
    # foliage first (behind blooms)
    for args in ((50, 90, 24, 62, -7, 11, LEAF, 1), (54, 90, 80, 60, 7, 11, LEAF, 2), (49, 90, 36, 70, -4, 10, LEAFW, 3), (56, 90, 70, 72, 4, 10, LEAF, 4), (52, 90, 92, 76, 8, 9, LEAFW, 5), (50, 90, 12, 80, -8, 9, LEAF, 6)):
        ph.leaf_blade(im, args[0], args[1], args[2], args[3], args[4], args[5], args[6], seed=10 + args[7])
    # stems
    for (x1, y1) in ((34, 34), (70, 28), (22, 54), (84, 50), (52, 44)):
        ph.stem_line(im, [(52, 90), (50 + (x1 - 52) * 0.45, 70), (x1, y1)], pal.LEAF[2], 2)
    _urn(im, cx, 86, 176, 22, 33, 17, seed=1)
    # blooms
    ph.bloom(im, 34, 32, 12, "lily", seed=1)
    ph.bloom(im, 70, 26, 11, "lily", seed=2)
    ph.bloom(im, 22, 54, 9, "rose_amber", seed=3)
    ph.bloom(im, 84, 50, 9, "rose_amber", seed=4)
    ph.bloom(im, 52, 44, 8, "rose_burg", seed=5)
    ph.bloom(im, 42, 64, 4.5, "daisy", seed=6)
    ph.bloom(im, 64, 62, 4.5, "daisy", seed=7)
    ph.bloom(im, 14, 74, 4.0, "daisy", seed=8)
    ak.outline(im, pal.INK)
    return im


def flower_vase_small():
    W, H = 72, 110
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 36.0
    for args in ((34, 60, 14, 42, -5, 8, LEAF, 1), (38, 60, 58, 40, 5, 8, LEAFW, 2), (36, 60, 64, 54, 6, 7, LEAF, 3), (35, 60, 8, 58, -6, 7, LEAFW, 4)):
        ph.leaf_blade(im, args[0], args[1], args[2], args[3], args[4], args[5], args[6], seed=20 + args[7])
    for (x1, y1) in ((20, 28), (48, 24), (36, 34), (56, 44)):
        ph.stem_line(im, [(36, 60), (36 + (x1 - 36) * 0.5, 46), (x1, y1)], pal.LEAF[2], 2)
    _urn(im, cx, 58, 110, 15, 23, 12, seed=11)
    ph.bloom(im, 20, 26, 9, "lily", seed=11)
    ph.bloom(im, 48, 22, 8.5, "rose_amber", seed=12)
    ph.bloom(im, 36, 36, 6, "rose_burg", seed=13)
    ph.bloom(im, 56, 44, 5, "daisy", seed=14)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# potted palm-like plants
# ----------------------------------------------------------------------------
def plant_potted():
    W, H = 100, 158
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 50.0
    # pot (dark glazed ceramic with gold band)
    pot_cols = [ak.rgb(pal.LEATHER[1]), ak.rgb(pal.LEATHER[2]), ak.rgb(pal.LEATHER[4]), ak.rgb(pal.LEATHER[5]), ak.rgb(pal.LEATHER[6]), ak.rgb(pal.LEATHER[7])]
    ph.poly(im, [(22, 116), (78, 116), (68, 157), (32, 157)], pot_cols, lambda x, y: 0.30 + 0.52 * clamp(1 - abs((x - 42) / 30.0)) ** 1.2 - 0.10 * ((y - 116) / 42.0), seed=1, dither=0.4)
    rim = ak.m_rrect(S, 18, 102, 82, 118, 4)
    ph.shade(im, rim, pot_cols, lambda x, y: 0.34 + 0.56 * clamp(1 - abs((x - 42) / 34.0)) ** 1.2 + 0.16 * (1 - (y - 102) / 16.0), seed=2, dither=0.35)
    band = ak.m_and(ak.m_rect(S, 25, 124, 75, 129), ak.m_poly(S, [(22, 116), (78, 116), (68, 157), (32, 157)]))
    ph.shade(im, band, GOLD, lambda x, y: 0.50 + 0.22 * (1 - abs(x - cx) / 26.0), seed=3, dither=0.3)
    # leaves: back row darker, front row lighter
    back = ((50, 104, 12, 46, -10, 13, 0.34), (50, 104, 88, 44, 10, 13, 0.36), (50, 104, 30, 20, -8, 13, 0.40), (50, 104, 70, 18, 8, 13, 0.40), (50, 104, 50, 6, 0, 13, 0.46))
    front = ((50, 106, 8, 74, -9, 12, 0.56), (50, 106, 92, 72, 9, 12, 0.56), (50, 106, 22, 86, -6, 11, 0.60), (50, 106, 78, 86, 6, 11, 0.60), (50, 106, 38, 54, -5, 11, 0.66), (50, 106, 63, 54, 5, 11, 0.66))
    for (x0, y0, x1, y1, bow, wd, light) in back + front:
        cols = LEAF if (x1 + y1) % 2 else LEAFW
        ph.leaf_blade(im, x0, y0, x1, y1, bow, wd, cols, seed=int(x1 * 3 + y1), light=light)
    # soil at the rim + small trailing sprigs over the pot
    ak.fill(im, ak.m_ellipse(S, cx, 117, 24, 4), pal.LEATHER[1])
    for (x0, y0, x1, y1, bow) in ((24, 118, 16, 134, -3), (76, 118, 86, 136, 3)):
        ph.leaf_blade(im, x0, y0, x1, y1, bow, 7, LEAF, seed=50 + x0, light=0.5)
    ak.outline(im, pal.INK)
    return im


def plant_small():
    W, H = 64, 88
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 32.0
    pot_cols = [ak.rgb(pal.LEATHER[1]), ak.rgb(pal.LEATHER[2]), ak.rgb(pal.LEATHER[4]), ak.rgb(pal.LEATHER[5]), ak.rgb(pal.LEATHER[6]), ak.rgb(pal.LEATHER[7])]
    ph.poly(im, [(14, 64), (50, 64), (44, 86), (20, 86)], pot_cols, lambda x, y: 0.30 + 0.52 * clamp(1 - abs((x - 27) / 20.0)) ** 1.2 - 0.10 * ((y - 64) / 22.0), seed=1, dither=0.4)
    ph.shade(im, ak.m_rrect(S, 11, 56, 53, 66, 3), pot_cols, lambda x, y: 0.34 + 0.56 * clamp(1 - abs((x - 27) / 22.0)) ** 1.2 + 0.14 * (1 - (y - 56) / 10.0), seed=2, dither=0.35)
    for (x0, y0, x1, y1, bow, wd, light) in ((32, 58, 10, 30, -5, 9, 0.42), (32, 58, 54, 28, 5, 9, 0.42), (32, 58, 22, 10, -4, 10, 0.56), (32, 58, 44, 8, 4, 10, 0.56), (32, 58, 32, 2, 0, 10, 0.62), (32, 58, 6, 52, -4, 8, 0.54), (32, 58, 58, 50, 4, 8, 0.54)):
        cols = LEAF if (x1 + y1) % 2 else LEAFW
        ph.leaf_blade(im, x0, y0, x1, y1, bow, wd, cols, seed=int(x1 * 3 + y1), light=light)
    ak.fill(im, ak.m_ellipse(S, cx, 65, 13, 2.5), pal.LEATHER[1])
    ak.outline(im, pal.INK)
    return im
