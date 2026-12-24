"""Pixel-quality inspection and contact sheets for the scene production framework.

Wraps the existing skill inspector (skills/pixel-art-studio/scripts/pixel_art.py)
and adds scene-scale metrics: transparent margins, dominant-colour flatness,
neighbour-detail density, edge density, dHash duplicates and contact sheets.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORK = HERE.parent
_SCRIPTS = FORK / "skills" / "pixel-art-studio" / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from PIL import Image, ImageDraw  # noqa: E402

import pixel_art  # noqa: E402  (existing skill inspector - reused, not modified)


def dhash(image: Image.Image, size: int = 8) -> str:
    """64-bit difference hash (hex) used for near-duplicate detection."""
    g = image.convert("RGBA")
    bg = Image.new("RGBA", g.size, (10, 10, 14, 255))
    bg.alpha_composite(g)
    small = bg.convert("L").resize((size + 1, size), Image.Resampling.BILINEAR)
    px = small.load()
    bits = 0
    for y in range(size):
        for x in range(size):
            bits = (bits << 1) | (1 if px[x, y] > px[x + 1, y] else 0)
    return "%016x" % bits


def inspect_image(path: Path, binary_alpha: bool = True, max_colors=None) -> dict:
    """Full inspection record for one PNG: skill inspector result + extended metrics."""
    path = Path(path)
    base = pixel_art.inspect(path, binary_alpha=binary_alpha, max_colors=max_colors)
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = im.load()
    bbox = im.getchannel("A").getbbox()
    visible = 0
    flat = 0
    detail = 0
    pairs = 0
    edges = 0
    opaque_pairs = 0
    colours = Counter()
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p[3] == 0:
                continue
            visible += 1
            colours[p[:3]] += 1
            q = px[x, y - 1] if y > 0 else (0, 0, 0, 0)
            if q[3]:
                opaque_pairs += 1
                pairs += 1
                if q[:3] == p[:3]:
                    flat += 1
                else:
                    detail += 1
    # horizontal neighbour-detail (sampled over all opaque horizontal pairs)
    hpairs = 0
    hdetail = 0
    for y in range(h):
        for x in range(1, w):
            p = px[x, y]
            q = px[x - 1, y]
            if p[3] and q[3]:
                hpairs += 1
                if p[:3] != q[:3]:
                    hdetail += 1
    # edge density: opaque pixels with at least one transparent 4-neighbour
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p[3] == 0:
                continue
            if x == 0 or y == 0 or x == w - 1 or y == h - 1 or not (px[x - 1, y][3] and px[x + 1, y][3] and px[x, y - 1][3] and px[x, y + 1][3]):
                edges += 1
    total_pairs = pairs + hpairs
    total_detail = detail + hdetail
    top_share = (colours.most_common(1)[0][1] / visible) if visible else 0.0
    # checkerboard test for accidental opaque background on sprites (corner transparency)
    corners = [px[0, 0][3], px[w - 1, 0][3], px[0, h - 1][3], px[w - 1, h - 1][3]]
    margins = None
    if bbox:
        margins = [bbox[0], bbox[1], w - bbox[2], h - bbox[3]]
    ext = {
        "size": [w, h],
        "visible_bbox": list(bbox) if bbox else None,
        "transparent_margins": margins,
        "visible_px": visible,
        "coverage": round(visible / float(w * h), 4),
        "unique_colors": len(colours),
        "dominant_color_share": round(top_share, 4),
        "neighbor_detail_ratio": round(total_detail / total_pairs, 4) if total_pairs else 0.0,
        "edge_pixel_share": round(edges / visible, 4) if visible else 0.0,
        "corner_alpha": corners,
        "corner_transparent_all": all(a == 0 for a in corners),
        "dhash": dhash(im),
    }
    out = dict(base)
    out["extended"] = ext
    out["binary_alpha_ok"] = all(a in (0, 255) for a in base["alpha_values"])
    # quality flags: not silent failures; surfaced in the manifest for review
    flags = []
    if base["errors"]:
        flags.append("inspection_errors")
    if binary_alpha and not out["binary_alpha_ok"]:
        flags.append("non_binary_alpha")
    if ext["coverage"] < 0.02:
        flags.append("almost_empty")
    if ext["dominant_color_share"] > 0.92 and visible > 4000:
        flags.append("flat_color_dominated")
    out["flags"] = flags
    out["passed"] = not base["errors"]
    return out


# ----------------------------------------------------------------------------
# contact sheets (inspection only; never a replacement for individual assets)
# ----------------------------------------------------------------------------
CHECKER_A = (20, 19, 26, 255)
CHECKER_B = (27, 26, 35, 255)
SHEET_BG = (13, 12, 18, 255)


def contact_sheet(items, out_path: Path, max_width: int = 1400, padding: int = 12, bg=SHEET_BG, checker: bool = True, scale: int = 1, cols: int | None = None, labelled: bool = False):
    """items: list of (label, png_path). Shelf-packs images onto a dark sheet."""
    imgs = []
    for label, p in items:
        im = Image.open(p).convert("RGBA")
        if scale != 1:
            im = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        imgs.append((label, im))
    if cols:
        rows = [imgs[i:i + cols] for i in range(0, len(imgs), cols)]
        widths = [max(i.width for _, i in r) + padding for r in rows]
        heights = [max(i.height for _, i in r) + padding + (14 if labelled else 0) for r in rows]
        W = max(sum(widths), 1) + padding
        H = sum(heights) + padding
        sheet = Image.new("RGBA", (W, H), bg)
        d = ImageDraw.Draw(sheet)
        y = padding
        for r, hh in zip(rows, heights):
            x = padding
            for label, im in r:
                cell_w = max(i.width for _, i in r) + padding
                ox = x + (cell_w - padding - im.width) // 2
                _paste_cell(sheet, im, ox, y, checker, d)
                if labelled:
                    d.text((ox, y + im.height + 2), str(label)[:24], fill=(190, 180, 160, 255))
                x += cell_w
            y += hh
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_path, "PNG")
        return sheet.size
    # shelf packing
    W = max_width
    x = padding
    y = padding
    shelf_h = 0
    placements = []
    for label, im in imgs:
        if x + im.width + padding > W and x > padding:
            x = padding
            y += shelf_h + padding
            shelf_h = 0
        placements.append((im, x, y))
        x += im.width + padding
        shelf_h = max(shelf_h, im.height)
    H = y + shelf_h + padding
    sheet = Image.new("RGBA", (W, H), bg)
    d = ImageDraw.Draw(sheet)
    for im, px_, py_ in placements:
        _paste_cell(sheet, im, px_, py_, checker, d)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")
    return sheet.size


def _paste_cell(sheet, im, x, y, checker, d):
    if checker:
        for yy in range(0, im.height, 16):
            for xx in range(0, im.width, 16):
                c = CHECKER_A if ((xx // 16 + yy // 16) & 1) == 0 else CHECKER_B
                d.rectangle([x + xx, y + yy, x + min(xx + 15, im.width - 1), y + min(yy + 15, im.height - 1)], fill=c)
    sheet.alpha_composite(im, (x, y))
    d.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline=(58, 50, 40, 255))
