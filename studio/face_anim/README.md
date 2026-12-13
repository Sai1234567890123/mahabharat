# Facial animation pass (13 December 2026)

sai asked for the facial animation workflow that film studios use to be studied and applied to every 3D asset made so
far, with a demo for each. The study is in [`FACIAL_ANIMATION_GUIDE.md`](FACIAL_ANIMATION_GUIDE.md).

This pass builds on the face rig stage that already exists in `studio/tools/blender/production/face_rig.py`
(ARKit 52 shape keys, an emotion layer and Rhubarb visemes). It does not change that script or any cast file: it
runs the stage on every hero, adds a creature face kit for the white horse, and renders an expression demo for each.

## Which assets have a face

423 mesh files were checked (`.blend`, `.glb`, `.fbx`, `.obj`). Only six assets have a face to animate.

| Asset | Source file (read only) | Face work in this pass |
|---|---|---|
| Karna | `studio/cast/karna/model/rig/karna_hero_v4.blend` | face rig (ARKit 52, 14 emotions, 9 visemes) + demo clip |
| Arjuna | `studio/cast/arjuna/model/rig/arjuna_hero_v4.blend` | face rig + demo clip |
| Arjuna, bare-headed | `studio/cast/arjuna_bare/model/rig/arjuna_bare_hero_v1.blend` | face rig + demo clip |
| Krishna | `studio/cast/krishna/model/rig/krishna_hero_v3.blend` | face rig + demo clip |
| Shalya | `studio/cast/shalya/model/rig/shalya_hero_v1.blend` | face rig + demo clip |
| White horse (Hastinapur) | `studio/assets/hastinapur/hst_white_horse_rig.blend` | creature face kit (15 keys, 8 moods) + demo clip |

Older Karna files (`karna_rigged_v*`, `karna_fulldraw_v*`, `karna_face_v1`, `work*/`) are earlier versions of the same
character, so the current hero (`karna_hero_v4`) stands for them. The same goes for Arjuna v1 to v3 and Krishna v1, v2.

The raw TRELLIS meshes (`studio/cast/*/model/trellis_out/*.glb`, `preproduction/**/krishna_*_trellis2_1536.glb`) are
the scan-like sources the heroes were built from. They have no rig, so they get no face rig of their own.

Not applicable (no face, so none was invented):

- India pack, 282 files: architecture, ritual vessels, weapons, vehicles, regalia and targets. The swayamvara fish
  and the bird on a branch are wooden archery targets, not creatures.
- Hastinapur kit, 86 files, including `SM_HST_mannequin` and `SM_HST_mannequin_seated`, which are faceless stand-in
  figures for set dressing.
- Kurukshetra game props, 6 files (chariot, Gandiva, Bhima's gada).
- `world/hermitage/hermitage_set.blend`: a set with no characters in it.

## How to run it

All scripts run on Blender 5.3 as the Python module (`pip install bpy==5.3.1`), CPU only.

```
export PROD_OUT=/mnt/project-files/face-anim/rigs
python3 -I studio/tools/blender/production/face_rig.py studio/cast/karna/model/rig/karna_hero_v4.blend karna
python3 -I studio/tools/blender/face_anim/face_demo.py /mnt/project-files/face-anim/rigs/karna karna /mnt/project-files/face-anim/demos
python3 -I studio/tools/blender/face_anim/horse_face.py studio/assets/hastinapur/hst_white_horse_rig.blend /mnt/project-files/face-anim/rigs/horse
python3 -I studio/tools/blender/face_anim/horse_face_demo.py /mnt/project-files/face-anim/rigs/horse /tmp/horse_frames all
```

`arjuna_bare` needs `--tag ARJUNA` on both scripts (its objects are named `ARJUNA_*`).

The demo clip plays neutral, joy, anger, sorrow, fear, surprise, disgust and determination, each eased in and held,
with a blink leading every change and a slight left/right difference on each pose, then a short run of the visemes
over a calm face. It sets the ARKit keys straight from `emotions.json` and `visemes.json`, so it works without the
file's scripts or drivers.

## Where the results are

Rigged `.blend` files and clips are large, so they stay out of git (`docs/RULES.md`), in the project's shared folder
`face-anim/`: `rigs/<name>/` (face blend, emotions.json, visemes.json, landmarks, QA sheet) and
`demos/<name>_expressions.mp4` with a contact sheet. Small contact sheets are copied into `previews/` here.
