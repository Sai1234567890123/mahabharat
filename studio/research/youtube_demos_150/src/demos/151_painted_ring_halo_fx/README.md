Demonstrates SpiderMenace's stacked painted-ring cards on spinning disc planes (his Blockbench black hole), turned into a painted light-halo FX for S1E01 sc01 S03 (Brahma appears in soft golden light above the lotus seat) and S05 (Brahma vanishes in light), on twos per the bible.

# 151 painted ring halo FX (from study 151, SpiderMenace)

His method: a sphere plus two crossed disc planes, each wearing a hand-painted texture built as concentric ring
layers (white core edge, orange, red, grey, wisps, noise and blur), spun by keyframes he "wound up" by hand to 8,640
degrees to cover a 21 s shot. We keep the idea (painted rings on cheap cards, two planes at an angle for depth) and
fix the mechanics: a driver spins the cards from the frame number for any shot length, with a step so the spin reads
on twos like our other 2D FX, and the ring texture is generated from a palette so sai can paint over it.

## Files
- `make_ring_texture.py` Python 3 + Pillow (runs anywhere, no Blender): writes `halo_rings.png` (1024 px, alpha)
  from a list of rings (radius, width, colour, opacity, wobble); defaults use the bible gold `#FFE9A8`, `#FFB02E`,
  `#D9A21B` fading to warm cream, no hard outlines. Noise and blur passes like the stream, done in code.
- `halo_fx.py` Blender 5.x, headless: builds `FX_halo` (empty) with two disc cards (`FX_halo_front` facing the camera,
  `FX_halo_tilt` at 70 degrees) using the texture as emission + alpha, places it behind and above the lotus seat
  (default object `Brahma_LotusSeat` or the 3D cursor), spins each card with a driver
  `floor(frame/2)*2 * deg_per_frame` in opposite directions, keys a 12-frame fade-in for S03 and a 10-frame flare
  and fade-out for S05, and adds a Glare (Fog Glow) node in the compositor.

## Run on sai's PC
```powershell
cd C:\Users\dharm\MahabharatBuild\hermitage
python make_ring_texture.py --out halo_rings.png
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" hermitage_set.blend -b -P halo_fx.py -- --tex halo_rings.png --cam CAM_S03_brahma_appears --save hermitage_d151.blend
```

## Expected result
From `CAM_S03_brahma_appears`, a soft gold ring disc blooms behind the seat over half a second and turns slowly
(one turn per 8 s, stepping every 2 frames), with a second tilted ring giving depth when the camera is not dead
centre. Light lives in the halo only (bible: glow on energy, sun and fire, never on skin). Paint over `halo_rings.png`
in Krita to replace the generated rings; the cards update on reload.
