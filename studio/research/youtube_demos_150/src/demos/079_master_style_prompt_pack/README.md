Demonstrates the video's "master style prompt" method (one detailed style block reused across every image/video prompt, derived from your own artwork) for our painted look, applied only to the allowed `route: "ai"` shots (establishing wide, sky, water, crowd) of S5E16 "The Embassy" (E16-02-01, E16-03-01, E16-03-02, E16-12-05), plus a Blender helper that renders the first frame and depth that drive them.

# 079 master style prompt pack (from study 079, Atomic Gains "30+ Insane Animation Styles For Seedance 2.5")

The video tests 30+ styles on Seedance 2.5 in OpenArt. Its reusable idea: write one long "master style prompt"
per style, append it to every story prompt, and build your own style by giving an agent a photo of your own
drawings and asking for that block. AI video for hero shots stays rejected for us (Veo, Nov 2026). Decision A
(9 Dec 2026, `studio/episodes/_series_spec/AGENT_BRIEF.md`) allows `route: "ai"` only for establishing wides,
crowds, sky and water, with Wan 2.2 / LTX image-to-video driven by our own render. This pack is for those only.

## Files
- `master_style_painted.md` our master style block, written from `studio/bible.md` (painted 3D, gold key
  `#FFC27A`, blue shadow `#3E5A86`, painted mattes, Never rules as negatives), plus how to regenerate it from sai's
  own paintings in `studio/refs/concept/` with a local or chat model (no upload of anyone else's work).
- `prompt_pack_s5e16.md` four shot prompts (story line + camera + the style block + the driving frame), each with
  the `@` reference it needs and what stays 3D.
- `ai_drive_frames.py` Blender 5.x. For a shot camera, renders the first frame (EEVEE) and a normalised depth PNG
  (Mist pass) at 832x480 (Wan 2.2 friendly), so the image-to-video model is driven by our layout, not invented.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b <set>.blend -P youtube-study\demos\079_master_style_prompt_pack\ai_drive_frames.py -- ^
  --camera CAM_E16_03_02 --out ai_drive\E16-03-02 --mist 5,400
```
Writes `first_frame.png` and `depth.png`. Generation itself (Wan 2.2 / LTX) is not run here; it needs sai's go if
it runs on a paid GPU. No network, no paid service in this demo.

## What the result should look like
`first_frame.png`: our set from the shot camera in the painted palette; `depth.png`: white near, black far, smooth.
Together with one prompt from `prompt_pack_s5e16.md` they are the full input for one allowed AI shot.
