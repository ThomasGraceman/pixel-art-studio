"""artkit - hard-edged pixel painting helpers for the CathedralRPG generators.

Pillow only. Everything draws on an integer pixel grid with binary alpha: no
anti-aliasing, no blur, no resampling. Shapes are rasterised to 8-bit masks and
shaded per pixel with banded ramps + ordered (Bayer 4x4) dithering so the output
reads as dense hand-pixelled art rather than smooth vector fills.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

BAYER4 = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


# ----------------------------------------------------------------------------
# colour helpers
# ----------------------------------------------------------------------------
def rgb(c):
    if isinstance(c, (tuple, list)):
        return (int(c[0]), int(c[1]), int(c[2]))
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def hexs(c):
    c = rgb(c)
    return "#%02x%02x%02x" % c


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    return (int(round(a[0] + (b[0] - a[0]) * t)),
            int(round(a[1] + (b[1] - a[1]) * t)),
            int(round(a[2] + (b[2] - a[2]) * t)))


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def hashf(x, y, seed=0):
    """Deterministic 0..1 noise per integer coordinate."""
    n = (int(x) * 374761393 + int(y) * 668265263 + int(seed) * 1442695041 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n ^= n >> 16
    return (n & 0xFFFFFF) / 16777216.0


def bayer(x, y):
    return (BAYER4[y & 3][x & 3] + 0.5) / 16.0


# ----------------------------------------------------------------------------
# masks ("L" images, 255 inside)
# ----------------------------------------------------------------------------
def blank_mask(size):
    return Image.new("L", size, 0)


def m_all(size):
    return Image.new("L", size, 255)


def m_poly(size, pts):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([(float(x), float(y)) for x, y in pts], fill=255)
    return m


def m_rect(size, x0, y0, x1, y1):
    m = Image.new("L", size, 0)
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    ImageDraw.Draw(m).rectangle([int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))], fill=255)
    return m


def m_rrect(size, x0, y0, x1, y1, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))], radius=int(r), fill=255)
    return m


def m_ellipse(size, cx, cy, rx, ry=None):
    if ry is None:
        ry = rx
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    return m


def m_ring(size, cx, cy, rx, ry, thickness):
    return m_sub(m_ellipse(size, cx, cy, rx, ry), m_ellipse(size, cx, cy, rx - thickness, ry - thickness))


def m_line(size, pts, width=1):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).line([(float(x), float(y)) for x, y in pts], fill=255, width=int(width), joint="curve")
    return m


def m_lines(size, segments, width=1):
    """Union of straight polylines: segments = [[(x,y),...], ...]."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    for pts in segments:
        d.line([(float(x), float(y)) for x, y in pts], fill=255, width=int(width), joint="curve")
    return m


def m_and(a, b):
    return ImageChops.multiply(a, b)


def m_or(*ms):
    out = ms[0]
    for m in ms[1:]:
        out = ImageChops.lighter(out, m)
    return out


def m_sub(a, b):
    return ImageChops.subtract(a, b)


def m_not(a):
    return ImageChops.invert(a)


def m_xor(a, b):
    return ImageChops.difference(a, b)


def m_shift(mask, dx, dy):
    dx, dy = int(round(dx)), int(round(dy))
    out = Image.new("L", mask.size, 0)
    out.paste(mask, (dx, dy))
    return out


def m_grow(mask, r=1):
    out = mask
    for i in range(r):
        out = m_or(out, m_shift(out, 1, 0), m_shift(out, -1, 0), m_shift(out, 0, 1), m_shift(out, 0, -1))
    return out


def m_grow8(mask, r=1):
    out = mask
    for i in range(r):
        acc = out
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            acc = m_or(acc, m_shift(out, dx, dy))
        out = acc
    return out


def m_shrink(mask, r=1):
    out = mask
    for i in range(r):
        acc = out
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc = m_and(acc, m_shift(out, dx, dy))
        out = acc
    return out


def m_outline(mask, diag=False):
    """Pixels just outside the mask (4- or 8-neighbourhood)."""
    grown = m_grow8(mask, 1) if diag else m_grow(mask, 1)
    return m_sub(grown, mask)


def m_rim(mask, dx, dy, t=1):
    """Lit rim: inside pixels near the edge facing (dx, dy)."""
    return m_sub(mask, m_shift(mask, -dx * t, -dy * t))


def m_bounds(mask):
    return mask.getbbox()


