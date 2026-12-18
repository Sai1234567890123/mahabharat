# Layer plan: sc01 S01 and S11 (step 10 passes, study 017)

| Band | S01 (ELS, 24 mm, push-in to the hut) | S11 (crane up from the palm leaf into the fire glow) | Blur start -> end (px at 960) |
|---|---|---|---|
| FAR | Forest backdrop, painted mattes, sky | Hut roof, trees above | S01 6 -> 3 ; S11 0 -> 5 |
| MID | Hut, fire altar, Vyasa's mat, river edge | Fire altar, Vyasa and Ganesha | S01 0 -> 0 ; S11 0 -> 0 |
| NEAR | Grass tufts, overhanging branch at frame edge | Palm-leaf stack, stylus (starts in focus) | S01 0 -> 2 ; S11 0 -> 4 |
| FX | Smoke wisps, dawn mist (2D on twos) | Fire glow, sparks, light bloom (2D on twos) | S01 1 -> 1 ; S11 0 -> 2 |

Rules from the video, adapted:
- Snow, sparks, drifting ash and mist fall/move linearly: set Vector handles (V) so they do not ease in and out.
- Camera moves: Camera to View lock, key location and rotation, then "Available" for later keys.
- Keep the band split stable through the shot (re-sort only if an object crosses the split; move it by hand).
- Grade per band in the compositor (exposure, hue/sat) before the step 11 finish; atmosphere band gets the most.
