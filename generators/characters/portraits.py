"""Character portraits for the UI frame (172x200, full-bleed opaque).

portrait_priest()    - the High Priest: mitre, grey-white beard, ivory & burgundy vestments
portrait_priestess() - the Ember Priestess: ivory wimple, gold circlet, burgundy mantle
"""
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
import charbase as cb  # noqa: E402
import palette as pal  # noqa: E402
from artkit import clamp, hashf, mix  # noqa: E402
from charbase import R, blob, fill_mask, ramp_at  # noqa: E402

W, H = 172, 200
CX, CY = 86.0, 86.0


def _background(im, warm=True):
    S = (W, H)
    m = ak.m_rect(S, 0, 0, W - 1, H - 1)
    cols = [ak.rgb("#0b0a12"), ak.rgb(pal.STONE[0]), ak.rgb(pal.STONE[1]), ak.rgb(pal.STONE[2]), ak.rgb(pal.STONE_W[2]), ak.rgb(pal.STONE_W[3]), ak.rgb(pal.AMBER[2]), ak.rgb(pal.AMBER[4])]
    def fn(x, y):
        d = math.hypot((x - CX + 2) / 70.0, (y - (CY - 8)) / 86.0)
        v = clamp(1.0 - d) ** 1.7
        # painted ambulatory arch behind the sitter
        ang = math.atan2(y - 150, x - CX)
        arch = 0.10 * math.exp(-(((abs(x - CX) - 56) / 7.0) ** 2)) * clamp(1 - (y - 10) / 150.0)
        return 0.06 + 0.72 * v + arch
    fill_mask(im, m, cols, fn, seed=1, dither=0.55, noise=0.06)
    # warm candle glow spots + sparkles
    ak.glow(im, 20, 168, 36, 30, "#ffb45a", strength=0.34, power=2.2, mode="add", levels=5)
    ak.glow(im, 154, 166, 34, 28, "#ff8a34", strength=0.28, power=2.2, mode="add", levels=5)
    ak.glow(im, 150, 30, 28, 24, "#ffd27a", strength=0.20, power=2.0, mode="add", levels=4)
    for i in range(26):
        sx, sy = int(hashf(i, 1, 9) * 164) + 4, int(hashf(i, 2, 9) * 110) + 6
        if hashf(sx, sy, 3) > 0.35:
            ak.put(im, sx, sy, pal.GOLD[7] if i % 3 else pal.GOLD[9])


