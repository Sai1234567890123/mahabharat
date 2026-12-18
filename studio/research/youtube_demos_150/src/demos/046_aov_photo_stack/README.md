Demonstrates study 046's compositor workflow (CG split into layers and AOVs, Cryptomatte for instant masks, grain added once at the end, then bloom / halation / chromatic aberration / vignette) as a Blender 5.x render-and-comp template for any S1E01 or teaser shot, first target sc01 S09 (broken tusk, S grade).

# 046 AOV photo stack (Crafthive, "How VFX Artists Composite CGI In Movies")

A career overview of film compositing: the compositor receives the plate, roto and clean plates, CG broken into
passes (AOVs) and layers, Cryptomatte to pick any object as a mask, sometimes deep data; does the technical prep
(reformat, retime, denoise); projects matte paintings onto cards; then adds the "magic sauce" (bloom and
exponential glow, halation, chromatic aberration, lens dirt, animated grain, depth of field). Our pipeline already
lists step 10 "render EEVEE in passes" and step 11 "photography and grade". This demo builds both as one script so
every shot leaves the renderer in the same comp-ready shape.

## Files
- `aov_photo_stack.py` Blender 5.x: three view layers (PLATE, CHAR, FX by collection name, plate as holdout for
  CHAR/FX), AOVs + Cryptomatte, multilayer 16-bit EXR; compositor with plate < char < FX, energy-only fog glow,
  halation, slight dispersion, vignette and animated grain last.
- `comp_checklist.md` the compositor's order of work from the video, mapped to our steps 10-11.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <S09 shot>.blend -P ^
  youtube-study\demos\046_aov_photo_stack\aov_photo_stack.py -- --out renders\S09 --char CHAR --fx FX --plate PLATE --frames 1-24 --render
```
The shot file needs top-level collections for set, characters and FX (rename or pass the names). Draft 24 frames
first at 960x540 to check timing on the GTX 1650. Free.

## What the result should look like
`renders\S09\exr\shot_0001.exr ...` multilayer EXRs with PLATE, CHAR and FX layers, each carrying Cryptomatte, Z,
Mist and light passes (open in Blender's compositor or Resolve Fusion and pick Ganesha's tusk with Cryptomatte in
one click). The composite output shows the white-gold flash blooming while skin and gold armour do not, a faint red
halo around the hottest highlights, a hint of colour fringe at the frame edges, a gentle vignette and moving grain.
