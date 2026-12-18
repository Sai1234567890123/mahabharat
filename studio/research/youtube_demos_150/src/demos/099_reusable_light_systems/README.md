Demonstrates SouthernShotty's solo-film rules "build systems once, reuse them in every scene" and "treat lights like textures (gobos), light for contrast and a colour scheme", as one reusable beat-lighting system plus a leaf-gobo key for the hermitage, targeting all of S1E01 sc01 (S01-S12), first tested on S02 (Vyasa close-up under the banyan).

# 099 reusable light systems (from study 099, The VFX Process #44 with SouthernShotty)

He made a 13-minute short alone by refusing to light each shot from scratch: one sky system, one grass system and
reusable walk cycles in every scene, plus gobo-textured lights so nothing looks like a clean digital lamp, and colour
schemes taken from palettes instead of white lights. Our colour script for sc01 already gives light values per beat
(`studio/episodes/s1e01_the_scribe/sc01/colour_script.md`), so we can make that a system instead of hand-keying 12 shots.

## Files
- `beat_lights.py` Blender 5.x. Reads `beats.json` (copied from the sc01 colour script: per beat the strengths of
  `Sun_DawnGoldRim`, `Fill_BlueDawnSky`, `Key_HomaFire`, `Key_DiyaFlame`, plus frame ranges) and keyframes those
  four lights on the episode timeline, with constant interpolation at cuts and a 12-frame fade where the colour script
  asks for one (Brahma leaves). Run once per edit change; every shot gets the same lighting logic.
- `beats.json` the six beats from the colour script v1 at 24 fps.
- `gobo_leaf_key.py` Blender 5.x. Adds `D099_LeafGobo`, a spot light whose colour goes through a node gobo
  (Voronoi + Noise leaf pattern, gold `#FFC27A` and dark gaps) so Vyasa's S01-S02 dawn rim comes through banyan leaves
  instead of as a perfect lamp. Options: `--target Vyasa_mat_point` default (-1.45, 0.08, 0.55), `--size` leaf scale.
- `solo_rules.md` his production rules turned into a one-page checklist for sai and the agents.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b world\hermitage\hermitage_set.blend -P youtube-study\demos\099_reusable_light_systems\beat_lights.py -- --beats youtube-study\demos\099_reusable_light_systems\beats.json --save hermitage_beatlit.blend
%B% -b hermitage_beatlit.blend -P youtube-study\demos\099_reusable_light_systems\gobo_leaf_key.py -- --render S02 --save hermitage_beatlit.blend
```
Expected: scrubbing the timeline, the set goes blue dawn (0-11 s), dims for Brahma's gold (11-31 s), warms with the
fire from S06, and falls to one lamp at S11-S12, matching the colour script table. The S02 still shows soft, broken
leaf light on Vyasa's mat rather than one clean pool. Lights missing from the file are reported and skipped.
