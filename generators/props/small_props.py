"""Smaller props: candles & candelabra, pews, tables, books, ritual vessels."""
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
from prop_helpers import BRONZE, BURG, GOLD, INK, IVORY, LEAF, LINEN, ST, STD, WOOD  # noqa: E402

PAPER = [ak.rgb(c) for c in pal.PAPER]


def _dish(im, cx, y, half, cols=BRONZE, seed=1):
    m = ak.m_ellipse(im.size, cx, y, half, max(2.0, half * 0.30))
    ph.shade(im, m, cols, lambda x, y_: 0.30 + 0.62 * (1 - abs((x + 0.5 - cx) / (half + 0.5))) ** 1.0, seed=seed, dither=0.3)
    ak.fill(im, ak.m_and(m, ak.m_rect(im.size, 0, y - 1, im.size[0], y + 1)), cols[-2] if cols is not GOLD else cols[-3])
    return m


# ----------------------------------------------------------------------------
# candlesticks
# ----------------------------------------------------------------------------
def candlestick_tall():
    W, H = 56, 176
    im = ak.new_rgba(W, H)
    cx = 28.0
    top = ph.brass_base(im, cx, 174, 44, 30, seed=1)
    ph.stem(im, cx, 68, top, 3.2, seed=2, knops=2)
    _dish(im, cx, 62, 16, seed=3)
    ph.candle(im, cx, 61, 11, 44, wax=pal.WAX, seed=4)
    ak.outline(im, pal.INK)
    return im


def candlestick_short():
    W, H = 44, 106
    im = ak.new_rgba(W, H)
    cx = 22.0
    top = ph.brass_base(im, cx, 104, 34, 22, seed=11)
    ph.stem(im, cx, 54, top, 2.6, seed=12, knops=1)
    _dish(im, cx, 50, 12, seed=13)
    ph.candle(im, cx, 49, 10, 34, wax=pal.WAX, seed=14)
    ak.outline(im, pal.INK)
    return im


def candelabra():
    W, H = 124, 178
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 62.0
    top = ph.brass_base(im, cx, 176, 66, 34, seed=21)
    ph.stem(im, cx, 112, top, 4.2, seed=22, knops=2)
    # arms sweeping out to two side dishes
    for sgn in (-1, 1):
        pts = [(cx + sgn * 2, 120), (cx + sgn * 14, 118), (cx + sgn * 26, 110), (cx + sgn * 33, 96), (cx + sgn * 34, 86)]
        ak.line(im, pts, pal.BRONZE[3], 4)
        ak.line(im, [(px_ - (1 if sgn > 0 else -1), py_ - 1) for px_, py_ in pts], pal.BRONZE[5], 1)
        # scroll curl
        ph.ell(im, cx + sgn * 14, 114, 4.5, 4.0, BRONZE, seed=23 + sgn, lo=0.2, hi=0.95)
        _dish(im, cx + sgn * 34, 82, 12, seed=25 + sgn)
        ph.candle(im, cx + sgn * 34, 81, 9, 32, wax=pal.WAX, seed=27 + sgn)
    # central dish & candle
    _dish(im, cx, 92, 14, seed=29)
    ph.candle(im, cx, 91, 11, 44, wax=pal.WAX, seed=30)
    # small gold cross on the stem
    ph.clover(im, cx, 136, 4.5, pal.GOLD[7])
    ak.outline(im, pal.INK)
    return im


def candle_cluster():
    W, H = 104, 92
    im = ak.new_rgba(W, H)
    S = (W, H)
    # pooled wax
    for (ex, ey, rx, ry, sd) in ((52, 85, 44, 5.5, 1), (26, 83, 20, 4, 2), (78, 83, 20, 4, 3)):
        ph.ell(im, ex, ey, rx, ry, [ak.rgb(c) for c in pal.WAX[1:7]], seed=sd, lit=(-0.15, -0.5), dither=0.3)
    # back row (shorter), then front row (taller)
    for (x, h, w, base, sd) in ((18, 26, 12, 86, 11), (82, 30, 11, 86, 12), (42, 20, 10, 84, 13), (74, 18, 10, 84, 14)):
        ph.candle(im, x, base, w, h, wax=pal.WAX, seed=sd)
    # warm halos baked onto wax
    ak.glow(im, 52, 40, 42, 34, "#ffb45a", strength=0.20, power=2.0, mode="screen", levels=5)
    for (x, h, w, base, sd) in ((34, 50, 13, 88, 15), (52, 38, 14, 88, 16), (67, 58, 12, 88, 17)):
        ph.candle(im, x, base, w, h, wax=pal.WAX, seed=sd)
    ak.outline(im, pal.INK)
    return im