def _head(im, skin, kind):
    S = (W, H)
    rx, ry = (29.0, 37.0) if kind == "priest" else (27.5, 35.0)
    face = ak.m_or(ak.m_ellipse(S, CX, CY, rx, ry), ak.m_ellipse(S, CX, CY + ry * 0.42, rx * 0.82, ry * 0.62))
    def fn(x, y):
        dx_ = (x - CX) / rx
        dy_ = (y - CY) / ry
        v = 1.0 - clamp(math.hypot(dx_ + 0.32, dy_ + 0.40) / 1.55)
        t = 0.22 + 0.74 * (v ** 1.08)
        if dx_ > 0.40:
            t -= 0.20 * (dx_ - 0.40)
        if dy_ > 0.48:
            t -= 0.15 * (dy_ - 0.48)
        # forehead highlight
        t += 0.10 * math.exp(-(((x - CX + 5) / 13.0) ** 2 + ((y - CY + 22) / 8.0) ** 2))
        return t
    fill_mask(im, face, skin, fn, seed=3, dither=0.3, noise=0.04)
    # ears
    for sgn in (-1, 1):
        blob(im, CX + sgn * rx * 1.02, CY + 6, rx * 0.20, ry * 0.24, skin, seed=5 + sgn, lo=0.16, hi=0.84, dither=0.3)
        blob(im, CX + sgn * rx * 1.03, CY + 7, rx * 0.09, ry * 0.12, [ramp_at(skin, 0.12), ramp_at(skin, 0.3), ramp_at(skin, 0.46)], seed=7 + sgn, lo=0.3, hi=0.8, dither=0.25)
    # cheeks
    for sgn in (-1, 1):
        blob(im, CX + sgn * 15, CY + 13, 8.5, 5.5, [ramp_at(skin, 0.58), ramp_at(skin, 0.74), ramp_at(skin, 0.86)], seed=9 + sgn, lo=0.15, hi=0.85, dither=0.35)
    # eye sockets
    ey = CY - 3
    for sgn in (-1, 1):
        blob(im, CX + sgn * 13, ey, 9.0, 6.0, [ramp_at(skin, 0.24), ramp_at(skin, 0.36), ramp_at(skin, 0.52)], seed=11 + sgn, lo=0.3, hi=0.95, dither=0.35)
    # eyes
    iris = R("BLUE") if kind == "priest" else R("HAIR_AUBURN")
    brow_hair = R("HAIR_WHITE") if kind == "priest" else R("HAIR_AUBURN")
    for sgn in (-1, 1):
        ex = CX + sgn * 13.0
        # sclera
        sc = ak.m_ellipse(S, ex, ey, 6.6, 3.6)
        fill_mask(im, sc, [ak.rgb("#8f8676"), ak.rgb("#d8cdb8"), ak.rgb("#f3ead8")], lambda x, y: 0.86 - 0.20 * (abs(x - ex) / 6.6) - 0.10 * ((y - ey) / 3.6), seed=13 + sgn, dither=0.25)
        # iris
        ir = ak.m_ellipse(S, ex + 0.5, ey, 3.4, 3.6)
        fill_mask(im, ir, [ak.rgb(iris[1]), ak.rgb(iris[3]), ak.rgb(iris[5]), ak.rgb(iris[7]) if len(iris) > 7 else ak.rgb(iris[6])], lambda x, y: 0.90 - 0.28 * ((y - ey + 0.5) / 3.6) - 0.22 * (abs(x - ex - 0.5) / 3.4), seed=15 + sgn, dither=0.25)
        ak.fill(im, ak.m_ellipse(S, ex + 0.5, ey, 1.7, 1.9), "#100c12")
        ak.put(im, int(ex - 1), int(ey - 2), "#fffbe6")
        ak.put(im, int(ex + 1), int(ey + 1), ramp_at(iris, 0.62))
        # upper lid shadow and lower lid
        lid = ak.m_arc_pts if hasattr(ak, "m_arc_pts") else None
        ak.line(im, [(ex - 6, ey - 1), (ex - 3, ey - 3.4), (ex + 3, ey - 3.4), (ex + 6, ey - 1)], ramp_at(skin, 0.08), 2)
        ak.line(im, [(ex - 5, ey + 3.2), (ex, ey + 4.0), (ex + 5, ey + 3.2)], ramp_at(skin, 0.26), 1)
        # brow
        if kind == "priest":
            pts = [(ex - sgn * 9, ey - 8), (ex, ey - 11), (ex + sgn * 10, ey - 9)]
            ak.line(im, pts, ramp_at(brow_hair, 0.36), 4)
            ak.line(im, [(p[0], p[1] - 1) for p in pts], ramp_at(brow_hair, 0.80), 1)
        else:
            pts = [(ex - sgn * 8, ey - 9), (ex, ey - 12), (ex + sgn * 9, ey - 9)]
            ak.line(im, pts, ramp_at(brow_hair, 0.30), 3)
            ak.line(im, [(p[0], p[1] - 1) for p in pts], ramp_at(brow_hair, 0.62), 1)
    # crow's feet / forehead lines
    if kind == "priest":
        for sgn in (-1, 1):
            ak.line(im, [(CX + sgn * 21, ey + 1), (CX + sgn * 25, ey - 1)], ramp_at(skin, 0.28), 1)
            ak.line(im, [(CX + sgn * 21, ey + 3), (CX + sgn * 25, ey + 5)], ramp_at(skin, 0.28), 1)
        for k in range(3):
            yy = int(CY - 24 + k * 4)
            ak.line(im, [(CX - 12 + k * 2, yy), (CX + 12 - k * 2, yy + 1)], ramp_at(skin, 0.40), 1)
        # nasolabial folds
        for sgn in (-1, 1):
            ak.line(im, [(CX + sgn * 8, CY + 8), (CX + sgn * 13, CY + 16), (CX + sgn * 12, CY + 22)], ramp_at(skin, 0.30), 1)
    # nose
    nx = CX + 1
    ny0, ny1 = int(ey + 4), int(CY + 12)
    fill_mask(im, ak.m_rect(S, int(nx - 2), ny0, int(nx + 1), ny1), skin, lambda x, y: 0.92 - 0.10 * (y - ny0) / (ny1 - ny0), seed=17, dither=0.25)
    fill_mask(im, ak.m_rect(S, int(nx + 1), ny0 + 2, int(nx + 5), ny1), [ramp_at(skin, 0.10), ramp_at(skin, 0.24), ramp_at(skin, 0.40)], lambda x, y: 0.42 + 0.25 * (y - ny0) / (ny1 - ny0) - 0.15 * (x - nx - 1) / 4.0, seed=18, dither=0.3)
    # nostrils & tip
    ak.fill(im, ak.m_ellipse(S, nx - 4, ny1 + 2, 3.0, 2.2), ramp_at(skin, 0.16))
    ak.fill(im, ak.m_ellipse(S, nx + 5, ny1 + 2, 3.2, 2.2), ramp_at(skin, 0.20))
    ak.fill(im, ak.m_ellipse(S, nx + 0.5, ny1 + 1, 3.4, 2.6), ramp_at(skin, 0.86))
    ak.fill(im, ak.m_rect(S, int(nx), ny1 + 3, int(nx + 2), ny1 + 5), ramp_at(skin, 0.30))
    return rx, ry


