---
name: scene-validation
description: End-to-end validation of the assembled Godot scene: build report, runtime QA report, screenshot and manifest refresh.
---
# Scene validation

1. Build truth: result of `godot_project_build_scene_from_manifest` saved as `qa/build_report.json` (copy from the tool result); `persisted` and per-scene `saved` must be true, `errors` empty.
2. Reference truth: `godot_project_validate_asset_references` -> `ok=true`, `missing_textures=[]`, `missing_scenes=[]`; `godot_project_validate_pixel_settings` -> `ok=true`.
3. Runtime capture: launch `Godot_v4.8-stable_win64_console.exe --path <project> -- --qa=<abs project>/qa --qa-quit=1`. `scene_manager.gd` waits 14 frames, saves `qa/running_scene.png` (1402x1122) and `qa/qa_report.json`, then quits.
4. `qa_report.json` checks: `characters_26` (27 members incl. High Priest), `characters_independent` (own Sprite2D per character), `character_textures`, `y_sort`, `z_order` (background < floor < dais < priest < altar < characters < foreground < UI layer 10), `ui_canvas_layer`, `screenshot_saved`, `screenshot_size`. It also embeds character instances (node path, position, z, flip, texture) and the live UI report (objective text, stats, portrait, toolbar buttons, rects).
5. Manifest refresh: `python -m framework.cli refresh` -> rerun `framework.manifest.validate_manifest` (via manifest build) and inspect `status`.
6. Screenshot sanity without vision: check dimensions, mean luminance, luminance of expected UI regions (top-left panel, top-right panel, bottom toolbar, lower-left portrait) versus surrounding scene, and absence of fully black regions using Pillow statistics.
7. Report failures honestly; never claim visual inspection. Failed checks go to the user with the raw numbers.