def candle_cluster_small():
    W, H = 60, 56
    im = ak.new_rgba(W, H)
    ph.ell(im, 30, 52, 25, 3.6, [ak.rgb(c) for c in pal.WAX[1:7]], seed=1, lit=(-0.15, -0.5), dither=0.3)
    ak.glow(im, 30, 22, 26, 22, "#ffb45a", strength=0.20, power=2.0, mode="screen", levels=5)
    ph.candle(im, 15, 53, 9, 22, wax=pal.WAX, seed=2)
    ph.candle(im, 45, 53, 9, 26, wax=pal.WAX, seed=3)
    ph.candle(im, 30, 54, 10, 36, wax=pal.WAX, seed=4)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# long wooden pew 300x110
# ----------------------------------------------------------------------------
def pew_long():
    W, H = 300, 110
    im = ak.new_rgba(W, H)
    S = (W, H)
    # backrest panels
    back = ak.m_rect(S, 20, 30, 280, 68)
    ph.shade(im, back, WOOD, lambda x, y: 0.36 + 0.20 * (1 - (y - 30) / 38.0) + 0.08 * math.sin(x * 0.045 + 0.4) - 0.10 * abs((x - 150) / 130.0) ** 2, seed=1, dither=0.42)
    # panel grooves
    for gx in range(62, 280, 44):
        ak.fill(im, ak.m_rect(S, gx, 34, gx + 1, 66), pal.WOOD[1])
        ak.fill(im, ak.m_rect(S, gx + 2, 34, gx + 2, 66), pal.WOOD[5])
    # carved top rail
    rail = ak.m_rrect(S, 16, 20, 284, 34, 4)
    ph.shade(im, rail, WOOD, lambda x, y: 0.62 + 0.22 * (1 - (y - 20) / 14.0) + 0.06 * math.sin(x * 0.11), seed=2, dither=0.36)
    ak.fill(im, ak.m_and(rail, ak.m_rect(S, 16, 20, 284, 22)), pal.WOOD[8])
    ak.fill(im, ak.m_and(rail, ak.m_rect(S, 16, 33, 284, 34)), pal.WOOD[1])
    for gx in range(40, 280, 44):
        ph.clover(im, gx, 27, 2.6, pal.WOOD[8])
    # end panels (gothic scroll tops)
    for x0, lit in ((0, True), (278, False)):
        pts = [(x0, 110), (x0 + 22, 110), (x0 + 22, 42), (x0 + 20, 24), (x0 + 14, 14), (x0 + 7, 12), (x0 + 1, 18), (x0, 30)]
        m = ak.m_poly(S, pts)
        ph.shade(im, m, WOOD, lambda x, y, x0=x0: (0.52 if x0 == 0 else 0.46) + 0.24 * (1 - y / 110.0) - (0.10 * (x - x0) / 22.0), seed=3 + x0, dither=0.38)
        ak.fill(im, ak.m_and(m, ak.m_sub(m, ak.m_shift(m, 1, 1))), pal.WOOD[8] if x0 == 0 else pal.WOOD[5])
        ph.ell(im, x0 + 11, 58, 5.0, 6.5, [ak.rgb(pal.WOOD[2]), ak.rgb(pal.WOOD[4]), ak.rgb(pal.WOOD[6]), ak.rgb(pal.WOOD[8])], seed=5 + x0, dither=0.25)
        ph.clover(im, x0 + 11, 58, 3.0, pal.BURG[4] if lit else pal.BURG[3])
    # seat slab
    seat = ak.m_poly(S, [(14, 66), (286, 66), (290, 80), (10, 80)])
    ph.shade(im, seat, WOOD, lambda x, y: 0.72 + 0.18 * (1 - (y - 66) / 14.0) - 0.08 * abs((x - 150) / 140.0) ** 2, seed=6, dither=0.36)
    ak.line(im, [(14, 66), (286, 66)], pal.WOOD[8], 2)
    ak.line(im, [(10, 80), (290, 80)], pal.WOOD[0], 2)
    # under-seat rail and kneeler
    front = ak.m_rect(S, 20, 82, 280, 96)
    ph.shade(im, front, WOOD, lambda x, y: 0.20 + 0.20 * (1 - (y - 82) / 14.0) + 0.06 * math.sin(x * 0.05), seed=7, dither=0.4)
    for gx in range(60, 280, 44):
        ph.clover(im, gx, 89, 3.2, pal.WOOD[5])
    kneel = ak.m_rect(S, 26, 100, 274, 110)
    ph.shade(im, kneel, WOOD, lambda x, y: 0.34 - 0.24 * ((y - 100) / 10.0), seed=8, dither=0.35)
    ak.fill(im, ak.m_rect(S, 26, 100, 274, 101), pal.WOOD[6])
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# side table with cloth, book, chalice and candle 124x104
# ----------------------------------------------------------------------------
def side_table():
    W, H = 124, 104
    im = ak.new_rgba(W, H)
    S = (W, H)
    # legs
    for lx in (14, 100):
        ph.cyl(im, lx + 5, 4.6, 46, 100, WOOD, seed=1 + lx, hi=0.8, lo=0.08, bounce=0.18)
        ph.ell(im, lx + 5, 62, 6.5, 3.6, WOOD, seed=3 + lx, lo=0.1, hi=0.88)
        ph.ell(im, lx + 5, 92, 7.0, 4.4, WOOD, seed=5 + lx, lo=0.1, hi=0.85)
    # stretcher
    ph.rect(im, 22, 80, 108, 86, WOOD, lambda x, y: 0.34 + 0.2 * (1 - (y - 80) / 6.0), seed=7)
    # apron
    ph.poly(im, [(8, 42), (116, 42), (112, 54), (12, 54)], WOOD, lambda x, y: 0.30 + 0.22 * (1 - (y - 42) / 12.0) + 0.06 * math.sin(x * 0.2), seed=8, dither=0.36)
    # table top
    top = ak.m_poly(S, [(2, 32), (122, 32), (116, 44), (8, 44)])
    ph.shade(im, top, WOOD, lambda x, y: 0.76 + 0.16 * (1 - abs((x - 62) / 62.0)) - 0.20 * ((y - 32) / 12.0), seed=9, dither=0.34)
    ak.line(im, [(2, 32), (122, 32)], pal.WOOD[8], 2)
    # burgundy runner with gold edge
    run = ak.m_poly(S, [(38, 32), (86, 32), (84, 64), (40, 64)])
    ph.shade(im, run, BURG, lambda x, y: 0.44 + 0.14 * math.sin((x - 38) / 6.0) + 0.12 * (1 - (y - 32) / 32.0), seed=10, dither=0.36)
    for lx in (39, 85):
        ak.line(im, [(lx, 33), (lx + (1 if lx > 60 else -1), 63)], pal.GOLD[6], 1)
    for x in range(40, 85, 4):
        ak.put(im, x, 64, pal.GOLD[5])
        ak.put(im, x + 1, 65, pal.GOLD[3])
    # book on the runner
    ph.poly(im, [(46, 20), (68, 18), (70, 32), (48, 34)], BURG, lambda x, y: 0.46 + 0.10 * (1 - (y - 18) / 16.0), seed=11, dither=0.3)
    ak.line(im, [(48, 34), (70, 32)], pal.PAPER[5], 2)
    ph.clover(im, 58, 26, 3.6, pal.GOLD[8])
    # candle
    ph.candle(im, 82, 31, 6, 15, wax=pal.WAX, seed=12)
    # chalice
    ph.ell(im, 30, 30, 8, 2.6, GOLD, seed=13, dither=0.25)
    ph.poly(im, [(24, 16), (36, 16), (33, 26), (27, 26)], GOLD, lambda x, y: 0.34 + 0.5 * (1 - abs((x - 27) / 8.0)), seed=14, dither=0.3)
    ph.ell(im, 30, 16, 6.4, 2.0, GOLD, seed=15, dither=0.2)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# offering / alms box 84x100
