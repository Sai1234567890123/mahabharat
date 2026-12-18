# 2D FX tool checklist (from study 070)

The video tried six free iPad apps. What separated good from bad had nothing to do with brushes: onion skin, undo,
layer safety, crashes and ads. Our 2D FX (step 9 of `studio/pipeline.md`) are drawn in Krita or Blender Grease Pencil,
both free with no ads. Before a drawing session:

- [ ] One tool for the whole effect. Switching tools mid-effect made her character change size every two frames.
- [ ] Guide layer, locked: impact circle, horizon, screen centre (`gp_impact_fx.py` makes one).
- [ ] Onion skin on: one key before and one after.
- [ ] Timing written first: flash on ones (2 frames), debris and dust on twos, hold the last drawing.
- [ ] Save a copy before deleting or merging any layer. She lost a whole animation by deleting the wrong layer.
- [ ] Draw over the layout render of the shot, not on a blank canvas.
- [ ] Export: PNG sequence with alpha into `fx/` for the library; bespoke effects only on S shots.
