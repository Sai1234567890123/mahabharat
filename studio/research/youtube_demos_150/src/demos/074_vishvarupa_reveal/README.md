Demonstrates a free Blender rebuild of the video's divine-form reveal (halo, light swell, court reacting), done to our rules, for S5E16 "The Embassy" shot E16-12-02 (universal form, 24mm locked symmetrical, slow crane up), plus a canon diff of the video against Ganguli and our S5E16 spec.

# 074 Vishvarupa reveal (from study 074, Epic Sanatan "Krishna in Chains!")

The video is an AI-image slideshow of Krishna's peace embassy. Its reveal (14:02) is a gold halo of light rings
behind a four-armed Krishna with a cosmic backdrop, the court flinching in the foreground. It glows on skin and
armour and drifts from the text. We keep the staging idea (centre halo, foreground silhouettes, light swell) and
build it in 3D with our palette, our locked symmetrical sacred frame (bible rule) and Ganguli's version: thumb-sized
gods of lightning pouring from his body, Brahma on the forehead, Rudra on the breast.

## Files
- `vishvarupa_reveal.py` Blender 5.x. Appends `krishna_hero_v3` (or uses a stand-in capsule), builds a blockout
  hall floor and pillars, a two-colour halo (gold core `#FFF1C2`, orange rim `#FF8A1E`; these are the bible's sun-gold glow pair, swap them if sai gives Krishna his own) as emissive rings that
  grow over 48 frames, 400 thumb-sized "gods" as instanced emissive points spiralling outward (Geometry Nodes),
  six foreground silhouette courtiers, a 24mm locked symmetrical camera with a slow 0.6 m crane up, and keys the
  key light from blue dawn to gold. Renders frames 1-96 to PNG (or `--still 60`).
- `canon_diff.md` what the video shows vs Ganguli (B05C091-B05C131) vs our `s5e16_the_embassy` spec, with
  verdicts, so the AI version's additions never leak into our boards.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\074_vishvarupa_reveal\vishvarupa_reveal.py -- ^
  --krishna studio\cast\krishna\model\rig\krishna_hero_v3.blend --out renders\e16_12_02_test --still 60
```
Leave out `--still` to render all 96 frames (about 10 minutes at 960x540 EEVEE on the GTX 1650). No network, no
paid service. The script does not save a .blend unless `--save` is given.

## What the result should look like
A locked, centred frame: Krishna small in the middle of a dark hall, a widening gold ring with an orange rim behind
him, sparks of light (the gods) spiralling out to the frame edges, dark courtier silhouettes in the bottom third.
Glow is on the light only; Krishna's skin keeps the painted gold key / blue shadow look. The camera rises slowly;
nothing else moves.
