---
name: character-production
description: Generate distinct full-body pixel-art characters, their metadata (origin, bbox, collision), portraits and atlases with the CathedralRPG character system.
---
# Character production

Code: `generators/characters/` - `charbase.py` (parametric robed-figure builder), `designs.py` (16 congregation specs), `priest.py` (hero), `portraits.py` (172x200 busts).

- Every character is a separate transparent PNG with binary alpha, cropped to its opaque bbox. Origin = bottom-centre `[w//2, h-1]`.
- Visual identity comes from layered parameters, not recolours: silhouette (`style` robe/gown/tunic/armor), `body_w`, `flare`, `facing` front/threeq/back, `turn`, clothing layers (`cloak`, `detail` stole/tabard/belt/rope/fur/doublet/apron/surcoat), `headwear` hood/veil/wimple/scarf/hat/cap/flatcap/helm/crown/circlet/turban, `hair_style`, `beard`, `arms` sides/clasped/book/scroll/staff/cane/lantern/raised, `expression`.
- To add a design: append an entry to `CONGREGATION` in `designs.py` (`label`, `role`, `description`, `spec`) and export it in `generators/cathedral/demo.py` (`generate_characters`).
- Regenerate a single character: `python -m framework.cli generate --only <design_id>`, then `manifest`.
- Metadata per character is written to `data/characters/<id>.json` (origin, collision, palette, atlas rect, inspection, instances) and into the production manifest.
- Godot side: `character_controller.gd` exported properties (`character_id`, `display_name`, `role`, `description`, `texture`, `origin`) drive the sprite; swap a character at runtime with `set_character(texture, origin, id, name, role, description)`.
- Quality gates: silhouette must be readable in `ascii_view`; check `qa/character_preview_sheet.png` (inspection only); avoid identical-looking designs; keep 1px ink outline and hue-shifted ramps.
