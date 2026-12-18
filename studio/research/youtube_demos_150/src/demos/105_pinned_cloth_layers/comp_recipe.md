# Element budget for a teaser hero hold (study 105)

| Element | Layer | Quality | Why |
|---|---|---|---|
| Hero + pinned uttariya | CHAR | full EEVEE samples, 1080p | the eye lands here |
| Battle haze / homa smoke | HAZE | 50 % res, low samples, blur 8-12 px | soft anyway; volumes are the slow part |
| Far ground (painted matte or Unreal plate) | BG | time-capped render or a still, then defocus | out of focus; a cap lets you plan the render ("done by dinner") |
| Sparks / embers | FX (2D library, step 9) | drawn on twos | house style, not a sim |

Rules taken from the video:
- If the camera will not see it, do not build it (no back, no legs on a bust shot).
- Pin the cloth to a vertex group and turn on Dynamic Mesh so the sim follows the animated rig.
- Give a still pose life with a breathing loop and moving cloth, so it does not read as a statue.
- Commit to one texture export; repeated bridge round-trips re-unwrap and change the textures.
- Use the free Auto Reload add-on (Blender 4.2+) so Krita repaints (step 5) show in Blender without reloading by hand.
- Comp every final shot: per-element grade, blur, then one shared grade (step 11).
