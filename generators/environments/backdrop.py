"""Cathedral apse backdrop 1402x1122 (continuous background layer).

A dim, painted romanesque/gothic wall: ashlar masonry, blind arcades high in the
corners, a painted gallery balustrade, string courses, a warm halo where the great
window will sit, and dithered shafts of coloured light falling toward the nave.
It contains NO characters, props, window, columns, floor or UI - those are separate
assets placed in front of it by the scene builder.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

_CORE = Path(__file__).resolve().parent.parent / "core"
if str(_CORE) not in sys.path:
    sys.path.insert(0, str(_CORE))

import artkit as ak  # noqa: E402
import palette as pal  # noqa: E402
from artkit import clamp, hashf, mix  # noqa: E402

W, H = 1402, 1122


def _ramp(ramp, t):
    n = len(ramp)
    i = int(clamp(t, 0.0, 1.0) * (n - 1) + 0.5)
    return tuple(ramp[i])


def build_backdrop():
    st = [ak.rgb(c) for c in pal.STONE[:7]]
    sw = [ak.rgb(c) for c in pal.STONE_W[:6]]
    warm = ak.rgb(pal.AMBER[5])
    cyan = ak.rgb(pal.CYAN[6])
    out = ak.new_rgba(W, H)
    px = out.load()
    cx = 701.0
    # beams: (angle from straight-down in degrees, half width at base, strength)
    beams = [(-64, 26, 0.30), (-47, 20, 0.26), (-29, 16, 0.20), (0, 30, 0.16), (29, 16, 0.20), (47, 20, 0.26), (64, 26, 0.30)]
    beam_cos = [(math.radians(a), math.cos(math.radians(a)), math.sin(math.radians(a))) for a, _, _ in beams]
    ox, oy = 701.0, 300.0
    for y in range(H):
        ny = y / float(H)
        # ---- row-constant terms ----
        gallery_band = 240.0 <= y <= 306.0
        course = 0
        for cy_ in (150, 236, 468, 636, 742):
            if cy_ <= y <= cy_ + 9:
                course = cy_ * 10 + (y - cy_)
                break
        for x in range(W):
            nx = (x - cx) / cx
            # ---------- ashlar masonry ----------
            row = y // 44
            yy = y - row * 44
            xoff = (row & 1) * 52
            xb = x + xoff
            col = xb // 104
            xx = xb - col * 104
            tone = 0.26 + (hashf(col, row, 3) - 0.5) * 0.12 + (hashf(x // 4, y // 4, 17) - 0.5) * 0.05
            if yy < 2 or xx < 2:
                tone -= 0.10
            elif yy == 2 or xx == 2:
                tone += 0.05
            elif yy > 41 or xx > 101:
                tone -= 0.04
            # ---------- light field ----------
            halo = math.exp(-((nx / 0.235) ** 2 + ((y - 250) / 340.0) ** 2))
            floor_glow = math.exp(-((nx / 0.30) ** 2 + ((y - 760) / 120.0) ** 2))
            vig = clamp((abs(nx) - 0.55) / 0.45) ** 1.4 * 0.30 + clamp((y - 600) / 520.0) * 0.10 * abs(nx)
            t = tone + 0.34 * halo + 0.16 * floor_glow - 0.06 + 0.10 * (1.0 - ny)
            t -= vig
            # ---------- painted architectural features ----------
            outer = x < 400 or x > 1002
            # blind pointed-arch niches (upper corners)
            if outer and 18 <= y <= 176 and course == 0:
                base = 0 if x < cx else 1002
                lx = (x - base + 30) % 150 - 75
                if y >= 124:
                    hw = 46.0
                else:
                    k = (124 - y) / 106.0
                    hw = 46.0 * (1.0 - k ** 1.9)
                if abs(lx) < hw:
                    if abs(lx) > hw - 3.0:
                        t += 0.10 - 0.04 * (y / 176.0)
                    else:
                        # deep niche interior with a hint of distant blue
                        t -= 0.14
                        if y > 150:
                            t += 0.05
                # thin impost line at the springing
                if 122 <= y <= 125 and abs(lx) < 52:
                    t += 0.07
            # painted triforium / gallery balustrade (outer bays)
            if outer and gallery_band:
                base = 0 if x < cx else 1002
                lx = x - base
                if y < 248:
                    t += 0.09 - 0.05 * ((y - 240) / 8.0)          # cornice highlight
                elif y < 262:
                    t -= 0.03
                elif y < 298:
                    ph = (lx % 22) / 22.0
                    prof = math.sin(math.pi * clamp(ph))
                    t += 0.05 + 0.05 * prof * (0.4 + 0.6 * (1.0 - (y - 262) / 36.0))
                    if lx % 22 < 2:
                        t -= 0.08
                else:
                    t -= 0.05
            # string courses
            if course:
                cy_ = course // 10 - (0)  # placeholder (computed below)
                yy_ = course % 10
                t += 0.10 if yy_ <= 1 else (-0.06 if yy_ <= 3 else 0.03)
            # ---------- light shafts ----------
            if y > 300 and 380 < y < 830 and abs(nx) < 0.95:
                dx = x - ox
                dy = y - oy
                dist = math.hypot(dx, dy)
                if dist > 60:
                    bsum = 0.0
                    for (ang, bcos, bsin), (_, bw, bs) in zip(beam_cos, beams):
                        # beam direction: (bsin, bcos) with angle measured from straight down
                        along = dx * bsin + dy * bcos
                        if along <= 40:
                            continue
                        perp = abs(dx * bcos - dy * bsin)
                        wdt = bw + along * 0.085
                        if perp < wdt * 2.2:
                            bsum += bs * math.exp(-((perp / wdt) ** 2)) * clamp((along - 40) / 200.0) * (1.0 - clamp((y - 560) / 280.0) * 0.75)
                    if bsum > 0.004:
                        bsum = round(clamp(bsum + (ak.bayer(x, y) - 0.5) * 0.035) * 14) / 14.0
                        t += bsum * 0.30
                        # warm/cool speckle inside beams (coloured glass light)
                        hs = hashf(x // 5, y // 5, 55)
                        if bsum > 0.05 and hs > 0.5:
                            c = mix(st[int(clamp(t) * 6)], warm if ((x // 5 + y // 5) // 3) % 3 else cyan, clamp(bsum * 3.6))
                            px[x, y] = (c[0], c[1], c[2], 255)
                            continue
            # ---------- final colour ----------
            bt = (ak.bayer(x, y) - 0.5) * 0.075
            tt = clamp(t + bt)
            c = st[int(tt * 6 + 0.5)]
            if halo > 0.05:
                wmix = (halo * 0.55) + (floor_glow * 0.45)
                wc = sw[int(clamp(0.18 + tt * 0.9) * (len(sw) - 1) + 0.5)]
                c = mix(c, wc, clamp(wmix))
            # faint cool rim just outside the centre (damp stone read)
            edge = math.exp(-(((abs(nx) - 0.30) / 0.06) ** 2)) * clamp(1.0 - abs(y - 300) / 300.0) * 0.25
            if edge > 0.02:
                c = mix(c, ak.rgb(pal.STONE[4]), edge)
            px[x, y] = (c[0], c[1], c[2], 255)
    # ---------- dust motes in the beams ----------
    for i in range(140):
        gx = 430 + int(hashf(i, 1, 99) * 1150)
        gy = 330 + int(hashf(i, 2, 99) * 420)
        hh = hashf(gx // 9, gy // 9, 77)
        if hh < 0.45:
            continue
        col = pal.GOLD[6] if i % 3 else pal.CYAN[5]
        ak.put(out, gx, gy, col)
        if i % 5 == 0:
            ak.put(out, gx + 1, gy, pal.GOLD[5])
    return out
