"""Parametric robed-figure builder for CathedralRPG characters.

build_figure(spec) paints one full-body character on a 260x320 canvas (feet at
y=310, centre x=130) and returns the RGBA image plus metadata. finish() crops
to the opaque bounding box and computes the bottom-centre origin.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

_CORE = Path(__file__).resolve().parent.parent / "core"
for _p in (str(_CORE),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import artkit as ak  # noqa: E402
import emblems as em  # noqa: E402
import palette as pal  # noqa: E402
from artkit import clamp, hashf, mix  # noqa: E402

W, H = 260, 320
CX, FEET = 130.0, 310.0
INK = ak.rgb(pal.INK)


def R(name):
    return [ak.rgb(c) for c in getattr(pal, name)]


def ramp_at(cols, t):
    n = len(cols)
    i = int(clamp(t, 0.0, 1.0) * (n - 1) + 0.5)
    return cols[0 if i < 0 else n - 1 if i >= n else i]


def fill_mask(im, mask, cols, fn, seed=1, dither=0.42, noise=0.05, lo=0.0, hi=1.0):
    px = im.load()
    bb = mask.getbbox()
    if not bb:
        return
    mp = mask.load()
    n = len(cols)
    for y in range(bb[1], bb[3]):
        row = ak.BAYER4[y & 3]
        for x in range(bb[0], bb[2]):
            if not mp[x, y]:
                continue
            t = lo + (hi - lo) * fn(x, y)
            t += (hashf(x // 2, y // 2, seed) - 0.5) * noise + (hashf(x, y, seed + 7) - 0.5) * noise * 0.5
            b = (row[x & 3] + 0.5) / 16.0 - 0.5
            i = int(clamp(t) * (n - 1) + b * dither + 0.5)
            i = 0 if i < 0 else n - 1 if i >= n else i
            c = cols[i]
            px[x, y] = (c[0], c[1], c[2], 255)


def blob(im, cx, cy, rx, ry, cols, seed=1, lo=0.05, hi=1.0, dither=0.35, lx=-0.35, ly=-0.4):
    m = ak.m_ellipse(im.size, cx, cy, rx, ry)
    fill_mask(im, m, cols, lambda x, y: 1.0 - clamp(math.hypot((x - cx + 0.5) / max(rx, 1) - lx, (y - cy + 0.5) / max(ry, 1) - ly) / 1.5), seed=seed, dither=dither, lo=lo, hi=hi)
    return m


def tube(im, p0, p1, w0, w1, cols, seed=1, lo=0.10, hi=0.72, light=-0.28, dither=0.38):
    """Tapered cloth/metal tube from p0 to p1 (widths w0 -> w1 in px)."""
    S = im.size
    ax, ay = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ax, ay) or 1.0
    nx, ny = -ay / ln, ax / ln
    n = 10
    L, Rr = [], []
    for i in range(n + 1):
        t = i / n
        px_, py_ = p0[0] + ax * t, p0[1] + ay * t
        wv = (w0 + (w1 - w0) * t) * 0.5
        # bell sleeves widen near the cuff (t ~ 0.75)
        L.append((px_ + nx * wv, py_ + ny * wv))
        Rr.append((px_ - nx * wv, py_ - ny * wv))
    m = ak.m_poly(S, L + list(reversed(Rr)))
    def fn(x, y):
        side = ((x - p0[0]) * nx + (y - p0[1]) * ny) / max(1.0, max(w0, w1) * 0.5)
        return lo + (hi - lo) * clamp(1.0 - ((side - light) / 1.35) ** 2) ** 1.2
    fill_mask(im, m, cols, fn, seed=seed, dither=dither, noise=0.06)
    return m


def _hand(im, x, y, r, skin, seed=1):
    blob(im, x, y, r, r * 1.12, skin, seed=seed, lo=0.20, hi=0.95, dither=0.3)


def build_figure(spec):
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = CX
    h = float(spec.get("h", 184))
    feet = FEET
    top = feet - h
    skin = R(spec.get("skin", "SKIN_FAIR"))
    hair = R(spec.get("hair", "HAIR_BROWN"))
    robe = R(spec.get("robe", "BURG"))
    robe_d = R(spec.get("robe_dark", "BURG_DARK")) if spec.get("robe_dark") else robe
    trim = R(spec.get("trim", "GOLD"))
    cloak = R(spec["cloak"]) if spec.get("cloak") else None
    trouser = R(spec.get("trouser", "CHAR"))
    facing = spec.get("facing", "front")
    turn = spec.get("turn", 0)
    bw = spec.get("body_w", 1.0)
    flare = spec.get("flare", 1.0)
    style = spec.get("style", "robe")
    arms = spec.get("arms", "sides")
    headwear = spec.get("headwear")
    head_cols = R(spec.get("head_colour", "LINEN")) if isinstance(spec.get("head_colour", "LINEN"), str) else None
    hair_style = spec.get("hair_style", "short")
    beard = spec.get("beard")
    expr = spec.get("expression", "calm")
    pri = spec.get("priest", False)
    detail = spec.get("detail", "none")
    seed0 = spec.get("seed", 3)

    head_c = top + 0.070 * h
    head_rx = 0.047 * h * spec.get("head_w", 1.0)
    head_ry = 0.068 * h
    neck_y = top + 0.135 * h
    sh_y = top + 0.152 * h
    sh_hw = 0.110 * h * bw * spec.get("shoulder", 1.0)
    waist_y = top + 0.44 * h
    waist_hw = sh_hw * 0.86
    hem_y = feet
    hem_hw = 0.170 * h * flare * (0.95 if style == "gown" else 1.0)
    if style == "tunic":
        hem_y = top + 0.70 * h
        hem_hw = 0.150 * h * flare
    if style == "armor":
        hem_y = top + 0.72 * h
        hem_hw = 0.135 * h * flare

    # ------------------------------------------------------------------ helpers
    def body_half(y):
        """Robe half-width at row y."""
        if y <= waist_y:
            t = clamp((y - sh_y) / max(1.0, waist_y - sh_y))
            return sh_hw + (waist_hw - sh_hw) * (t ** 1.3)
        t = clamp((y - waist_y) / max(1.0, hem_y - waist_y))
        return waist_hw + (hem_hw - waist_hw) * (t ** 0.92)

    def robe_mask(y0, y1, extra=0.0):
        m = ak.blank_mask(S)
        from PIL import ImageDraw
        d = ImageDraw.Draw(m)
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            hw = body_half(y) + extra
            d.rectangle([int(round(cx - hw)), y, int(round(cx + hw)), y], fill=255)
        return m

    def mask_below(m, y_cut):
        """Keep only pixels at or below y_cut."""
        from PIL import ImageChops
        keep = ak.m_rect(S, 0, int(y_cut), W, H)
        return ak.m_and(m, keep)

    # --------------------------------------------------------------- 1. cloak behind
    if cloak is not None and facing != "back":
        cl_y1 = feet if spec.get("cloak_len", "long") == "long" else top + 0.72 * h
        top_hw = sh_hw * 1.22
        rows = []
        for y in range(int(sh_y - 0.01 * h), int(cl_y1) + 1):
            t = clamp((y - sh_y) / max(1.0, cl_y1 - sh_y))
            rows.append((y, cx - top_hw - (0.085 * h) * (t ** 0.9), cx + top_hw + (0.085 * h) * (t ** 0.9)))
        cm = ak.blank_mask(S)
        from PIL import ImageDraw
        d = ImageDraw.Draw(cm)
        for y, x0, x1 in rows:
            d.rectangle([int(round(x0)), y, int(round(x1)), y], fill=255)
        # split cape edges at the hem (two lobes)
        fill_mask(im, cm, cloak, lambda x, y: 0.36 + 0.16 * math.sin((x - cx) / (0.06 * h) + 0.5 * math.sin(y * 0.05)) * (0.4 + 0.6 * clamp((y - sh_y) / (cl_y1 - sh_y))) - 0.12 * clamp((y - sh_y) / (cl_y1 - sh_y)) + 0.10 * (1 - abs(x - cx) / (top_hw + 0.09 * h)), seed=seed0 + 1, dither=0.42)

    # ------------------------------------------------------- 2. back-facing body (cloak/robe)
    is_back = facing == "back"
    if is_back:
        rm = robe_mask(sh_y, feet if style in ("robe", "gown") else hem_y)
        cols_b = cloak if cloak is not None else robe
        def back_fn(x, y):
            v = clamp((y - sh_y) / max(1.0, feet - sh_y))
            u = (x - cx) / (sh_hw * 1.6)
            return 0.50 + 0.14 * math.sin(u * 7.0 + 0.7 * math.sin(v * 6.0)) * (0.35 + 0.65 * v) + 0.16 * (1 - abs(u) * 0.85) - 0.16 * (v ** 1.5)
        fill_mask(im, rm, cols_b, back_fn, seed=seed0 + 2, dither=0.42)
        # hem trim
        if style in ("robe", "gown"):
            hm = mask_below(rm, feet - 0.034 * h)
            fill_mask(im, hm, trim, lambda x, y: 0.50 + 0.16 * math.sin((x - cx) * 0.35), seed=seed0 + 3, dither=0.3)
        # centre back seam + gold trim
        ak.fill(im, ak.m_and(ak.m_rect(S, cx - 1, int(sh_y + 0.03 * h), cx, int(min(feet, hem_y) - 0.02 * h)), rm), ramp_at(trim, 0.62))
    else:
        # ------------------------------------------------------------ 3. legs / boots
        if style in ("tunic", "armor"):
            for sgn in (-1, 1):
                lx = cx + sgn * 0.045 * h
                leg = tube(im, (lx, hem_y - 0.04 * h), (lx + sgn * 0.012 * h, feet - 0.022 * h), 0.060 * h, 0.046 * h, trouser, seed=seed0 + 4 + sgn, lo=0.14, hi=0.70)
                # boot
                by = feet - 0.012 * h
                bm = ak.m_or(ak.m_ellipse(S, lx + sgn * 0.020 * h, by, 0.050 * h, 0.020 * h), ak.m_rect(S, lx - 0.034 * h, feet - 0.045 * h, lx + 0.034 * h, by))
                fill_mask(im, bm, R("LEATHER"), lambda x, y: 0.30 + 0.34 * (1 - (y - (feet - 0.045 * h)) / (0.045 * h)) + 0.10 * (1 if sgn < 0 else 0), seed=seed0 + 7 + sgn, dither=0.35)
        # ------------------------------------------------------------ 4. robe body
        body_bottom = feet if style in ("robe", "gown") else hem_y
        rm = robe_mask(sh_y, body_bottom)
        # shoulders rounds
        rm = ak.m_or(rm, ak.m_ellipse(S, cx - sh_hw + 0.018 * h, sh_y + 0.022 * h, 0.034 * h, 0.030 * h), ak.m_ellipse(S, cx + sh_hw - 0.018 * h, sh_y + 0.022 * h, 0.034 * h, 0.030 * h))
        base_t = spec.get("robe_tone", 0.50)
        def robe_fn(x, y):
            v = clamp((y - sh_y) / max(1.0, feet - sh_y))
            u = (x - cx) / (sh_hw * 1.75)
            fold = base_t + 0.15 * math.sin(u * 7.5 + 0.8 * math.sin(v * 6.0)) * (0.30 + 0.70 * v) + 0.055 * math.sin(u * 17.0 + v * 4.0)
            fold += 0.17 * (1.0 - abs(u) * 0.95) - 0.19 * (v ** 1.55) + 0.07 * (1.0 - v)
            return fold
        fill_mask(im, rm, robe, robe_fn, seed=seed0 + 10, dither=0.42, noise=0.055)
        # subtle darker right side to model volume
        px = im.load()
        bb = rm.getbbox()
        mp = rm.load()
        for y in range(bb[1], bb[3]):
            for x in range(int(cx) + 2, bb[2]):
                if mp[x, y]:
                    f = clamp((x - cx) / (sh_hw * 1.9)) * 0.20
                    px[x, y] = (*mix(px[x, y], ak.rgb(robe_d[1]), f), 255)
        # ------------------------------------------------------------ 5. robe details
        if style in ("robe", "gown"):
            # hem band
            hm = mask_below(rm, feet - 0.036 * h)
            fill_mask(im, hm, trim, lambda x, y: 0.44 + 0.16 * math.sin((x - cx) * 0.30 + 0.5) + 0.10 * (1 - (y - (feet - 0.036 * h)) / (0.036 * h)), seed=seed0 + 11, dither=0.32)
            # gold hem line above the band
            lm = ak.m_and(ak.m_rect(S, 0, int(feet - 0.045 * h), W, int(feet - 0.042 * h)), rm)
            ak.fill(im, lm, ramp_at(trim, 0.86))
        if detail in ("stole", "tabard", "priest", "doublet") or pri:
            sw_ = 0.032 * h if detail != "tabard" else 0.050 * h
            top_p = sh_y + (0.0 if pri else 0.012 * h)
            panel = ak.m_and(ak.m_rect(S, cx - sw_, top_p, cx + sw_, body_bottom - 0.004 * h), rm)
            if detail == "doublet":
                pass
            else:
                fill_mask(im, panel, trim, lambda x, y: 0.42 + 0.26 * (1 - abs(x - cx) / (sw_ + 0.5)) + 0.08 * (1 - clamp((y - top_p) / (feet - top_p))), seed=seed0 + 12, dither=0.34)
                # edge lines
                ak.fill(im, ak.m_and(ak.m_rect(S, cx - sw_, top_p, cx - sw_ + 1, body_bottom), panel), ramp_at(trim, 0.88))
                ak.fill(im, ak.m_and(ak.m_rect(S, cx + sw_ - 1, top_p, cx + sw_, body_bottom), panel), ramp_at(trim, 0.16))
                # diamonds down the stole
                step = 0.086 * h
                y = top_p + 0.055 * h
                while y < min(body_bottom - 0.06 * h, feet - 0.07 * h):
                    dcol = ak.rgb(robe[5]) if detail in ("stole", "priest", "tabard") and (trim[0][0] > 100) else ramp_at(trim, 0.92)
                    ak.fill(im, ak.m_poly(S, [(cx, y - 0.021 * h), (cx + 0.020 * h, y), (cx, y + 0.021 * h), (cx - 0.020 * h, y)]), dcol)
                    ak.fill(im, ak.m_poly(S, [(cx, y - 0.009 * h), (cx + 0.008 * h, y), (cx, y + 0.009 * h), (cx - 0.008 * h, y)]), ramp_at(trim, 0.92))
                    y += step
        if detail == "doublet":
            # row of buttons + belt
            y = sh_y + 0.05 * h
            while y < waist_y - 0.02 * h:
                blob(im, cx, y, 0.008 * h, 0.008 * h, trim, seed=int(y), lo=0.35, hi=0.95, dither=0.2)
                y += 0.045 * h
        if detail in ("belt", "rope", "doublet", "armor") or style == "armor":
            bm = ak.m_and(ak.m_rect(S, 0, int(waist_y - 0.018 * h), W, int(waist_y + 0.020 * h)), rm)
            if detail == "rope" or spec.get("belt_kind") == "rope":
                fill_mask(im, bm, R("LEATHER"), lambda x, y: 0.50 + 0.14 * math.sin((x - cx) * 0.9 + y * 0.6), seed=seed0 + 13, dither=0.3)
            else:
                fill_mask(im, bm, R("LEATHER"), lambda x, y: 0.34 + 0.26 * (1 - abs(x - cx) / (waist_hw + 2)) + 0.08 * (1 - abs(y - waist_y) / (0.02 * h)), seed=seed0 + 14, dither=0.34)
                if detail != "rope":
                    ak.fill(im, ak.m_poly(S, [(cx - 0.018 * h, waist_y - 0.014 * h), (cx + 0.018 * h, waist_y - 0.014 * h), (cx + 0.018 * h, waist_y + 0.016 * h), (cx - 0.018 * h, waist_y + 0.016 * h)]), ramp_at(trim, 0.72))
                    ak.fill(im, ak.m_rect(S, cx - 0.007 * h, waist_y - 0.006 * h, cx + 0.007 * h, waist_y + 0.008 * h), ramp_at(trim, 0.14))
        if detail == "apron":
            pm = ak.m_and(ak.m_poly(S, [(cx - 0.075 * h, waist_y), (cx + 0.075 * h, waist_y), (cx + 0.085 * h, feet - 0.04 * h), (cx - 0.085 * h, feet - 0.04 * h)]), rm)
            fill_mask(im, pm, R("LINEN"), lambda x, y: 0.60 + 0.16 * math.sin((x - cx) * 0.18) + 0.10 * (1 - (y - waist_y) / (feet - waist_y)), seed=seed0 + 15, dither=0.36)
            ak.fill(im, ak.m_and(ak.m_rect(S, 0, int(waist_y), W, int(waist_y + 0.018 * h)), pm), R("LEATHER")[4])
        if detail == "fur":
            fm = ak.m_or(ak.m_ellipse(S, cx - sh_hw * 0.86, sh_y + 0.018 * h, 0.060 * h, 0.034 * h), ak.m_ellipse(S, cx + sh_hw * 0.86, sh_y + 0.018 * h, 0.060 * h, 0.034 * h), ak.m_ellipse(S, cx, sh_y + 0.030 * h, 0.050 * h, 0.036 * h))
            fm = ak.m_and(fm, ak.m_rect(S, int(cx - sh_hw - 0.05 * h), int(sh_y - 0.02 * h), int(cx + sh_hw + 0.05 * h), int(sh_y + 0.075 * h)))
            fill_mask(im, fm, R("BONE") if spec.get("fur_ramp") is None else R(spec["fur_ramp"]), lambda x, y: 0.45 + 0.34 * (1 - abs(x - cx) / (sh_hw + 0.06 * h)) + 0.16 * (hashf(x // 2, y // 2, 5) - 0.5), seed=seed0 + 16, dither=0.4, noise=0.14)
        if detail == "surcoat" or style == "armor":
            # burgundy surcoat panel over armour
            if spec.get("surcoat"):
                sc = R(spec["surcoat"])
                sm = ak.m_and(ak.m_poly(S, [(cx - 0.082 * h, sh_y + 0.02 * h), (cx + 0.082 * h, sh_y + 0.02 * h), (cx + 0.092 * h, hem_y + 0.02 * h), (cx - 0.092 * h, hem_y + 0.02 * h)]), ak.m_rect(S, 0, 0, W, int(hem_y + 0.025 * h)))
                fill_mask(im, sm, sc, lambda x, y: 0.42 + 0.16 * math.sin((x - cx) / (0.055 * h)) * clamp((y - sh_y) / (hem_y - sh_y)) + 0.14 * (1 - abs(x - cx) / (0.09 * h)), seed=seed0 + 17, dither=0.4)
                ak.fill(im, ak.m_and(ak.m_rect(S, 0, int(hem_y + 0.0 * h), W, int(hem_y + 0.018 * h)), sm), ramp_at(trim, 0.70))
                # emblem: simple gold flame
                em.draw_flame(im, cx, sh_y + 0.165 * h, 0.085 * h, 0.040 * h, ramp=pal.FLAME, levels=3)
                ak.line(im, [(cx - 0.030 * h, sh_y + 0.175 * h), (cx + 0.030 * h, sh_y + 0.175 * h)], pal.GOLD[7], 2)
        if style == "armor":
            # breastplate sheen lines
            for sgn in (-1, 1):
                ak.fill(im, ak.m_rect(S, int(cx + sgn * 0.035 * h), int(sh_y + 0.06 * h), int(cx + sgn * 0.035 * h) + 1, int(waist_y - 0.01 * h)), ramp_at(R("STEEL"), 0.80))
            # pauldrons
            for sgn in (-1, 1):
                blob(im, cx + sgn * (sh_hw + 0.004 * h), sh_y + 0.028 * h, 0.056 * h, 0.042 * h, R("STEEL"), seed=seed0 + 18 + sgn, lo=0.16, hi=0.95)
                ak.fill(im, ak.m_and(ak.m_ellipse(S, cx + sgn * (sh_hw + 0.004 * h), sh_y + 0.028 * h, 0.056 * h, 0.042 * h), ak.m_rect(S, 0, int(sh_y + 0.060 * h), W, H)), R("STEEL")[1])
        # ------------------------------------------------------------ 6. arms
        hand_y = sh_y + 0.275 * h
        sleeve_w0 = 0.062 * h * spec.get("sleeve", 1.0)
        sleeve_w1 = 0.080 * h * spec.get("sleeve", 1.0) * (1.25 if spec.get("wide_sleeves") else 1.0)
        arm_cols = cloak if (is_back and cloak is not None) else robe
        def sleeve(p0, p1, seed, w0=None, w1=None):
            m = tube(im, p0, p1, sleeve_w0 if w0 is None else w0, sleeve_w1 if w1 is None else w1, arm_cols, seed=seed, lo=0.14, hi=0.80)
            # cuff trim: last 14% of the tube
            ex, ey = p1[0] - p0[0], p1[1] - p0[1]
            c0 = (p1[0] - ex * 0.16, p1[1] - ey * 0.16)
            cm = tube(im, c0, p1, (sleeve_w0 if w0 is None else w0) * 0.55 + (sleeve_w1 if w1 is None else w1) * 0.45, (sleeve_w1 if w1 is None else w1), trim, seed=seed + 1, lo=0.30, hi=0.86)
            return m
        if is_back:
            for sgn in (-1, 1):
                sleeve((cx + sgn * (sh_hw - 0.006 * h), sh_y + 0.045 * h), (cx + sgn * (sh_hw + 0.028 * h), hand_y + 0.01 * h), seed0 + 20 + sgn)
                _hand(im, cx + sgn * (sh_hw + 0.03 * h), hand_y + 0.028 * h, 0.024 * h, skin, seed=seed0 + 22 + sgn)
        elif arms == "sides":
            for sgn in (-1, 1):
                sleeve((cx + sgn * (sh_hw - 0.008 * h), sh_y + 0.045 * h), (cx + sgn * (sh_hw + 0.022 * h), hand_y + 0.01 * h), seed0 + 20 + sgn)
                _hand(im, cx + sgn * (sh_hw + 0.026 * h), hand_y + 0.030 * h, 0.024 * h, skin, seed=seed0 + 22 + sgn)
        elif arms == "clasped":
            for sgn in (-1, 1):
                sleeve((cx + sgn * (sh_hw - 0.008 * h), sh_y + 0.045 * h), (cx + sgn * 0.020 * h, sh_y + 0.245 * h), seed0 + 20 + sgn)
            _hand(im, cx - 0.016 * h, sh_y + 0.262 * h, 0.024 * h, skin, seed=seed0 + 25)
            _hand(im, cx + 0.016 * h, sh_y + 0.266 * h, 0.024 * h, skin, seed=seed0 + 26)
        elif arms in ("book", "scroll", "censer", "bowl", "lantern"):
            # left arm (viewer's left) bent to the chest, right arm holds the item / hangs
            sleeve((cx - (sh_hw - 0.008 * h), sh_y + 0.045 * h), (cx - 0.030 * h, sh_y + 0.215 * h), seed0 + 20)
            _hand(im, cx - 0.026 * h, sh_y + 0.236 * h, 0.024 * h, skin, seed=seed0 + 22)
            if arms == "book":
                # open book held at chest
                bx0, bx1, by0, by1 = cx - 0.052 * h, cx + 0.050 * h, sh_y + 0.175 * h, sh_y + 0.245 * h
                bk = ak.m_poly(S, [(bx0, by0 + 0.012 * h), (cx, by0), (bx1, by0 + 0.012 * h), (bx1, by1), (cx, by1 - 0.010 * h), (bx0, by1)])
                fill_mask(im, bk, R(spec.get("book_colour", "BURG")), lambda x, y: 0.46 + 0.16 * (1 - abs(x - cx) / 0.06 / h), seed=seed0 + 30, dither=0.35)
                pg = ak.m_poly(S, [(bx0 + 3, by0 + 0.014 * h), (cx, by0 + 4), (bx1 - 3, by0 + 0.014 * h), (bx1 - 3, by1 - 4), (cx, by1 - 0.012 * h), (bx0 + 3, by1 - 4)])
                fill_mask(im, pg, R("PAPER"), lambda x, y: 0.82 - 0.20 * (abs(x - cx) / (0.05 * h)), seed=seed0 + 31, dither=0.25)
                ak.line(im, [(cx, by0 + 3), (cx, by1 - 0.012 * h)], ramp_at(trim, 0.55), 2)
                for k in range(4):
                    yy = by0 + 0.028 * h + k * 0.014 * h
                    ak.line(im, [(bx0 + 6, yy + 0.004 * h), (cx - 4, yy)], pal.PAPER[1], 1)
                    ak.line(im, [(cx + 4, yy), (bx1 - 6, yy + 0.004 * h)], pal.PAPER[1], 1)
                _hand(im, cx - 0.050 * h, by1 - 0.012 * h, 0.022 * h, skin, seed=seed0 + 32)
                sleeve((cx + (sh_hw + 0.014 * h), hand_y + 0.01 * h), (cx + 0.046 * h, by1 - 0.02 * h), seed0 + 21)
                _hand(im, cx + 0.050 * h, by1 - 0.010 * h, 0.022 * h, skin, seed=seed0 + 33)
            else:
                sleeve((cx + (sh_hw - 0.008 * h), sh_y + 0.045 * h), (cx + (sh_hw + 0.022 * h), hand_y + 0.01 * h), seed0 + 21)
                _hand(im, cx + (sh_hw + 0.026 * h), hand_y + 0.030 * h, 0.024 * h, skin, seed=seed0 + 23)
        elif arms in ("staff", "cane", "lantern"):
            # staff/cane: viewer-right arm reaches out to grip a pole; lantern: arm holds a lantern out
            grip_x = cx + sh_hw + 0.066 * h
            grip_y = sh_y + 0.235 * h
            sleeve((cx + (sh_hw - 0.010 * h), sh_y + 0.045 * h), (grip_x - 0.012 * h, grip_y - 0.010 * h), seed0 + 21)
            sleeve((cx - (sh_hw - 0.008 * h), sh_y + 0.045 * h), (cx - (sh_hw + 0.022 * h), hand_y + 0.01 * h), seed0 + 20)
            _hand(im, cx - (sh_hw + 0.026 * h), hand_y + 0.030 * h, 0.024 * h, skin, seed=seed0 + 22)
            if arms == "staff":
                # wooden staff with gold Ember Crown finial
                x_ = grip_x
                ak.line(im, [(x_, feet - 0.004 * h), (x_, top - 0.045 * h)], pal.WOOD[3], 5)
                ak.line(im, [(x_ - 1, feet - 0.004 * h), (x_ - 1, top - 0.040 * h)], pal.WOOD[6], 1)
                ak.line(im, [(x_ + 2, feet - 0.02 * h), (x_ + 2, top - 0.030 * h)], pal.WOOD[1], 1)
                lay = em.ember_crown_layer(S, x_, top - 0.050 * h, 0.070 * h, outline=pal.INK, ring=False, star=True)
                ak.blit(im, lay, 0, 0)
                _hand(im, grip_x, grip_y + 0.004 * h, 0.026 * h, skin, seed=seed0 + 24)
            elif arms == "cane":
                x_ = grip_x - 0.006 * h
                ak.line(im, [(x_, feet - 0.002 * h), (x_, grip_y - 0.012 * h)], pal.WOOD[3], 4)
                ak.line(im, [(x_ - 1, feet - 0.002 * h), (x_ - 1, grip_y - 0.010 * h)], pal.WOOD[6], 1)
                # crook handle
                for k in range(9):
                    a = math.radians(180 + k * 24)
                    ak.fill(im, ak.m_ellipse(S, x_ - 0.016 * h + math.cos(a) * 0.016 * h, grip_y - 0.020 * h + math.sin(a) * 0.016 * h, 2.6, 2.6), pal.WOOD[4] if k < 6 else pal.WOOD[6])
                _hand(im, grip_x - 0.004 * h, grip_y, 0.026 * h, skin, seed=seed0 + 24)
            else:  # lantern
                lx_, ly_ = grip_x, grip_y + 0.030 * h
                ak.line(im, [(grip_x - 0.004 * h, grip_y + 0.006 * h), (lx_, ly_ - 0.006 * h)], pal.GOLD[4], 2)
                # glow behind
                ak.glow(im, lx_, ly_ + 0.012 * h, 0.085 * h, 0.085 * h, "#ffb45a", strength=0.42, power=2.0, mode="screen", levels=5)
                fr = ak.m_rrect(S, lx_ - 0.019 * h, ly_ - 0.004 * h, lx_ + 0.019 * h, ly_ + 0.042 * h, 3)
                fill_mask(im, fr, R("GOLD"), lambda x, y: 0.34 + 0.42 * (1 - abs(x - lx_) / (0.02 * h)), seed=seed0 + 26, dither=0.3)
                gl = ak.m_rect(S, lx_ - 0.012 * h, ly_ + 0.003 * h, lx_ + 0.012 * h, ly_ + 0.034 * h)
                fill_mask(im, gl, R("AMBER"), lambda x, y: 0.92 - 0.35 * (math.hypot(x - lx_, y - (ly_ + 0.020 * h)) / (0.022 * h)), seed=seed0 + 27, dither=0.3)
                ak.fill(im, ak.m_rect(S, int(lx_ - 2), int(ly_ + 0.012 * h), int(lx_ + 2), int(ly_ + 0.026 * h)), "#fff3c2")
                ak.fill(im, ak.m_rect(S, int(lx_ - 0.022 * h), int(ly_ + 0.040 * h), int(lx_ + 0.022 * h), int(ly_ + 0.046 * h)), pal.GOLD[5])
                ak.fill(im, ak.m_rect(S, int(lx_ - 0.022 * h), int(ly_ - 0.006 * h), int(lx_ + 0.022 * h), int(ly_ - 0.001 * h)), pal.GOLD[8])
                _hand(im, grip_x, grip_y, 0.025 * h, skin, seed=seed0 + 24)
        elif arms == "raised":
            for sgn in (-1, 1):
                p0 = (cx + sgn * (sh_hw - 0.006 * h), sh_y + 0.045 * h)
                p1 = (cx + sgn * (sh_hw + 0.150 * h), sh_y - 0.015 * h)
                m = tube(im, p0, p1, sleeve_w0 * 1.05, sleeve_w1 * 1.15, arm_cols, seed=seed0 + 20 + sgn, lo=0.16, hi=0.84)
                # hanging bell cuff
                cxe = p1[0]
                bell = ak.m_poly(S, [(cxe - 0.028 * h, p1[1] - 0.020 * h), (cxe + 0.028 * h, p1[1] - 0.020 * h), (cxe + 0.042 * h, p1[1] + 0.070 * h), (cxe - 0.034 * h, p1[1] + 0.080 * h)])
                fill_mask(im, bell, arm_cols, lambda x, y, cxe=cxe: 0.30 + 0.44 * (1 - abs(x - cxe) / (0.045 * h)) - 0.10 * clamp((y - p1[1]) / (0.08 * h)), seed=seed0 + 24 + sgn, dither=0.4)
                ak.fill(im, ak.m_and(bell, ak.m_rect(S, 0, int(p1[1] + 0.064 * h), W, int(p1[1] + 0.080 * h))), ramp_at(trim, 0.62))
                # open hand above the cuff
                hx, hy = cxe + sgn * 0.012 * h, p1[1] - 0.038 * h
                _hand(im, hx, hy, 0.024 * h, skin, seed=seed0 + 26 + sgn)
                for fx, fy in ((-0.014, -0.034), (0.0, -0.042), (0.014, -0.034)):
                    ak.line(im, [(hx + fx * h * 0.5, hy + fy * h * 0.5), (hx + fx * h, hy + fy * h)], ramp_at(skin, 0.62), 3)
                ak.line(im, [(hx - sgn * 0.020 * h, hy), (hx - sgn * 0.034 * h, hy - 0.012 * h)], ramp_at(skin, 0.62), 3)

    # ------------------------------------------------------------ 7. item overlays for side-held items
    if not is_back:
        if arms == "scroll" and spec.get("scroll_item", True):
            sx0, sx1, sy0 = cx - 0.045 * h, cx + 0.045 * h, sh_y + 0.215 * h
            sr = ak.m_rrect(S, sx0, sy0, sx1, sy0 + 0.030 * h, 4)
            fill_mask(im, sr, R("PAPER"), lambda x, y: 0.66 + 0.26 * (1 - abs((y - sy0) / (0.012 * h) - 1.2)), seed=seed0 + 40, dither=0.3)
            blob(im, sx0, sy0 + 0.015 * h, 0.012 * h, 0.017 * h, R("PAPER"), seed=seed0 + 41, lo=0.2, hi=0.85, dither=0.25)
            blob(im, sx1, sy0 + 0.015 * h, 0.012 * h, 0.017 * h, R("PAPER"), seed=seed0 + 42, lo=0.2, hi=0.85, dither=0.25)
            ak.fill(im, ak.m_rect(S, int(cx - 0.008 * h), int(sy0), int(cx + 0.008 * h), int(sy0 + 0.030 * h)), ramp_at(R("BURG"), 0.5))
            _hand(im, cx + 0.020 * h, sy0 + 0.032 * h, 0.024 * h, skin, seed=seed0 + 43)
        if arms == "censer":
            # chain + thurible swinging from the right hand
            hx, hy = cx + sh_hw + 0.020 * h, hand_y + 0.030 * h
            tx, ty = hx + 0.020 * h, hy + 0.090 * h
            for k in range(0, 10):
                t = k / 9.0
                ak.fill(im, ak.m_ellipse(S, hx + (tx - hx) * t, hy + 0.012 * h + (ty - hy - 0.020 * h) * t, 1.6, 1.6), pal.GOLD[6] if k % 2 else pal.BRONZE[5])
            ak.glow(im, tx, ty + 0.030 * h, 0.095 * h, 0.095 * h, "#ff8a34", strength=0.40, power=2.0, mode="screen", levels=5)
            cap = ak.m_poly(S, [(tx - 0.024 * h, ty + 0.020 * h), (tx, ty), (tx + 0.024 * h, ty + 0.020 * h)])
            fill_mask(im, cap, R("GOLD"), lambda x, y: 0.34 + 0.48 * (1 - abs(x - tx) / (0.025 * h)), seed=seed0 + 50, dither=0.3)
            bd = ak.m_poly(S, [(tx - 0.024 * h, ty + 0.020 * h), (tx + 0.024 * h, ty + 0.020 * h), (tx + 0.028 * h, ty + 0.045 * h), (tx + 0.018 * h, ty + 0.062 * h), (tx - 0.018 * h, ty + 0.062 * h), (tx - 0.028 * h, ty + 0.045 * h)])
            fill_mask(im, bd, R("BRONZE"), lambda x, y: 0.24 + 0.60 * (1 - abs((x - tx + 0.006 * h) / (0.032 * h))) ** 1.2, seed=seed0 + 51, dither=0.36)
            for dx, dy in ((0, 0.030), (-0.012, 0.042), (0.012, 0.042), (0, 0.052)):
                ak.fill(im, ak.m_ellipse(S, tx + dx * h, ty + dy * h, 2.2, 2.8), pal.EMBER[3])
                ak.put(im, int(tx + dx * h), int(ty + dy * h), pal.FLAME[6])
            # wisp of incense smoke
            for k in range(8):
                if hashf(k, 2, 88) > 0.3:
                    ak.put(im, int(tx + 4 + math.sin(k * 0.8) * 5), int(ty - 4 - k * 3), pal.CHAR[5] if k < 4 else pal.CHAR[3])
    # ------------------------------------------------------------ 8. neck & head base
    if not is_back:
        neck = ak.m_rect(S, cx - 0.020 * h, neck_y - 0.012 * h, cx + 0.020 * h, sh_y + 0.022 * h)
        fill_mask(im, neck, skin, lambda x, y: 0.50 - 0.28 * clamp((x - cx + 0.02 * h) / (0.04 * h)) + 0.06 * (1 - (y - neck_y) / 0.03 / h), seed=seed0 + 60, dither=0.3)
        # collar neckline shading on the robe
        col = ak.m_and(ak.m_ellipse(S, cx, sh_y + 0.012 * h, 0.040 * h, 0.024 * h), rm)
        fill_mask(im, col, [ramp_at(robe, 0.62), ramp_at(robe, 0.78), ramp_at(trim, 0.72)], lambda x, y: 0.30 + 0.30 * (1 - abs(x - cx) / (0.042 * h)) + 0.10 * (1 - (y - sh_y) / 0.036 / h), seed=seed0 + 61, dither=0.3)

    # ---- long hair behind head/shoulders (front facing only)
    if is_back:
        head_y0 = top
    else:
        if hair_style in ("long", "wavy", "braid") and facing != "back":
            hb = ak.m_or(ak.m_ellipse(S, cx - head_rx * 0.98, head_c + head_ry * 0.85, head_rx * 0.60, head_ry * 1.5), ak.m_ellipse(S, cx + head_rx * 0.98, head_c + head_ry * 0.85, head_rx * 0.60, head_ry * 1.5), ak.m_rect(S, cx - head_rx * 1.15, head_c, cx + head_rx * 1.15, head_c + head_ry * 1.6))
            fill_mask(im, hb, hair, lambda x, y: 0.30 + 0.26 * (1 - abs(x - cx) / (head_rx * 1.6)) + 0.20 * (1 - abs(y - head_c) / (head_ry * 2.4)), seed=seed0 + 62, dither=0.4)

    # ------------------------------------------------------------ 9. head
    if not is_back:
        face_m = ak.m_or(ak.m_ellipse(S, cx, head_c, head_rx, head_ry), ak.m_ellipse(S, cx, head_c + head_ry * 0.42, head_rx * 0.80, head_ry * 0.60))
        def face_fn(x, y):
            dx_ = (x - cx) / head_rx
            dy_ = (y - head_c) / head_ry
            v = 1.0 - clamp(math.hypot(dx_ + 0.30, dy_ + 0.38) / 1.55)
            t = 0.22 + 0.72 * (v ** 1.1)
            # temple / jaw shading
            if dx_ > 0.45:
                t -= 0.16 * (dx_ - 0.45)
            if dy_ > 0.55:
                t -= 0.12 * (dy_ - 0.55)
            return t
        fill_mask(im, face_m, skin, face_fn, seed=seed0 + 63, dither=0.32, noise=0.045)
        # cheek warmth
        px = im.load()
        for sgn in (-1, 1):
            blob(im, cx + sgn * head_rx * 0.52 + turn * 0.004 * h, head_c + head_ry * 0.30, head_rx * 0.30, head_ry * 0.20, [ramp_at(skin, 0.62), ramp_at(skin, 0.78), ramp_at(skin, 0.88)], seed=seed0 + 64 + sgn, lo=0.2, hi=0.9, dither=0.3) if spec.get("blush", True) else None
        # ears
        if hair_style not in ("long", "wavy") and not headwear in ("veil", "hood", "wimple", "scarf", "turban"):
            for sgn in (-1, 1):
                blob(im, cx + sgn * head_rx * 1.02, head_c + head_ry * 0.06, head_rx * 0.22, head_ry * 0.26, skin, seed=seed0 + 66 + sgn, lo=0.16, hi=0.82, dither=0.3)
        # facial features
        fx = cx + turn * 0.006 * h
        ey = head_c - 0.004 * h
        eye_dx = head_rx * 0.46
        brow_y = ey - 0.016 * h
        if facing == "threeq" or turn != 0:
            # far eye slightly narrower
            eyes = [(-1, 1.0), (1, 0.78 if turn >= 0 else 1.0)]
        else:
            eyes = [(-1, 1.0), (1, 1.0)]
        dark = ramp_at(skin, 0.03)
        brow_col = ramp_at(hair, 0.25)
        for sgn, wf in eyes:
            ex = fx + sgn * eye_dx * (0.95 if wf < 1 else 1.0)
            ew = max(2, int(round(0.013 * h * wf)))
            # eye socket shadow
            ak.fill(im, ak.m_rect(S, int(ex - ew - 1), int(ey - 3), int(ex + ew + 1), int(ey + 3)), ramp_at(skin, 0.30))
            if expr == "stern":
                # eye white (narrow), iris, heavy brow slanting inward
                ak.fill(im, ak.m_rect(S, int(ex - ew), int(ey - 1), int(ex + ew), int(ey + 1)), "#efe6d6")
                ak.fill(im, ak.m_rect(S, int(ex - 1 + (1 if sgn < 0 else 0)), int(ey - 1), int(ex + 1 + (1 if sgn < 0 else 0)), int(ey + 1)), dark)
                inx = int(fx + sgn * eye_dx * 0.55)
                ak.line(im, [(int(ex - sgn * ew), int(brow_y + 1)), (inx, int(brow_y - 2))], brow_col, 2)
            elif expr == "kind":
                ak.fill(im, ak.m_rect(S, int(ex - ew), int(ey - 1), int(ex + ew), int(ey + 1)), "#efe6d6")
                ak.fill(im, ak.m_rect(S, int(ex - 1 + (1 if sgn < 0 else 0)), int(ey - 1), int(ex + 1 + (1 if sgn < 0 else 0)), int(ey + 1)), dark)
                inx = int(fx + sgn * eye_dx * 0.45)
                ak.line(im, [(int(ex - sgn * ew), int(brow_y + 1)), (int(ex + sgn * ew), int(brow_y))], brow_col, 2)
                ak.line(im, [(int(ex - ew), int(brow_y - 1)), (int(ex + sgn * ew * 0.2), int(brow_y - 2))], brow_col, 1)
            elif expr in ("sad", "weary", "proud"):
                # heavier lids, lids slanting down outward
                ak.fill(im, ak.m_rect(S, int(ex - ew), int(ey - 1), int(ex + ew), int(ey + 1)), dark if expr != "weary" else ramp_at(skin, 0.06))
                ak.fill(im, ak.m_rect(S, int(ex - sgn * ew), int(ey - 1), int(ex), int(ey)), dark)
                if expr == "proud":
                    ak.line(im, [(int(ex - sgn * ew), int(brow_y + 2)), (int(ex + sgn * ew), int(brow_y - 1))], brow_col, 2)
                elif expr == "sad":
                    ak.line(im, [(int(ex + sgn * ew), int(brow_y + 2)), (int(ex - sgn * ew), int(brow_y - 1))], brow_col, 2)
                else:
                    ak.line(im, [(int(ex - ew - 1), int(brow_y)), (int(ex + ew + 1), int(brow_y))], brow_col, 2)
            else:  # calm
                ak.fill(im, ak.m_rect(S, int(ex - ew), int(ey - 1), int(ex + ew), int(ey + 1)), "#e9dfcf" if spec.get("eye_white", True) else ramp_at(skin, 0.1))
                ak.fill(im, ak.m_rect(S, int(ex - 1 + (1 if sgn < 0 else 0)), int(ey - 1), int(ex + 1 + (1 if sgn < 0 else 0)), int(ey + 1)), dark)
                ak.put(im, int(ex - 1 + (1 if sgn < 0 else 0)), int(ey - 1), "#fffbe6")
                ak.line(im, [(int(ex - ew - 1), int(brow_y)), (int(ex + ew + 1), int(brow_y))], brow_col, 2)
        # nose
        nx_ = int(fx + (1 if turn >= 0 else -1) * max(1, int(head_rx * 0.10)))
        ny0, ny1 = int(ey + 0.008 * h), int(head_c + 0.030 * h)
        ak.fill(im, ak.m_rect(S, nx_ + 1, ny0, nx_ + 2, ny1), ramp_at(skin, 0.28))
        ak.fill(im, ak.m_rect(S, nx_ - 1, ny0, nx_, ny1 - 1), ramp_at(skin, 0.86))
        ak.fill(im, ak.m_rect(S, nx_ - 2, ny1, nx_ + 2, ny1 + 1), ramp_at(skin, 0.22))
        # mouth
        my = int(head_c + 0.040 * h)
        mw = max(2, int(head_rx * 0.44))
        mcol = ramp_at(R("RED"), 0.22)
        if expr in ("kind",):
            ak.line(im, [(fx - mw, my), (fx - mw * 0.4, my + 1), (fx + mw * 0.4, my + 1), (fx + mw, my)], mcol, 1)
            ak.line(im, [(fx - mw * 0.6, my + 2), (fx + mw * 0.6, my + 2)], ramp_at(skin, 0.42), 1)
        elif expr == "stern":
            ak.line(im, [(fx - mw, my + 1), (fx, my), (fx + mw, my + 1)], mcol, 2)
        elif expr == "sad":
            ak.line(im, [(fx - mw, my + 1), (fx - mw * 0.3, my - 1), (fx + mw * 0.3, my - 1), (fx + mw, my + 1)], mcol, 1)
        else:
            ak.line(im, [(fx - mw, my), (fx, my + 1), (fx + mw, my)], mcol, 1)
            if spec.get("female"):
                ak.line(im, [(fx - mw * 0.6, my - 1), (fx, my - 2), (fx + mw * 0.6, my - 1)], ramp_at(R("RED"), 0.42), 1)
        # eyebrows / expression shading done; chin light
        ak.fill(im, ak.m_rect(S, int(fx - 2), int(head_c + 0.055 * h), int(fx + 1), int(head_c + 0.056 * h)), ramp_at(skin, 0.86))

        # ---- hair front
        if hair_style != "bald" and headwear not in ("veil", "hood", "wimple", "scarf", "turban", "helm"):
            if hair_style == "bald":
                pass
            else:
                # cap of hair: top/sides of the skull
                cap_m = ak.m_sub(ak.m_ellipse(S, cx, head_c - head_ry * 0.16, head_rx * 1.10, head_ry * 0.95), ak.m_ellipse(S, cx, head_c + head_ry * 0.30, head_rx * 0.93, head_ry * 0.86))
                cap_m = ak.m_and(cap_m, ak.m_rect(S, 0, 0, W, int(head_c + head_ry * 0.10)))
                if hair_style in ("bun",):
                    cap_m = ak.m_or(cap_m, ak.m_ellipse(S, cx, head_c - head_ry * 0.88, head_rx * 0.52, head_rx * 0.46))
                fill_mask(im, cap_m, hair, lambda x, y: 0.26 + 0.52 * (1 - clamp(math.hypot((x - cx + head_rx * 0.3) / (head_rx * 1.2), (y - (head_c - head_ry * 0.55)) / (head_ry * 0.9)))) + 0.10 * (hashf(x // 2, y, 3) - 0.5), seed=seed0 + 70, dither=0.4, noise=0.08)
                # sideburns / side hair
                for sgn in (-1, 1):
                    sb = ak.m_and(ak.m_ellipse(S, cx + sgn * head_rx * 1.02, head_c - head_ry * 0.05, head_rx * 0.20, head_ry * 0.55), face_m)
                    ak.fill(im, sb, ramp_at(hair, 0.34))
            if hair_style == "braid":
                bx_ = cx - head_rx * 1.25
                by_ = head_c + head_ry * 0.6
                for k in range(5):
                    blob(im, bx_ - k * 0.004 * h - 0.004 * h, by_ + k * 0.040 * h, 0.016 * h, 0.024 * h, hair, seed=seed0 + 71 + k, lo=0.2, hi=0.9, dither=0.35)
                ak.fill(im, ak.m_ellipse(S, bx_ - 0.020 * h, by_ + 0.2 * h, 0.008 * h, 0.008 * h), ramp_at(trim, 0.7))
        elif hair_style == "bald":
            # fringe of hair around the sides/back
            fr = ak.m_and(ak.m_sub(ak.m_ellipse(S, cx, head_c - head_ry * 0.05, head_rx * 1.08, head_ry * 0.98), ak.m_ellipse(S, cx, head_c - head_ry * 0.42, head_rx * 0.92, head_ry * 0.76)), ak.m_rect(S, 0, int(head_c - head_ry * 0.30), W, int(head_c + head_ry * 0.45)))
            fill_mask(im, fr, hair, lambda x, y: 0.34 + 0.22 * (1 - abs(x - cx) / (head_rx * 1.2)), seed=seed0 + 72, dither=0.35, noise=0.08)
        # ---- beard
        if beard:
            by0 = head_c + head_ry * 0.22
            if beard == "short":
                bm = ak.m_and(ak.m_sub(face_m, ak.m_ellipse(S, cx, head_c - head_ry * 0.10, head_rx * 0.96, head_ry * 0.72)), ak.m_rect(S, 0, int(by0), W, H))
                fill_mask(im, bm, hair, lambda x, y: 0.30 + 0.26 * (1 - abs(x - cx) / head_rx) + 0.10 * (hashf(x // 2, y, 5) - 0.5), seed=seed0 + 73, dither=0.4, noise=0.10)
            else:
                bl = 0.115 * h if beard == "long" else 0.085 * h
                bm = ak.m_poly(S, [(cx - head_rx * 1.04, head_c + head_ry * 0.16), (cx - head_rx * 0.50, head_c + head_ry * 0.42), (cx, head_c + head_ry * 0.40), (cx + head_rx * 0.50, head_c + head_ry * 0.42), (cx + head_rx * 1.04, head_c + head_ry * 0.16), (cx + head_rx * 0.94, head_c + bl * 0.82), (cx + head_rx * 0.42, head_c + bl), (cx, head_c + bl * 1.08), (cx - head_rx * 0.42, head_c + bl), (cx - head_rx * 0.94, head_c + bl * 0.82)])
                fill_mask(im, bm, hair, lambda x, y: 0.26 + 0.48 * (1 - abs(x - cx) / (head_rx * 1.15)) + 0.13 * math.sin((x - cx) / (head_rx * 0.34) + 0.6) + 0.12 * (1 - clamp((y - (head_c + head_ry * 0.3)) / bl)), seed=seed0 + 74, dither=0.42, noise=0.10)
                # re-draw the mouth gap as a moustache shadow line
                ak.line(im, [(fx - mw, my), (fx, my + 1), (fx + mw, my)], ramp_at(R("RED"), 0.14), 1)
                ak.fill(im, ak.m_rect(S, int(fx - 2), int(my + 1), int(fx + 2), int(my + 2)), ramp_at(skin, 0.30))
            # moustache
            ak.fill(im, ak.m_ellipse(S, cx, my - 2, head_rx * 0.56, 1.8), ramp_at(hair, 0.44))

    # ------------------------------------------------------------ 10. headwear
    def cloth_fold(seed, base=0.50, amp=0.18, y0=None, y1=None):
        def fn(x, y):
            u = (x - cx) / (head_rx * 1.8)
            return base + amp * math.sin(u * 5.0 + 0.4 * math.sin(y * 0.11)) + 0.12 * (1 - abs(u) * 0.7) - 0.08 * (hashf(x // 2, y // 2, seed) - 0.5)
        return fn

    def do_hood(cols, seed, deep=1.0, opening_scale=0.93):
        # cowl around the head + drape over the shoulders
        cowl = ak.m_or(ak.m_ellipse(S, cx, head_c + 0.004 * h, head_rx * 1.72 * deep, head_ry * 1.42),
                       ak.m_ellipse(S, cx - 0.078 * h * deep, sh_y + 0.052 * h, 0.050 * h, 0.062 * h),
                       ak.m_ellipse(S, cx + 0.078 * h * deep, sh_y + 0.052 * h, 0.050 * h, 0.062 * h),
                       ak.m_rect(S, cx - 0.070 * h * deep, head_c + head_ry * 0.9, cx + 0.070 * h * deep, sh_y + 0.085 * h))
        cowl = ak.m_and(cowl, ak.m_rect(S, 0, int(top - 0.030 * h), W, int(sh_y + 0.095 * h)))
        opening = ak.m_ellipse(S, cx, head_c + 0.008 * h, head_rx * opening_scale, head_ry * opening_scale * 1.05)
        m = ak.m_sub(cowl, opening)
        fill_mask(im, m, cols, cloth_fold(seed, 0.46, 0.16), seed=seed, dither=0.42, noise=0.07)
        # rim light on the top of the hood
        rim_ = ak.m_and(m, ak.m_sub(m, ak.m_shift(m, 0, 2)))
        rim_ = ak.m_and(rim_, ak.m_rect(S, 0, int(top - 0.04 * h), W, int(head_c)))
        ak.fill(im, rim_, ramp_at(cols, 0.86))
        # inner shadow just inside the opening rim
        inn = ak.m_and(ak.m_or(ak.m_sub(ak.m_grow(opening, 3), opening), ak.m_sub(cowl, ak.m_ellipse(S, cx, head_c + 0.008 * h, head_rx * (opening_scale + 0.10), head_ry * (opening_scale + 0.10) * 1.05))) if facing != "back" else ak.blank_mask(S), ak.blank_mask(S))
        if facing != "back":
            shadow_ring = ak.m_and(m, ak.m_sub(ak.m_ellipse(S, cx, head_c + 0.008 * h, head_rx * (opening_scale + 0.16), head_ry * (opening_scale + 0.16) * 1.05), opening))
            ak.fill(im, shadow_ring, ramp_at(cols, 0.06))
        return m

    if headwear in ("veil", "wimple") and head_cols is None:
        head_cols = R("LINEN")
    if headwear in ("hood", "cowl") and head_cols is None:
        head_cols = cloak if cloak is not None else robe
    if headwear == "hood" or headwear == "cowl":
        hc = head_cols if head_cols is not None else (cloak if cloak is not None else robe)
        if is_back:
            # hood seen from behind: full dome + drape
            hm = ak.m_or(ak.m_ellipse(S, cx, head_c + 0.004 * h, head_rx * 1.62, head_ry * 1.40), ak.m_poly(S, [(cx - 0.100 * h, sh_y + 0.085 * h), (cx - 0.060 * h, head_c + head_ry * 0.8), (cx + 0.060 * h, head_c + head_ry * 0.8), (cx + 0.100 * h, sh_y + 0.085 * h)]))
            fill_mask(im, hm, hc, cloth_fold(seed0 + 80, 0.46, 0.16), seed=seed0 + 80, dither=0.42, noise=0.07)
            rim_ = ak.m_and(hm, ak.m_sub(hm, ak.m_shift(hm, 0, 3)))
            ak.fill(im, rim_, ramp_at(hc, 0.88))
            # centre seam
            ak.line(im, [(cx, top + 0.012 * h), (cx - 0.004 * h, sh_y + 0.06 * h)], ramp_at(hc, 0.16), 2)
        else:
            do_hood(hc, seed0 + 80)
    elif headwear in ("veil", "wimple", "scarf"):
        hc = head_cols if head_cols is not None else R("LINEN")
        is_scarf = headwear == "scarf"
        outer = ak.m_or(ak.m_ellipse(S, cx, head_c - 0.004 * h, head_rx * 1.26, head_ry * 1.20),
                        ak.m_poly(S, [(cx - head_rx * 1.05, head_c), (cx - head_rx * 1.55, sh_y + 0.075 * h), (cx - 0.060 * h, sh_y + 0.095 * h), (cx, sh_y + 0.060 * h), (cx + 0.060 * h, sh_y + 0.095 * h), (cx + head_rx * 1.55, sh_y + 0.075 * h), (cx + head_rx * 1.05, head_c)]))
        if is_back or headwear == "wimple":
            # wimple / veil covers the hair fully; face opening shows only the face oval
            op = ak.m_ellipse(S, cx, head_c + 0.008 * h, head_rx * 0.90, head_ry * 0.94)
            m = ak.m_sub(outer, ak.blank_mask(S) if is_back else op)
            fill_mask(im, m, hc, cloth_fold(seed0 + 82, 0.56, 0.10), seed=seed0 + 82, dither=0.4, noise=0.06)
            # folds falling from the crown
            for k in (-0.50, -0.20, 0.15, 0.46):
                xk = cx + k * head_rx
                ak.line(im, [(xk, int(head_c - head_ry * 0.85)), (xk + k * 0.020 * h, int(sh_y + 0.085 * h))], ramp_at(hc, 0.34), 1, mask=m)
            if not is_back:
                # band across the forehead
                band_ = ak.m_and(ak.m_ellipse(S, cx, head_c - head_ry * 0.62, head_rx * 1.08, head_ry * 0.30), m)
                ak.fill(im, band_, ramp_at(hc, 0.86))
                # inner shadow around the face
                ring_ = ak.m_and(m, ak.m_sub(ak.m_ellipse(S, cx, head_c + 0.008 * h, head_rx * 1.06, head_ry * 1.10), op))
                ak.fill(im, ring_, ramp_at(hc, 0.18))
                # chin cloth (wimple)
                chin = ak.m_and(ak.m_poly(S, [(cx - head_rx * 0.92, head_c + head_ry * 0.55), (cx + head_rx * 0.92, head_c + head_ry * 0.55), (cx + head_rx * 1.05, sh_y + 0.068 * h), (cx - head_rx * 1.05, sh_y + 0.068 * h)]), ak.m_sub(m, op))
                fill_mask(im, chin, hc, lambda x, y: 0.72 - 0.30 * clamp((y - head_c) / (0.11 * h)) + 0.08 * math.sin((x - cx) / 8.0), seed=seed0 + 83, dither=0.35)
        else:
            # light scarf: hair and neck covered, face open, tail hanging on one shoulder
            op = ak.m_ellipse(S, cx, head_c + 0.012 * h, head_rx * 0.92, head_ry * 0.96)
            m = ak.m_sub(outer, op)
            fill_mask(im, m, hc, cloth_fold(seed0 + 82, 0.48, 0.16), seed=seed0 + 82, dither=0.42, noise=0.07)
            rim_ = ak.m_and(m, ak.m_sub(m, ak.m_shift(m, 0, 2)))
            ak.fill(im, rim_, ramp_at(hc, 0.84))
            ak.fill(im, ak.m_and(m, ak.m_sub(ak.m_ellipse(S, cx, head_c + 0.012 * h, head_rx * 1.08, head_ry * 1.12), op)), ramp_at(hc, 0.12))
        if is_back and not outer is None:
            pass
        # gold circlet on the veil brow (optional)
        if spec.get("veil_circlet", False):
            cm_ = ak.m_ring(S, cx, head_c - head_ry * 0.58, head_rx * 1.10, head_ry * 0.30, 3.0)
            cm_ = ak.m_and(cm_, ak.m_rect(S, 0, 0, W, int(head_c - head_ry * 0.30)))
            fill_mask(im, ak.m_and(cm_, outer), R("GOLD"), lambda x, y: 0.50 + 0.30 * (1 - abs(x - cx) / (head_rx * 1.2)), seed=seed0 + 84, dither=0.3)
            ak.fill(im, ak.m_ellipse(S, cx, head_c - head_ry * 0.62, 3.0, 3.0), ramp_at(R("GOLD"), 0.9))
    elif headwear == "hat":
        hc = head_cols if head_cols is not None else R("LEATHER") if False else R(spec.get("hat_colour", "WOOD_DARK"))
        # crown
        cr = ak.m_rrect(S, cx - head_rx * 0.92, head_c - head_ry * 1.48, cx + head_rx * 0.92, head_c - head_ry * 0.20, 5)
        fill_mask(im, cr, hc, lambda x, y: 0.34 + 0.42 * (1 - abs((x - cx + head_rx * 0.3) / (head_rx * 1.2))) + 0.12 * (1 - clamp((y - (head_c - head_ry * 1.5)) / (head_ry * 1.2))), seed=seed0 + 85, dither=0.4)
        # brim
        br_ = ak.m_ellipse(S, cx, head_c - head_ry * 0.28, head_rx * 2.05, head_ry * 0.34)
        fill_mask(im, br_, hc, lambda x, y: 0.30 + 0.46 * (1 - abs((x - cx + head_rx * 0.4) / (head_rx * 2.2))) + 0.22 * (1 - (y - (head_c - head_ry * 0.6)) / (head_ry * 0.7)), seed=seed0 + 86, dither=0.4)
        ak.fill(im, ak.m_and(br_, ak.m_rect(S, 0, int(head_c - head_ry * 0.22), W, int(head_c))), ramp_at(hc, 0.14))
        # hat band
        bnd = ak.m_and(cr, ak.m_rect(S, cx - head_rx, head_c - head_ry * 0.52, cx + head_rx, head_c - head_ry * 0.26))
        fill_mask(im, bnd, R("GOLD"), lambda x, y: 0.46 + 0.34 * (1 - abs(x - cx) / (head_rx * 1.1)), seed=seed0 + 87, dither=0.3)
        if spec.get("plume"):
            pl = R(spec.get("plume_colour", "BURG"))
            plumes = [
                [(cx + head_rx * 0.5, head_c - head_ry * 1.0), (cx + head_rx * 1.8, head_c - head_ry * 1.9), (cx + head_rx * 2.6, head_c - head_ry * 1.6), (cx + head_rx * 1.6, head_c - head_ry * 1.2), (cx + head_rx * 0.9, head_c - head_ry * 0.7)],
                [(cx + head_rx * 0.4, head_c - head_ry * 0.95), (cx + head_rx * 1.5, head_c - head_ry * 1.25), (cx + head_rx * 1.9, head_c - head_ry * 0.95), (cx + head_rx * 0.8, head_c - head_ry * 0.62)],
            ]
            for k, pts in enumerate(plumes):
                pm = ak.m_poly(S, pts)
                fill_mask(im, pm, pl, lambda x, y: 0.44 + 0.28 * clamp(1 - math.hypot(x - cx - head_rx, y - head_c + head_ry * 1.2) / (head_rx * 2.0)) + 0.10 * math.sin(x * 0.3 + y * 0.25), seed=seed0 + 88 + k, dither=0.38)
            # plume jewel
            ak.fill(im, ak.m_ellipse(S, cx + head_rx * 0.55, head_c - head_ry * 0.92, 3.2, 3.2), ramp_at(R("GOLD"), 0.86))
            ak.fill(im, ak.m_ellipse(S, cx + head_rx * 0.55, head_c - head_ry * 0.92, 1.6, 1.6), ramp_at(R("BURG"), 0.7))
    elif headwear in ("cap", "flatcap"):
        hc = R(spec.get("hat_colour", "WOOL") if spec.get("hat_colour") else "CHAR")
        if headwear == "flatcap":
            cap_m = ak.m_sub(ak.m_ellipse(S, cx, head_c - head_ry * 0.42, head_rx * 1.42, head_ry * 0.58), ak.m_rect(S, 0, int(head_c - head_ry * 0.26), W, H))
            fill_mask(im, cap_m, hc, lambda x, y: 0.38 + 0.40 * (1 - abs((x - cx + head_rx * 0.3) / (head_rx * 1.4))) + 0.10 * (1 - (y - (top)) / (head_ry * 1.6)), seed=seed0 + 90, dither=0.4)
            ak.fill(im, ak.m_and(cap_m, ak.m_rect(S, 0, int(head_c - head_ry * 0.34), W, int(head_c - head_ry * 0.22))), ramp_at(hc, 0.14))
            if spec.get("cap_button", True):
                ak.fill(im, ak.m_ellipse(S, cx, head_c - head_ry * 0.98, 3.0, 2.4), ramp_at(hc, 0.84))
        else:
            cap_m = ak.m_sub(ak.m_ellipse(S, cx, head_c - head_ry * 0.28, head_rx * 1.08, head_ry * 0.86), ak.m_ellipse(S, cx, head_c + head_ry * 0.10, head_rx * 0.96, head_ry * 0.80))
            cap_m = ak.m_and(cap_m, ak.m_rect(S, 0, 0, W, int(head_c - head_ry * 0.05)))
            fill_mask(im, cap_m, hc, lambda x, y: 0.34 + 0.42 * (1 - clamp(math.hypot((x - cx + head_rx * 0.2) / (head_rx * 1.2), (y - (head_c - head_ry * 0.7)) / (head_ry * 0.9)))), seed=seed0 + 91, dither=0.4)
            rim_ = ak.m_and(cap_m, ak.m_rect(S, 0, int(head_c - head_ry * 0.20), W, int(head_c)))
            ak.fill(im, rim_, ramp_at(trim, 0.55))
    elif headwear == "helm":
        steel = R("STEEL")
        dome = ak.m_ellipse(S, cx, head_c - head_ry * 0.06, head_rx * 1.16, head_ry * 1.10)
        dome = ak.m_and(dome, ak.m_rect(S, 0, int(head_c - head_ry * 1.2), W, int(head_c + head_ry * 0.30)))
        fill_mask(im, dome, steel, lambda x, y: 0.22 + 0.66 * (1 - clamp(math.hypot((x - cx + head_rx * 0.35) / (head_rx * 1.35), (y - (head_c - head_ry * 0.45)) / (head_ry * 1.2)))) ** 1.1, seed=seed0 + 92, dither=0.4)
        # brow band + nasal
        bb = ak.m_and(dome, ak.m_rect(S, 0, int(head_c - head_ry * 0.30), W, int(head_c - head_ry * 0.10)))
        fill_mask(im, bb, R("GOLD"), lambda x, y: 0.42 + 0.34 * (1 - abs(x - cx) / (head_rx * 1.2)), seed=seed0 + 93, dither=0.3)
        nasal = ak.m_rect(S, int(cx - 0.007 * h), int(head_c - head_ry * 0.20), int(cx + 0.007 * h), int(head_c + head_ry * 0.62))
        fill_mask(im, nasal, steel, lambda x, y: 0.36 + 0.44 * (1 - abs(x - cx) / (0.008 * h)) + 0.10 * (1 - (y - head_c) / (head_ry * 0.7)), seed=seed0 + 94, dither=0.3)
        # cheek guards
        for sgn in (-1, 1):
            cg = ak.m_poly(S, [(cx + sgn * head_rx * 1.02, head_c - head_ry * 0.10), (cx + sgn * head_rx * 1.22, head_c - head_ry * 0.02), (cx + sgn * head_rx * 1.08, head_c + head_ry * 0.86), (cx + sgn * head_rx * 0.86, head_c + head_ry * 0.62)])
            fill_mask(im, cg, steel, lambda x, y, sgn=sgn: (0.44 if sgn < 0 else 0.30) + 0.32 * (1 - abs(x - cx) / (head_rx * 1.3)), seed=seed0 + 95 + sgn, dither=0.36)
        # ridge
        ak.line(im, [(cx, int(top + 0.004 * h)), (cx, int(head_c - head_ry * 0.35))], ramp_at(steel, 0.86), 2)
    elif headwear in ("crown", "circlet"):
        gold = R("GOLD")
        band_ = ak.m_ring(S, cx, head_c - head_ry * 0.42, head_rx * 1.06, head_ry * 0.34, 3.2)
        band_ = ak.m_and(band_, ak.m_rect(S, 0, 0, W, int(head_c - head_ry * 0.22)))
        fill_mask(im, band_, gold, lambda x, y: 0.42 + 0.40 * (1 - abs(x - cx + head_rx * 0.3) / (head_rx * 1.2)) + 0.10 * (1 - (y - (head_c - head_ry * 0.75)) / (head_ry * 0.6)), seed=seed0 + 96, dither=0.3)
        pts = [(-0.80, 0.0), (-0.46, 0.0), (-0.52, 0.38), (-0.22, 0.0), (0.0, 0.0), (0.0, 0.62), (0.22, 0.0), (0.52, 0.38), (0.46, 0.0), (0.80, 0.0)]
        if headwear == "circlet":
            pts = [(-0.80, 0.0), (-0.40, 0.0), (-0.40, 0.26), (-0.14, 0.0), (0.0, 0.0), (0.0, 0.40), (0.14, 0.0), (0.40, 0.26), (0.40, 0.0), (0.80, 0.0)]
        base_y = head_c - head_ry * 0.50
        poly_pts = [(cx + u * head_rx, base_y - v * head_ry * 0.92) for u, v in pts]
        cm_ = ak.m_poly(S, poly_pts)
        fill_mask(im, cm_, gold, lambda x, y: 0.40 + 0.46 * (1 - clamp((y - (base_y - head_ry * 0.6)) / (head_ry * 0.8))) * 0.0 + 0.34 * (1 - abs(x - cx + head_rx * 0.25) / (head_rx * 1.1)) - 0.20 * clamp((y - base_y + head_ry * 0.45) / (head_ry * 0.45)), seed=seed0 + 97, dither=0.32)
        # gems
        for u, col in ((-0.40, R("BURG")), (0.0, R("CYAN")), (0.40, R("BURG"))):
            blob(im, cx + u * head_rx, base_y - 0.04 * head_ry, max(2.2, head_rx * 0.15), max(2.6, head_rx * 0.19), col, seed=seed0 + 98, lo=0.25, hi=0.95, dither=0.25)
            ak.put(im, int(cx + u * head_rx - 1), int(base_y - 0.04 * head_ry - 1), "#fffbe6")
    elif headwear == "turban":
        hc = R(spec.get("hat_colour", "IVORY")) if isinstance(spec.get("hat_colour", "IVORY"), str) else head_cols
        tb = ak.m_or(ak.m_ellipse(S, cx, head_c - head_ry * 0.40, head_rx * 1.32, head_ry * 0.86), ak.m_ellipse(S, cx + head_rx * 0.18, head_c - head_ry * 0.72, head_rx * 0.95, head_ry * 0.52))
        fill_mask(im, tb, hc, lambda x, y: 0.42 + 0.30 * (1 - abs((x - cx + head_rx * 0.3) / (head_rx * 1.4))) + 0.16 * math.sin((x - cx) * 0.22 + (y - head_c) * 0.3), seed=seed0 + 100, dither=0.4, noise=0.07)
        for k in (-0.5, 0.0, 0.5):
            ak.line(im, [(cx - head_rx * 1.15, head_c - head_ry * (0.10 + 0.12 * k)), (cx + head_rx * 0.2, head_c - head_ry * (0.70 + 0.10 * k)), (cx + head_rx * 1.15, head_c - head_ry * (0.35 + 0.15 * k))], ramp_at(hc, 0.24), 1, mask=tb)
        # jewel
        blob(im, cx - head_rx * 0.18, head_c - head_ry * 0.62, 3.4, 3.8, R("GOLD"), seed=seed0 + 101, dither=0.25)
        blob(im, cx - head_rx * 0.18, head_c - head_ry * 0.62, 1.8, 2.0, R("BURG"), seed=seed0 + 102, dither=0.2)
    else:
        # nothing: hair only (bald handled)
        pass

    # ------------------------------------------------------------ 11. outline & finish
    ak.outline(im, pal.INK, diag=False, only_empty=True)
    return im


def finish(im, name, extra=None):
    """Crop to the opaque bounding box; bottom-centre origin."""
    cropped, (ox, oy) = ak.crop_alpha(im, pad=0)
    w, h = cropped.size
    meta = {"name": name, "size": [w, h], "origin": [int(w // 2), int(h - 1)], "pivot": "bottom_centre"}
    if extra:
        meta.update(extra)
    return cropped, meta
