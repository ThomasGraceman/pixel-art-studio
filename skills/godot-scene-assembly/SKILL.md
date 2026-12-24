---
name: godot-scene-assembly
description: Assemble the Godot scenes inside the live editor from data/scene/layout.json via godot_project_build_scene_from_manifest, then verify and refine.
---
# Godot scene assembly

- Source of truth: `generators/cathedral/layout.py` -> `data/scene/layout.json` (scenes: main, priest, congregation_character, altar, architecture, candle_cluster, objective_panel, statistics_panel, character_portrait, bottom_toolbar, game_ui).
- Node dict format: `{name, type|instance, props, children}`; props are applied generically (`_scene_lib.gd::apply_props`): arrays of 2 -> Vector2, arrays of 4 on color keys -> Color, `res://...` on texture keys -> load(), `theme_override_*` via `set_indexed`, `shape_type` builds a CollisionShape. Unknown properties are reported as errors, never ignored silently.
- Assemble: `godot_project_build_scene_from_manifest(manifest_path="res://data/scene/layout.json", dry_run=True)` first, then without dry-run. The tool builds PackedScenes, saves them with `ResourceSaver.save`, updates the editor filesystem and reloads the main scene in the editor.
- What the main scene contains: Cathedral (Node2D + scene_manager.gd) -> World [Background, Architecture (instanced), Floor, Platforms, Altar (instanced), Decorations, Characters (y_sort, 27 members), Lighting, Foreground] -> Camera2D -> GameUI (instanced CanvasLayer).
- Refine one object conversationally: `godot_project_update_asset_transform(scene_path, node_path, position, z_index, visible, flip_h)`; add a new sprite: `godot_project_place_asset(...)`; rebuild everything: `build_scene_from_manifest` again. Record lasting changes in `layout.py` so a rebuild does not undo them.
- After assembly call `godot_project_validate_asset_references` (no missing textures/scenes) and `godot_project_validate_pixel_settings` (nearest filter, pixel snap, 1402x1122, gl_compatibility).
