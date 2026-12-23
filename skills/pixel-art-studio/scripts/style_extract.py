"""Extract a reusable pixel-art style profile from reference images.

Reads one or more reference PNGs and writes a style.json containing:

- per image: size, alpha bbox (the sprite footprint), grid pitch and whether the
  image is a clean upscale of a coarser grid, and a native pixel size estimate.
- palette: a k-means cluster of the visible colors in OKLab, capped at
  `--max-colors` (default 48), with counts and hue families.
- ramps: hue families split into lightness bands (a coarse shade ramp guess).
- outline: the darkest visible color (a common outline base) plus a heuristic
  for whether the sprite is outlined and what color outlines use.
- alpha: whether edges are binary (pixel-art convention).

This is analysis only: it never rewrites the input images. Runs locally with
Pillow and the standard library.
"""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
import sys

from PIL import Image

# Reuse the grid JSON helpers and color parsing where convenient, but keep the
# numeric work here so this script stays self-contained.
try:
    import pixel_art as pa
except ImportError:  # allow running the script from outside the scripts dir
    pa = None


def _clamp(v):
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def srgb_to_oklab(r, g, b):
    """Convert an sRGB byte triple to OKLab (L in 0..1, a/b roughly -0.4..0.4)."""
    rl, gl, bl = _clamp(r / 255.0), _clamp(g / 255.0), _clamp(b / 255.0)
    f = lambda c: ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
    rl, gl, bl = f(rl), f(gl), f(bl)
    l = 0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl
    m = 0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl
    s = 0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl
    l_, m_, s_ = l ** (1 / 3), m ** (1 / 3), s ** (1 / 3)
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def oklab_distance(c1, c2):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2)))


def _hex(rgb):
    return "#" + "".join(f"{v:02x}" for v in rgb)


def _hue_family(a, b, l):
    """A loose, human-readable hue family from OKLab a/b; darkness drives neutrals."""
    chroma = math.hypot(a, b)
    if chroma < 0.025 or l < 0.10:
        return "neutral"
    hue = math.degrees(math.atan2(b, a))
    if -30 <= hue < 30:
        return "red"
    if 30 <= hue < 75:
        return "orange"
    if 75 <= hue < 130:
        return "yellow"
    if 130 <= hue < 180:
        return "green"
    if 180 <= hue < 245:
        return "cyan"
    if 245 <= hue < 300:
        return "blue"
    return "magenta"


def kmeans(oklabs, k, restarts=4, seed=0):
    """Tiny k-means on OKLab coordinates; returns (labels, centroids)."""
    n = len(oklabs)
    if k >= n:
        return list(range(n)), list(oklabs)
    best, best_err = None, float("inf")
    for attempt in range(restarts):
        rng = (seed * 7919 + attempt * 104729) % 2147483647
        order = sorted(range(n), key=lambda i: (oklabs[i][0], oklabs[i][1], oklabs[i][2], i))
        stride = n / k
        centers = [oklabs[order[int(i * stride)]] for i in range(k)]
        for _ in range(60):
            labels = [min(range(k), key=lambda c: oklab_distance(oklabs[i], centers[c])) for i in range(n)]
            new_centers = []
            moved = False
            for c in range(k):
                members = [oklabs[i] for i in range(n) if labels[i] == c]
                if members:
                    m = len(members)
                    nc = [sum(p[d] for p in members) / m for d in range(3)]
                else:
                    nc = centers[c]
                if any(abs(nc[d] - centers[c][d]) > 1e-6 for d in range(3)):
                    moved = True
                new_centers.append(nc)
            centers = new_centers
            if not moved:
                break
        err = sum(oklab_distance(oklabs[i], centers[labels[i]]) ** 2 for i in range(n))
        if err < best_err:
            best, best_err = (labels, centers), err
    return best


def _round_rgb(ok):
    l, a, b = ok
    l_ = l + 0.3963377774 * a + 0.2158037573 * b
    m_ = l - 0.1055613458 * a - 0.0638541728 * b
    s_ = l - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    def to_byte(v):
        c = v
        c = c / 12.92 if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055
        return max(0, min(255, round(_clamp(c) * 255)))
    return (to_byte(r), to_byte(g), to_byte(bl))