# ----------------------------------------------------------------------------
# painting primitives
# ----------------------------------------------------------------------------
def new_rgba(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put(im, x, y, color, only_empty=False):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < im.width and 0 <= y < im.height:
        if only_empty and im.getpixel((x, y))[3]:
            return
        c = rgb(color)
        im.putpixel((x, y), (c[0], c[1], c[2], 255))


def get(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height:
        return im.getpixel((x, y))
    return (0, 0, 0, 0)


def fill(im, mask, color, only_empty=False):
    c = rgb(color)
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    px = im.load()
    for y in range(bbox[1], bbox[3]):
        for x in range(bbox[0], bbox[2]):
            if mp[x, y]:
                if only_empty and px[x, y][3]:
                    continue
                px[x, y] = (c[0], c[1], c[2], 255)


def fill_where_alpha(im, mask, color):
    """Paint only where the image already has opaque pixels (clipped repaint)."""
    c = rgb(color)
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    px = im.load()
    for y in range(bbox[1], bbox[3]):
        for x in range(bbox[0], bbox[2]):
            if mp[x, y] and px[x, y][3]:
                px[x, y] = (c[0], c[1], c[2], 255)


def erase(im, mask):
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    px = im.load()
    for y in range(bbox[1], bbox[3]):
        for x in range(bbox[0], bbox[2]):
            if mp[x, y]:
                px[x, y] = (0, 0, 0, 0)


def shade(im, mask, ramp, p0=None, p1=None, *, lo=0.0, hi=1.0, gamma=1.0, bias=0.0,
          dither=0.6, fn=None, only_empty=False, clamp_t=True):
    """Shade mask pixels with a ramp. t=0 at p0, t=1 at p1 (linear projection).
    fn(x, y, t) -> t can add folds / radial falloff. `dither` is the ordered
    dither width in colour steps (0 = crisp bands, 1 = one dithered step)."""
    cols = [rgb(c) for c in ramp]
    n = len(cols)
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    px = im.load()
    if p0 is not None and p1 is not None:
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        den = float(dx * dx + dy * dy) or 1.0
        x0, y0 = p0
    else:
        x0 = y0 = dx = dy = den = 0
    for y in range(bbox[1], bbox[3]):
        row = BAYER4[y & 3]
        for x in range(bbox[0], bbox[2]):
            if not mp[x, y]:
                continue
            if only_empty and px[x, y][3]:
                continue
            t = 0.5
            if p0 is not None:
                t = ((x + 0.5 - x0) * dx + (y + 0.5 - y0) * dy) / den
            if fn is not None:
                t = fn(x, y, t)
            if clamp_t:
                t = clamp(t)
            t = lo + (hi - lo) * (t ** gamma if gamma != 1.0 else t)
            b = (row[x & 3] + 0.5) / 16.0 - 0.5
            idx = int(t * (n - 1) + bias * (n - 1) + b * dither + 0.5)
            idx = 0 if idx < 0 else n - 1 if idx >= n else idx
            c = cols[idx]
            px[x, y] = (c[0], c[1], c[2], 255)


def shade_fn(im, mask, fn, only_empty=False):
    """General shader: fn(x, y) -> rgb tuple or None (skip pixel)."""
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    px = im.load()
    for y in range(bbox[1], bbox[3]):
        for x in range(bbox[0], bbox[2]):
            if not mp[x, y]:
                continue
            if only_empty and px[x, y][3]:
                continue
            c = fn(x, y)
            if c is not None:
                px[x, y] = (c[0], c[1], c[2], 255)


def shade_radial(im, mask, ramp, cx, cy, rx, ry=None, *, hi=1.0, dither=0.7, bias=0.0, fn=None, only_empty=False, gamma=1.0):
    """Ball shading: t = 1 at (cx, cy), 0 at the ellipse rim."""
    if ry is None:
        ry = rx
    irx, iry = 1.0 / rx, 1.0 / ry
    shade(im, mask, ramp, fn=lambda x, y, t: hi * (1.0 - clamp(math.hypot((x + 0.5 - cx) * irx, (y + 0.5 - cy) * iry)) ** gamma) if fn is None else fn(x, y, hi * (1.0 - clamp(math.hypot((x + 0.5 - cx) * irx, (y + 0.5 - cy) * iry)) ** gamma)),
          dither=dither, bias=bias, only_empty=only_empty, clamp_t=False)


def line(im, pts, color, width=1, mask=None, only_empty=False):
    """Draw a polyline (optionally clipped to a mask)."""
    lm = m_line(im.size, pts, width)
    if mask is not None:
        lm = m_and(lm, mask)
    fill(im, lm, color, only_empty=only_empty)


def lines(im, segments, color, width=1, mask=None):
    for pts in segments:
        line(im, pts, color, width, mask)


def rim(im, mask, color, dx, dy, t=1, only_empty=False):
    fill(im, m_rim(mask, dx, dy, t), color, only_empty=only_empty)


def inner_rim(im, mask, color, dx, dy, t=1, only_empty=False):
    fill(im, m_sub(mask, m_shift(mask, dx * t, dy * t)), color, only_empty=only_empty)


def outline(im, color, diag=False, only_empty=True):
    """Outline the current silhouette of the whole image."""
    opaque = alpha_mask(im)
    ring = m_outline(opaque, diag)
    fill(im, ring, color, only_empty=only_empty)


def alpha_mask(im):
    """L mask: 255 where alpha > 0."""
    return im.getchannel("A").point(lambda a: 255 if a > 0 else 0)


def blit(dst, src, x, y, mask=None):
    """Hard alpha copy of src onto dst at (x, y)."""
    x, y = int(round(x)), int(round(y))
    src = src.convert("RGBA")
    if mask is not None:
        r, g, b, a = src.split()
        src = Image.merge("RGBA", (r, g, b, ImageChops.multiply(a, mask)))
    region = (max(0, x), max(0, y), min(dst.width, x + src.width), min(dst.height, y + src.height))
    if region[0] >= region[2] or region[1] >= region[3]:
        return
    crop = src.crop((region[0] - x, region[1] - y, region[2] - x, region[3] - y))
    dst.alpha_composite(crop, (region[0], region[1]))


def flip_h(im):
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def crop_alpha(im, pad=0):
    bbox = im.getchannel("A").getbbox()
    if not bbox:
        return im, (0, 0)
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(im.width, x1 + pad)
    y1 = min(im.height, y1 + pad)
    return im.crop((x0, y0, x1, y1)), (x0, y0)


# ----------------------------------------------------------------------------
# light & atmosphere helpers (baked, dithered - still binary alpha)
# ----------------------------------------------------------------------------
def glow(im, cx, cy, rx, ry=None, color="#ffd27a", strength=0.6, power=1.8, *, mode="add",
         levels=6, only_mask=None, dither=1.0, shape="ellipse"):
    """Baked glow over existing opaque pixels. Ordered-dithered so the falloff
    stays pixel-art rather than a smooth gradient."""
    if ry is None:
        ry = rx
    col = rgb(color)
    w, h = im.size
    x0 = max(0, int(cx - rx - 1))
    x1 = min(w, int(cx + rx + 2))
    y0 = max(0, int(cy - ry - 1))
    y1 = min(h, int(cy + ry + 2))
    px = im.load()
    om = only_mask.load() if only_mask is not None else None
    for y in range(y0, y1):
        for x in range(x0, x1):
            p = px[x, y]
            if p[3] == 0:
                continue
            if om is not None and not om[x, y]:
                continue
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if shape == "diamond":
                d = abs(dx) + abs(dy)
            elif shape == "square":
                d = max(abs(dx), abs(dy))
            else:
                d = math.hypot(dx, dy)
            if d >= 1.0:
                continue
            f = ((1.0 - d) ** power) * strength
            # ordered dither -> quantised mix ratio
            b = bayer(x, y) - 0.5
            f = clamp(f + b * dither / levels)
            f = round(f * levels) / levels
            if f <= 0:
                continue
            if mode == "add":
                r = min(255, int(p[0] + col[0] * f))
                g = min(255, int(p[1] + col[1] * f))
                bl = min(255, int(p[2] + col[2] * f))
            elif mode == "screen":
                r = int(255 - (255 - p[0]) * (1 - col[0] / 255 * f))
                g = int(255 - (255 - p[1]) * (1 - col[1] / 255 * f))
                bl = int(255 - (255 - p[2]) * (1 - col[2] / 255 * f))
            else:  # mix
                r, g, bl = mix(p, col, f)
            px[x, y] = (r, g, bl, 255)


def dither_tint(im, mask, color, t_fn, levels=4):
    """Ordered-dither tint of existing pixels inside mask. t_fn(x, y) -> 0..1 mix."""
    col = rgb(color)
    px = im.load()
    bbox = mask.getbbox()
    if not bbox:
        return
    mp = mask.load()
    for y in range(bbox[1], bbox[3]):
        for x in range(bbox[0], bbox[2]):
            if not mp[x, y]:
                continue
            p = px[x, y]
            if p[3] == 0:
                continue
            t = clamp(t_fn(x, y))
            if t <= 0:
                continue
            t = clamp(t + (bayer(x, y) - 0.5) / levels)
            t = round(t * levels) / levels
            r, g, b = mix(p, col, t)
            px[x, y] = (r, g, b, 255)


# ----------------------------------------------------------------------------
# saving / preview
# ----------------------------------------------------------------------------
_MASTER = None


def master_palette():
    """Union of every ramp stop in palette.py (+ a few UI whites): the project's
    unified palette. Final assets are snapped to it so every generator shares
    one coherent dark-fantasy colour set."""
    global _MASTER
    if _MASTER is None:
        import palette as pal
        cols = set()
        for name in dir(pal):
            v = getattr(pal, name)
            if isinstance(v, str) and v.startswith("#") and len(v) == 7:
                cols.add(rgb(v))
            elif isinstance(v, (list, tuple)) and v and isinstance(v[0], str) and v[0].startswith("#"):
                for c in v:
                    cols.add(rgb(c))
        cols.update([rgb("#fffbe6"), rgb("#fff6d8"), rgb("#0a0910"), rgb("#ffe6d6"), rgb("#ffe2d2")])
        _MASTER = sorted(cols)
    return _MASTER


def quantize(im, palette=None):
    """Snap every opaque pixel to the nearest master-palette colour (OKLab).
    Authored palette colours map to themselves exactly. Returns the same image."""
    from vendor import pixelforge as pf
    pal_ = palette or master_palette()
    pal_lab = [pf.rgb_to_oklab(c) for c in pal_]
    px = im.load()
    cache = {}
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] == 0:
                continue
            key = p[:3]
            q = cache.get(key)
            if q is None:
                lab = pf.rgb_to_oklab(key)
                best = 0
                bd = 1e9
                for i, pl in enumerate(pal_lab):
                    d = (lab[0] - pl[0]) ** 2 + 0.9 * ((lab[1] - pl[1]) ** 2 + (lab[2] - pl[2]) ** 2)
                    if d < bd:
                        bd = d
                        best = i
                q = pal_[best]
                cache[key] = q
            px[x, y] = (q[0], q[1], q[2], 255)
    return im


def save(im, path, binary=True, quantize_colors=True):
    from pathlib import Path
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    im = im.convert("RGBA")
    if quantize_colors:
        im = quantize(im.copy())
    if binary:
        r, g, b, a = im.split()
        a = a.point(lambda v: 255 if v > 0 else 0)
        im = Image.merge("RGBA", (r, g, b, a))
        # normalise RGB of fully transparent pixels to 0 so files are deterministic
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] == 0 and px[x, y][:3] != (0, 0, 0):
                    px[x, y] = (0, 0, 0, 0)
    im.save(path, "PNG", optimize=False)
    return path


