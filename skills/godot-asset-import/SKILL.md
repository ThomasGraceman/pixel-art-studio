---
name: godot-asset-import
description: Export generated assets into the Godot project, import them and confirm Godot can load every texture.
---
# Godot asset import

- Output layout in the Godot project (`CathedralRPG/`): `assets/{characters/{priest,congregation,portraits,atlas},environment/{architecture,altar,stained_glass,candles,banners,decorations},props,ui/{icons,panels,portraits},effects[/lights]}`; `data/{assets_manifest.json,characters/*.json,scene/*,atlas/*,inspection_report.json}`; `scenes/{main,characters,environment,ui}`; `scripts/`; `tools/mcp/`; `qa/`.
- Import (pipeline): `python -m framework.cli export` copies scripts, project tools and addon; `generate` writes PNGs. Then run the editor headless import: `Godot_v4.8-stable_win64_console.exe --headless --path <project> --import` (creates `.import` sidecars and `.godot/imported`).
- Verify in the live editor: `godot_project_import_asset_collection()` walks `data/assets_manifest.json`, loads every texture and returns `checked/loaded/missing/failed/rescan_pending`. `godot_project_import_sprite(path)` does one file (`EditorFileSystem.update_file`).
- Manifest refresh: `python -m framework.cli refresh` updates `godot_import_status`, `godot_built`, `godot_runtime_qa` from `.import` sidecars and QA reports.
- Settings guaranteed by `project.godot`: `default_texture_filter=0` (Nearest), `snap_2d_transforms_to_pixel=true`, `snap_2d_vertices_to_pixel=true`, viewport 1402x1122, stretch `canvas_items` / `keep`, `gl_compatibility`, autoload `MCPRuntimeProbe`, editor plugin `godot_mcp`.
- PNG only, lossless, no upscaling, no anti-aliasing; smooth light cookies are the only non-binary-alpha files.
