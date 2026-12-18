Demonstrates the video's "pinned cape follows the armature (Dynamic Mesh) + render elements at different quality, then comp" trick on our Arjuna hero rig, for the teaser's Arjuna hero hold (uttariya blowing in wind, battle haze behind) and S1E01 S11 (fire smoke as a cheap separate element).

# 105 pinned cloth + layered elements (from study 105, J Hill "How I Created Batman in 3D")

J Hill gives a sculpted bust a cape that is pinned to a vertex group and set to Dynamic Mesh so it follows a
simple armature (breathing, small puppet moves) under a wind force. He renders the character, an EmberGen smoke VDB
and a low-poly city separately, each at the quality it needs (smoke low samples + heavy denoise, city with a time cap
and lens blur), and joins them in comp. We do the same in Blender only, free.

## Files
- `pinned_cloth_layers.py` Blender 5.x. Opens a hero rig .blend (default Arjuna v4), and:
  1. adds an uttariya strip (subdivided plane) over the left shoulder, parents its top edge to the chest bone
     through a `PIN` vertex group, adds Cloth with pin group = `PIN`, Dynamic Mesh ON, self-collision, and a Wind
     force field blowing screen-left;
  2. keys a 2 s "breathing" loop on the chest bone (scale 1.0 -> 1.015, 48 frames) so the
     pinned cloth has something to follow (the video's idle-statue idea);
  3. makes three view layers: `CHAR` (rig + cloth), `HAZE` (a volume cube, low samples), `BG` (anything in a
     collection named `BG`), and sets EEVEE samples per layer through the compositor (HAZE is rendered at 50 %
     resolution and blurred, like his soft smoke);
  4. builds a compositor tree: BG -> Defocus/Blur -> Alpha Over HAZE -> Alpha Over CHAR -> gold/blue grade.
- `comp_recipe.md` the element list and per-element quality budget for a teaser shot, with the video's rules.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\105_pinned_cloth_layers\pinned_cloth_layers.py -- --frames 1-48 --out demo105\arjuna_
```
- `--bone` chest bone name (default: first bone whose name contains "chest" or "spine"), `--no-render` to build only,
  `--save demo105.blend` to keep a copy (the rig file is never overwritten).
- Free, offline. Cloth bake of 48 frames plus a 960x540 EEVEE draft: a few minutes on the GTX 1650.

## What the result should look like
A 2 s loop: Arjuna in his hero pose breathing slightly, the uttariya end lifting and rippling to frame left while
its shoulder edge stays locked to the chest; a soft gold-grey haze band behind him, a blurred background, gold key
and blue shadow from the grade node. If the cloth drops off the shoulder, the pin group is empty: check `PIN` weights.
