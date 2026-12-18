# Depth bands for teaser shots (from study 090)

| Band | Distance from camera (A02, 24mm) | What | Source |
|---|---|---|---|
| Hero | 0 to 25 m | Arjuna, Krishna, Karna, Shalya, chariots, horses: full rigs, animated | `studio/cast/*/model/`, `world/kurukshetra/hero/` |
| Near crowd | 25 to 60 m | Low-res soldier instances with 3 to 4 looping actions, time offsets per instance | `layout.py` blocks, `krk_*_b` front ranks |
| Mid crowd | 60 to 220 m | Rendered cards (`crowd_cards.py place`) facing the camera | `crowd_cards/cards/` |
| Far | 220 m and beyond | Painted matte and dust fog | step 6, `studio/pipeline.md` |

Archer volley (A06 background, A02 if armies loose):
1. Animate one archer draw-and-loose once (bow bend by shape key or bone, string by hook).
2. Export as Alembic, or keep as an NLA strip; place copies with start offsets of 0 to 8 frames and +-5 percent speed.
3. Arrows: a particle system emitting arrow meshes from the bow line, velocity along the aim, gravity on.
4. Our rule: arrows in flight are 2D streaks (bible: energy is drawn), so the particles only guide the FX layer.

Notes from the video worth keeping:
- Cloth sim only on selected parts (sashes, dhoti ends) with the body as collision: secondary motion at low cost.
- HDRI + fog + shallow depth of field hides how simple the far environment is.
- Ragdoll deaths (Cascadeur) are out for us: no gore, and Kurukshetra falls are staged.
