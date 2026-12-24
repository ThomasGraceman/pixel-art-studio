---
name: architectural-generation
description: Modular gothic architecture modules with an explicit projection profile (elevated three-quarter for the cathedral; isometric is separate).
---
# Architectural generation

Code: `generators/architecture/arch_struct.py` (columns, pilasters, wall panels, arcade, railing, gothic arch), `generators/core/arch_floor.py` (floor plane, floor tile, carpet, dais, foreground balustrade), `generators/core/glass.py` (stained glass + tracery).

- Projection profiles are never mixed: cathedral modules use **elevated three-quarter** coordinates on the 1402x1122 logical stage; isometric building generators stay in their own modules (`projection: isometric` in the plan).
- Sizes and anchors are part of the asset contract (see `generators/cathedral/layout.py` for placement). Sprites are `centered=false`, `offset = -(origin)` so `position` is the ground anchor.
- `z_as_relative=false` everywhere; architecture sits at z -78..-57, floor -80, dais -50, foreground occluder +40.
- Stained glass: leaded Voronoi mosaic + polar radial rose (`glass.py`), stone tracery painted from the same masks; `window_frame_gothic.png` is a tracery-only overlay, `stained_glass_radial/lancet` are standalone modules.
- Shading: use `shade_cyl` for shafts, `shade_flat` for carved stone, gold bosses via `gold_boss`, always finish with `ak.outline(im, pal.INK)` and `ak.save` (master-palette snap).
- Light direction: candle/window warmth comes from the centre; right-hand sides get a warm rim (`STONE_W`), left sides stay cool.
