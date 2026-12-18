Demonstrates study 058's drawn-face texture rig (mouth frames as a flipbook texture on a 3D head, keyed from lip sync) in Blender, targeting the one spoken Hindi line in S1E01 sc01 (Vyasa, S07 the_condition) and later Karna close-ups.

# 058 face flipbook rig (from The VFX Process #78, Denver Jackson)

Denver's technical director put hand-drawn mouths, eyes and brows on the 3D face as texture frames with a
picker. We do the mouth part, driven by Rhubarb Lip Sync (already in our toolset, step 7):
- A mouth set of 9 PNGs (Rhubarb shapes A, B, C, D, E, F, G, H, X) painted in Krita.
- A decal plane parented to the head bone (or a UV-projected decal), with an Image Texture in "Image Sequence"
  mode. Its frame offset is driven by a custom property `mouth` (0 to 8) on the rig.
- `--rhubarb file.tsv` keys `mouth` with CONSTANT interpolation, so the mouth snaps like 2D (bible: 2D on twos).

## Files
- `face_flipbook.py` Blender 5.x script. Makes placeholder mouth PNGs if none exist (simple painted shapes),
  builds the decal material and driver, parents the decal to `--bone` of `--rig` (or to an object), and keys it
  from a Rhubarb TSV. Saves to `--save` only if given.
- `mouth_set_spec.md` what sai should draw (size, names, shapes, line weight).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
rhubarb -f tsv -r phonetic studio\episodes\s1e01_the_scribe\audio\vyasa_line01.wav > vyasa_line01.tsv
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\vyasa\model\vyasa_rig.blend ^
  -P youtube-study\demos\058_face_flipbook_rig\face_flipbook.py -- --rig vyasa_rig --bone head ^
  --mouths studio\cast\vyasa\mouths --rhubarb vyasa_line01.tsv --save flipbook_test.blend
```
Paths for the rig and the audio are examples; use the real file names. Without `--rig` the script builds a test
head (UV sphere) so it runs in an empty file: `blender -b --factory-startup -P face_flipbook.py -- --test`.

## What the result should look like
Playing the timeline, the decal mouth switches between drawn shapes in sync with the line, holding each shape at
least 2 frames; the 3D head turns underneath it. In a 3/4 view the decal must follow the jaw: if it slides, parent
it to the jaw bone instead of the head.