# ----------------------------------------------------------------------------
def offering_box():
    W, H = 84, 100
    im = ak.new_rgba(W, H)
    S = (W, H)
    # feet
    for fx in (10, 66):
        ph.rect(im, fx, 92, fx + 10, 98, WOOD, lambda x, y: 0.3 - 0.1 * ((y - 92) / 6.0), seed=1 + fx)
    # body
    body = ak.m_rect(S, 8, 44, 76, 94)
    ph.shade(im, body, WOOD, lambda x, y: 0.34 + 0.26 * (1 - abs((x - 30) / 44.0)) + 0.10 * (1 - (y - 44) / 50.0) - 0.08 * (y - 44) / 50.0, seed=2, dither=0.42)
    for gx in (32, 52):
        ak.fill(im, ak.m_rect(S, gx, 46, gx + 1, 92), pal.WOOD[1])
    # lid (sloped top)
    lid = ak.m_poly(S, [(4, 42), (10, 24), (74, 24), (80, 42)])
    ph.shade(im, lid, WOOD, lambda x, y: 0.66 + 0.18 * (1 - abs((x - 38) / 42.0)) - 0.20 * ((y - 24) / 18.0), seed=3, dither=0.38)
    # gold straps & rim
    for gx in (18, 58):
        strap = ak.m_and(ak.m_rect(S, gx, 24, gx + 8, 92), ak.m_or(body, lid))
        ph.shade(im, strap, GOLD, lambda x, y, gx=gx: 0.30 + 0.46 * (1 - abs((x - gx - 4) / 5.0)) + 0.08 * (1 - (y - 24) / 68.0), seed=5 + gx, dither=0.3)
        for ry in (40, 60, 80):
            ak.put(im, gx + 2, ry, pal.GOLD[9])
            ak.put(im, gx + 5, ry, pal.GOLD[4])
    ph.shade(im, ak.m_and(ak.m_rect(S, 4, 42, 80, 46), ak.m_or(body, lid)), GOLD, lambda x, y: 0.62 - 0.04 * abs(x - 42), seed=6, dither=0.28)
    # lock plate
    plate = ak.m_poly(S, [(34, 48), (50, 48), (52, 58), (42, 66), (32, 58)])
    ph.shade(im, plate, GOLD, lambda x, y: 0.44 + 0.40 * (1 - abs((x - 40) / 11.0)) + 0.10 * (1 - (y - 48) / 18.0), seed=7, dither=0.28)
    ak.fill(im, ak.m_ellipse(S, 42, 55, 2.2, 2.2), pal.INK)
    ak.fill(im, ak.m_rect(S, 41, 56, 43, 61), pal.INK)
    # coin slot on the lid
    ak.line(im, [(28, 32), (56, 32)], pal.INK, 2)
    ak.line(im, [(28, 31), (56, 31)], pal.GOLD[6], 1)
    # small burgundy gems on the straps
    for gx in (22, 62):
        ph.clover(im, gx, 33, 3.0, pal.BURG[6])
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# books / scrolls
# ----------------------------------------------------------------------------
def book_tome():
    W, H = 44, 58
    im = ak.new_rgba(W, H)
    S = (W, H)
    # page block
    ph.rect(im, 9, 8, 39, 54, PAPER, lambda x, y: 0.62 + 0.3 * (1 - (y - 8) / 46.0), seed=1, dither=0.2)
    for yy in range(12, 53, 3):
        ak.line(im, [(36, yy), (39, yy)], pal.PAPER[2], 1)
    # spine
    ph.cyl(im, 8, 4.2, 6, 54, BURG, seed=2, hi=0.62, lo=0.10, bounce=0.2, dither=0.3)
    # cover
    cov = ak.m_poly(S, [(10, 5), (39, 8), (39, 52), (10, 55)])
    ph.shade(im, cov, BURG, lambda x, y: 0.42 + 0.22 * (1 - abs((x - 20) / 24.0)) + 0.08 * (1 - (y - 5) / 50.0), seed=3, dither=0.4)
    # gold corner pieces
    for pts in ([(10, 5), (20, 6), (10, 16)], [(39, 8), (29, 7), (39, 18)], [(10, 55), (20, 54), (10, 44)], [(39, 52), (29, 53), (39, 42)]):
        ph.poly(im, pts, GOLD, lambda x, y: 0.62 + 0.02 * (x % 3), seed=4, dither=0.25)
    # gold frame line
    frame = ak.m_sub(ak.m_poly(S, [(14, 11), (36, 13), (36, 48), (14, 51)]), ak.m_poly(S, [(16, 13), (34, 15), (34, 46), (16, 49)]))
    ak.fill(im, frame, pal.GOLD[6])
    # central emblem: flame over an open diamond
    ph.ell(im, 25, 31, 6.5, 6.5, [ak.rgb(pal.BURG[2]), ak.rgb(pal.BURG[4]), ak.rgb(pal.BURG[5])], seed=5, dither=0.2)
    em.draw_flame(im, 25, 36, 15, 7, ramp=pal.FLAME, levels=3)
    ph.clover(im, 25, 41, 3.0, pal.GOLD[8])
    # spine bands
    for yy in (14, 28, 44):
        ak.line(im, [(4, yy), (12, yy + 0.5)], pal.GOLD[6], 2)
    ak.outline(im, pal.INK)
    return im


