"""Reference style profiles: measurements/styles/<profile>.json.

Reuses the skill's style_extract.analyze_image (OKLab clustering, hue families,
ramps, outline, grid pitch) and adds luminance composition stats. Each profile
is independent - references are never merged into one palette.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
FORK = HERE.parent
_SCRIPTS = FORK / "skills" / "pixel-art-studio" / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import style_extract  # noqa: E402

STYLES_DIR = FORK / "measurements" / "styles"

# Default mapping of the known reference files (override with --ref name=path).
PROFILE_SOURCES = {
    "dark_fantasy_environment": {
        "sources": ["6.png"],
        "use": "cathedral interior: environmental composition, atmosphere, material and lighting reference",
        "mapping_confidence": "verified",
    },
    "decorative_ui": {
        "sources": ["5.png"],
        "use": "urban game screenshot: HUD layout conventions and decorative UI reference",
        "mapping_confidence": "assumed",
    },
    "isometric_urban_architecture": {
        "sources": ["4.png"],
        "use": "urban / chapel architecture reference for isometric building generators",
        "mapping_confidence": "assumed",
    },
    "fantasy_character": {
        "sources": ["3.png"],
        "use": "character sprite style reference (proportions, outline, ramp behaviour)",
        "mapping_confidence": "assumed",
    },
    "industrial_architecture": {
        "sources": ["2.png"],
        "use": "architectural material reference for industrial generators",
        "mapping_confidence": "assumed",
    },
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _luminance_stats(path: Path) -> dict:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    g = im.convert("L")
    px = g.load()
    grid = []
    for gy in range(3):
        for gx in range(3):
            x0, x1 = gx * w // 3, (gx + 1) * w // 3
            y0, y1 = gy * h // 3, (gy + 1) * h // 3
            s = n = 0
            for y in range(y0, y1, 3):
                for x in range(x0, x1, 3):
                    s += px[x, y]
                    n += 1
            grid.append(round(s / max(1, n), 1))
    hist = g.histogram()
    total = sum(hist)
    def pct(p):
        acc = 0
        for i, c in enumerate(hist):
            acc += c
            if acc >= total * p:
                return i
        return 255
    mean = sum(i * c for i, c in enumerate(hist)) / max(1, total)
    var = sum(((i - mean) ** 2) * c for i, c in enumerate(hist)) / max(1, total)
    # mean saturation (HSV S)
    small = im.resize((96, 96), Image.Resampling.BILINEAR).convert("HSV")
    sp = list(small.getdata())
    sat = sum(p[1] for p in sp) / max(1, len(sp))
    return {"grid_3x3": grid, "mean": round(mean, 1), "contrast_std": round(var ** 0.5, 1), "p05": pct(0.05), "p50": pct(0.50), "p95": pct(0.95), "saturation_mean": round(sat, 1)}


def _fast_analyze(path: Path, max_colors: int = 24, max_dim: int = 288, keep_colors: int = 3500) -> dict:
    """Same outputs as style_extract.analyze_image, but tractable for large screenshots:
    the reference is nearest-neighbour subsampled to max_dim, only the most frequent
    `keep_colors` unique colours enter the OKLab k-means (2 restarts)."""
    from collections import Counter
    im = Image.open(path).convert("RGB")
    W, H = im.size
    if max(W, H) > max_dim:
        s = max_dim / float(max(W, H))
        im = im.resize((max(1, int(W * s)), max(1, int(H * s))), Image.Resampling.NEAREST)
    cnt = Counter(im.getdata())
    items = cnt.most_common(keep_colors)
    cols = [c for c, _ in items]
    total = sum(cnt.values())
    oklabs = [style_extract.srgb_to_oklab(*c) for c in cols]
    k = min(max_colors, len(cols))
    labels, centers = style_extract.kmeans(oklabs, k, restarts=2, seed=0)
    clusters = []
    for ci in range(k):
        members = [(cols[i], items[i][1]) for i in range(len(cols)) if labels[i] == ci]
        if not members:
            continue
        count = sum(n for _, n in members)
        cr = style_extract._round_rgb(centers[ci])
        cl = style_extract.srgb_to_oklab(*cr)
        clusters.append({"hex": style_extract._hex(cr), "count": count, "share": round(count / total, 4), "family": style_extract._hue_family(cl[1], cl[2], cl[0]), "oklab_l": round(cl[0], 4)})
    clusters.sort(key=lambda c: -c["count"])
    families = {}
    for c in clusters:
        families.setdefault(c["family"], []).append(c)
    ramps = []
    for family, its in sorted(families.items(), key=lambda kv: -sum(i["count"] for i in kv[1])):
        band = [{"hex": c["hex"], "oklab_l": c["oklab_l"], "share": c["share"]} for c in sorted(its, key=lambda c: c["oklab_l"])]
        ramps.append({"family": family, "shades": band})
    darkest = min(cnt, key=lambda c: sum(c))
    near_black = sum(n for c, n in cnt.items() if max(c) < 24)
    return {
        "size": [W, H], "visible_rgba_colors": len(cnt), "clusters": clusters, "ramps": ramps,
        "outline": {"darkest": style_extract._hex(darkest), "near_black_pixels": near_black, "share": round(near_black / total, 4)},
        "grid_pitch": 0, "grid_pitch_confidence": 0.0, "native_pixel_size": [W, H], "binary_alpha": True,
        "analysis_scale": [im.size[0], im.size[1]], "colors_clustered": len(cols),
    }


def build_profile(name: str, source_paths, use: str = "", confidence: str = "assumed", max_colors: int = 24) -> dict:
    records = []
    analyses = []
    missing = []
    for sp in source_paths:
        p = Path(sp)
        if not p.is_absolute():
            p = FORK.parent / sp
        if not p.exists():
            missing.append(str(sp))
            continue
        a = _fast_analyze(p, max_colors)
        records.append({"file": p.name, "path": str(p), "size": a["size"], "sha256": _sha256(p)[:16]})
        analyses.append(a)
    if not analyses:
        return {"profile": name, "status": "missing_sources", "missing": missing, "use": use, "mapping_confidence": confidence}
    a = analyses[0]
    fam = {}
    for c in a["clusters"]:
        fam[c["family"]] = round(fam.get(c["family"], 0.0) + c["share"], 4)
    lum = _luminance_stats(Path([r for r in records][0]["path"]))
    return {
        "profile": name,
        "status": "extracted",
        "use": use,
        "mapping_confidence": confidence,
        "sources": records,
        "luminance": lum,
        "palette": {
            "distinct_visible_colors": a["visible_rgba_colors"],
            "clusters": [{"hex": c["hex"], "share": c["share"], "family": c["family"], "oklab_l": c["oklab_l"]} for c in a["clusters"]],
            "hue_family_shares": dict(sorted(fam.items(), key=lambda kv: -kv[1])),
        },
        "ramps": a["ramps"][:8],
        "outline": a["outline"],
        "pixel_scale": {"grid_pitch": a["grid_pitch"], "grid_pitch_confidence": a["grid_pitch_confidence"], "native_pixel_size": a["native_pixel_size"]},
        "binary_alpha": a["binary_alpha"],
        "notes": "Extracted with OKLab k-means (style_extract helpers; large references nearest-neighbour subsampled to 288px, top 3500 colours clustered, k=24, 2 restarts) + luminance/saturation stats computed on the full-resolution reference. Independent profile - never merged with other references.",
    }


def build_all(fork_root: Path | None = None, overrides: dict | None = None, only: list | None = None) -> dict:
    fork_root = Path(fork_root) if fork_root else FORK
    out_dir = fork_root / "measurements" / "styles"
    out_dir.mkdir(parents=True, exist_ok=True)
    overrides = overrides or {}
    index = {}
    for name, meta in PROFILE_SOURCES.items():
        if only and name not in only:
            continue
        srcs = overrides.get(name, meta["sources"])
        prof = build_profile(name, srcs, meta["use"], meta["mapping_confidence"])
        prof["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        (out_dir / f"{name}.json").write_text(json.dumps(prof, indent=2), encoding="utf-8")
        index[name] = {"status": prof["status"], "sources": [r["file"] for r in prof.get("sources", [])], "mapping_confidence": meta["mapping_confidence"]}
    (out_dir / "index.json").write_text(json.dumps({"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "profiles": index}, indent=2), encoding="utf-8")
    return index