def grid_pitch(image):
    """Estimate whether the image is a clean upscale of a coarser pixel grid.

    Returns (pitch, confidence). pitch == 1 means the image is already native
    (every pixel is an independent grid cell). pitch > 1 means every NxN block
    is uniform, i.e. the sprite was drawn on a grid N times smaller and scaled.
    """
    px = image.load()
    w, h = image.size
    # Collect horizontal and vertical run lengths of identical visible pixels.
    runs = Counter()
    for y in range(h):
        x = 0
        while x < w:
            c = px[x, y]
            if c[3] == 0:
                x += 1
                continue
            r = 1
            while x + r < w and px[x + r, y] == c:
                r += 1
            runs[r] += 1
            x += r
    for x in range(w):
        y = 0
        while y < h:
            c = px[x, y]
            if c[3] == 0:
                y += 1
                continue
            r = 1
            while y + r < h and px[x, y + r] == c:
                r += 1
            runs[r] += 1
            y += r
    if not runs:
        return 1, 0.0
    total = sum(runs.values())
    one_share = runs.get(1, 0) / total
    # A native 1:1 pixel image has most runs of length 1 and a fast decay.
    if one_share > 0.55:
        return 1, min(1.0, one_share)
    # Otherwise test uniform NxN blocks for N in 2..16.
    for n in range(2, 17):
        if w % n or h % n:
            continue
        bad = 0
        for by in range(0, h, n):
            for bx in range(0, w, n):
                ref = px[bx, by]
                if any(px[bx + dx, by + dy] != ref for dy in range(n) for dx in range(n)):
                    bad += 1
        blocks = (w // n) * (h // n)
        if blocks and bad / blocks < 0.01:
            return n, 1.0 - bad / blocks
    return 1, one_share


def analyze_image(path, max_colors):
    with Image.open(path) as opened:
        image = opened.convert("RGBA")
    px = image.load()
    w, h = image.size
    pixels = []
    bbox = image.getchannel("A").getbbox()
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0:
                pixels.append(px[x, y][:3])
                xs.append(x)
                ys.append(y)
    pitch, confidence = grid_pitch(image)
    footprint = [max(xs) - min(xs) + 1, max(ys) - min(ys) + 1] if xs else [0, 0]
    visible = Counter(pixels)
    alpha_values = sorted({px[x, y][3] for y in range(h) for x in range(w)})
    binary_alpha = all(a in (0, 255) for a in alpha_values)

    # Palette: cluster unique visible colors, weighted by frequency.
    uniques = list(visible.keys())
    weights = [visible[c] for c in uniques]
    k = min(max_colors, len(uniques))
    oklabs = [srgb_to_oklab(*c) for c in uniques]
    labels, centers = kmeans(oklabs, k)
    clusters = []
    for c in range(k):
        members = [uniques[i] for i in range(len(uniques)) if labels[i] == c]
        if not members:
            continue
        count = sum(visible[m] for m in members)
        center_rgb = _round_rgb(centers[c])
        cl = srgb_to_oklab(*center_rgb)
        clusters.append({
            "hex": _hex(center_rgb),
            "count": count,
            "share": round(count / sum(visible.values()), 4),
            "family": _hue_family(cl[1], cl[2], cl[0]),
            "oklab_l": round(cl[0], 4),
        })
    clusters.sort(key=lambda c: c["count"], reverse=True)

    # Ramps: for each hue family, group cluster centers by lightness band.
    families = {}
    for c in clusters:
        families.setdefault(c["family"], []).append(c)
    ramps = []
    for family, items in sorted(families.items(), key=lambda kv: -sum(i["count"] for i in kv[1])):
        items = sorted(items, key=lambda c: c["oklab_l"])
        band = []
        for c in items:
            band.append({"hex": c["hex"], "oklab_l": c["oklab_l"], "share": c["share"]})
        ramps.append({"family": family, "shades": band})

    # Outline: darkest visible color as a base; flag presence of near-black lines.
    darkest = min(uniques, key=lambda c: sum(c))
    near_black = sum(count for c, count in visible.items() if max(c) < 24)

    return {
        "image": Path(path).name,
        "size": [w, h],
        "alpha_values": alpha_values,
        "binary_alpha": binary_alpha,
        "bbox": list(bbox) if bbox else None,
        "footprint": footprint,
        "grid_pitch": pitch,
        "grid_pitch_confidence": round(confidence, 3),
        "native_pixel_size": [footprint[0] // pitch, footprint[1] // pitch],
        "visible_rgba_colors": len(visible),
        "clusters": clusters,
        "ramps": ramps,
        "outline": {
            "darkest": _hex(darkest),
            "near_black_pixels": near_black,
            "share": round(near_black / sum(visible.values()), 4),
        },
    }


def palette_preview(clusters, out_path):
    swatch, cell = 32, 28
    n = len(clusters)
    columns = max(1, min(n, 8))
    rows = (n + columns - 1) // columns
    from PIL import ImageDraw
    im = Image.new("RGB", (columns * cell, rows * cell), "#1b1e24")
    d = ImageDraw.Draw(im)
    for i, c in enumerate(clusters):
        x, y = (i % columns) * cell, (i // columns) * cell
        d.rectangle((x, y, x + cell - 1, y + cell - 1), fill=c["hex"])
    im = im.resize((im.width * swatch // cell, im.height * swatch // cell), Image.Resampling.NEAREST)
    im.save(out_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path, help="Reference PNG images")
    parser.add_argument("--out", type=Path, default=Path("style.json"), help="Output style.json path")
    parser.add_argument("--max-colors", type=int, default=48, help="Palette cluster cap (16-64)")
    parser.add_argument("--preview", type=Path, help="Optional palette swatch PNG path")
    args = parser.parse_args()

    try:
        max_colors = max(16, min(64, args.max_colors))
        images = [analyze_image(p, max_colors) for p in args.sources]
        result = {
            "format": "pixel-art-studio-style-v1",
            "max_colors": max_colors,
            "images": images,
        }
        out = args.out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if args.preview:
            palette_preview(images[0]["clusters"], args.preview)
        print(json.dumps({"output": str(out), "images": len(images), "max_colors": max_colors}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