def _vestments_priest(im):
    S = (W, H)
    burg = R("BURG"); gold = R("GOLD"); ivory = R("IVORY")
    # cope shoulders (burgundy), broad cape
    cape = ak.m_poly(S, [(4, H), (10, 164), (34, 148), (58, 146), (CX, 160), (114, 146), (138, 148), (162, 164), (168, H)])
    fill_mask(im, cape, burg, lambda x, y: 0.36 + 0.16 * math.sin((x - CX) / 9.0 + 0.6 * math.sin(y * 0.08)) + 0.14 * (1 - abs(x - CX) / 86.0) - 0.12 * clamp((y - 146) / 54.0), seed=21, dither=0.42, noise=0.06)
    # ivory alb in the centre opening
    alb = ak.m_poly(S, [(62, H), (66, 160), (CX, 150), (106, 160), (110, H)])
    fill_mask(im, alb, ivory, lambda x, y: 0.66 + 0.18 * math.sin((x - CX) / 5.0) * 0.5 + 0.14 * (1 - abs(x - CX) / 26.0) - 0.16 * clamp((y - 150) / 50.0), seed=22, dither=0.42)
    # gold orphrey edges of the cope
    for sgn in (-1, 1):
        op = ak.m_poly(S, [(CX + sgn * 24, 153), (CX + sgn * 36, 150), (CX + sgn * 40, 162), (CX + sgn * 32, H), (CX + sgn * 20, H)])
        fill_mask(im, op, gold, lambda x, y, sgn=sgn: 0.38 + 0.34 * (1 - abs((x - CX - sgn * 29) / 10.0)) + 0.10 * (1 - clamp((y - 150) / 50.0)), seed=23 + sgn, dither=0.34)
        for yy in range(166, H, 12):
            ak.fill(im, ak.m_poly(S, [(CX + sgn * 29, yy - 4), (CX + sgn * 33, yy), (CX + sgn * 29, yy + 4), (CX + sgn * 25, yy)]), ramp_at(burg, 0.52))
    # gold morse at the throat with garnet
    blob(im, CX, 158, 15, 11, gold, seed=25, lo=0.12, hi=0.98, dither=0.3)
    ak.fill(im, ak.m_ellipse(S, CX, 158, 6.0, 5.5), ramp_at(gold, 0.16))
    blob(im, CX, 158, 4.6, 4.6, burg, seed=26, lo=0.25, hi=0.95, dither=0.2)
    ak.put(im, CX - 2, 155, "#ffe6d6")


def _vestments_priestess(im):
    S = (W, H)
    burg = R("BURG"); gold = R("GOLD"); linen = R("LINEN")
    cape = ak.m_poly(S, [(2, H), (8, 166), (30, 150), (56, 146), (CX, 158), (116, 146), (142, 150), (164, 166), (170, H)])
    fill_mask(im, cape, burg, lambda x, y: 0.38 + 0.16 * math.sin((x - CX) / 8.0 + 0.6 * math.sin(y * 0.08)) + 0.14 * (1 - abs(x - CX) / 86.0) - 0.12 * clamp((y - 146) / 54.0), seed=31, dither=0.42, noise=0.06)
    # gold embroidered border along the neckline
    for sgn in (-1, 1):
        op = ak.m_poly(S, [(CX + sgn * 20, 154), (CX + sgn * 30, 150), (CX + sgn * 34, 162), (CX + sgn * 16, 174)])
        fill_mask(im, op, gold, lambda x, y, sgn=sgn: 0.40 + 0.32 * (1 - abs((x - CX - sgn * 26) / 12.0)), seed=33 + sgn, dither=0.34)
    # ivory wimple under the chin spreading over the shoulders
    wim = ak.m_poly(S, [(52, 168), (62, 140), (CX, 132), (110, 140), (120, 168), (CX, 182)])
    fill_mask(im, wim, linen, lambda x, y: 0.66 + 0.20 * (1 - abs(x - CX) / 40.0) + 0.10 * math.sin((x - CX) / 6.0) - 0.14 * clamp((y - 132) / 50.0), seed=35, dither=0.38)
    # gold pectoral cross with garnet
    ak.fill(im, ak.m_rect(S, CX - 2, 166, CX + 2, 192), ramp_at(gold, 0.72))
    ak.fill(im, ak.m_rect(S, CX - 9, 173, CX + 9, 177), ramp_at(gold, 0.72))
    ak.fill(im, ak.m_rect(S, CX - 1, 167, CX + 1, 190), ramp_at(gold, 0.94))
    blob(im, CX, 175, 3.4, 3.4, burg, seed=36, lo=0.25, hi=0.95, dither=0.2)
    ak.put(im, CX - 1, 174, "#ffe6d6")


