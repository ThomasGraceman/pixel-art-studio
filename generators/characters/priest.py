"""The High Priest: hero character behind the altar, both arms raised in blessing.

Ivory alb with gold embroidery and a burgundy cope, jewelled gold mitre,
grey-white beard, open hands raised in a ceremonial gesture.  Canvas 380x400,
cropped to the opaque bbox; origin = bottom-centre.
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
from charbase import R, blob, fill_mask, ramp_at, tube  # noqa: E402
from PIL import ImageDraw  # noqa: E402

PW, PH = 380, 400


def build_priest():
    # temporarily widen the shared canvas constants for this build (charbase helpers use im.size)
    im = ak.new_rgba(PW, PH)
    S = (PW, PH)
    cx = 190.0
    feet = 388.0
    h = 300.0
    top = feet - h
    skin = R("SKIN_FAIR")
    hair = R("HAIR_WHITE")
    ivory = R("IVORY")
    linen = R("LINEN")
    burg = R("BURG")
    gold = R("GOLD")
    INK = ak.rgb(pal.INK)

    head_c = top + 0.070 * h
    head_rx = 0.047 * h * 1.06
    head_ry = 0.068 * h * 1.03
    sh_y = top + 0.152 * h
    sh_hw = 0.110 * h * 1.06
    waist_y = top + 0.44 * h
    hem_hw = 0.170 * h * 1.12

    def body_half(y):
        if y <= waist_y:
            t = clamp((y - sh_y) / (waist_y - sh_y))
            return sh_hw + (sh_hw * 0.88 - sh_hw) * (t ** 1.3)
        t = clamp((y - waist_y) / (feet - waist_y))
        return sh_hw * 0.88 + (hem_hw - sh_hw * 0.88) * (t ** 0.92)

    def mask_rows(rows):
        m = ak.blank_mask(S)
        d = ImageDraw.Draw(m)
        for y, x0, x1 in rows:
            d.rectangle([int(round(x0)), int(y), int(round(x1)), int(y)], fill=255)
        return m

    # ---------------------------------------------------------------- 1. cope behind
    back_rows = []
    for y in range(int(sh_y - 2), int(feet - 18) + 1):
        t = clamp((y - sh_y) / (feet - 18 - sh_y), 0.0, 1.0)
        hw = 48 + 30 * (t ** 0.9)
        back_rows.append((y, cx - hw, cx + hw))
    bm = mask_rows(back_rows)
    fill_mask(im, bm, burg, lambda x, y: 0.30 + 0.14 * math.sin((x - cx) / 9.0 + 0.4 * math.sin((y - sh_y) * 0.045)) * (0.4 + 0.6 * clamp((y - sh_y) / 250.0)) - 0.14 * clamp((y - sh_y) / 250.0) + 0.10 * (1 - abs(x - cx) / 80.0), seed=1, dither=0.42, noise=0.06)
    # gold hem on the back of the cope
    hm = ak.m_and(bm, ak.m_rect(S, 0, int(feet - 26), PW, int(feet - 18)))
    fill_mask(im, hm, gold, lambda x, y: 0.44 + 0.16 * math.sin((x - cx) * 0.22) + 0.10 * (1 - (y - (feet - 26)) / 8.0), seed=2, dither=0.32)

    # ---------------------------------------------------------------- 2. ivory alb
    alb_rows = [(y, cx - body_half(y), cx + body_half(y)) for y in range(int(sh_y - 3), int(feet) + 1)]
    am = mask_rows(alb_rows)
    am = ak.m_or(am, ak.m_ellipse(S, cx - sh_hw + 5, sh_y + 7, 11, 10), ak.m_ellipse(S, cx + sh_hw - 5, sh_y + 7, 11, 10))
    def alb_fn(x, y):
        v = clamp((y - sh_y) / (feet - sh_y))
        u = (x - cx) / (sh_hw * 1.9)
        fold = 0.66 + 0.14 * math.sin(u * 8.0 + 0.8 * math.sin(v * 6.5)) * (0.30 + 0.70 * v) + 0.05 * math.sin(u * 19.0 + v * 4.0)
        fold += 0.16 * (1.0 - abs(u) * 0.9) - 0.22 * (v ** 1.6) + 0.05 * (1 - v)
        return fold
    fill_mask(im, am, ivory, alb_fn, seed=3, dither=0.42, noise=0.05)
    # darker right-hand side fold shading
    px = im.load()
    mp = am.load()
    bb = am.getbbox()
    for y in range(bb[1], bb[3]):
        for x in range(int(cx) + 3, bb[2]):
            if mp[x, y]:
                px[x, y] = (*mix(px[x, y], ak.rgb(ivory[2]), clamp((x - cx) / (sh_hw * 2.0)) * 0.26), 255)
    # burgundy hem embroidery band with gold lines and small crosses
    hem = ak.m_and(am, ak.m_rect(S, 0, int(feet - 14), PW, int(feet - 1)))
    fill_mask(im, hem, burg, lambda x, y: 0.42 + 0.14 * math.sin((x - cx) * 0.30 + 0.4) + 0.08 * (1 - (y - (feet - 14)) / 13.0), seed=4, dither=0.32)
    for yy in (feet - 15, feet - 1):
        ak.fill(im, ak.m_and(am, ak.m_rect(S, 0, int(yy), PW, int(yy) + 1)), ramp_at(gold, 0.80))
    gx = cx - 52
    while gx <= cx + 52:
        if abs(gx - cx) < 15 or True:
            ix = int(gx)
            ak.fill(im, ak.m_rect(S, ix - 1, int(feet - 11), ix + 1, int(feet - 5)), ramp_at(gold, 0.84))
            ak.fill(im, ak.m_rect(S, ix - 3, int(feet - 9), ix + 3, int(feet - 8)), ramp_at(gold, 0.84))
        gx += 13
    # alb vertical gold pin-stripes near the centre opening
    for sgn in (-1, 1):
        ak.fill(im, ak.m_and(ak.m_rect(S, int(cx + sgn * 28), int(sh_y + 14), int(cx + sgn * 28) + 1, int(feet - 16)), am), ramp_at(gold, 0.66))

    # ---------------------------------------------------------------- 3. stole bands
    for sgn in (-1, 1):
        x0 = cx + sgn * 10 if sgn > 0 else cx - 24
        x1 = x0 + 14
        sm = ak.m_and(ak.m_rect(S, int(x0), int(sh_y + 12), int(x1), int(feet - 62)), am)
        fill_mask(im, sm, gold, lambda x, y, x0=x0: 0.40 + 0.30 * (1 - abs((x - x0 - 7) / 8.0)) + 0.10 * (1 - clamp((y - sh_y - 12) / 190.0)), seed=5 + sgn, dither=0.34)
        ak.fill(im, ak.m_and(ak.m_rect(S, int(x0), int(sh_y + 12), int(x0) + 1, int(feet - 62)), sm), ramp_at(gold, 0.86))
        ak.fill(im, ak.m_and(ak.m_rect(S, int(x1) - 1, int(sh_y + 12), int(x1), int(feet - 62)), sm), ramp_at(gold, 0.14))
        yy = sh_y + 40
        while yy < feet - 80:
            # burgundy lozenge + ivory cross bar
            ak.fill(im, ak.m_poly(S, [(x0 + 7, yy - 8), (x0 + 12, yy), (x0 + 7, yy + 8), (x0 + 2, yy)]), ramp_at(burg, 0.5))
            ak.fill(im, ak.m_rect(S, int(x0 + 6), int(yy - 3), int(x0 + 8), int(yy + 3)), ramp_at(ivory, 0.95))
            yy += 34
        # fringe at the stole end
        for fx in range(int(x0), int(x1) + 1, 2):
            ak.put(im, fx, int(feet - 61), ramp_at(gold, 0.74))

    # ---------------------------------------------------------------- 4. cope front panels
    for sgn in (-1, 1):
        rows = []
        for y in range(int(sh_y - 2), int(feet - 16) + 1):
            t = clamp((y - sh_y) / (feet - 16 - sh_y), 0.0, 1.0)
            inner = 36 + 2 * math.sin(t * 3.0) - 6 * t
            outer = 50 + 28 * (t ** 0.9)
            if sgn > 0:
                rows.append((y, cx + inner, cx + outer))
            else:
                rows.append((y, cx - outer, cx - inner))
        pm = mask_rows(rows)
        def pfn(x, y, sgn=sgn):
            t = clamp((y - sh_y) / (feet - 16 - sh_y))
            d = (abs(x - cx) - (36 + 22 * t))
            fold = 0.34 + 0.16 * math.sin(d / 5.0 + 0.6 * math.sin(t * 7.0)) * (0.35 + 0.65 * t) + 0.10 * (1 - t) - 0.10 * t + 0.10 * (1 if sgn < 0 else -0.4)
            return fold
        fill_mask(im, pm, burg, pfn, seed=7 + sgn, dither=0.42, noise=0.06)
        # gold orphrey strip along the inner edge
        st = []
        for y in range(int(sh_y - 2), int(feet - 16) + 1):
            t = clamp((y - sh_y) / (feet - 16 - sh_y), 0.0, 1.0)
            inner = 36 + 2 * math.sin(t * 3.0) - 6 * t
            if sgn > 0:
                st.append((y, cx + inner, cx + inner + 9))
            else:
                st.append((y, cx - inner - 9, cx - inner))
        stm = mask_rows(st)
        fill_mask(im, stm, gold, lambda x, y, sgn=sgn: 0.40 + 0.34 * (1 - abs((abs(x - cx) - (36 + 4))) / 6.0) + 0.08 * (1 - clamp((y - sh_y) / 250.0)), seed=9 + sgn, dither=0.32)
        # little gold crosses on the orphrey
        yy = sh_y + 30
        while yy < feet - 40:
            t = (yy - sh_y) / (feet - 16 - sh_y)
            ccx = cx + sgn * (36 + 2 * math.sin(t * 3.0) - 6 * t + 4.5)
            ak.fill(im, ak.m_rect(S, int(ccx) - 1, int(yy) - 4, int(ccx) + 1, int(yy) + 4), ramp_at(burg, 0.5))
            ak.fill(im, ak.m_rect(S, int(ccx) - 3, int(yy) - 1, int(ccx) + 3, int(yy) + 1), ramp_at(burg, 0.5))
            yy += 32
        # bottom hem band of the panel
        bhem = ak.m_and(pm, ak.m_rect(S, 0, int(feet - 24), PW, int(feet - 16)))
        fill_mask(im, bhem, [ramp_at(gold, 0.3), ramp_at(gold, 0.55), ramp_at(gold, 0.8)], lambda x, y: 0.50 + 0.20 * math.sin((x - cx) * 0.3), seed=11 + sgn, dither=0.3)
        # Ember Crown embroidered on each panel (small, facing the nave)
        # (drawn as a simple gold cross-lozenge to keep the silhouette clean)
        for yy in (int(sh_y + 86), int(sh_y + 150)):
            ccx = cx + sgn * (36 + 2 * math.sin((yy - sh_y) / (feet - 16 - sh_y) * 3.0) - 6 * (yy - sh_y) / (feet - 16 - sh_y) + 29)
            ak.fill(im, ak.m_poly(S, [(ccx, yy - 9), (ccx + 7, yy), (ccx, yy + 9), (ccx - 7, yy)]), ramp_at(gold, 0.74))
            ak.fill(im, ak.m_poly(S, [(ccx, yy - 4), (ccx + 3, yy), (ccx, yy + 4), (ccx - 3, yy)]), ramp_at(burg, 0.5))

    # ---------------------------------------------------------------- 5. cope collar & morse
    collar = ak.m_ellipse(S, cx, sh_y + 10, 47, 21)
    fill_mask(im, collar, burg, lambda x, y: 0.40 + 0.22 * (1 - abs(x - cx) / 48.0) + 0.14 * (1 - (y - (sh_y - 11)) / 42.0), seed=13, dither=0.4)
    crim = ak.m_and(collar, ak.m_sub(collar, ak.m_shift(collar, 0, 3)))
    ak.fill(im, crim, ramp_at(gold, 0.74))
    # gold morse (clasp) with a garnet
    blob(im, cx, sh_y + 14, 15, 12, gold, seed=14, lo=0.12, hi=0.98, dither=0.3)
    ak.fill(im, ak.m_ellipse(S, cx, sh_y + 14, 6.5, 6.5), ramp_at(gold, 0.16))
    blob(im, cx, sh_y + 14, 5.0, 5.0, burg, seed=15, lo=0.25, hi=0.95, dither=0.2)
    ak.put(im, int(cx - 2), int(sh_y + 11), "#ffe6d6")

    # ---------------------------------------------------------------- 6. raised arms
    for sgn in (-1, 1):
        p0 = (cx + sgn * (sh_hw - 2), sh_y + 10)
        p1 = (cx + sgn * 104, sh_y - 40)
        tube(im, p0, p1, 44, 42, ivory, seed=20 + sgn, lo=0.26, hi=0.94)
        # fold lines on the sleeve
        for k in (-0.28, 0.05, 0.32):
            ox = sgn * -10
            ak.line(im, [(p0[0] + (p1[0] - p0[0]) * 0.35 + k * 14, p0[1] + (p1[1] - p0[1]) * 0.35 + 16), (p0[0] + (p1[0] - p0[0]) * 0.72 + k * 9, p0[1] + (p1[1] - p0[1]) * 0.72 + 10)], ramp_at(ivory, 0.30), 1)
        ex, ey = p1
        # hanging bell cuff
        bell_pts = [(ex + sgn * 24, ey - 12), (ex - sgn * 22, ey + 12), (ex - sgn * 30, ey + 62), (ex + sgn * 16, ey + 72)]
        bell = ak.m_poly(S, bell_pts)
        fill_mask(im, bell, ivory, lambda x, y, ex=ex, ey=ey: 0.34 + 0.44 * (1 - abs(x - ex - sgn * 2) / 34.0) + 0.14 * (1 - clamp((y - ey) / 70.0)) - 0.10 * clamp((y - ey) / 70.0), seed=22 + sgn, dither=0.42, noise=0.05)
        # cuff trim: burgundy band + gold line
        cm = ak.m_poly(S, [(ex - sgn * 26, ey + 52), (ex + sgn * 18, ey + 44), (ex + sgn * 17, ey + 56), (ex - sgn * 28, ey + 64)])
        fill_mask(im, cm, burg, lambda x, y: 0.44 + 0.16 * math.sin(x * 0.2), seed=24 + sgn, dither=0.3)
        ak.line(im, [(ex - sgn * 25, ey + 51), (ex + sgn * 18, ey + 43)], ramp_at(gold, 0.82), 2)
        ak.line(im, [(ex - sgn * 28, ey + 64), (ex + sgn * 17, ey + 56)], ramp_at(gold, 0.70), 2)
        # gold embroidery stripes on the bell cuff
        for k in (0.3, 0.55, 0.8):
            ak.line(im, [(ex + sgn * (10 - 26 * k), ey + 10 - 4 * k), (ex + sgn * (6 - 30 * k), ey + 50 + 14 * k)], ramp_at(gold, 0.64), 1)
        # hand raised above the cuff, palm open, fingers spread
        hx, hy = ex + sgn * 5, ey - 22
        blob(im, hx, hy, 11.5, 13.0, skin, seed=26 + sgn, lo=0.25, hi=0.98, dither=0.3, lx=-0.3, ly=-0.35)
        # palm crease
        ak.line(im, [(hx - 5, hy + 1), (hx + 3, hy - 2)], ramp_at(skin, 0.36), 1)
        # fingers fanning outward/up
        fingers = [(-0.50, -1.0, 17), (-0.22, -1.0, 20), (0.06, -1.0, 20), (0.34, -0.95, 17)]
        for k, (fx, fy, ln) in enumerate(fingers):
            bx_, by_ = hx + sgn * fx * 9 + sgn * 2, hy + fy * 7
            tx_, ty_ = hx + sgn * fx * ln * 1.05 + sgn * 3, hy - ln * 0.95
            ak.line(im, [(bx_, by_), (tx_, ty_)], ramp_at(skin, 0.62), 4)
            ak.line(im, [(bx_ - 1, by_), (tx_ - 1, ty_)], ramp_at(skin, 0.88), 1)
            ak.fill(im, ak.m_ellipse(S, tx_, ty_, 2.2, 2.4), ramp_at(skin, 0.80))
        # thumb pointing inward/up
        ak.line(im, [(hx - sgn * 6, hy + 4), (hx - sgn * 15, hy - 8), (hx - sgn * 16, hy - 15)], ramp_at(skin, 0.66), 4)
        ak.fill(im, ak.m_ellipse(S, hx - sgn * 16, hy - 15, 2.4, 2.6), ramp_at(skin, 0.84))

    # ---------------------------------------------------------------- 7. neck & head
    neck = ak.m_rect(S, cx - 7, head_c + 12, cx + 7, sh_y + 14)
    fill_mask(im, neck, skin, lambda x, y: 0.46 - 0.26 * clamp((x - cx + 7) / 14.0) + 0.05 * (1 - (y - head_c) / 30.0), seed=30, dither=0.3)

    face_m = ak.m_or(ak.m_ellipse(S, cx, head_c, head_rx, head_ry), ak.m_ellipse(S, cx, head_c + head_ry * 0.45, head_rx * 0.82, head_ry * 0.62))
    def face_fn(x, y):
        dx_ = (x - cx) / head_rx
        dy_ = (y - head_c) / head_ry
        v = 1.0 - clamp(math.hypot(dx_ + 0.30, dy_ + 0.38) / 1.55)
        t = 0.24 + 0.72 * (v ** 1.1)
        if dx_ > 0.42:
            t -= 0.18 * (dx_ - 0.42)
        if dy_ > 0.50:
            t -= 0.14 * (dy_ - 0.50)
        return t
    fill_mask(im, face_m, skin, face_fn, seed=31, dither=0.32, noise=0.045)
    # cheeks, forehead lines
    for sgn in (-1, 1):
        blob(im, cx + sgn * head_rx * 0.52, head_c + head_ry * 0.28, head_rx * 0.30, head_ry * 0.19, [ramp_at(skin, 0.62), ramp_at(skin, 0.78), ramp_at(skin, 0.88)], seed=32 + sgn, lo=0.2, hi=0.9, dither=0.3)
        blob(im, cx + sgn * head_rx * 1.03, head_c + head_ry * 0.06, head_rx * 0.22, head_ry * 0.26, skin, seed=34 + sgn, lo=0.16, hi=0.82, dither=0.3)
    for k in range(3):
        yy = int(head_c - head_ry * (0.66 - k * 0.10))
        ak.line(im, [(cx - 7 + k, yy), (cx + 7 - k, yy + 1)], ramp_at(skin, 0.42), 1)
    # eyes (kind, slightly narrowed)
    ey = head_c - 2
    eye_dx = head_rx * 0.46
    dark = ramp_at(skin, 0.03)
    brow = ramp_at(hair, 0.30)
    for sgn in (-1, 1):
        ex = cx + sgn * eye_dx
        ak.fill(im, ak.m_rect(S, int(ex - 5), int(ey - 4), int(ex + 5), int(ey + 4)), ramp_at(skin, 0.30))
        ak.fill(im, ak.m_rect(S, int(ex - 4), int(ey - 2), int(ex + 4), int(ey + 2)), "#efe6d6")
        ak.fill(im, ak.m_rect(S, int(ex - 2 + (1 if sgn > 0 else 0)), int(ey - 2), int(ex + 2 + (1 if sgn > 0 else 0)), int(ey + 2)), R("SKIN_TAN")[2])
        ak.fill(im, ak.m_rect(S, int(ex - 1 + (1 if sgn > 0 else 0)), int(ey - 1), int(ex + 1 + (1 if sgn > 0 else 0)), int(ey + 1)), dark)
        ak.put(im, int(ex - 1 + (1 if sgn > 0 else 0)), int(ey - 2), "#fffbe6")
        ak.line(im, [(int(ex - 5), int(ey - 3)), (int(ex), int(ey - 4)), (int(ex + 5), int(ey - 3))], brow, 2)
        ak.line(im, [(int(ex - 5), int(ey - 6)), (int(ex), int(ey - 8)), (int(ex + 5), int(ey - 6))], ramp_at(hair, 0.45), 2)
        ak.line(im, [(int(ex - 4), int(ey + 3)), (int(ex + 4), int(ey + 3))], ramp_at(skin, 0.30), 1)
    # nose
    ak.fill(im, ak.m_rect(S, int(cx + 1), int(ey + 3), int(cx + 3), int(head_c + 11)), ramp_at(skin, 0.28))
    ak.fill(im, ak.m_rect(S, int(cx - 2), int(ey + 3), int(cx), int(head_c + 10)), ramp_at(skin, 0.88))
    ak.fill(im, ak.m_rect(S, int(cx - 3), int(head_c + 11), int(cx + 4), int(head_c + 13)), ramp_at(skin, 0.24))
    ak.put(im, int(cx - 2), int(head_c + 12), ramp_at(skin, 0.08))
    ak.put(im, int(cx + 3), int(head_c + 12), ramp_at(skin, 0.08))
    # mouth (kind, gentle smile) with lips
    my = int(head_c + 0.045 * h)
    ak.line(im, [(cx - 7, my), (cx - 2, my + 2), (cx + 2, my + 2), (cx + 7, my)], ramp_at(R("RED"), 0.22), 2)
    ak.line(im, [(cx - 4, my + 4), (cx + 4, my + 4)], ramp_at(skin, 0.40), 1)

    # ---- grey hair at the temples/sides (under the mitre)
    for sgn in (-1, 1):
        hm = ak.m_ellipse(S, cx + sgn * head_rx * 1.04, head_c - head_ry * 0.10, head_rx * 0.34, head_ry * 0.62)
        fill_mask(im, hm, hair, lambda x, y: 0.30 + 0.30 * (1 - clamp(math.hypot((x - cx - sgn * head_rx) / (head_rx * 0.7), (y - head_c + head_ry * 0.3) / (head_ry * 0.9)))) + 0.14 * (hashf(x // 2, y, 3) - 0.5), seed=36 + sgn, dither=0.4, noise=0.10)

    # ---- flowing grey-white beard
    by0 = head_c + head_ry * 0.20
    bl = 0.150 * h
    bm_pts = [(cx - head_rx * 1.08, by0 - 4), (cx - head_rx * 0.55, by0 + 9), (cx, by0 + 8), (cx + head_rx * 0.55, by0 + 9), (cx + head_rx * 1.08, by0 - 4),
              (cx + head_rx * 1.12, by0 + 22), (cx + head_rx * 0.80, by0 + 44), (cx + head_rx * 0.50, bl * 1.0 + head_c + 6), (cx + head_rx * 0.18, bl + head_c + 20),
              (cx - head_rx * 0.18, bl + head_c + 20), (cx - head_rx * 0.50, bl * 1.0 + head_c + 6), (cx - head_rx * 0.80, by0 + 44), (cx - head_rx * 1.12, by0 + 22)]
    bm = ak.m_poly(S, bm_pts)
    def beard_fn(x, y):
        u = (x - cx) / (head_rx * 1.1)
        v = clamp((y - head_c) / (bl + 30))
        return 0.30 + 0.40 * (1 - abs(u) * 0.9) + 0.16 * math.sin(u * 5.5 + 0.5 * math.sin(v * 9.0)) + 0.16 * (1 - v) - 0.06 * v
    fill_mask(im, bm, hair, beard_fn, seed=40, dither=0.44, noise=0.10)
    # beard strand highlights
    for u in (-0.62, -0.30, 0.0, 0.30, 0.62):
        pts = [(cx + u * head_rx * 1.1 + 2 * math.sin(k * 0.9 + u * 3), head_c + head_ry * 0.55 + k * (bl + 14) / 8.0) for k in range(9)]
        ak.line(im, pts, ramp_at(hair, 0.95) if abs(u) < 0.5 else ramp_at(hair, 0.72), 1, mask=bm)
    # moustache
    for sgn in (-1, 1):
        mk = ak.m_poly(S, [(cx, my - 3), (cx + sgn * 5, my - 5), (cx + sgn * 13, my - 1), (cx + sgn * 15, my + 7), (cx + sgn * 8, my + 2), (cx + sgn * 6, my + 1)])
        fill_mask(im, mk, hair, lambda x, y: 0.56 + 0.26 * (1 - abs(x - cx) / 16.0) - 0.10 * (y - my + 3) / 10.0, seed=42 + sgn, dither=0.35, noise=0.08)
    # mouth opening inside the beard
    ak.fill(im, ak.m_rect(S, int(cx - 5), my - 1, int(cx + 5), my + 1), ramp_at(R("RED"), 0.16))
    ak.put(im, int(cx), int(my + 1), ramp_at(R("RED"), 0.36))
    ak.line(im, [(cx - 4, my - 2), (cx, my - 3), (cx + 4, my - 2)], ramp_at(hair, 0.88), 1)

    # ---------------------------------------------------------------- 8. mitre & lappets
    # lappets (infulae) hanging behind the shoulders from the back of the mitre
    for sgn in (-1, 1):
        lx = cx + sgn * 26
        lm = ak.m_poly(S, [(lx - 5, head_c - 6), (lx + 5, head_c - 6), (lx + 7, sh_y + 44), (lx, sh_y + 50), (lx - 7, sh_y + 44)])
        fill_mask(im, lm, burg, lambda x, y: 0.40 + 0.20 * (1 - abs(x - lx) / 6.0) + 0.10 * (1 - clamp((y - head_c) / 80.0)), seed=44 + sgn, dither=0.36)
        for yy in range(int(head_c + 6), int(sh_y + 44), 14):
            ak.fill(im, ak.m_rect(S, int(lx - 2), yy, int(lx + 2), yy + 5), ramp_at(gold, 0.76))
        for fx in range(int(lx - 6), int(lx + 7), 2):
            ak.put(im, fx, int(sh_y + 48), ramp_at(gold, 0.72))
            ak.put(im, fx, int(sh_y + 49), ramp_at(gold, 0.60))
    # mitre body: pointed ivory with gold trim
    base_y = head_c - head_ry * 0.52
    mit = ak.m_poly(S, [(cx - 22, base_y + 6), (cx - 21, base_y - 18), (cx, base_y - 56), (cx + 21, base_y - 18), (cx + 22, base_y + 6)])
    fill_mask(im, mit, ivory, lambda x, y: 0.62 + 0.22 * (1 - abs((x - cx + 4) / 23.0)) - 0.14 * clamp((y - (base_y - 56)) / 62.0) * 0.4 + 0.06 * math.sin(x * 0.4), seed=46, dither=0.4, noise=0.05)
    # gold edge trim (front edges of the mitre)
    for sx in (-1, 1):
        ak.line(im, [(cx + sx * 22, base_y + 6), (cx + sx * 21, base_y - 18), (cx, base_y - 56)], ramp_at(gold, 0.74), 3)
        ak.line(im, [(cx + sx * 20, base_y + 5), (cx + sx * 19, base_y - 17), (cx, base_y - 52)], ramp_at(gold, 0.92), 1)
    # gold central band (titulus) with a small cross and flame
    tb = ak.m_poly(S, [(cx - 4, base_y + 4), (cx - 4, base_y - 40), (cx, base_y - 54), (cx + 4, base_y - 40), (cx + 4, base_y + 4)])
    fill_mask(im, tb, gold, lambda x, y: 0.44 + 0.30 * (1 - abs(x - cx) / 5.0) + 0.10 * (1 - clamp((y - (base_y - 50)) / 54.0)), seed=47, dither=0.3)
    ak.fill(im, ak.m_rect(S, int(cx - 1), int(base_y - 38), int(cx + 1), int(base_y - 16)), ramp_at(gold, 0.10))
    ak.fill(im, ak.m_rect(S, int(cx - 6), int(base_y - 32), int(cx + 6), int(base_y - 30)), ramp_at(gold, 0.10))
    # small Ember Crown / flame motif above the band
    from emblems import draw_flame
    draw_flame(im, cx, base_y - 34, 20, 9, ramp=pal.FLAME, levels=3)
    # jewels on the mitre border
    for sx, yy in ((-15, base_y - 12), (15, base_y - 12), (-9, base_y - 34), (9, base_y - 34)):
        blob(im, cx + sx, base_y + (yy - (base_y - 12)) + 0, 2.8, 3.2, gold, seed=48 + sx + int(yy), lo=0.3, hi=0.95, dither=0.2)
    # jewelled circlet band at the base of the mitre
    band_ = ak.m_rrect(S, cx - 24, base_y + 1, cx + 24, base_y + 13, 3)
    fill_mask(im, band_, gold, lambda x, y: 0.36 + 0.44 * clamp(1 - abs((x - cx + 6) / 26.0)) ** 1.2 + 0.10 * (1 - (y - base_y) / 13.0), seed=49, dither=0.34)
    ak.fill(im, ak.m_and(band_, ak.m_rect(S, 0, int(base_y + 11), PW, int(base_y + 13))), ramp_at(gold, 0.14))
    for gx, cols in ((cx - 15, R("BURG")), (cx, R("CYAN")), (cx + 15, R("BURG"))):
        blob(im, gx, base_y + 7, 4.2, 4.6, cols, seed=50 + int(gx), lo=0.22, hi=0.96, dither=0.22)
        blob(im, gx, base_y + 7, 1.8, 1.8, R("GOLD"), seed=51 + int(gx), lo=0.6, hi=0.98, dither=0.2)
        ak.put(im, int(gx - 2), int(base_y + 4), "#fffbe6")

    # ---------------------------------------------------------------- 9. outline & finish
    ak.outline(im, pal.INK, diag=False, only_empty=True)
    crop, (ox, oy) = ak.crop_alpha(im, pad=0)
    w, hh = crop.size
    meta = {"name": "high_priest", "label": "High Priest", "role": "main_priest", "description": "High Priest in ivory alb and burgundy cope, jewelled mitre, both arms raised in blessing.", "size": [w, hh], "origin": [int(w // 2), int(hh - 1)], "pivot": "bottom_centre"}
    return crop, meta
