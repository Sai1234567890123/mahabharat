Demonstrates study 031's two news items applied to our sets: "agent-ready" scenes (semantic labels plus a validation report an agent can read, like the NVIDIA Blender/OpenUSD demo) on the S1E01 sc01 hermitage set for all 12 shots, and a Blender 5.3 Gaussian-splat far backdrop test for the S01 extreme wide.

# 031 semantic labels and splat backdrop (from study 031, CGconnect Industry Pulse)

## Files
- `semantic_labels.py`: labels every object (`sem_class`, `sem_zone`, `shots` = which CAM_Sxx see it), then checks
  unlabelled objects, missing materials, unapplied scale, repeated meshes that are not instanced, lights with no
  `motivation` note, and shots in `shots.json` with no camera. Writes `scene_manifest.json`; `--usd` exports a USD
  with the labels; `--save` keeps the labels in the .blend (off by default).
- `scene_validator_skill_draft.md`: a Claude skill draft that reads the manifest and reports blockers per shot,
  handing fixes to the owning lane instead of editing the set.
- `splat_backdrop.py`: Blender 5.3+ only. Imports a splat `.ply` (our own capture or CC0 with licence), puts it 45 m
  across the river side, blue-shifts it as a far layer, renders `CAM_S01`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b world\hermitage\hermitage_set.blend -P youtube-study\demos\031_semantic_labels_and_splat_backdrop\semantic_labels.py -- --out world\hermitage\scene_manifest.json
rem splat test needs Blender 5.3 (stable expected Nov 2026 per the video):
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b world\hermitage\hermitage_set.blend -P youtube-study\demos\031_semantic_labels_and_splat_backdrop\splat_backdrop.py -- --ply C:\captures\riverbank.ply
```
Free and offline. The label script takes seconds; nothing is saved unless `--save`.

## What the result should look like
`scene_manifest.json` with about one record per object, counts per class, and an `issues` block. Expect a few
`light_without_motivation` entries (no light has a note yet) and possibly `repeated_not_instanced` for scattered
roots or grass. The splat still: a soft, slightly blue far bank behind the hut; if it looks photographic next to the
painted set, keep it as a layout reference only (bible look wins).
