"""Pixelize an image onto a target pixel grid and a palette from a style profile.

This is the "contract" stage: it takes any source image (a generated proposal at
high resolution, or an existing sprite) and forces it onto a clean pixel grid by

1. optional background key (replaces the key color with transparency),
2. optional block-majority downsampling to the target grid,
3. palette snapping in OKLab (nearest palette color, no dithering),
4. removal of isolated single pixels,
5. forced binary alpha,
6. an optional outline pass that draws ramp-dark pixels at silhouette edges.

Runs locally with Pillow. Output is a PNG plus a grid JSON that the existing
`pixel_art.py render` can read back, so every result stays editable.
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageFilter

try:
    import pixel_art as pa
except ImportError:
    pa = None


def _clamp(v):
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def srgb_to_oklab(r, g, b):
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
    return "#" + "".join(f"{v:02x}" for v in rgb[:3])


def parse_hex(value):
    value = value.lstrip("#")
    if len(value) == 6:
        return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))
    raise ValueError(f"Expected #RRGGBB, got {value!r}")


def load_style(path):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    palette = {}
    for image in doc.get("images", []):
        for c in image.get("clusters", []):
            rgb = parse_hex(c["hex"])
            # Collapse duplicates: keep the first (highest count) version.
            palette.setdefault(rgb, rgb)
    if not palette:
        raise ValueError("style profile has no palette clusters")
    return palette


def downscale_block(im, block):
    """Block-majority downsample: each block of `block` pixels becomes one pixel
    of the most common visible color (or transparent if the block is mostly empty)."""
    w, h = im.size
    nw, nh = w // block, h // block
    out = Image.new("RGBA", (nw, nh))
    src = im.load()
    dst = out.load()
    for y in range(nh):
        for x in range(nw):
            counts = Counter()
            for dy in range(block):
                for dx in range(block):
                    p = src[x * block + dx, y * block + dy]
                    if p[3] > 0:
                        counts[p[:3]] += 1
                    else:
                        counts[None] += 1
            if not counts or (None in counts and counts[None] >= counts.most_common(1)[0][1] and counts.most_common(1)[0][0] is None):
                dst[x, y] = (0, 0, 0, 0)
            else:
                top = counts.most_common(1)[0][0]
                dst[x, y] = top + (255,) if top is not None else (0, 0, 0, 0)
    return out


def key_background(im, key, tol=40):
    """Make pixels close to `key` transparent. Returns a new image."""
    px = im.load()
    out = Image.new("RGBA", im.size)
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if max(abs(p[c] - key[c]) for c in range(3)) <= tol:
                dst[x, y] = (0, 0, 0, 0)
            else:
                dst[x, y] = p
    return out


def snap_palette(im, palette):
    """Nearest-neighbor palette snap in OKLab. Transparent pixels stay transparent."""
    entries = list(palette.keys())
    oklabs = [srgb_to_oklab(*c) for c in entries]
    px = im.load()
    out = Image.new("RGBA", im.size)
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] == 0:
                dst[x, y] = (0, 0, 0, 0)
                continue
            lab = srgb_to_oklab(*p[:3])
            best = min(range(len(oklabs)), key=lambda i: oklab_distance(lab, oklabs[i]))
            dst[x, y] = entries[best] + (255,)
    return out


def remove_isolated(im):
    """Remove a visible pixel that has no visible 4-neighbor."""
    px = im.load()
    out = im.copy()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] == 0:
                continue
            neighbors = 0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < im.width and 0 <= ny < im.height and px[nx, ny][3] > 0:
                    neighbors += 1
            if neighbors == 0:
                dst[x, y] = (0, 0, 0, 0)
    return out


def binary_alpha(im):
    px = im.load()
    out = im.copy()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if 0 < p[3] < 255:
                dst[x, y] = p[:3] + (255,)
    return out


def add_outline(im, color):
    """Draw a one-pixel `color` outline around every visible pixel (background-style)."""
    padded = Image.new("RGBA", (im.width + 2, im.height + 2))
    mask = Image.new("L", padded.size)
    alpha = im.getchannel("A").point(lambda v: 255 if v else 0)
    for dx, dy in [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]:
        mask.paste(255, (1 + dx, 1 + dy), alpha)
    padded.paste(Image.new("RGBA", padded.size, color + (255,)), (0, 0), mask)
    padded.alpha_composite(im, (1, 1))
    # Trim back to the original size (drop the outer ring).
    return padded.crop((1, 1, 1 + im.width, 1 + im.height))


def to_grid_json(im, name="pixelized"):
    """Build a grid JSON the existing render tool understands."""
    px = im.load()
    visible = sorted({px[x, y] for y in range(im.height) for x in range(im.width) if px[x, y][3] > 0})
    keys = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    if len(visible) > len(keys):
        raise ValueError(f"Too many colors for grid format: {len(visible)} > {len(keys)}")
    mapping = {c: keys[i] for i, c in enumerate(visible)}
    rows = [
        "".join(mapping[px[x, y]] if px[x, y][3] else "." for x in range(im.width))
        for y in range(im.height)
    ]
    return {
        "version": 1,
        "name": name,
        "canvas": [im.width, im.height],
        "pivot": [im.width // 2, im.height],
        "palette": {k: _hex(c) for c, k in mapping.items()},
        "frames": [{"name": "default", "duration_ms": 100, "rows": rows}],
    }


def pixelize(source, out, style, key=None, block=1, outline=None, keep_grid=False):
    out = Path(out)
    with Image.open(source) as opened:
        im = opened.convert("RGBA")
    steps = []
    if key:
        im = key_background(im, tuple(key))
        steps.append("background-key")
    if block and block > 1:
        im = downscale_block(im, block)
        steps.append(f"block-downscale-{block}")
    im = snap_palette(im, style)
    steps.append("palette-snap")
    im = remove_isolated(im)
    steps.append("isolated-removal")
    im = binary_alpha(im)
    steps.append("binary-alpha")
    if outline:
        im = add_outline(im, tuple(outline))
        steps.append("outline")
    out.mkdir(parents=True, exist_ok=True)
    im.save(out / "pixelized.png")
    grid = to_grid_json(im)
    out_json = out / "pixelized.json"
    out_json.write_text(json.dumps(grid, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"output": str(out), "size": list(im.size), "steps": steps}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--style", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--key", help="Background key color #RRGGBB")
    parser.add_argument("--block", type=int, default=1, help="Downscale factor (1 = no downscale)")
    parser.add_argument("--outline", help="Outline color #RRGGBB")
    args = parser.parse_args()
    try:
        style = load_style(args.style)
        key = parse_hex(args.key) if args.key else None
        outline = parse_hex(args.outline) if args.outline else None
        result = pixelize(args.source, args.out, style, key=key, block=args.block, outline=outline)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