def _priest(im):
    S = (W, H)
    skin = R("SKIN_FAIR"); hair = R("HAIR_WHITE"); gold = R("GOLD"); ivory = R("IVORY"); burg = R("BURG")
    _vestments_priest(im)
    _head(im, skin, "priest")
    # grey hair at the temples
    for sgn in (-1, 1):
        hm = ak.m_or(ak.m_ellipse(S, CX + sgn * 27, CY - 12, 8, 15), ak.m_ellipse(S, CX + sgn * 30, CY + 4, 6, 11))
        fill_mask(im, hm, hair, lambda x, y: 0.28 + 0.34 * (1 - clamp(math.hypot((x - CX - sgn * 28) / 9.0, (y - CY + 8) / 16.0))) + 0.14 * (hashf(x // 2, y, 3) - 0.5), seed=41 + sgn, dither=0.42, noise=0.10)
    # beard: full, flowing, parted around the mouth
    by = CY + 12
    bm = ak.m_poly(S, [(CX - 30, by - 4), (CX - 16, by + 8), (CX - 6, by + 2), (CX, by + 6), (CX + 6, by + 2), (CX + 16, by + 8), (CX + 30, by - 4),
                       (CX + 34, by + 26), (CX + 30, by + 58), (CX + 18, by + 92), (CX + 6, by + 104), (CX - 6, by + 104), (CX - 18, by + 92), (CX - 30, by + 58), (CX - 34, by + 26)])
    def bfn(x, y):
        u = (x - CX) / 34.0
        v = clamp((y - by) / 100.0)
        return 0.26 + 0.42 * (1 - abs(u) * 0.9) + 0.15 * math.sin(u * 5.0 + 0.5 * math.sin(v * 9.0)) + 0.18 * (1 - v) - 0.06 * v
    fill_mask(im, bm, hair, bfn, seed=44, dither=0.44, noise=0.10)
    for u in (-0.66, -0.34, 0.0, 0.34, 0.66):
        pts = [(CX + u * 33 + 2 * math.sin(k * 0.8 + u * 3), by + 14 + k * 11) for k in range(8)]
        ak.line(im, pts, ramp_at(hair, 0.96) if abs(u) < 0.45 else ramp_at(hair, 0.66), 1, mask=bm)
    # mouth & moustache
    my = CY + 20
    ak.fill(im, ak.m_ellipse(S, CX, my, 9, 2.6), ramp_at(R("RED"), 0.16))
    ak.fill(im, ak.m_ellipse(S, CX, my, 6, 1.4), ramp_at(R("RED"), 0.34))
    for sgn in (-1, 1):
        mk = ak.m_poly(S, [(CX, my - 5), (CX + sgn * 7, my - 7), (CX + sgn * 18, my - 2), (CX + sgn * 22, my + 8), (CX + sgn * 12, my + 3), (CX + sgn * 6, my + 1)])
        fill_mask(im, mk, hair, lambda x, y: 0.58 + 0.28 * (1 - abs(x - CX) / 20.0) - 0.10 * (y - my + 4) / 12.0, seed=46 + sgn, dither=0.35, noise=0.08)
    # ---- mitre (tall, pointed, ivory with gold trim and jewels)
    base_y = CY - 25
    mit = ak.m_poly(S, [(CX - 31, base_y + 4), (CX - 29, base_y - 22), (CX - 12, base_y - 48), (CX, base_y - 66), (CX + 12, base_y - 48), (CX + 29, base_y - 22), (CX + 31, base_y + 4)])
    fill_mask(im, mit, ivory, lambda x, y: 0.60 + 0.24 * (1 - abs((x - CX + 6) / 32.0)) + 0.06 * math.sin(x * 0.35) - 0.10 * clamp((y - (base_y - 66)) / 70.0) * 0.4, seed=50, dither=0.4, noise=0.05)
    # gold lappets/trim along the sloping edges
    for sgn in (-1, 1):
        ak.line(im, [(CX + sgn * 31, base_y + 4), (CX + sgn * 29, base_y - 22), (CX + sgn * 12, base_y - 48), (CX, base_y - 66)], ramp_at(gold, 0.72), 4)
        ak.line(im, [(CX + sgn * 28, base_y + 3), (CX + sgn * 26, base_y - 21), (CX + sgn * 11, base_y - 45), (CX, base_y - 61)], ramp_at(gold, 0.94), 1)
        # embroidered half-medallions on each face of the mitre
        mm = ak.m_ellipse(S, CX + sgn * 17, base_y - 18, 8.5, 11.5)
        fill_mask(im, mm, [ramp_at(gold, 0.22), ramp_at(gold, 0.42), ramp_at(gold, 0.62)], lambda x, y: 0.60 - 0.04 * abs(x - CX - sgn * 17) - 0.02 * abs(y - (base_y - 18)), seed=52 + sgn, dither=0.3)
        ak.fill(im, ak.m_ellipse(S, CX + sgn * 17, base_y - 18, 4.0, 6.5), ramp_at(burg, 0.5))
        ak.fill(im, ak.m_ellipse(S, CX + sgn * 16, base_y - 20, 1.8, 2.6), ramp_at(gold, 0.92))
    # central titulus with cross
    tb = ak.m_poly(S, [(CX - 6, base_y + 3), (CX - 5, base_y - 36), (CX, base_y - 64), (CX + 5, base_y - 36), (CX + 6, base_y + 3)])
    fill_mask(im, tb, gold, lambda x, y: 0.44 + 0.32 * (1 - abs(x - CX) / 7.0) + 0.10 * (1 - clamp((y - (base_y - 60)) / 64.0)), seed=54, dither=0.3)
    ak.fill(im, ak.m_rect(S, CX - 1, base_y - 42, CX + 2, base_y - 14), ramp_at(gold, 0.10))
    ak.fill(im, ak.m_rect(S, CX - 8, base_y - 35, CX + 9, base_y - 32), ramp_at(gold, 0.10))
    ak.fill(im, ak.m_ellipse(S, CX, base_y - 40, 3.2, 3.2), ramp_at(gold, 0.92))
    # jewelled circlet at the base
    band_ = ak.m_rrect(S, CX - 34, base_y - 3, CX + 34, base_y + 10, 4)
    fill_mask(im, band_, gold, lambda x, y: 0.34 + 0.46 * clamp(1 - abs((x - CX + 7) / 36.0)) ** 1.2 + 0.10 * (1 - (y - (base_y - 3)) / 13.0), seed=56, dither=0.34)
    ak.fill(im, ak.m_and(band_, ak.m_rect(S, 0, base_y + 7, W, base_y + 11)), ramp_at(gold, 0.14))
    for gx, cols in ((CX - 22, R("BURG")), (CX, R("CYAN")), (CX + 22, R("BURG"))):
        blob(im, gx, base_y + 3, 5.6, 6.0, cols, seed=58 + int(gx), lo=0.22, hi=0.96, dither=0.22)
        blob(im, gx, base_y + 3, 2.4, 2.6, R("GOLD"), seed=59 + int(gx), lo=0.6, hi=0.98, dither=0.2)
        ak.put(im, int(gx - 2), int(base_y), "#fffbe6")


def _priestess(im):
    S = (W, H)
    skin = R("SKIN_PALE"); linen = R("LINEN"); gold = R("GOLD"); hair = R("HAIR_AUBURN"); burg = R("BURG")
    _vestments_priestess(im)
    # ---- veil / wimple behind and around the face
    veil = ak.m_or(ak.m_ellipse(S, CX, CY - 6, 46, 56), ak.m_poly(S, [(CX - 46, CY - 4), (CX - 52, 168), (CX + 52, 168), (CX + 46, CY - 4)]))
    veil = ak.m_and(veil, ak.m_rect(S, 0, 24, W, 178))
    def vfn(x, y):
        u = (x - CX) / 40.0
        v = clamp((y - 30) / 140.0)
        return 0.60 + 0.16 * math.sin(u * 5.0 + 0.5 * math.sin(v * 7.0)) + 0.16 * (1 - abs(u) * 0.8) + 0.10 * (1 - v) - 0.12 * v
    fill_mask(im, veil, linen, vfn, seed=60, dither=0.42, noise=0.06)
    # inner shadowed rim around the face opening
    op = ak.m_or(ak.m_ellipse(S, CX, CY, 28.0, 35.5), ak.m_ellipse(S, CX, CY + 15, 23, 22))
    ring_ = ak.m_and(veil, ak.m_sub(ak.m_ellipse(S, CX, CY + 2, 34, 42), op))
    fill_mask(im, ring_, [ramp_at(linen, 0.20), ramp_at(linen, 0.34), ramp_at(linen, 0.50)], lambda x, y: 0.36 + 0.22 * (1 - abs(x - CX) / 40.0) + 0.12 * clamp((CY + 40 - y) / 60.0), seed=61, dither=0.36)
    # face
    _head(im, skin, "priestess")
    # auburn hair parted at the brow
    for sgn in (-1, 1):
        hm = ak.m_poly(S, [(CX + sgn * 1, CY - 36), (CX + sgn * 18, CY - 34), (CX + sgn * 29, CY - 18), (CX + sgn * 27, CY - 2), (CX + sgn * 22, CY - 16), (CX + sgn * 12, CY - 26)])
        fill_mask(im, hm, hair, lambda x, y: 0.34 + 0.34 * (1 - clamp(math.hypot((x - CX - sgn * 12) / 20.0, (y - CY + 26) / 16.0))) + 0.12 * math.sin(x * 0.6 + y * 0.3), seed=63 + sgn, dither=0.4, noise=0.08)
    # wimple chin cloth under the face
    chin = ak.m_poly(S, [(CX - 26, CY + 26), (CX - 12, CY + 44), (CX, CY + 50), (CX + 12, CY + 44), (CX + 26, CY + 26), (CX + 30, 150), (CX - 30, 150)])
    fill_mask(im, chin, linen, lambda x, y: 0.68 - 0.30 * clamp((y - (CY + 26)) / 42.0) + 0.10 * math.sin((x - CX) / 6.0), seed=65, dither=0.38)
    for sgn in (-1, 1):
        ak.line(im, [(CX + sgn * 20, CY + 32), (CX + sgn * 24, 148)], ramp_at(linen, 0.40), 1)
    # gold circlet with a garnet over the brow
    cr = ak.m_and(ak.m_ring(S, CX, CY - 16, 30.5, 24.0, 4.0), ak.m_rect(S, 0, CY - 44, W, CY - 14))
    fill_mask(im, cr, gold, lambda x, y: 0.42 + 0.40 * clamp(1 - abs((x - CX + 6) / 32.0)) ** 1.2 + 0.10 * (1 - clamp((y - (CY - 44)) / 26.0)), seed=67, dither=0.32)
    ak.fill(im, ak.m_ellipse(S, CX, CY - 37, 5.0, 5.4), ramp_at(gold, 0.18))
    blob(im, CX, CY - 37, 3.8, 4.2, burg, seed=68, lo=0.25, hi=0.96, dither=0.2)
    ak.put(im, int(CX - 2), int(CY - 40), "#ffe6d6")
    for sgn in (-1, 1):
        blob(im, CX + sgn * 16, CY - 38, 3.0, 3.2, R("CYAN"), seed=69 + sgn, lo=0.25, hi=0.95, dither=0.2)
        ak.put(im, int(CX + sgn * 16 - 1), int(CY - 39), "#fffbe6")
    # small drop earrings
    for sgn in (-1, 1):
        ak.fill(im, ak.m_ellipse(S, CX + sgn * 29, CY + 12, 2.2, 2.2), ramp_at(gold, 0.80))
        ak.fill(im, ak.m_ellipse(S, CX + sgn * 29, CY + 16, 1.8, 2.6), ramp_at(burg, 0.62))


def build(kind="priest"):
    im = ak.new_rgba(W, H)
    _background(im)
    if kind == "priest":
        _priest(im)
        meta = {"name": "portrait_priest", "subject": "high_priest", "size": [W, H], "origin": [0, 0]}
    else:
        _priestess(im)
        meta = {"name": "portrait_priestess", "subject": "priestess_ember", "size": [W, H], "origin": [0, 0]}
    return im, meta


def portrait_priest():
    return build("priest")[0]


def portrait_priestess():
    return build("priestess")[0]
