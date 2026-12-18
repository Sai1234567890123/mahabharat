# Permanent painted shadows per S1E01 hero (study 038)

Noggi's reference model carries some shadows painted into the colour so the key forms always read, whatever the
light does. For our step 5 repaint (2K, toward the painted look), paint these in a cool blue-grey (`#3E5A86` at
20-35% over the base colour), soft-edged inside, never on the silhouette edge. Tick when painted.

| Hero (passport) | Always-shadowed forms | Never shadow |
|---|---|---|
| Vyasa (`studio/cast/vyasa/passport.md`) | under the beard mass, eye sockets, inner elbow, folds where the dhoti meets the mat | the forehead tilak, palms in S03 namaskar |
| Ganesha (`studio/cast/ganesha/passport.md`) | under the trunk root, under the crown rim, the belly-to-lap fold, behind the ears | the broken tusk end (S09 hero detail), the stylus hand |
| Brahma (`studio/cast/brahma/passport.md`) | under each of the four crowns, between the faces, lotus petal undersides | the faces' foreheads (they glow in S03 and S05) |

Rules
- Paint the shadow once in the texture; do not key it per shot. Per-shot light is added in comp (`comp_relight.py`).
- Keep it subtle enough that the gold key still wins in the lit areas; check against `relit.png` from the demo.
