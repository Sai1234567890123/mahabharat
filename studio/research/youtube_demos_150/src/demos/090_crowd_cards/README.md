Demonstrates the video's three-band battle crowd (hero rigs near, low-res instances next, rendered 2D soldier cards behind) and the "animate once, reuse with offsets" archer volley, rebuilt free in Blender for teaser shot A02 (two halted armies watch the chariots) and the A06 volley background.

# 090 crowd cards (from study 090, FxForge "How I made this viking battle in blender")

He fills a battle by depth: animated characters closest to camera, low-res animated models one step back, and
beyond that flat cards made by rendering a row of soldiers orthographically and turning each card to face the
camera. Our Kurukshetra layout already places 20,000 soldiers per side as instances (`world/kurukshetra/layout.py`);
on the GTX 1650 the far ranks are the cost. Cards replace the far ranks inside the shot's frustum only.

## Files
- `crowd_cards.py` Blender 5.x script, two modes:
  - `bake` renders each soldier model (5 yaw angles, optional action frames) with an orthographic camera and
    transparent film, gold key light, one small PNG per card.
  - `place` scatters camera-facing image planes (Locked Track, upright) between `--near` and `--far` metres in
    front of the shot camera, only inside its horizontal field of view, with size and value jitter per card.
- `depth_bands.md` which soldiers go in which band for A02 and A06, and the archer reuse recipe.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b kurukshetra\hero_out\krk_soldiers.blend -P youtube-study\demos\090_crowd_cards\crowd_cards.py -- ^
    bake --objects krk_kaurava_soldier,krk_pandava_archer --out kurukshetra\crowd_cards
%B% -b ep01\layout\A02.blend -P youtube-study\demos\090_crowd_cards\crowd_cards.py -- ^
    place --cards kurukshetra\crowd_cards\cards --camera CAM_A02 --near 60 --far 220 --count 600
```
File names above are placeholders: point `bake` at whichever .blend holds the `build_hero.py` soldiers, and
`place` at the A02 layout file. Cards stand at Z = height/2; on the real terrain snap them with
`terrain_heights.json` (marked TODO in the script).

## What you should see
`crowd_cards/cards/` holds 10 small transparent PNGs (2 soldiers x 5 angles). In A02 the far ranks become a dense,
slightly varied wall of soldiers that turns with the camera during the slow push-in; with dust fog and depth of
field they read as 3D. If the push-in is long enough to show the flatness, move `--near` further out.
