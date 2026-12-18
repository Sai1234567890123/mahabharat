Demonstrates the useful core of the LTX 2.5 Alpha Gen video (a clean, temporally stable matte from ordinary video) for our step 8 animation reference, free: key sai's phone acting clip in Blender's compositor and float it as a viewport-only ghost in the shot camera, first for S1E01 sc01 S02 (Vyasa opens his eyes) and S07 (the condition).

# 110 matte phone reference ghost

## Files
- `key_phone_ref.py` Blender compositor Keying on a phone clip shot against a plain green/blue cloth, out to an RGBA PNG
  sequence. Notes the 8n+1 frame rule from the video (97/121/145 frames) so the same clips could go to an AI matte later.
- `ref_ghost_plane.py` parents a plane to the shot camera, sized to fill frame at 2.5 m, plays the PNG sequence at 35 %
  opacity from the shot's start frame, hidden from render.
- `ai_matte_option.md` when an AI matte (LTX Alpha Gen) would be worth it for us, and what it would cost.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b -P youtube-study\demos\110_matte_phone_reference_ghost\key_phone_ref.py -- --clip refs\phone\vyasa_s02.mp4 --out refs\s02_ghost\ --frames 1-121
%B% repo\world\hermitage\hermitage_set.blend -P youtube-study\demos\110_matte_phone_reference_ghost\ref_ghost_plane.py ^
  -- --seq refs\s02_ghost\ref_0001.png --camera CAM_S02_vyasa_cu --start 145
```
Expected: `refs\s02_ghost\` fills with transparent PNGs of sai's performance (no cloth behind him); the hermitage opens
with a faint sai over the Vyasa stand-in in CAM_S02's view that plays with the timeline and does not render.
Shoot tip: even light on the cloth, sai 1.5 m in front of it (less spill), 30 fps, 5 s per take.

## Not done here
Not run (no Blender here). Phone clips are sai's own footage only; nothing from film or TV. The 30 fps phone clip is
not retimed to 24 fps; set the scene to 30 fps while blocking or convert the clip first.