LUM_CHARS = " .:-=+*#%@"


def ascii_view(im, cols=72, chars=LUM_CHARS, mode="lum"):
    """Text preview for review (host has no vision): luminance map."""
    im = im.convert("RGBA")
    W, H = im.size
    rows = max(1, int(round(cols * H / W * 0.5)))
    px = im.load()
    out = []
    for r in range(rows):
        y0, y1 = r * H // rows, max(r * H // rows + 1, (r + 1) * H // rows)
        line_s = ""
        for c in range(cols):
            x0, x1 = c * W // cols, max(c * W // cols + 1, (c + 1) * W // cols)
            s = 0.0
            n = 0
            for y in range(y0, y1, max(1, (y1 - y0) // 4)):
                for x in range(x0, x1, max(1, (x1 - x0) // 4)):
                    p = px[x, y]
                    if p[3]:
                        s += 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]
                        n += 1
                    else:
                        s += 34.0   # transparent = dark slate
                        n += 1
            v = s / max(1, n) / 256.0
            line_s += chars[min(len(chars) - 1, int(v * len(chars)))]
        out.append(line_s)
    return "\n".join(out)


def stats(im):
    from collections import Counter
    im = im.convert("RGBA")
    px = list(im.getdata())
    vis = Counter(p for p in px if p[3])
    total = len(px)
    opaque = sum(vis.values())
    top = vis.most_common(6)
    return {"size": list(im.size), "colors": len(vis), "visible_px": opaque,
            "coverage": round(opaque / total, 3), "top": [(hexs(c), n) for c, n in top]}
