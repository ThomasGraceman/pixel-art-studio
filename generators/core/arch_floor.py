"""Floor, carpet, dais and foreground balustrade generators (CathedralRPG)."""
from __future__ import annotations

import math

import artkit as ak
import emblems as em
import palette as pal
from artkit import clamp, hashf, mix


def _ramp(ramp, t):
    n = len(ramp)
    i = int(clamp(t, 0.0, 1.0) * (n - 1) + 0.5)
    return ak.rgb(ramp[i])


# ============================================================================
# seamless 128x128 stone floor tile
# ============================================================================
def floor_tile():
    S = 128
    im = ak.new_rgba(S, S)
    px = im.load()
    rows = [(0, 64, 0), (64, 128, 32)]   # (y0, y1, x offset)
    rng_st = [pal.STONE[1], pal.STONE[2], pal.STONE[3], pal.STONE[4], pal.STONE[5]]
    rng_wa = [pal.STONE_W[1], pal.STONE_W[2], pal.STONE_W[3], pal.STONE_W[4]]
    for y in range(S):
        row = 0 if y < 64 else 1
        y0, y1, off = rows[row]
        tile_y = y - y0
        for x in range(S):
            xs = (x - off) % 128
            col = xs // 64
            tile_x = xs - col * 64
            tid = row * 2 + col
            par = (row + col) & 1
            h = hashf(tid, row, 77)
            base = 0.36 + (h - 0.5) * 0.20 + (0.06 if par else -0.03)
            # per-pixel mineral variation (clustered)
            n = (hashf(x // 3, y // 3, 5) - 0.5) * 0.10 + (hashf(x, y, 9) - 0.5) * 0.07
            # grout
            edge_y = min(tile_y, 63 - tile_y)
            edge_x = min(tile_x, 63 - tile_x)
            if edge_y <= 1 or edge_x <= 1:
                c = ak.rgb(rng_st[0]) if ((edge_y == 0 and tile_y == 0) or (edge_x == 0 and tile_x == 0)) else mix(rng_st[0], rng_st[1], 0.6)
                if edge_y == 2 and edge_x > 2 and tile_y == 2:
                    c = ak.rgb(rng_st[3])
                elif edge_x == 2 and edge_y > 2 and tile_x == 2:
                    c = mix(rng_st[2], rng_st[3], 0.6)
                px[x, y] = (*c, 255)
                continue
            # bevel: light top-left of each tile, shadow bottom-right
            bevel = 0.0
            if tile_y <= 5:
                bevel += 0.10 * (1.0 - (tile_y - 2) / 3.5)
            if tile_x <= 5:
                bevel += 0.08 * (1.0 - (tile_x - 2) / 3.5)
            if tile_y >= 58:
                bevel -= 0.12 * ((tile_y - 57) / 6.0)
            if tile_x >= 58:
                bevel -= 0.08 * ((tile_x - 57) / 6.0)
            # chips in the corners
            chip = (tile_x + tile_y < 7 and hashf(tid, 3, 4) > 0.55) or ((63 - tile_x) + (63 - tile_y) < 6 and hashf(tid, 6, 4) > 0.6)
            if chip:
                px[x, y] = (*mix(rng_st[1], rng_st[0], 0.3), 255)
                continue
            t = base + n + bevel + (ak.bayer(x, y) - 0.5) * 0.10
            if par:
                c = _ramp(rng_wa, clamp(t * 1.05 + 0.06))
                c = mix(c, rng_st[3], 0.25)
            else:
                c = _ramp(rng_st, clamp(t + 0.02))
            px[x, y] = (*c, 255)
    return im


# ============================================================================
# perspective floor plane 1402x380
# ============================================================================
FLOOR_W, FLOOR_H = 1402, 380
FLOOR_CX = 701.0


def floor_plane():
    W, H = FLOOR_W, FLOOR_H
    im = ak.new_rgba(W, H)
    px = im.load()
    st = [pal.STONE[0], pal.STONE[1], pal.STONE[2], pal.STONE[3], pal.STONE[4], pal.STONE[5], pal.STONE[6], pal.STONE[7]]
    sw = [pal.STONE_W[1], pal.STONE_W[2], pal.STONE_W[3], pal.STONE_W[4], pal.STONE_W[5]]
    TILE_X, TILE_Z = 0.66, 0.56
    for y in range(H):
        u = y / (H - 1.0)
        hw = 0.25 + u * 1.42                 # visible half-width in world units
        Z = 1.0 / (0.20 + u * 1.92)          # depth
        iz = int(Z / TILE_Z)
        fz = Z / TILE_Z - iz
        grout_z = 0.0125 * Z * Z
        seam_z = fz < grout_z or fz > 1.0 - grout_z
        near_seam = (1.0 - fz) < grout_z * 2.6 and not seam_z
        dZ = 1.92 / H * Z * Z
        shade_y = 0.44 - 0.16 * u + 0.16 * math.exp(-((y - 8) / 150.0) ** 2)
        for x in range(W):
            nx = (x - FLOOR_CX) / 701.0
            X = nx * hw
            ix = int(math.floor(X / TILE_X))
            fx = X / TILE_X - ix
            h = hashf(ix, iz, 31)
            jx = (hashf(ix, iz, 47) - 0.5) * 0.07
            grout_x = 1.15 * (hw / 701.0) / TILE_X
            seam_x = fx < grout_x * 1.6 or fx > 1.0 - grout_x * 1.6
            # per-tile base tone
            tone = 0.40 + (h - 0.5) * 0.24
            warm = ((ix + iz) & 1) == 1 and h > 0.35
            n = (hashf(x // 4, y // 2, 13) - 0.5) * 0.10 + (hashf(x, y, 21) - 0.5) * 0.08
            # light: pool near the dais / centre aisle, falloff toward edges and bottom
            light = shade_y + 0.20 * math.exp(-((x - 701) / 380.0) ** 2) * (1.0 - 0.35 * u)
            t = tone * 0.72 + n + light - 0.10 * abs(nx) ** 2
            if seam_z or seam_x:
                # dark grout with lighter lip just inside the near edge
                c = mix(st[0], st[1], clamp(0.25 + 0.5 * hashf(x // 2, iz, 3)))
                px[x, y] = (*c, 255)
                continue
            if near_seam:
                t += 0.16
            # tile-edge shading (inner bevel): far edge catches light, near edge falls off
            if fz < grout_z * 5.0:
                t += 0.10 * (1.0 - fz / (grout_z * 5.0))
            elif fz > 1.0 - grout_z * 6.0:
                t -= 0.10 * ((fz - (1.0 - grout_z * 6.0)) / (grout_z * 6.0))
            # long veins / cracks per tile
            v = hashf(ix, iz, 59)
            if v > 0.72:
                ck = abs((fx + jx) * 1.3 - (1.0 - fz) * 0.9 - (v - 0.72) * 2.0)
                if ck < 0.020 * Z:
                    t -= 0.20
            # wear streaks
            if hashf(x // 9, y // 3, 83) > 0.92:
                t += 0.07
            t += (ak.bayer(x, y) - 0.5) * 0.085
            t = clamp(t, 0.0, 1.0)
            if warm:
                c = mix(_ramp(st, clamp(t + 0.03)), _ramp(sw, clamp(t * 0.95 + 0.10)), 0.42)
            else:
                c = _ramp(st, t)
            # distance haze at the very top + shadow under the dais/architecture
            if y < 26:
                fade = (1.0 - y / 26.0)
                c = mix(c, ak.rgb(pal.STONE[0]), fade * clamp(fade * 0.70))
            # gentle edge vignette
            vg = clamp((abs(nx) - 0.72) * 1.6) * 0.55
            if vg > 0:
                c = mix(c, ak.rgb("#090a10"), vg + (ak.bayer(x, y) - 0.5) * 0.08)
            px[x, y] = (c[0], c[1], c[2], 255)
    return im


# ============================================================================
# burgundy aisle carpet 520x318 (perspective trapezoid, transparent corners)
# ============================================================================
CARPET_W, CARPET_H = 520, 318


def carpet_aisle():
    W, H = CARPET_W, CARPET_H
    im = ak.new_rgba(W, H)
    px = im.load()
    cx = W / 2.0
    half_far, half_near = 78.0, 260.0
    for y in range(H):
        s = y / (H - 1.0)
        hw = half_far + (half_near - half_far) * (s ** 0.92)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        # depth rhythm: motifs compress toward the far end
        depth = 1.0 / (0.35 + s * 1.15)
        for x in range(max(0, x0), min(W, x1 + 1)):
            t = (x + 0.5 - cx) / hw
            at = abs(t)
            if at > 1.0:
                continue
            # perspective-correct lateral coordinate scaled to world units
            tw = t * (0.30 + s * 1.10)
            # --- pattern -------------------------------------------------
            field = True
            is_border = at > 0.955
            is_gold_line = (0.868 < at < 0.905) or (0.30 < at < 0.325) and False
            # colour roles
            tx = tw
            tz = depth * 1.0
            # gold diamonds along the centre line and sides
            def diamond(cx_, cz_, rx_, rz_):
                return abs(tx - cx_) / rx_ + abs(((tz % 1.0) - 0.5) - cz_) / rz_ < 1.0

            # repeated motif in depth: period 1.0 in tz
            pz = tz % 1.0
            centre_d = abs(tx) / 0.20 + abs(pz - 0.5) / 0.34
            side_d = abs(abs(tx) - 0.105) / 0.085 + abs(pz - 0.5) / 0.20
            small_d = abs(tx) / 0.05 + abs((pz + 0.25) % 0.5 - 0.25) / 0.11
            latch = abs(tx) / 0.30 + abs(pz - 0.5) / 0.48   # outer lozenge outline
            # --- colour ---------------------------------------------------
            h = hashf(x // 2, y // 2, 41)
            wv = (h - 0.5) * 0.12 + (hashf(x, y, 43) - 0.5) * 0.10
            if is_border:
                # dark outer binding + antique gold edge cord
                c = mix(ak.rgb(pal.BURG_DARK[1]), ak.rgb(pal.BURG[2]), clamp(0.4 + wv))
                if at > 0.985:
                    c = ak.rgb(pal.INK)
            elif is_gold_line:
                c = mix(ak.rgb(pal.GOLD[3]), ak.rgb(pal.GOLD[6]), clamp(0.45 + wv * 2.2 + (0.15 if (pz * 3 % 1.0) > 0.5 else -0.05)))
            else:
                # field burgundy with woven stripes
                stripes = 0.5 + 0.5 * math.sin(tw * 46.0 + math.sin(tz * 9.0) * 0.7)
                base = 0.30 + 0.10 * stripes + wv
                # darker corners / edges
                base -= 0.10 * clamp((at - 0.55) / 0.4) * 0.5
                c = _ramp(pal.BURG, clamp(base))
                if latch < 1.0 and latch > 0.80:
                    c = mix(c, ak.rgb(pal.GOLD[5]), 0.78)
                if centre_d < 1.0:
                    if centre_d < 0.52:
                        c = mix(ak.rgb(pal.BURG[7]), ak.rgb(pal.BURG[9]), clamp(0.45 + wv * 2.5 + (1.0 - centre_d) * 0.1))
                        # tiny Ember Crown flame dot in the centre
                        if abs(tx) < 0.035 and 0.42 < pz < 0.62:
                            c = ak.rgb(pal.GOLD[8])
                        if abs(tx) < 0.02 and 0.40 < pz < 0.46:
                            c = ak.rgb(pal.GOLD[9])
                    elif centre_d > 0.80:
                        c = mix(c, ak.rgb(pal.GOLD[8]), 0.92)
                    else:
                        c = mix(ak.rgb(pal.BURG[4]), ak.rgb(pal.BURG[6]), clamp(0.5 + wv * 2.0))
                if side_d < 1.0 and side_d > 0.74:
                    c = mix(c, ak.rgb(pal.GOLD[6]), 0.88)
                if small_d < 1.0:
                    c = mix(c, ak.rgb(pal.IVORY[7]), 0.75)
            # --- lighting ---------------------------------------------------
            # candle glow from the dais at the far end, vignette toward the viewer
            glow = math.exp(-((s * 2.5) ** 2))
            lightf = 0.92 + 0.30 * glow - 0.26 * s - 0.10 * (at ** 3)
            c = mix(c, (0, 0, 0), clamp(1.0 - lightf) if lightf < 1 else 0.0)
            if lightf > 1.0:
                c = mix(c, ak.rgb(pal.AMBER[8]), clamp((lightf - 1.0) * 0.55))
            c = tuple(int(clamp(v + (ak.bayer(x, y) - 0.5) * 10.0, 0, 255)) for v in c)
            px[x, y] = (c[0], c[1], c[2], 255)
    # gold fringe tassels along the far edge
    for x in range(int(cx - half_far) - 2, int(cx + half_far) + 3):
        if (x % 3) == 0:
            for k in range(6):
                yy = -1 + k
                yy = k
                col = pal.GOLD[6] if k < 3 else (pal.GOLD[4] if k < 5 else pal.GOLD[3])
                ak.put(im, x, yy, col)
        elif (x % 3) == 1:
            ak.put(im, x, 0, pal.GOLD[5])
            ak.put(im, x, 1, pal.GOLD[4])
    return im


# ============================================================================
# three-step altar dais 780x260
# ============================================================================
DAIS_W, DAIS_H = 780, 260


def _span_x(y, y0, x0a, x0b, y1, x1a, x1b):
    """Linear x-range (xa, xb) at row y between y0 and y1."""
    t = clamp((y - y0) / float(y1 - y0))
    return (x0a + (x1a - x0a) * t, x0b + (x1b - x0b) * t)


def altar_dais():
    W, H = DAIS_W, DAIS_H
    im = ak.new_rgba(W, H)
    px = im.load()
    cx = W / 2.0
    # geometry per row: (xa, xb) of the silhouette top->bottom
    def sil(y):
        if y < 128:
            return _span_x(y, 0, 112, 668, 128, 22, 758)
        if y < 160:
            return _span_x(y, 128, 22, 758, 160, 16, 764)
        if y < 176:
            return _span_x(y, 160, 14, 766, 176, 8, 772)
        if y < 208:
            return _span_x(y, 176, 8, 772, 208, 2, 778)
        if y < 222:
            return _span_x(y, 208, 0, 780, 222, -4, 784)
        return (-6, 786)

    def carpet_hw(y, scale=1.0):
        # central runner width grows toward the viewer
        return (56 + (y / H) * 42) * scale

    for y in range(H):
        xa, xb = sil(y)
        xa_i, xb_i = max(0, int(math.floor(xa))), min(W - 1, int(math.ceil(xb)))
        for x in range(xa_i, xb_i + 1):
            # clip by silhouette slope
            if x < xa or x > xb:
                continue
            n = (hashf(x // 3, y // 3, 17) - 0.5) * 0.085 + (hashf(x, y, 19) - 0.5) * 0.06
            # ---------------- top platform surface (y < 128) ----------------
            if y < 128:
                v = y / 128.0                      # 0 far .. 1 near
                # surface: lit by window/candles, brighter at the back and centre, falls off at edges
                light = 0.50 + 0.16 * (1.0 - v) + 0.16 * math.exp(-((x - cx) / 300.0) ** 2) - 0.14 * abs(x - cx) / 390.0
                # perspective slabs converging to a vanishing point above
                u = (x - cx) / (112.0 + 558.0 * v)
                # radial joints
                jr = 0.5 + 0.0 * u
                # converging joints at fixed u values
                dj = 1e9
                uu = u * 5.2
                du = abs(uu - round(uu)) / 5.2 * (112.0 + 558.0 * v)
                fade_far = clamp(v * 4.0)          # joints fade near the far edge
                # horizontal slab joints at depth positions
                zz = 1.0 / (0.45 + v * 1.7)
                fz = zz * 2.1
                dz_px = abs(fz - round(fz)) * (128.0 * 0.12) * (0.45 + v * 1.7) ** 2 / 2.1 * 2.0
                rv = 0.34 + n + (light - 0.5) * 0.75
                # warm light spill from the centre (candles on the altar)
                if du < 1.1 * (0.5 + v) * fade_far or dz_px < 0.9:
                    c = _ramp(pal.STONE, clamp(rv * 0.7 - 0.12))
                else:
                    c = _ramp(pal.STONE, clamp(rv))
                    if du < 2.4 * (0.5 + v) * fade_far:
                        c = mix(c, _ramp(pal.STONE, clamp(rv + 0.20)), 0.6)
                # carpet runner on the top surface
                chw = carpet_hw(y)
                if abs(x + 0.5 - cx) <= chw:
                    t = (x + 0.5 - cx) / chw
                    pz = (zz * 2.1) % 1.0
                    c = _carpet_px(t, pz, hashf, _ramp)
            # ---------------- risers and treads ------------------------------
            elif y < 160:      # riser 1
                ry = y - 128
                light = 0.46 - 0.10 * (ry / 32.0) + 0.12 * math.exp(-((x - cx) / 320.0) ** 2)
                c = _ramp(pal.STONE, clamp(light - 0.18 + n))
                if ry <= 2:
                    c = _ramp(pal.STONE_LIT, clamp(0.66 + n))      # lit top lip
                elif ry <= 7:
                    c = _ramp(pal.STONE, clamp(0.24 + n))          # shadow under lip
                elif 16 <= ry <= 19:
                    c = _ramp(pal.STONE, clamp(0.58 + n))          # mid moulding highlight
                    if (x // 14) % 2 == 0:
                        c = _ramp(pal.STONE, clamp(0.30 + n))      # dentil blocks
                # vertical block joints
                bj = (x - int(xa) + (y // 2)) % 86
                if bj <= 1 and ry > 7:
                    c = _ramp(pal.STONE, 0.20)
                chw = carpet_hw(y, 1.0)
                if abs(x + 0.5 - cx) <= chw:
                    c = _carpet_riser(x, cx, chw, ry, 32.0, hashf, _ramp)
            elif y < 176:      # tread 2
                ry = y - 160
                c = _ramp(pal.STONE_LIT, clamp(0.44 + n + 0.08 * math.exp(-((x - cx) / 330.0) ** 2)))
                if ry >= 13:
                    c = _ramp(pal.STONE, clamp(0.34 + n))
                chw = carpet_hw(y, 1.0)
                if abs(x + 0.5 - cx) <= chw:
                    c = _carpet_tread(x, cx, chw, ry / 16.0, hashf, _ramp)
            elif y < 208:      # riser 2
                ry = y - 176
                light = 0.40 - 0.08 * (ry / 32.0) + 0.10 * math.exp(-((x - cx) / 330.0) ** 2)
                c = _ramp(pal.STONE, clamp(light - 0.18 + n))
                if ry <= 2:
                    c = _ramp(pal.STONE_LIT, clamp(0.60 + n))
                elif ry <= 7:
                    c = _ramp(pal.STONE, clamp(0.20 + n))
                elif 16 <= ry <= 19:
                    c = _ramp(pal.STONE, clamp(0.52 + n))
                    if (x // 14) % 2 == 0:
                        c = _ramp(pal.STONE, clamp(0.26 + n))
                bj = (x - int(xa)) % 92
                if bj <= 1 and ry > 7:
                    c = ak.rgb(pal.STONE[0])
                chw = carpet_hw(y, 1.0)
                if abs(x + 0.5 - cx) <= chw:
                    c = _carpet_riser(x, cx, chw, ry, 32.0, hashf, _ramp, dim=0.88)
            elif y < 222:      # tread 3
                ry = y - 208
                c = _ramp(pal.STONE, clamp(0.52 + n + 0.06 * math.exp(-((x - cx) / 340.0) ** 2)))
                if ry >= 10:
                    c = _ramp(pal.STONE, clamp(0.30 + n))
                chw = carpet_hw(y, 1.04)
                if abs(x + 0.5 - cx) <= chw:
                    c = _carpet_tread(x, cx, chw, 0.5 + ry / 28.0, hashf, _ramp, dim=0.85)
            else:              # riser 3
                ry = y - 222
                light = 0.34 - 0.06 * (ry / 38.0) + 0.08 * math.exp(-((x - cx) / 340.0) ** 2)
                c = _ramp(pal.STONE, clamp(light - 0.16 + n))
                if ry <= 2:
                    c = _ramp(pal.STONE_LIT, clamp(0.54 + n))
                elif ry <= 6:
                    c = _ramp(pal.STONE, clamp(0.18 + n))
                elif 10 <= ry <= 13:
                    c = _ramp(pal.STONE, clamp(0.46 + n))
                bj = (x - int(xa) + 20) % 98
                if bj <= 1 and ry > 6:
                    c = ak.rgb(pal.STONE[0])
                chw = carpet_hw(y, 1.04)
                if abs(x + 0.5 - cx) <= chw:
                    c = _carpet_riser(x, cx, chw, ry, 38.0, hashf, _ramp, dim=0.78)
                # ground-contact shadow at the very bottom
                if ry >= 33:
                    c = mix(c, ak.rgb(pal.INK), clamp((ry - 32) / 5.0) * 0.7)
            # ordered dither + noise jitter
            b = (ak.bayer(x, y) - 0.5) * 0.09
            c = mix(c, ak.rgb(pal.STONE[3]), clamp(b) * 0.35) if b > 0 else mix(c, ak.rgb(pal.INK), clamp(-b) * 0.5)
            px[x, y] = (c[0], c[1], c[2], 255)
    # gold trim studs along the platform's far edge
    for x in range(120, 664, 24):
        yy = 1
        col = pal.STONE_LIT[8] if ((x // 24) % 2 == 0) else pal.STONE_LIT[6]
        ak.put(im, x, yy, col)
        ak.put(im, x + 1, yy, col)
    # dark seam under the platform lip along its length
    for x in range(24, 758):
        if 0 <= x < W:
            px = im.load()
            p = px[x, 128]
            px[x, 128] = (*mix(p, ak.rgb(pal.INK), 0.55), 255)
    ak.outline(im, pal.INK)
    return im


def _carpet_px(t, pz, hashf, _ramp):
    at = abs(t)
    h = hashf(int(t * 50), int(pz * 20), 61)
    wv = (h - 0.5) * 0.14
    if at > 0.93:
        c = _ramp(pal.BURG_DARK, clamp(0.45 + wv))
        if at > 0.985:
            c = ak.rgb(pal.INK)
        return c
    if at > 0.85:
        return mix(ak.rgb(pal.GOLD[3]), ak.rgb(pal.GOLD[6]), clamp(0.45 + wv * 2.2))
    c = _ramp(pal.BURG, clamp(0.38 + wv))
    d = abs(t) / 0.42 + abs(pz - 0.5) / 0.42
    if d < 1.0:
        if d < 0.5:
            c = mix(ak.rgb(pal.BURG[6]), ak.rgb(pal.BURG[8]), clamp(0.5 + wv))
            if abs(t) < 0.09 and 0.42 < pz < 0.60:
                c = ak.rgb(pal.GOLD[8])
        elif d > 0.78:
            c = mix(c, ak.rgb(pal.GOLD[7]), 0.9)
    return c


def _carpet_riser(x, cx, chw, ry, hh, hashf, _ramp, dim=1.0):
    t = (x + 0.5 - cx) / chw
    at = abs(t)
    h = hashf(x // 2, int(ry), 67)
    wv = (h - 0.5) * 0.16
    if at > 0.90:
        c = _ramp(pal.BURG_DARK, clamp(0.42 + wv))
    elif at > 0.80:
        c = mix(ak.rgb(pal.GOLD[3]), ak.rgb(pal.GOLD[5]), clamp(0.4 + wv * 2.0))
    else:
        # vertical folds + lit top edge
        fold = 0.36 + 0.12 * math.sin(t * 22.0 + 0.6) + wv
        fold += 0.20 * (1.0 - ry / hh) ** 2          # light from above
        fold -= 0.16 * (ry / hh)
        c = _ramp(pal.BURG, clamp(fold))
        if abs(at) < 0.09 and 0.3 < ry / hh < 0.75:
            c = mix(c, ak.rgb(pal.GOLD[7]), 0.8)
    if dim < 1.0:
        c = mix(c, ak.rgb(pal.INK), (1.0 - dim) * 0.8)
    return c


def _carpet_tread(x, cx, chw, ry, hashf, _ramp, dim=1.0):
    t = (x + 0.5 - cx) / chw
    at = abs(t)
    h = hashf(x // 2, int(ry * 30), 71)
    wv = (h - 0.5) * 0.14
    if at > 0.90:
        c = _ramp(pal.BURG_DARK, clamp(0.50 + wv))
    elif at > 0.80:
        c = mix(ak.rgb(pal.GOLD[5]), ak.rgb(pal.GOLD[8]), clamp(0.5 + wv * 2.0))
    else:
        c = _ramp(pal.BURG, clamp(0.46 + wv + 0.08 * (1.0 - ry)))
        if abs(at) < 0.09:
            c = mix(c, ak.rgb(pal.BURG[8]), 0.6)
    if dim < 1.0:
        c = mix(c, ak.rgb(pal.INK), (1.0 - dim) * 0.7)
    return c


# ============================================================================
# foreground balustrade 330x240 (left corner; right side uses mirror)
# ============================================================================
FG_W, FG_H = 330, 240


def foreground_balustrade():
    W, H = FG_W, FG_H
    im = ak.new_rgba(W, H)
    size = (W, H)
    dark = [pal.STONE[0], pal.STONE[1], pal.STONE[2], pal.STONE[3], pal.STONE[4]]
    # --- top rail: slopes down toward the left, from (W, 118) to (-10, 196) ---
    rail = ak.m_poly(size, [(W, 112), (W, 146), (-10, 214), (-10, 186)])
    ak.shade(im, rail, dark, p0=(0, 112), p1=(0, 214), lo=0.0, hi=0.5, dither=0.4, clamp_t=False)
    ak.fill(im, ak.m_and(rail, ak.m_poly(size, [(W, 112), (W, 122), (-10, 190), (-10, 183)])), pal.STONE[4])
    # --- newel post (right side of the piece) ---
    post = ak.m_or(ak.m_rrect(size, 236, 52, 306, 240, 5), ak.m_rect(size, 246, 30, 296, 60))
    ak.shade(im, post, dark, p0=(236, 0), p1=(306, 0), lo=0.42, hi=0.96, dither=0.35, bias=0.0)
    # capital & base mouldings
    cap = ak.m_rrect(size, 226, 58, 316, 84, 4)
    ak.shade(im, cap, [pal.STONE[2], pal.STONE[4], pal.STONE[5], pal.STONE[6]], p0=(226, 58), p1=(316, 84), dither=0.35, lo=0.15, hi=0.85)
    base = ak.m_rrect(size, 228, 196, 314, 240, 3)
    ak.shade(im, base, dark, p0=(228, 196), p1=(314, 240), dither=0.35, lo=0.25, hi=0.80)
    neck = ak.m_rect(size, 234, 86, 308, 92)
    ak.fill(im, neck, pal.GOLD[2])
    ak.fill(im, ak.m_rect(size, 234, 86, 308, 87), pal.GOLD[5])
    # carved Ember Crown finial silhouette on the post top, tiny ember-lit
    fin = em.ember_crown_layer(size, 271, 30, 44, outline=pal.INK, ring=True, ring_w=1.25)
    for y in range(8, 52):
        for x in range(236, 306):
            p = fin.getpixel((x, y))
            if p[3]:
                lum = 0.55 + 0.35 * (0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]) / 255.0
                q = mix(p, ak.rgb(pal.STONE[2]), 0.35)
                q = tuple(int(clamp(v * (0.72 + 0.30 * lum), 0, 255)) for v in q)
                fin.putpixel((x, y), (*q, 255))
    ak.blit(im, fin, 0, 0)
    # --- balusters (three turned columns beneath the rail) ---
    def baluster(cx_, top_y, bot_y, w_):
        m = ak.blank_mask(size)
        n = 80
        for i in range(n + 1):
            yy = top_y + (bot_y - top_y) * i / n
            t = i / n
            # vase profile: bulge around t=0.45
            prof = 0.30 + 0.70 * (math.sin(math.pi * clamp(t * 0.92 + 0.04)) ** 1.5)
            prof += 0.28 * math.exp(-((t - 0.46) / 0.17) ** 2)
            prof = clamp(prof, 0.25, 1.15)
            hw = w_ * prof * 0.5
            seg = ak.m_rect(size, cx_ - hw, yy - 0.6, cx_ + hw, yy + 0.6)
            m = ak.m_or(m, seg)
        return m

    for cx_, top_y, bot_y, w_ in ((36, 190, 244, 34), (118, 172, 244, 38), (200, 152, 244, 40)):
        bm = baluster(cx_, top_y, bot_y, w_)
        ak.shade(im, bm, dark, fn=lambda x, y, t: 0.18 + 0.52 * (1.0 - abs((x - cx_) / (w_ * 0.62))) + 0.16 * (1.0 - (y - top_y) / 90.0), dither=0.35, clamp_t=False)
        # warm rim light on the right side of each baluster (candles are to the right)
        rimm = ak.m_and(bm, ak.m_sub(bm, ak.m_shift(bm, -3, 0)))
        ak.fill(im, rimm, pal.STONE_W[4])
    # rail highlight + shadow line
    ak.line(im, [(W, 114), (-10, 188)], pal.STONE[5], 2)
    ak.line(im, [(W, 144), (-10, 212)], pal.STONE[0], 2)
    # low base plinth strip under the balusters
    plinth = ak.m_poly(size, [(W, 224), (W, 240), (-10, 240), (-10, 232)])
    ak.fill(im, plinth, pal.STONE[1])
    # warm ember rim light from the dais side along post's left edge and rail top-right
    ak.line(im, [(236, 84), (236, 196)], pal.STONE_W[4], 2)
    ak.line(im, [(306, 60), (306, 196)], pal.INK, 2)
    # very dark overall so it reads as foreground silhouette (occluder)
    px = im.load()
    for y in range(H):
        for x in range(W):
            p = px[x, y]
            if p[3]:
                if p[:3] != ak.rgb(pal.INK):
                    px[x, y] = (*mix(p, ak.rgb(pal.STONE[0]), 0.42), 255)
    ak.outline(im, pal.INK)
    return im