def book_open():
    W, H = 92, 60
    im = ak.new_rgba(W, H)
    S = (W, H)
    # cover under pages
    cover = ak.m_poly(S, [(2, 22), (45, 15), (88, 22), (86, 57), (48, 52), (4, 56)])
    ph.shade(im, cover, BURG, lambda x, y: 0.34 + 0.10 * (1 - (y - 15) / 42.0), seed=1, dither=0.35)
    # pages
    left = ak.m_poly(S, [(5, 20), (44, 14), (45, 49), (7, 54)])
    right = ak.m_poly(S, [(47, 14), (86, 20), (84, 54), (47, 49)])
    ph.shade(im, left, PAPER, lambda x, y: 0.86 - 0.30 * ((x - 5) / 39.0) ** 1.5 - 0.06 * ((y - 14) / 40.0), seed=2, dither=0.3)
    ph.shade(im, right, PAPER, lambda x, y: 0.86 - 0.30 * ((86 - x) / 39.0) ** 1.5 - 0.06 * ((y - 14) / 40.0), seed=3, dither=0.3)
    # gold page edges
    ak.line(im, [(5, 20), (44, 14), (44, 16), (6, 22)], pal.GOLD[7], 1)
    ak.line(im, [(47, 14), (86, 20), (85, 22), (47, 16)], pal.GOLD[7], 1)
    # text lines (dark dashes) with rubric capitals
    for i in range(6):
        y = 24 + i * 4
        ak.line(im, [(11, y - 1), (40, y - 2.4)], pal.PAPER[1], 1)
        if i in (0, 3):
            ak.fill(im, ak.m_rect(S, 11, y - 2, 14, y), pal.BURG[6])
        else:
            ak.line(im, [(12, y + 1.2), (39, y - 0.2)], pal.PAPER[4], 1)
        ak.line(im, [(51, y - 2.4), (80, y - 1)], pal.PAPER[1], 1)
        if i in (0, 2, 4):
            ak.fill(im, ak.m_rect(S, 51, y - 4, 54, y - 2), pal.BURG[6])
            ak.line(im, [(56, y), (79, y + 1.2)], pal.PAPER[4], 1)
        else:
            ak.line(im, [(52, y - 0.2), (79, y + 1.2)], pal.PAPER[4], 1)
    # red rubricated second line on left page
    ak.line(im, [(15, 28), (30, 27)], pal.BURG[5], 1)
    # spine highlight
    ak.line(im, [(45, 13), (45, 50)], pal.BURG[2], 2)
    ak.line(im, [(46, 14), (46, 49)], pal.GOLD[6], 1)
    # ribbon marker
    ph.poly(im, [(62, 50), (66, 50), (68, 59), (64, 57), (61, 60)], BURG, lambda x, y: 0.55 - 0.01 * (y - 50), seed=4, dither=0.25)
    ak.outline(im, pal.INK)
    return im


