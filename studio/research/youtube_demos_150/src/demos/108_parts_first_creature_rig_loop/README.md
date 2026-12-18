Demonstrates Stefan 3D AI's "logical parts, then rig, then iterate each action against a reference" creature workflow on our own Kurukshetra chariot horse (teaser chariot shots and the Kurukshetra horse teams), with no paid model or AI video: the rig comes from the joint list in `creatures.horse()` and a trot is keyed on twos.

# 108 parts-first creature rig loop

## Files
- `horse_rig_trot.py` Blender 5.x, headless. Builds the horse with the repo's `world/kurukshetra/hero/creatures.py`
  (stand pose, no harness), makes `HORSE_RIG` from the same joint coordinates (spine, neck, tail, four 3-bone legs),
  automatic weights on the body blob, then keys a 12-frame trot (diagonal pairs) on twos with body drop, neck nod,
  asymmetric tail sway and a 1-drawing hoof scale accent on each contact.
- `agent_feedback_loop.md` the reference -> action -> contact sheet -> one-line feedback loop for a crew agent,
  with public-domain Muybridge plates instead of generated reference video.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b -P youtube-study\demos\108_parts_first_creature_rig_loop\horse_rig_trot.py -- --repo repo ^
  --save scratch\horse_trot_v1.blend --render scratch\horse_trot\f_####.png
```
Expected: 24 PNG frames (two strides) of the white horse trotting in place under a gold key; diagonal legs move
together, the body drops twice per stride. Check weights with `demos/102_rig_three_layer_audit/rig_audit.py`.
Then run a horse team by linking `horse_trot_v1` onto each horse of `horse_team()` with a 1-drawing offset per horse.

## Not done here
Not run (no Blender here). Automatic weights on a voxel blob may need a fix at the elbow/stifle; hooves, eyes and
nostrils are joined into the blob by `horse()`, so they deform with weights rather than riding a bone (splitting
them out is the "logical parts" step to do next). No Tripo, Seedance or GPT-6 (paid; AI video rejected Nov 2026).
