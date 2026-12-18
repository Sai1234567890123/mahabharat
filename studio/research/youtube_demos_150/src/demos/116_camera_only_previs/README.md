Demonstrates study 116's "camera-only previs, draft first, finalise only keepers" rule on S1E01 sc01 S11 ("the lamp" crane-up) in the hermitage set, as a free Blender script.

# 116 camera-only previs (from CyberJungle, "Blender Method & Seedance 2.5 Draft Mode")

The video found that previs with block puppets made the AI actors move like mannequins; removing the puppets and
keeping only the camera path plus a few object anchors fixed it. He then tests every take at 480p and pays for
1080p only on keepers (450 vs 720 credits on one project). We do not use AI video (Veo rejected Nov 2026), but both
rules apply to our own Blender/EEVEE workflow:

1. A layout previs for a camera move should carry the move and the anchors, not stiff stand-ins that people then
   start judging as performance.
2. Draft renders are 480x270 EEVEE at 8 samples; a shot gets a 1080p render only after sai lists it in `approved.txt`.

## Files
- `camera_only_previs.py`: opens nothing itself; run it on the hermitage set. Hides grey-box figures by name, keeps
  altar, scribe board, palm leaf, diya, hut, banyan; keys a 6 s S11 crane (start = `CAM_S11_the_lamp` from
  `studio/episodes/s1e01_the_scribe/sc01/set_cameras.md`); renders draft or final.
- `approved.txt`: the keeper list.
- `draft_log.md`: a template to note each draft take and the decision.

## Run on sai's PC
```
blender -b C:\Users\dharm\MahabharatBuild\hermitage\hermitage_set.blend -P camera_only_previs.py -- --mode draft
```
Expect 144 small PNGs in `previs_S11\`: the camera starts low on the incised palm-leaf strip, rises past the
scribe board, and ends high with the fire glow centred, no figures in frame. If the move reads, add `S11` to
`approved.txt` and run with `--mode final`. Not run here (no Blender in this container). Object-name hints may need
adjusting to the names in the current `hermitage_set.blend`; the script prints how many puppets it hid.
