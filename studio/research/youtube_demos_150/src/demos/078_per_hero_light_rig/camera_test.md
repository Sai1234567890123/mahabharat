# Camera test and imperfection checks (from study 078)

Use on every S and A shot pose before it goes to dailies (`demos/077_dailies_loop`). Judge only through the
shot camera (Numpad 0, camera locked); nothing seen from another angle counts.

## Camera test (video 16:06)
- [ ] Would I have drawn this pose like this from this camera? If not, change the pose, not the camera.
- [ ] Silhouette reads with the sound off: hands, bow, weapon tips clear of the body.
- [ ] Break the model if it helps the frame (longer forearm on a reach, bigger near hand, head tilted past
      anatomy): allowed when only this camera sees it. Note it in the shot row so no one "fixes" it.
- [ ] Faces: light shape on the face reads as one or two planes (see `demos/075_painted_dot_shader`).
- [ ] No self-shadow speckle under crowns, inside ears, across the chest (keys have shadows off; `hero_light_rig.py`).

## Per-hero light (video 5:52)
- [ ] Each hero's key azimuth/elevation set for that hero in this shot (`--aim`), not one sun for all.
- [ ] Drop shadows on the ground all fall the same way (one `SHADOW_SUN`).

## Stepped animation (video 14:59)
- [ ] Poses made on twos by hand (pipeline step 8), not a stepped modifier over splined motion.
- [ ] Releases and impacts on ones.

## Deliberate imperfection (video 17:16)
- [ ] At least one hand-made off-model touch per S shot (a mouth shifted on the face, a cheek reshaped on a smear
      frame), never on the locked hero look in a held close-up.

## Lines
- [ ] Outline thickness painted per vertex (vertex group on the Solidify), thinner at fingers and face.
- [ ] Inner lines (armour seams, cloth folds) as UV edges on straight texture lines where a seam edge exists.
