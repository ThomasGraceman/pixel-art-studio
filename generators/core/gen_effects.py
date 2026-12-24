"""Generate lighting / effects assets for CathedralRPG.

Run:  python tools/gen_effects.py

Two families:
  * pixel-art glows + animated flame sheet  -> binary alpha, snapped to the master palette
      assets/effects/glow_warm_128.png, glow_gold_128.png, glow_cool_160.png
      assets/effects/candle_flame_sheet.png     (4 frames of 16x24, horizontal)
      assets/effects/halo_gold_64.png, ray_burst_160.png, mote_spark_12.png
  * smooth radial light cookies for Godot PointLight2D -> 8-bit alpha gradient
      assets/effects/lights/light_warm_256.png, light_gold_256.png, light_cool_256.png,
      light_ember_128.png
    (the only non-binary-alpha files in the project; documented exception because
    PointLight2D expects a smooth intensity mask, and they are generated, not baked art)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from PIL import Image  # noqa: E402

import artkit as ak  # noqa: E402
import emblems as em  # noqa: E402
import palette as pal  # noqa: E402
from artkit import clamp, hashf, mix  # noqa: E402

ROOT = HERE.parent
FX = ROOT / "assets" / "effects"
LIGHTS = FX / "lights"


def _save_smooth(im, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "PNG", optimize=False)
    return path


def glow_sprite(size, color, ramp, seed=1, power=2.1, levels=6, inner=0.0, strength=1.0):
    """Dithered radial glow on transparent background (binary alpha)."""
    im = ak.new_rgba(size, size)
    c = size / 2.0
    R = size * 0.47
    px = im.load()
    col = ak.rgb(color)
    for y in range(size):
        for x in range(size):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c) / R
            if d >= 1.0:
                continue
            f = ((1.0 - d) ** power) * strength
            if inner > 0.0:
                f = max(f, inner * clamp(1.0 - d * 1.35))
            f = clamp(f + (ak.bayer(x, y) - 0.5) * (1.0 / levels))
            f = round(f * levels) / levels
            if f <= 0.02:
                continue
            # quantised ramp band: core almost white, fringe saturated
            idx = int(clamp(f, 0, 1) * (len(ramp) - 1) + 0.5)
            cc = mix(ramp[idx], col, 0.42)
            if f >= 0.92:
                cc = mix(cc, "#fffbe8", 0.55)
            px[x, y] = (cc[0], cc[1], cc[2], 255)
    return im


def halo_gold():
    S = 64
    im = ak.new_rgba(S, S)
    cx = cy = S / 2.0
    ring = ak.m_ring((S, S), cx, cy, 25.5, 25.5, 4.5)
    ak.shade(im, ring, pal.GOLD, p0=(cx - 26, cy - 26), p1=(cx + 26, cy + 26), dither=0.3, bias=0.08)
    # gaps in ring at top/bottom so it reads as a radiant halo rather than a coin
    ak.erase(im, ak.m_rect((S, S), cx - 4, 0, cx + 4, 8))
    ak.erase(im, ak.m_rect((S, S), cx - 4, S - 9, cx + 4, S))
    for k in range(8):
        a = math.radians(k * 45.0)
        r0, r1 = 28.5, (32.0 if k % 2 == 0 else 30.5)
        p0 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        p1 = (cx + math.cos(a) * r1, cy + math.sin(a) * r1)
        ak.line(im, [p0, p1], pal.GOLD[7], 2)
    ak.fill(im, ak.m_ellipse((S, S), cx, cy, 3.5, 3.5), pal.GOLD[9])
    return im


def ray_burst(size=160, rays=12):
    im = ak.new_rgba(size, size)
    cx = cy = size / 2.0
    for i in range(rays):
        a = i * 360.0 / rays + (180.0 / rays if rays % 2 == 0 else 0)
        r_len = size * (0.46 if i % 2 == 0 else 0.34)
        half = math.radians(2.6 if i % 2 == 0 else 2.0)
        ar = math.radians(a)
        p0 = (cx + math.cos(ar) * 10, cy + math.sin(ar) * 10)
        p1 = (cx + math.cos(ar) * r_len, cy + math.sin(ar) * r_len)
        a_l = (cx + math.cos(ar - half) * r_len, cy + math.sin(ar - half) * r_len)
        a_r = (cx + math.cos(ar + half) * r_len, cy + math.sin(ar + half) * r_len)
        m = ak.m_poly((size, size), [p0, a_l, p1, a_r])
        px = im.load()
        bbox = m.getbbox()
        if not bbox:
            continue
        mp = m.load()
        for y in range(bbox[1], bbox[3]):
            for x in range(bbox[0], bbox[2]):
                if not mp[x, y]:
                    continue
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / (size * 0.5)
                v = clamp(1.0 - d)
                v = round(clamp(v + (ak.bayer(x, y) - 0.5) * 0.22) * 5) / 5
                if v <= 0:
                    continue
                idx = int(clamp(v) * (len(pal.GOLD) - 1))
                c = pal.GOLD[max(3, idx)]
                px[x, y] = (*ak.rgb(c), 255)
    # soft core
    core = ak.m_ellipse((size, size), cx, cy, 13, 13)
    ak.shade_radial(im, core, [pal.AMBER[6], pal.GOLD[8], "#fff6d8", "#fffbe8"], cx - 2, cy - 2, 15, dither=0.5)
    return im


def mote_spark():
    S = 12
    im = ak.new_rgba(S, S)
    px = im.load()
    for y in range(S):
        for x in range(S):
            d = math.hypot(x - 5.5, y - 5.5)
            if d < 1.6:
                c = "#fffbe8"
            elif d < 2.7:
                c = pal.GOLD[8]
            elif d < 4.0 and (x == y or x + y == 11 or x == 5 or x == 6 or y == 5 or y == 6):
                c = pal.GOLD[6]
            elif d < 5.3 and ak.bayer(x, y) > 0.62:
                c = pal.AMBER[5]
            else:
                continue
            px[x, y] = (*ak.rgb(c), 255)
    return im


# ----------------------------------------------------------------------------
# candle flame animation sheet: 4 frames, 16x24 each
# ----------------------------------------------------------------------------
FLAME_W, FLAME_H, FLAME_FRAMES = 16, 24, 4
# (lean, height factor, width factor, side flicker px)
FLAME_POSES = [
    (0.06, 1.00, 1.00, 0),
    (-0.14, 0.94, 0.96, -1),
    (0.16, 1.04, 1.02, 1),
    (-0.02, 0.90, 0.92, 0),
]


def flame_frame(i):
    lean, hf, wf, _ = FLAME_POSES[i]
    im = ak.new_rgba(FLAME_W, FLAME_H)
    cx = 8.0
    base_y = 21.0
    h = 17.5 * hf
    w = 5.6 * wf
    layer = ak.new_rgba(FLAME_W, FLAME_H)
    em.draw_flame(layer, cx, base_y, h, w, ramp=pal.FLAME, levels=3)
    # per-frame shimmer: bright core shifts + ember sparks
    if i == 1:
        ak.fill(layer, ak.m_ellipse((FLAME_W, FLAME_H), cx - 1.2, base_y - h * 0.22, 1.6, 2.4), pal.FLAME[6])
    if i == 2:
        ak.put(layer, 9, 3, pal.AMBER[7])
        ak.put(layer, 10, 2, pal.AMBER[6])
    if i == 3:
        ak.put(layer, 11, 5, pal.AMBER[6])
    ak.blit(im, layer, 0, 0)
    # wick glow at the base
    ak.fill(im, ak.m_rect((FLAME_W, FLAME_H), 7, 21, 8, 22), pal.AMBER[2])
    return im


def build_flame_sheet():
    sheet = ak.new_rgba(FLAME_W * FLAME_FRAMES, FLAME_H)
    for i in range(FLAME_FRAMES):
        ak.blit(sheet, flame_frame(i), i * FLAME_W, 0)
    return sheet


# ----------------------------------------------------------------------------
# smooth point-light cookies
# ----------------------------------------------------------------------------
def light_cookie(size, color, power=2.0, inner=0.25, satellites=None):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    c = size / 2.0
    R = size * 0.5 - 1.0
    col = ak.rgb(color)
    for y in range(size):
        for x in range(size):
            dx = (x + 0.5 - c) / R
            dy = (y + 0.5 - c) / R
            d = math.hypot(dx, dy)
            if d >= 1.0:
                continue
            f = (1.0 - d) ** power
            f = max(f, inner * (1.0 - d))
            if satellites:
                for sx, sy, sr, wt in satellites:
                    dd = math.hypot(x + 0.5 - sx * c, y + 0.5 - sy * c) / (sr * c)
                    if dd < 1.0:
                        f = max(f, wt * ((1.0 - dd) ** 2.0))
            a = int(round(clamp(f) * 255))
            if a <= 0:
                continue
            # slightly whiter at the hot centre
            t = clamp(f) ** 2.2 * 0.55
            r = int(col[0] + (255 - col[0]) * t)
            g = int(col[1] + (255 - col[1]) * t)
            b = int(col[2] + (255 - col[2]) * t)
            px[x, y] = (r, g, b, a)
    return im


def build(out_root=None):
    """Generate all effect/light assets beneath out_root/assets/effects."""
    global FX, LIGHTS
    root = Path(out_root) if out_root else ROOT
    FX = root / "assets" / "effects"
    LIGHTS = FX / "lights"
    out = []
    out.append(ak.save(glow_sprite(128, "#ffb45a", [pal.AMBER[4], pal.AMBER[6], pal.AMBER[7], pal.AMBER[8], pal.FLAME[5], pal.FLAME[6]], seed=3, power=2.2, inner=0.20), FX / "glow_warm_128.png"))
    out.append(ak.save(glow_sprite(128, "#ffd27a", [pal.GOLD[4], pal.GOLD[6], pal.GOLD[8], "#fff3c8"], seed=4, power=2.4, inner=0.16), FX / "glow_gold_128.png"))
    out.append(ak.save(glow_sprite(160, "#69b7c7", [pal.CYAN[2], pal.CYAN[4], pal.CYAN[6], pal.CYAN[8]], seed=5, power=2.0, inner=0.10, strength=0.9), FX / "glow_cool_160.png"))
    out.append(ak.save(halo_gold(), FX / "halo_gold_64.png"))
    out.append(ak.save(ray_burst(), FX / "ray_burst_160.png"))
    out.append(ak.save(mote_spark(), FX / "mote_spark_12.png"))
    out.append(ak.save(build_flame_sheet(quantize_colors=True) if False else build_flame_sheet(), FX / "candle_flame_sheet.png"))
    # smooth cookies (no palette snap, no binary alpha)
    out.append(_save_smooth(light_cookie(256, "#ffb45a", power=2.0, inner=0.28), LIGHTS / "light_warm_256.png"))
    out.append(_save_smooth(light_cookie(256, "#ffd88a", power=2.2, inner=0.22), LIGHTS / "light_gold_256.png"))
    out.append(_save_smooth(light_cookie(256, "#7fc4d4", power=1.8, inner=0.18), LIGHTS / "light_cool_256.png"))
    out.append(_save_smooth(light_cookie(128, "#ff8a34", power=2.4, inner=0.35), LIGHTS / "light_ember_128.png"))
    return out


if __name__ == "__main__":
    import sys
    files = build(sys.argv[1] if len(sys.argv) > 1 else None)
    print("gen_effects: wrote %d files" % len(files))
    for f in files:
        print("  ", f)
