---
name: prop-generation
description: Generate reusable props (candles, books, banners, flowers, plants, furniture, ritual vessels) with consistent scale, pivots and controlled variants.
---
# Prop generation

Code: `generators/props/prop_helpers.py` (flame, candle, turned bases, leaf blades, blooms, ramps), `altar_props.py` (altars, pedestal, lectern, symbol, banners, urns, plants), `small_props.py` (candlesticks, candelabra, candle clusters, pew, table, offering box, books, scrolls, chalice, censer, bowl, reliquary).

- One prop = one function returning RGBA; origin is bottom-centre (ground contact) unless listed in `TOPLEFT_IDS` (see `framework/pipeline.py`).
- Scale anchors: candle flame ~17px tall on a 56x176 candlestick; pew 300x108; altar 420x220; characters 122..349 px tall. Keep new props inside these ranges or update placements.
- Candles always render their own flame + dithered warm halo (`prop_helpers.flame`); `candle_cluster.tscn` adds a PointLight2D for extra glow.
- Variants: reuse helpers with different ramps/leaf sets/height lists instead of copying functions.
- Props are plain sprites; only characters use `character_controller.gd`.