def scroll_bundle():
    W, H = 76, 44
    im = ak.new_rgba(W, H)
    S = (W, H)
    # two scrolls below, one on top
    for (cx_, cy_, half, ln, sd) in ((36, 32, 5.5, 28, 1), (40, 22, 5.0, 26, 2)):
        m = ak.m_rrect(S, cx_ - ln, cy_ - half, cx_ + ln, cy_ + half, 3)
        ph.shade(im, m, PAPER, lambda x, y, cy_=cy_, half=half: 0.68 + 0.28 * (1 - abs((y - cy_ + half * 0.3) / (half * 1.2))) - 0.10 * (x - cx_ + ln) / (2 * ln), seed=sd, dither=0.35)
        # rolled ends (spiral)
        for ex in (cx_ - ln, cx_ + ln):
            ph.ell(im, ex, cy_, half * 0.86, half, [ak.rgb(pal.PAPER[1]), ak.rgb(pal.PAPER[3]), ak.rgb(pal.PAPER[5]), ak.rgb(pal.PAPER[7])], seed=sd + ex, dither=0.2)
            ak.fill(im, ak.m_ellipse(S, ex, cy_, 1.6, 1.6), pal.PAPER[1])
        # gold end bands
        for ex in (cx_ - ln + 4, cx_ + ln - 4):
            ak.line(im, [(ex, cy_ - half + 1), (ex, cy_ + half - 1)], pal.GOLD[6], 2)
    # top scroll with burgundy ribbon
    top = ak.m_rrect(S, 10, 5, 58, 15, 3)
    ph.shade(im, top, PAPER, lambda x, y: 0.72 + 0.24 * (1 - abs((y - 8.5) / 6.0)) - 0.08 * (x - 10) / 48.0, seed=3, dither=0.35)
    for ex in (10, 58):
        ph.ell(im, ex, 10, 5, 5.4, [ak.rgb(pal.PAPER[1]), ak.rgb(pal.PAPER[3]), ak.rgb(pal.PAPER[5]), ak.rgb(pal.PAPER[7])], seed=5 + ex, dither=0.2)
    band = ak.m_rect(S, 40, 5, 46, 15)
    ph.shade(im, band, BURG, lambda x, y: 0.50 + 0.2 * (1 - abs(x - 43) / 4.0), seed=7, dither=0.2)
    for ex in (14, 54):
        ak.line(im, [(ex, 6), (ex, 14)], pal.GOLD[6], 2)
    ak.outline(im, pal.INK)
    return im


