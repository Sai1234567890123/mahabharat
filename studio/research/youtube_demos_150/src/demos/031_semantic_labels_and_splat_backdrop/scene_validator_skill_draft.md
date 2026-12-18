---
name: scene-validator
description: Read a set's scene_manifest.json (made by semantic_labels.py) and report what blocks a shot, without opening Blender. Use before layout, lighting or render work on any world/ set.
---
# Scene validator (draft, from study 031)

The NVIDIA demo's agent did not generate pictures; it read a structured scene, added labels, found gaps and fixed
the boring parts. This skill gives our crew agents the same habit on our sets.

## Steps
1. If `scene_manifest.json` is older than the .blend, ask sai (or the renderer agent on the PC) to run
   `semantic_labels.py` again. Do not run Blender from a lane that does not own the set.
2. Read `issues`. Report, per shot in `sc01/shots.json`, anything that blocks it:
   - `shot_without_camera`, `unlabelled` objects that the shot sees (`items[].shots`),
   - `no_material` on anything a shot sees, `repeated_not_instanced` (memory on the GTX 1650),
   - `light_without_motivation` (study 029 rule: every light needs a visible source).
3. Propose fixes as a handoff note in `studio/handoffs/` for the lane that owns `world/`; never edit the set yourself.
4. Never change a locked look; never feed renders of the set to a paid model.

## Output
A short table: shot | blocking issues | suggested fix | owner lane.
