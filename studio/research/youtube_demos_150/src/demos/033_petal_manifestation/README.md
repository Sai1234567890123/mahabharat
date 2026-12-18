Demonstrates study 033's Geometry Nodes "figure made of leaves that gathers from a cloud" as a petal manifestation for S1E01 sc01 S06 `ganesha_arrives` (Ganesha appears before Vyasa, locked symmetrical wide, 35mm); the same setup with `--petal lotus` fits S03 Brahma on his lotus seat.

# 033 petal manifestation (from study 033, Maria Kallevik "I Remade Narnia in 1 Month")

She turned a body mesh into points, put a leaf on each point, laid the leaves along the body's curvature (the fix
that made the figure readable), added noise, used a painted mask to spread the skirt, gave the face its own layer of
smaller leaves, and spent two days on the timing of the cloud-to-figure morph. A divine figure that forms from
marigold or lotus petals is a natural, canon-safe way to show "appears" in our painted look, and is all procedural.

## Files
- `petal_manifest.py` (Blender 5.x): builds a `PetalManifest` Geometry Nodes modifier on a target mesh (or a seated
  stand-in on Ganesha's mat if no rig exists yet). Inputs: Spread (keyed 1 to 0), Density, Radius, Noise.
  Two layers: body petals, and denser half-size petals where a `face` vertex group exists. Petals lie along the
  surface; higher petals arrive later so the figure builds bottom-up; 4D noise keeps them breathing.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\033_petal_manifestation\petal_manifest.py -- --petal marigold --frames 1-72 --render
```
72 EEVEE frames at 960x540 (3 s at 24 fps). Free. The set is not saved unless `--save copy.blend`.
For Brahma: `--target <brahma mesh> --petal lotus --cam CAM_S03_brahma_appears`.

## What the result should look like
Frame 1: a loose cloud of orange-gold marigold petals spinning above and around the mat. By frame 36 the lower body is
packed with petals lying flat on it; by frame 72 a closed petal figure sits on the mat, face slightly finer-grained
than the body, petals gently breathing. Pair with the study 028 back glow and study 030 shadow pass. Tune Density
(900) down if EEVEE slows on the GTX 1650.
