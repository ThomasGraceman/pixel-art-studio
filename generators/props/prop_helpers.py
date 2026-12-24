"""Shared prop-drawing helpers (candles, foliage, blooms, cloth)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

_CORE = Path(__file__).resolve().parent.parent / "core"
if str(_CORE) not in sys.path:
    sys.path.insert(0, str(_CORE))

import artkit as ak  # noqa: E402
import emblems as em  # noqa: E402
import palette as pal  # noqa: E402
from artkit import clamp, hashf, mix  # noqa: E402


def rp(ramp, t):
    n = len(ramp)
    i = int(clamp(t, 0.0, 1.0) * (n - 1) + 0.5)
    return tuple(ramp[i])


ST = [ak.rgb(c) for c in pal.STONE_LIT]
STD = [ak.rgb(c) for c in pal.STONE]
GOLD = [ak.rgb(c) for c in pal.GOLD]
BURG = [ak.rgb(c) for c in pal.BURG]
BURGD = [ak.rgb(c) for c in pal.BURG_DARK]
WOOD = [ak.rgb(c) for c in pal.WOOD]
IVORY = [ak.rgb(c) for c in pal.IVORY]
LINEN = [ak.rgb(c) for c in pal.LINEN]
LEAF = [ak.rgb(c) for c in pal.LEAF]
LEAFW = [ak.rgb(c) for c in pal.LEAF_WARM]
BRONZE = [ak.rgb(c) for c in pal.BRONZE]
STEEL = [ak.rgb(c) for c in pal.STEEL]
INK = ak.rgb(pal.INK)


def shade(im, mask, cols, fn, seed=1, dither=0.4, noise=0.05, lo=0.0, hi=1.0):
    """Ramp-fill *mask* using fn(x, y) -> t (clamped 0..1) plus dither/noise."""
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
            t += (hashf(x // 2, y // 2, seed) - 0.5) * noise + (hashf(x, y, seed + 9) - 0.5) * noise * 0.5
            b = (row[x & 3] + 0.5) / 16.0 - 0.5
            idx = int(clamp(t) * (n - 1) + b * dither + 0.5)
            idx = 0 if idx < 0 else n - 1 if idx >= n else idx
            c = cols[idx]
            px[x, y] = (c[0], c[1], c[2], 255)


def ell(im, cx, cy, rx, ry, cols, seed=1, dither=0.3, lit=(-0.35, -0.4), lo=0.05, hi=1.0):
    """Radial-shaded ellipse blob."""
    m = ak.m_ellipse(im.size, cx, cy, rx, ry)
    shade(im, m, cols, lambda x, y: 1.0 - clamp(math.hypot((x - cx) / rx - lit[0], (y - cy) / ry - lit[1]) / 1.45), seed=seed, dither=dither, lo=lo, hi=hi)
    return m


def rect(im, x0, y0, x1, y1, cols, fn, seed=1, dither=0.35, noise=0.05):
    m = ak.m_rect(im.size, x0, y0, x1, y1)
    shade(im, m, cols, fn, seed=seed, dither=dither, noise=noise)
    return m


def poly(im, pts, cols, fn, seed=1, dither=0.4, noise=0.05):
    m = ak.m_poly(im.size, pts)
    shade(im, m, cols, fn, seed=seed, dither=dither, noise=noise)
    return m


def cyl(im, cx, half, y0, y1, cols, seed=1, hi=0.9, lo=0.04, bounce=0.2, lit=-0.28, power=1.25, dither=0.35):
    m = ak.m_rect(im.size, cx - half, y0, cx + half, y1)

    def fn(x, y):
        nx = clamp((x + 0.5 - cx) / max(1.0, half), -1, 1)
        base = clamp(1.0 - ((nx - lit) / 1.30) ** 2) ** power
        if nx > 0.42:
            base = max(base, bounce * math.exp(-((nx - 0.88) / 0.16) ** 2))
        return lo + (hi - lo) * base
    shade(im, m, cols, fn, seed=seed, dither=dither, noise=0.05)
    return m


def flame(im, cx, base_y, h, w=None, glow=True):
    """Pixel flame with a small baked glow over existing pixels."""
    layer = ak.new_rgba(*im.size)
    em.draw_flame(layer, cx, base_y, h, w, ramp=pal.FLAME, levels=3)
    if glow:
        ak.glow(im, cx, base_y - h * 0.45, h * 1.5, h * 1.6, "#ffb45a", strength=0.40, power=2.0, mode="add", levels=5)
    ak.blit(im, layer, 0, 0, mask=None)
    return layer


def candle(im, cx, base_y, w, h, wax=pal.WAX, lit=True, seed=1, drips=True):
    """Pillar candle standing on base_y (bottom at base_y), returns top y."""
    top = base_y - h
    cols = [ak.rgb(c) for c in wax[1:]]
    cyl(im, cx, w / 2.0, top, base_y, cols, seed=seed, hi=0.95, lo=0.10, bounce=0.30, power=1.1, dither=0.3)
    # molten top: bright ellipse rim
    m = ak.m_ellipse(im.size, cx, top + 1, w / 2.0, 2.2)
    shade(im, m, [ak.rgb(pal.WAX[3]), ak.rgb(pal.WAX[5]), ak.rgb(pal.WAX[7])], lambda x, y: 0.55 + 0.30 * (1 - abs(x - cx) / (w / 2.0 + 1)), seed=seed + 1, dither=0.2)
    # drips
    if drips:
        for dx, dl in ((-w * 0.28, h * 0.28), (w * 0.12, h * 0.18), (w * 0.32, h * 0.36)):
            x_ = int(cx + dx)
            for k in range(int(dl)):
                yy = int(top + 2 + k)
                if abs(x_ - cx) <= w / 2 - 1:
                    p = im.getpixel((x_, yy))
                    if p[3]:
                        im.putpixel((x_, yy), (*mix(p, ak.rgb(pal.WAX[7]), 0.55), 255))
    # wick
    ak.put(im, cx, top - 1, pal.INK)
    ak.put(im, cx, top - 2, pal.INK)
    if lit:
        # transparent gap then flame: draw flame after candle (flame layer overwrites wick tip)
        flame(im, cx, top - 1, max(9.0, w * 1.05), w * 0.46)
    return top


def brass_base(im, cx, base_y, w, h, cols=BRONZE, seed=1, gold_rim=True):
    """Stepped turned-metal foot: wide dish tapering to a stem."""
    S = im.size
    for i, (ww, hh) in enumerate(((w, h * 0.26), (w * 0.78, h * 0.22), (w * 0.52, h * 0.24), (w * 0.86, h * 0.28))):
        y1 = base_y if i == 0 else y1_prev
        y0 = y1 - hh
        m = ak.m_and(ak.m_ellipse(S, cx, (y0 + y1) / 2.0 + (1 if i in (1, 3) else 0), ww / 2.0, max(1.6, hh * 0.62)), ak.m_rect(S, 0, y0, S[0], y1))
        shade(im, m, cols, lambda x, y, cx=cx, ww=ww: 0.25 + 0.70 * (1 - abs((x + 0.5 - cx) / (ww / 2.0 + 0.5))) ** 0.9, seed=seed + i, dither=0.3)
        if gold_rim:
            ak.fill(im, ak.m_and(m, ak.m_rect(S, 0, y0, S[0], y0 + 1)), cols[-2])
        y1_prev = y0
    return y1_prev


def stem(im, cx, y0, y1, half, cols=BRONZE, seed=1, knops=2):
    """Turned metal stem from y0 (top) to y1 (bottom) with knops."""
    cyl(im, cx, half, y0, y1, cols, seed=seed, hi=0.92, lo=0.08, bounce=0.25, power=1.2)
    for k in range(knops):
        ky = y0 + (y1 - y0) * (k + 0.5) / knops
        ell(im, cx, ky, half * 2.1, half * 1.25, cols, seed=seed + 5 + k, lo=0.12, hi=0.95)


def leaf_blade(im, x0, y0, x1, y1, bow, width, cols=LEAF, seed=1, light=0.55, warm=False):
    """Tapered, bowed leaf from base (x0,y0) to tip (x1,y1)."""
    S = im.size
    n = 12
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        px_ = x0 + (x1 - x0) * t + bow * math.sin(math.pi * t)
        py_ = y0 + (y1 - y0) * t
        wv = width * (math.sin(math.pi * clamp(t * 0.92 + 0.06)) ** 0.7) * 0.5
        # perpendicular to leaf axis
        ax, ay = (x1 - x0), (y1 - y0)
        ln = math.hypot(ax, ay) or 1
        nx_, ny_ = -ay / ln, ax / ln
        left.append((px_ + nx_ * wv, py_ + ny_ * wv))
        right.append((px_ - nx_ * wv, py_ - ny_ * wv))
    m = ak.m_poly(S, left + list(reversed(right)))
    def fn(x, y):
        # light along one side of the blade
        ax, ay = (x1 - x0), (y1 - y0)
        ln = math.hypot(ax, ay) or 1
        nx_, ny_ = -ay / ln, ax / ln
        side = ((x - x0) * nx_ + (y - y0) * ny_) / max(1.0, width * 0.5)
        return light + 0.30 * side - 0.10 * (hashf(x // 2, y // 2, seed) - 0.5)
    shade(im, m, cols, fn, seed=seed, dither=0.35, noise=0.06)
    # midrib
    rib = ak.m_line(S, [(x0 + (x1 - x0) * t / 8.0 + bow * math.sin(math.pi * t / 8.0), y0 + (y1 - y0) * t / 8.0) for t in range(9)], 1)
    ak.fill(im, ak.m_and(rib, m), cols[min(len(cols) - 1, int(light * (len(cols) - 1)) + 2)] if not warm else cols[-1])


def bloom(im, cx, cy, r, kind="lily", seed=1):
    """Flower bloom: lily (ivory star), rose (layered amber/burgundy), daisy."""
    S = im.size
    if kind == "lily":
        cols = [ak.rgb(c) for c in pal.IVORY[4:]]
        for ang, ln in ((-90, 1.25), (-35, 1.1), (-145, 1.1), (10, 0.95), (170, 0.95), (55, 0.8), (125, 0.8)):
            a = math.radians(ang)
            tipx, tipy = cx + math.cos(a) * r * ln, cy + math.sin(a) * r * ln
            nx_, ny_ = -math.sin(a), math.cos(a)
            wv = r * 0.34
            m = ak.m_poly(S, [(cx, cy), (cx + math.cos(a) * r * ln * 0.45 + nx_ * wv, cy + math.sin(a) * r * ln * 0.45 + ny_ * wv), (tipx, tipy),
                              (cx + math.cos(a) * r * ln * 0.45 - nx_ * wv, cy + math.sin(a) * r * ln * 0.45 - ny_ * wv)])
            shade(im, m, cols, lambda x, y: 0.45 + 0.5 * clamp(1 - math.hypot(x - cx, y - cy) / (r * ln)), seed=seed + ang, dither=0.3)
        ell(im, cx, cy, r * 0.26, r * 0.26, [ak.rgb(pal.AMBER[4]), ak.rgb(pal.AMBER[6]), ak.rgb(pal.GOLD[8]), ak.rgb(pal.GOLD[9])], seed=seed + 3, dither=0.2)
    elif kind == "rose_amber":
        cols = [ak.rgb(pal.AMBER[3]), ak.rgb(pal.AMBER[5]), ak.rgb(pal.AMBER[7]), ak.rgb(pal.GOLD[8]), ak.rgb(pal.GOLD[9])]
        ell(im, cx, cy, r, r, cols, seed=seed, lit=(-0.3, -0.35))
        for rr, col in ((0.72, cols[1]), (0.50, cols[3]), (0.30, cols[2]), (0.14, cols[4])):
            ring = ak.m_ring(S, cx + r * 0.08, cy + r * 0.06, r * rr, r * rr, min(r * rr * 0.75, max(1.0, r * 0.12)))
            ak.fill(im, ring, col)
    elif kind == "rose_burg":
        cols = [ak.rgb(pal.BURG[3]), ak.rgb(pal.BURG[5]), ak.rgb(pal.BURG[7]), ak.rgb(pal.BURG[8]), ak.rgb(pal.BURG[9])]
        ell(im, cx, cy, r, r, cols, seed=seed, lit=(-0.3, -0.35))
        for rr, col in ((0.72, cols[1]), (0.50, cols[3]), (0.30, cols[2]), (0.14, cols[4])):
            ring = ak.m_ring(S, cx + r * 0.08, cy + r * 0.06, r * rr, r * rr, min(r * rr * 0.75, max(1.0, r * 0.12)))
            ak.fill(im, ring, col)
    else:  # daisy
        cols = [ak.rgb(c) for c in pal.IVORY[5:]]
        for k in range(8):
            a = math.radians(k * 45.0 + 10)
            px_, py_ = cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72
            ell(im, px_, py_, r * 0.36, r * 0.30, cols, seed=seed + k, dither=0.2)
        ell(im, cx, cy, r * 0.32, r * 0.32, [ak.rgb(pal.AMBER[4]), ak.rgb(pal.GOLD[7]), ak.rgb(pal.GOLD[9])], seed=seed + 9, dither=0.2)


def stem_line(im, pts, col=pal.LEAF[3], w=2):
    ak.line(im, pts, col, w)


def clover(im, cx, cy, r=4, col=pal.GOLD[6], seed=0):
    """Small decorative gold diamond / stud."""
    m = ak.m_poly(im.size, [(cx, cy - r), (cx + r * 0.8, cy), (cx, cy + r), (cx - r * 0.8, cy)])
    ak.fill(im, m, col)
    ak.put(im, int(cx - 0.5), int(cy - 0.5), pal.GOLD[9])
