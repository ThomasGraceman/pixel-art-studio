---
name: environment-composition
description: Compose complete environments from backgrounds, architecture, props, characters, lighting and UI layers; rules for depth, ground contact and occlusion.
---
# Environment composition

- Layers (back to front): Background -> Architecture -> Floor -> Platforms -> Altar -> Decorations -> Characters (y-sorted) -> Lighting -> Foreground -> CanvasLayer UI.
- Backdrops contain only the static wall/sky: no characters, window, floor, columns or UI.
- Ground contract: each stage has a floor line. Cathedral: wall/floor seam y=742, dais top surface y 548..676, base row y~660 on the dais, nave carpet from y=800 to 1122. Characters stand with their `position.y` = feet.
- Perspective cues: figure height grows modestly with base y (kept as design heights 122..208 px), dais/carpet/floor use converging joints toward the centre vanishing point x=701.
- Y-sorting: `World/Characters` has `y_sort_enabled=true`; the priest (z=-30) and altar (z=-20) stay behind every nave character (z=0).
- Foreground occluder: `Foreground/Balustrade*` z=+40; put 2 characters at base y~1112 behind it on purpose.
- Aim for symmetry about x=701 with deliberate asymmetry in characters and props. Keep the centre aisle clear: `|x-701| > carpet_half_width(y) + character_half_width`.
- Layout data lives in `generators/cathedral/layout.py` -> `data/scene/layout.json`; scenes are assembled in the editor by `godot_project_build_scene_from_manifest`.
