# Smoke and explosion sheets

`boom.webp` and `wisp.webp` are made here from nothing but code: `pipeline/fx/bake.cjs` models the smoke as clumps in space and lights them, `pipeline/fx/sheets.py` packs the pictures, 6 x 6 each.
Red: heat, green: how it is lit, blue: cover. The clean steps of shade and the colours are laid on in `js/dang/air.js`.
