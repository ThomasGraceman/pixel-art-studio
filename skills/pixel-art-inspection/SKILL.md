---
name: pixel-art-inspection
description: Inspect every generated asset and scene; never silently drop failed assets.
---
# Pixel-art inspection

- Skill inspector reused unchanged: `skills/pixel-art-studio/scripts/pixel_art.py inspect <png> [--binary-alpha] [--size W H] [--max-colors N]`.
- Framework wrapper (`framework/imaging.py::inspect_image`) adds: transparent margins, visible coverage, unique colours, dominant-colour share, neighbour-detail ratio, edge-pixel share, corner alpha, dHash (duplicate detection), quality flags.
- `python -m framework.cli manifest` inspects every asset of the scene, stores the full inspection per asset in `data/assets_manifest.json`, writes `data/inspection_report.json` and copies the manifest to `measurements/inspection/<scene>_manifest.json`.
- Validation rules (`framework/manifest.py::validate_manifest`): unique asset ids and texture paths, valid sizes/origins, sha256 present, every asset passed inspection, every scene_ref points at a known asset.
- Failed assets stay in the manifest with `passed=false` and `flags` - fix the generator, regenerate only that asset (`generate --only <id>`), rerun `manifest`.
- Review sheets (never replacements for individual PNGs): `qa/character_preview_sheet.png`, `qa/environment_preview_sheet.png`, `qa/architecture_preview_sheet.png`, `qa/props_preview_sheet.png`, `qa/ui_preview_sheet.png`.
- Scene-level checks are in `scripts/scene_manager.gd::build_report` -> `qa/qa_report.json` (character independence, layer order, UI separation, screenshot).