# ----------------------------------------------------------------------------
# ritual vessels
# ----------------------------------------------------------------------------
def chalice():
    W, H = 44, 68
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 22.0
    # foot
    ph.ell(im, cx, 60, 17, 5.2, GOLD, seed=1, dither=0.3)
    ph.ell(im, cx, 57, 10, 3.2, GOLD, seed=2, dither=0.25)
    # stem with knop
    ph.cyl(im, cx, 2.8, 36, 57, GOLD, seed=3, hi=0.9, lo=0.12, bounce=0.2)
    ph.ell(im, cx, 47, 7.0, 4.6, GOLD, seed=4, dither=0.25)
    ak.fill(im, ak.m_ellipse(S, cx, 47, 2.4, 2.2), pal.BURG[6])
    # bowl
    bowl = ak.m_poly(S, [(6, 10), (38, 10), (36, 20), (31, 30), (26, 37), (18, 37), (13, 30), (8, 20)])
    ph.shade(im, bowl, GOLD, lambda x, y: 0.24 + 0.66 * clamp(1 - abs((x + 0.5 - (cx - 5)) / 15.0)) ** 1.3 + 0.10 * (1 - (y - 10) / 28.0), seed=5, dither=0.36)
    # rim & dark wine
    ph.ell(im, cx, 10, 16.2, 4.2, GOLD, seed=6, dither=0.25)
    inn = ak.m_ellipse(S, cx, 10, 13.2, 2.8)
    ak.fill(im, inn, pal.BURG[2])
    ak.fill(im, ak.m_ellipse(S, cx - 3, 9.4, 5.5, 1.2), pal.BURG[5])
    ak.fill(im, ak.m_rect(S, 9, 10, 13, 11), "#fffbe6")
    # gems around the bowl
    for gx, gy in ((12, 20), (22, 23), (32, 20)):
        ph.clover(im, gx, gy, 2.8, pal.BURG[6])
        ak.put(im, gx - 1, gy - 1, pal.BURG[9])
    ak.outline(im, pal.INK)
    return im


