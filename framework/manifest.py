"""Production manifest helpers: hashing, record building, validation, status summary."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

MANIFEST_SCHEMA_VERSION = "1.0.0"

ASSET_REQUIRED = ["id", "name", "category", "type", "generator", "style_profile", "texture", "source_file", "size", "origin", "layer", "y_sort", "godot_node_type", "dependencies", "status", "inspection", "hash", "scene_refs"]
PALETTE_NAMES = {  # semantic palette families from generators/core/palette.py
    "charcoal": ["#0c0c11", "#131319", "#1b1b22", "#25252d", "#31313a", "#3f3f48", "#4f4f59", "#62626c", "#7a7a83"],
    "stone": ["#10121a", "#171b25", "#202635", "#2b3345", "#394459", "#4b5870", "#617089", "#7b8a9f", "#98a6b4", "#b8c3c9", "#d4dada"],
    "stone_lit": ["#2a2c38", "#3a3e4e", "#4e5468", "#646d84", "#7f8a9f", "#9ea9b8", "#bfc8ce", "#dde2df", "#f2f0e6"],
    "wood": ["#170e0c", "#241510", "#34201a", "#472c20", "#5d3b29", "#764d34", "#926241", "#af7d55", "#c99a6e"],
    "burgundy": ["#160810", "#230b14", "#340e1b", "#481323", "#5e1a2c", "#772337", "#922f43", "#ae3f50", "#c95a64", "#e28080"],
    "gold": ["#241709", "#3a2610", "#553818", "#734e20", "#93682b", "#b38437", "#d1a248", "#e8c067", "#f8de92", "#fff3c8"],
    "ivory": ["#2a241f", "#3e352c", "#57493b", "#73604a", "#91795c", "#ad9371", "#c6ad8a", "#dcc6a2", "#eddcbb", "#f9edd3", "#fff8e8"],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def asset_record(**kw) -> dict:
    rec = {k: kw.get(k) for k in ASSET_REQUIRED}
    rec.update({k: v for k, v in kw.items() if k not in rec})
    rec.setdefault("tags", [])
    rec.setdefault("atlas", None)
    rec.setdefault("collision", {"type": "none"})
    rec.setdefault("dependencies", [])
    return rec


def validate_manifest(manifest: dict) -> list:
    """Structure validation (mirrors framework/schema/production_manifest.schema.json)."""
    errors = []
    for key in ["schema_version", "scene_id", "scene_type", "projection", "logical_resolution", "style_profile", "generated_at", "assets", "status"]:
        if key not in manifest:
            errors.append(f"manifest missing key: {key}")
    assets = manifest.get("assets", [])
    if not isinstance(assets, list) or not assets:
        errors.append("manifest.assets must be a non-empty list")
    ids = set()
    textures = set()
    for i, a in enumerate(assets):
        for k in ASSET_REQUIRED:
            if k not in a:
                errors.append(f"asset[{i}] {a.get('id', '?')} missing key: {k}")
        if a.get("id") in ids:
            errors.append(f"duplicate asset id: {a.get('id')}")
        ids.add(a.get("id"))
        tex = a.get("texture", "")
        if not (isinstance(tex, str) and (tex.startswith("res://assets/") or tex.startswith("res://data/"))):
            errors.append(f"asset {a.get('id')} has invalid texture path: {tex}")
        if tex in textures:
            errors.append(f"duplicate texture path used by two assets: {tex} ({a.get('id')})")
        textures.add(tex)
        if not (isinstance(a.get("size"), list) and len(a["size"]) == 2 and all(isinstance(v, int) and v > 0 for v in a["size"])):
            errors.append(f"asset {a.get('id')} has invalid size: {a.get('size')}")
        if not (isinstance(a.get("origin"), list) and len(a["origin"]) == 2):
            errors.append(f"asset {a.get('id')} has invalid origin: {a.get('origin')}")
        if a.get("inspection", {}).get("passed") is False:
            errors.append(f"asset {a.get('id')} failed inspection: {a['inspection'].get('errors')}")
        if not (isinstance(a.get("hash"), dict) and a["hash"].get("sha256")):
            errors.append(f"asset {a.get('id')} missing sha256 hash")
    for ref in manifest.get("scene_refs", []):
        if ref.get("asset_id") not in ids:
            errors.append(f"scene_ref references unknown asset id: {ref.get('asset_id')}")
    return errors


def status_summary(manifest: dict) -> dict:
    assets = manifest.get("assets", [])
    def count(pred):
        return sum(1 for a in assets if pred(a))
    return {
        "assets_total": len(assets),
        "generated": count(lambda a: a.get("status", {}).get("generated")),
        "inspected": count(lambda a: a.get("status", {}).get("inspected")),
        "passed": count(lambda a: a.get("inspection", {}).get("passed")),
        "approved": count(lambda a: a.get("status", {}).get("approved")),
        "exported": count(lambda a: a.get("status", {}).get("exported")),
        "godot_imported": count(lambda a: a.get("status", {}).get("godot_import_status") == "imported"),
        "placed_in_scene": count(lambda a: len(a.get("scene_refs", [])) > 0),
        "by_category": {c: count(lambda a, c=c: a.get("category") == c) for c in sorted({a.get("category") for a in assets if a.get("category")})},
        "stages": manifest.get("status", {}),
        "failed_inspection": [a["id"] for a in assets if not a.get("inspection", {}).get("passed")],
    }


def write_manifest(manifest: dict, project_dir: Path, fork_root: Path | None = None) -> Path:
    project_dir = Path(project_dir)
    data = project_dir / "data"
    data.mkdir(parents=True, exist_ok=True)
    path = data / "assets_manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    if fork_root is not None:
        out = Path(fork_root) / "measurements" / "inspection"
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{manifest['scene_id']}_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return path
