# FX library (teaser and series)

Free 2D energy effects drawn in code, in the bible's look: flat drawn shapes that re-draw on twos, two-colour astra
glow (Karna `#FFF1C2`/`#FF8A1E`, Arjuna `#F2FAFF`/`#3FA9FF`), and flat-colour impact frames. Pure Python (numpy and
Pillow), so it runs in a cloud thread, on sai's PC or on the 5090. No model call.

| Effect | Function | Teaser shots |
|---|---|---|
| Arrow streak (tapered light trail, arrowhead, speed hairlines) | `arrow_streak` | A06, A07, A08, A12, A18, A20 |
| Gold sun-fire (three nested flame tongues and embers) | `sun_fire` | A01, A06, A10, A11, A12 |
| Blue lightning (bolt with branches; short crawling arcs) | `lightning`, `lightning_wrap` | A01, A04, A07, A19 |
| Shockwave ring (broken drawn ring, ink ring, spikes; flatten for the ground) | `shockwave` | A01, A06, A13, A14, A19 |
| Dust burst (cel-shaded puffs in three tones, no glow) | `dust_burst` | A05, A13, A16 |
| Sacred ring (halo with petals and two triangles, slowly turning) | `sacred_ring` | A01, A19, A21 |
| Impact cards (paper / energy / ink from the plate's own values) and flash | `impact_card`, `flash` | A01, A07, A14, A20 |

Positions are 0 to 1 of the frame, sizes are fractions of frame height, times are frames at 24 fps, so one call works
at 960x540 drafts and 4K finals.

```python
import sys; sys.path.insert(0, "studio/fx")
import fxlib as fx
lay = fx.Layer(w, h)
fx.arrow_streak(lay, t, p0=(0.1, 0.6), p1=(0.9, 0.4), dur=14, astra=fx.KARNA)
frame = lay.over(plate)      # plate: float32 HxWx3 in 0..1 (a Blender render frame)
```

`lay.rgba()` gives a straight-alpha RGBA frame to save as PNG and lay over a render in Blender's compositor or Resolve.

**Test reel and shot A01.** `python studio/fx/fx_reel.py OUT_DIR [--size 960x540] [--png]` writes
`fx_library_reel.mp4` (each effect for about 2 s), `A01_fx_draft.mp4` (the whole 4 s "clash" shot, which is FX only)
and `fx_contact.jpg`. About 2 minutes on 4 CPU cores at 960x540.

**Teaser FX layout pass.** `python studio/fx/teaser_fx.py OUT_DIR [--only A06,A12]` places every effect of the 22
shot cards in its shot's layout camera. Each effect is anchored to a world point of the layout scene and projected
through the camera in `layout/cameras.json` (`camproj.py`, checked against the stills), so the recipes line up again
when a shot is re-rendered from the same camera with the real rigs. The plate is the layout still held for the card
length, so the output (`teaser_fx_layout.mp4`, about 90 s) is a timing and placement draft. The anchors per shot are
saved in `episodes/ep01_arjuna_vs_karna/layout/fx_tracks.json`. About 8 minutes on 4 CPU cores at 960x540.

**Not done yet.** Anchors follow the first frame of each camera; camera moves from the cards (whip-pans, orbits,
cranes) need the animated cameras from the real shot files.
Bespoke FX on S shots (A06, A12, A14, A19) are sai's to draw over these. A Grease Pencil port is optional; it only
matters if sai wants to redraw frames by hand inside Blender.
