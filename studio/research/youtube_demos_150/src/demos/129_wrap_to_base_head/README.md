Demonstrates the MetaWrap idea (study 129) free in Blender: wrap a dense TRELLIS hero head onto one shared base-head topology so face keys, visemes and UVs are built once, first on Arjuna (teaser A01/A06 close-ups), then on the S1E01 heads (Vyasa, Ganesha, Brahma).

# 129 wrap to base head

## Files
- `wrap_to_base.py` Blender 5.x. Inputs: the dense head (.glb or object in a .blend), the base head .blend (object
  `BASE_head` with vertex groups `lm_eye_L`, `lm_eye_R`, `lm_mouth`, `lm_chin`, `lm_nose`) and the hero's landmark
  JSON (same format as `studio/cast/arjuna/model/rig/arjuna_web_face_landmarks_v2.json`). Steps:
  1. **Landmark fit**: moves, scales and rotates a copy of the base so its eye/mouth landmark centres match the hero's
     (least-squares similarity fit on 4 points: both eyes, mouth, chin from `face_box.zmin`).
  2. **Wrap**: Shrinkwrap (nearest surface point, small offset) then Corrective Smooth (only smooth, 6 iterations) to
     keep the base edge flow; applied as a new mesh `<hero>_wrapped`. Lip and eye loops are pinned with a lower
     Shrinkwrap weight so they stay open.
  3. **Transfer**: bakes the dense head's colour onto the base UV (Cycles, selected to active, cage extrusion 3 mm)
     into `<hero>_wrapped_albedo_2k.png`.
  4. **Keys**: if the base carries shape keys (built once with `face_rig.py`), they are kept on the wrapped copy, so the
     visemes in `visemes.json` work unchanged.
  Never edits the input files; writes `<out>.blend` and the PNG.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\129_wrap_to_base_head\wrap_to_base.py -- ^
  --dense studio\cast\arjuna\model\trellis_out\arjuna_web_head_1536.glb --base base_head\BASE_head_v1.blend ^
  --landmarks studio\cast\arjuna\model\rig\arjuna_web_face_landmarks_v2.json --out wrapped\arjuna_head_wrapped
```

## What the result should look like
A light (about 6 k verts) Arjuna head with the base head's clean loops, his face shape within a few millimetres of the
TRELLIS sculpt, and a 2K albedo on the shared UV ready for the step 5 repaint. If the base has keys, `jaw_open` opens
his mouth correctly with no new work. Not tested here (no Blender in this container); the base head does not exist yet
(action item 1 in the study).
