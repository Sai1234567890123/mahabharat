Demonstrates Stefan 3D AI's "AI high-poly, clean low-poly, bake the detail back" step plus his double-sphere eye, rebuilt on a TRELLIS.2 hero for our pipeline step 5, targeting the teaser hero Arjuna and the S1E01 cast close-ups (sc01 S02 Vyasa CU).

# 149 high-to-low bake and eyes (from study 149, Stefan 3D AI)

Our TRELLIS heroes are one dense mesh (about 150k faces after `hero_rig.py`) with colour baked in and painted eyes.
The video's pipeline keeps the AI mesh only as the high-poly source: a light low-poly is made per part, UV-unwrapped
per material, and normal + AO are baked from high to low with a tuned cage extrusion. Eyes are real geometry: an
inner textured eyeball plus an outer clear, glossy cornea sphere that catches the key light.

## Files
- `bake_high_to_low.py` Blender 5.x, headless:
  - makes `<obj>_low` by Quadriflow remesh (target faces, default 12k) or decimate fallback, keeps the original as
    `<obj>_high` (hidden);
  - Smart UV Project on the low (or keeps an existing UV map named `UVMap`), packs islands;
  - bakes `<obj>_normal.png` (tangent) and `<obj>_ao.png` in Cycles, selected-to-active, cage extrusion 0.06
    (the value that worked in the video; try 0.01 to 0.1), max ray distance 0.1, 2048 px;
  - bakes base colour too (diffuse colour only) so the TRELLIS paint survives on the new UVs;
  - wires the three maps into a Principled material on the low.
- `double_eye.py` Blender 5.x: builds `EYE_ball.L/R` (UV sphere, iris image on the front cap, slightly pushed in)
  and `EYE_cornea.L/R` (slightly larger sphere, IOR 1.376, roughness 0.03, transmission 1) at the eye centres from
  the hero's `landmarks.json` (same file `face_rig.py` reads), parented to the head bone.
- `checklist.md` part split, material split and what not to do on our budget.

## Run on sai's PC
```powershell
cd C:\Users\dharm\MahabharatBuild\cast\arjuna
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" arjuna_hero_v4.blend -b -P bake_high_to_low.py -- --obj ARJUNA_body --faces 12000 --size 2048 --out bake --save arjuna_low_d149.blend
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" arjuna_low_d149.blend -b -P double_eye.py -- --landmarks landmarks.json --iris iris_brown.png --save arjuna_low_eyes_d149.blend
```
Cycles bake on the GTX 1650 at 2048 px takes several minutes per map; fine to leave running.

## Expected result
`bake/ARJUNA_body_normal.png` shows the armour and cloth folds as purple-blue relief; the 12k low mesh in
`arjuna_low_d149.blend` looks close to the 150k mesh under our gold key light. Green/yellow blotches in the normal
map mean the cage is too small: raise `--extrusion`. The eyes show a sharp highlight from the key light, which is
what the painted-on eyes lack in close-ups. Rig the low mesh with `hero_rig.py` afterwards, not the high.
