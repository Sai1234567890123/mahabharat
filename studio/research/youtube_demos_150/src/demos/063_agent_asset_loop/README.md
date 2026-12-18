Demonstrates study 063's agent-drives-Blender idea as a safe closed loop for OUR assets: a prompt template (licences, scale, a 3-round cap) plus a headless Blender check script whose report a reviewer agent reads, targeting new S1E01 hermitage props (e.g. the kamandalu or a palm-leaf bundle for S08).

# 063 agent asset loop (from Brendan Jowett, GPT-6 Astra builds games)

The video shows a coding agent building games in Unreal with Blender assets from one prompt: engine logic and
lighting are good, agent-made meshes are weak. We keep agents for what they do well and force a check loop.

## Files
- `agent_loop_prompt.md` prompt template for Claude (or any coding agent) to build or fix one prop: allowed
  sources, scale, triangle budget, style rules from the bible, and the loop (build -> `asset_check.py` -> read the
  report and sheet -> fix -> at most 3 rounds -> hand to the reviewer agent).
- `asset_check.py` Blender 5.x headless check. For one object in a .blend: real-world size vs expected
  (`--expect-height` m), triangle count vs budget, non-manifold edges, missing UVs, materials without textures,
  scale/rotation not applied, origin on the ground; renders a 3-view check sheet (front, 3/4, top) in the bible's
  gold key / blue shadow light; writes `report.json` with pass/fail per check.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\063_agent_asset_loop\asset_check.py -- --object kamandalu --expect-height 0.22 ^
  --tri-budget 8000 --out checks\kamandalu
```
## What the result should look like
`checks/kamandalu/check_sheet.png` (three views side by side) and `report.json` like
`{"height_m": 0.21, "height_ok": true, "tris": 5120, "tris_ok": true, "non_manifold": 0, ...,"pass": true}`.
A failed check lists the fix the agent must make in its next round.