def censer():
    W, H = 52, 88
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 26.0
    # chain
    for yy in range(0, 22, 3):
        ak.fill(im, ak.m_ellipse(S, cx, yy + 1.5, 1.6, 1.6), pal.GOLD[6] if (yy // 3) % 2 else pal.BRONZE[5])
    # cap (roof)
    cap = ak.m_poly(S, [(16, 34), (26, 20), (36, 34)])
    ph.shade(im, cap, GOLD, lambda x, y: 0.32 + 0.50 * (1 - abs((x - 24) / 12.0)) + 0.10 * (1 - (y - 20) / 14.0), seed=1, dither=0.32)
    ph.ell(im, cx, 20, 3.2, 3.2, GOLD, seed=2, dither=0.2)
    ak.fill(im, ak.m_rect(S, 14, 34, 38, 37), pal.GOLD[4])
    # body (barrel)
    body = ak.m_poly(S, [(14, 37), (38, 37), (42, 50), (38, 64), (14, 64), (10, 50)])
    ph.shade(im, body, BRONZE, lambda x, y: 0.22 + 0.68 * clamp(1 - abs((x + 0.5 - (cx - 5)) / 18.0)) ** 1.2 + 0.10 * (1 - abs(y - 48) / 20.0), seed=3, dither=0.36)
    # pierced cross holes glowing with embers
    for (hx, hy) in ((26, 44), (19, 52), (26, 52), (33, 52), (26, 60)):
        ak.fill(im, ak.m_rect(S, hx - 2, hy - 1, hx + 2, hy + 1), pal.EMBER[2])
        ak.fill(im, ak.m_rect(S, hx - 1, hy - 2, hx + 1, hy + 2), pal.EMBER[2])
        ak.fill(im, ak.m_rect(S, hx - 1, hy - 1, hx + 1, hy + 1), pal.FLAME[4])
        ak.put(im, hx, hy, pal.FLAME[6])
    ak.glow(im, cx, 52, 20, 16, "#ff8a34", strength=0.22, power=2.0, mode="screen", levels=5)
    # bands and base finial
    ak.fill(im, ak.m_rect(S, 11, 48, 41, 50), pal.GOLD[3])
    ak.fill(im, ak.m_rect(S, 13, 62, 39, 65), pal.GOLD[5])
    ph.poly(im, [(20, 65), (32, 65), (26, 76)], ph.BRONZE, lambda x, y: 0.4 + 0.4 * (1 - abs(x - 25) / 7.0), seed=4, dither=0.3)
    # thin smoke wisps (dithered grey)
    for (sx, sy, dx) in ((36, 34, 1), (40, 24, -1), (44, 14, 1)):
        for k in range(6):
            if hashf(k, dx, 9) > 0.35:
                ak.put(im, sx + dx * k + (k // 2), sy - k * 2, pal.CHAR[5] if k < 3 else pal.CHAR[3])
    ak.outline(im, pal.INK)
    return im


def ritual_bowl():
    W, H = 60, 42
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 30.0
    ph.ell(im, cx, 36, 14, 3.6, GOLD, seed=1, dither=0.28)
    body = ak.m_poly(S, [(5, 12), (55, 12), (46, 31), (38, 36), (22, 36), (14, 31)])
    ph.shade(im, body, GOLD, lambda x, y: 0.24 + 0.62 * clamp(1 - abs((x + 0.5 - (cx - 9)) / 26.0)) ** 1.3 - 0.10 * ((y - 12) / 24.0), seed=2, dither=0.38)
    # rim and water
    ph.ell(im, cx, 12, 25.5, 6.0, GOLD, seed=3, dither=0.28)
    water = ak.m_ellipse(S, cx, 12, 21.5, 4.4)
    ph.shade(im, water, [ak.rgb(pal.CYAN[0]), ak.rgb(pal.CYAN[2]), ak.rgb(pal.CYAN[4]), ak.rgb(pal.CYAN[6])], lambda x, y: 0.5 + 0.4 * (1 - abs(x - cx + 6) / 22.0) - 0.3 * ((y - 9) / 8.0), seed=4, dither=0.35)
    ak.line(im, [(18, 11), (26, 10)], pal.CYAN[9], 1)
    ak.line(im, [(34, 12), (40, 11.4)], pal.CYAN[8], 1)
    # floating ember petals
    for (px_, py_) in ((22, 12), (36, 13), (30, 9)):
        ak.fill(im, ak.m_ellipse(S, px_, py_, 1.8, 1.2), pal.AMBER[7])
    # embossed leaf pattern on the body
    for gx in (18, 30, 42):
        ph.clover(im, gx, 22, 3.4, pal.GOLD[2])
        ph.clover(im, gx, 21, 2.0, pal.GOLD[8])
    ak.outline(im, pal.INK)
    return im


def reliquary():
    W, H = 76, 68
    im = ak.new_rgba(W, H)
    S = (W, H)
    cx = 38.0
    # feet
    for fx in (10, 58):
        ph.ell(im, fx + 4, 64, 5.0, 3.0, GOLD, seed=1 + fx, dither=0.25)
    # base box
    box = ak.m_rect(S, 6, 38, 70, 62)
    ph.shade(im, box, GOLD, lambda x, y: 0.28 + 0.46 * clamp(1 - abs((x + 0.5 - 26) / 38.0)) ** 1.2 + 0.14 * (1 - (y - 38) / 24.0), seed=2, dither=0.4)
    # gabled roof
    roof = ak.m_poly(S, [(2, 38), (38, 10), (74, 38)])
    ph.shade(im, roof, GOLD, lambda x, y: 0.70 + 0.16 * (1 - (y - 10) / 28.0) - 0.34 * abs((x - 38) / 36.0) ** 1.6, seed=3, dither=0.4)
    ak.line(im, [(38, 10), (38, 38)], pal.GOLD[2], 2)
    ak.line(im, [(4, 37), (72, 37)], pal.GOLD[8], 2)
    ak.line(im, [(2, 38), (74, 38)], pal.GOLD[1], 1)
    # arched window with relic
    arch = ak.m_poly(S, em.vesica_points(cx, 50, 22, 16, power=1.0, n=12))
    win = ak.m_and(arch, ak.m_rect(S, 26, 40, 50, 62))
    ak.fill(im, win, "#120b12")
    inner = ak.m_and(ak.m_rect(S, 29, 43, 47, 60), ak.m_poly(S, em.vesica_points(cx, 50, 17, 11, power=1.0, n=12)))
    ph.shade(im, inner, [ak.rgb(pal.BONE[1]), ak.rgb(pal.BONE[3]), ak.rgb(pal.BONE[5]), ak.rgb(pal.BONE[6])], lambda x, y: 0.72 - 0.05 * abs(x - cx) - 0.01 * (y - 43), seed=4, dither=0.3)
    ak.fill(im, ak.m_ellipse(S, cx, 48, 2.6, 2.6), pal.GOLD[7])
    # gems along the base: burgundy / cyan / amber
    for gx, col, hi in ((14, pal.BURG[5], pal.BURG[8]), (26, pal.CYAN[4], pal.CYAN[8]), (50, pal.CYAN[4], pal.CYAN[8]), (62, pal.BURG[5], pal.BURG[8])):
        ph.clover(im, gx, 54, 4.2, col)
        ak.put(im, gx - 1, 52, hi)
    # roof ridge finial (Ember Crown in miniature)
    em.draw_ember_crown(im, cx, 10, 18, ring=False, star=True)
    ak.line(im, [(8, 36), (16, 28)], pal.GOLD[9], 1)
    ak.line(im, [(60, 28), (68, 36)], pal.GOLD[5], 1)
    ak.glow(im, cx, 50, 26, 22, "#ffd27a", strength=0.10, power=2.0, mode="screen", levels=4)
    ak.outline(im, pal.INK)
    return im
