---
name: palette-and-material-design
description: Independent style profiles from references (OKLab k-means) and material-aware ramps shared by all CathedralRPG generators.
---
# Palette and material design

- Extract profiles: `python -m framework.cli profiles [--ref profile=path1;path2]` -> `measurements/styles/*.json` (+ `index.json`). Profiles: `fantasy_character`, `isometric_urban_architecture`, `industrial_architecture`, `dark_fantasy_environment`, `decorative_ui`. Each stores palette clusters, hue-family shares, ramps, outline stats, luminance grid/contrast/saturation, grid pitch. **Never merge references into one palette.**
- `mapping_confidence` records whether the reference assignment is verified (6.png -> dark_fantasy_environment) or assumed; override with `--ref`.
- Materials (generators/core/palette.py): STONE / STONE_LIT for cool stone, STONE_W for warm-lit stone, BURG / BURG_DARK / RED cloth, GOLD / BRONZE metals, IVORY / LINEN / PAPER / WAX, LEAF / LEAF_WARM foliage, SKIN_* / HAIR_* characters, CYAN / GLASS_BLUE glass, AMBER / FLAME / EMBER fire.
- Every ramp runs dark -> light with hand-tuned hue shifts. `ak.save` snaps every opaque pixel to the union master palette (OKLab nearest) and forces binary alpha, so all assets share one coherent dark-fantasy colour set.
- Emission exceptions: dithered glows (`glow_*`, `ray_burst_*`, `halo_gold_*`) keep binary alpha; only `assets/effects/lights/*.png` are smooth 8-bit alpha PointLight2D cookies.
- Dark-fantasy look: keep 60-75% of each scene in dark desaturated stone/charcoal, reserve saturated gold/burgundy/amber for focal accents (window, altar, candles, banners).
