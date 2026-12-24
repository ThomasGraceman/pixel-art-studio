---
name: godot-mcp-integration
description: Use the installed Godot Editor MCP (hybridindie/godot-mcp) with the Pixel Art Studio project tools for asset import, scene assembly, validation and preview capture.
---
# Godot MCP integration

Installed dependency: `godot-editor-mcp` 2026.12.11 (uv tool) with the editor addon `addons/godot_mcp` (copied by `framework.cli export`). Protocol: agent -> MCP server (listener ws://127.0.0.1:9080) -> addon in the live Godot editor.

Workflow:
1. Start the editor on the Godot project (`Godot_v4.8-stable_win64.exe --editor --path <project>`). The addon connects out; `godot_get_server_info` must report `bridge.connected=true` and `project_name`.
2. Enable toolsets: `godot_enable_toolset(category="author,playtest,ship")` - core+inspection only are on by default.
3. Project-defined tools live in `<project>/tools/mcp/*.gd` (`@tool extends RefCounted`, typed params, `## @mcp_tool safety=...`). They are registered by `godot_project_scan_tools` as `godot_project_<script stem>_<function>`.
4. Trust the result fields: `persisted`, `undoable`, `reversible_by`, `rescan_pending`, `aborted_at`. A rebuild from `layout.json` is deterministic and reported as `reversible_by`.
5. If imports are stale after external file writes, restart the editor or run `--headless --path <project> --import`; the project tools call `EditorFileSystem.update_file` on what they save.

Project tools provided by the framework (`godot_integration/project_tools/` -> `<project>/tools/mcp/`):
- `godot_project_import_sprite(path, dry_run)`
- `godot_project_import_asset_collection(manifest_path="res://data/assets_manifest.json")`
- `godot_project_build_scene_from_manifest(manifest_path="res://data/scene/layout.json", scene_ids="", dry_run)`
- `godot_project_place_asset(scene_path, parent_path, node_name, texture_path, position, offset, z_index, flip_h, dry_run)`
- `godot_project_update_asset_transform(scene_path, node_path, position, z_index, visible, flip_h, dry_run)`
- `godot_project_validate_asset_references(scene_path="", layout_path=...)`
- `godot_project_validate_pixel_settings()`
- `godot_project_capture_scene_preview(out_dir="res://qa", dry_run)` - launches the game once with `--qa=<dir> --qa-quit=1`; the game saves `running_scene.png` + `qa_report.json` and quits.

Never modify the upstream MCP package. Parameter types are limited to int/float/bool/String/Vector2/Color/enum/Array[T]; no Dictionary or untyped params.
