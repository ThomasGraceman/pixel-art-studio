---
name: scene-decomposition
description: Turn a game-scene description and/or reference images into a structured scene plan, asset classes, production manifest stub and dependency graph. Use at the start of any new scene.
---
# Scene decomposition

Run: `python -m framework.cli decompose --description "<text>" --ref 6.png [--project <Godot dir>]`

What it does (`framework/decomposition.py`):
1. Scores the description against the archetype knowledge base (`cathedral`, `town_square`, `street`, `urban_building`, `industrial_building`, `harbor`, `rpg_interior`). Add new archetypes by extending `ARCHETYPES`.
2. Analyses each reference image: 3x3 luminance grid, brightest/darkest cells (composition hint), and points at the matching independent style profile (see `palette-and-material-design`).
3. Emits one element per semantic item with its **asset class**:
   - `independent_sprite` - own PNG, individually movable (characters, props, candles).
   - `reusable_component` - scene-sized composite or packed scene (altar, windows, dais, foreground occluder).
   - `modular_piece` - tiled/repeated architecture module (columns, pilasters, panels, banners).
   - `continuous_background` - illustrated backdrop that must contain no movable/editable elements.
   - `native_ui` - Godot Control scenes (never baked into art).
   - `effect` - glow sprites, flame sheets, PointLight2D cookies.
4. Builds the dependency graph (`data/scene/dependency_graph.json` + `.mmd` for Mermaid).
5. Writes `data/scene/scene_plan.json` and validates it (required keys, unique ids, known asset classes). The plan is editable before generation; the pipeline never invents file paths - generators own them.

Rules: never classify editable text, numbers or progress bars as art; never bundle movable characters into a background.
