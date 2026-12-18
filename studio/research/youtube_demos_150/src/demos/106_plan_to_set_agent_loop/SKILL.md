---
name: plan-to-set
description: Build or fix a set piece from a dimensioned plan file in Blender, port it to Unreal, and improve it over at most three check rounds. Use when sai asks for a hut, room, courtyard or kit piece "from the plan".
---

# plan-to-set (draft, study 106)

The video's lesson: the first agent pass is never the result; the value is in named fix rounds. Keep every change
in the plan file so a rebuild is repeatable and sai can read what changed.

## Inputs
- A plan JSON like `hut_plan.json` (metres, Z up, material slots from `world/ASSEMBLY_METHOD.md`).
- Reference: only our own concept images or text from `studio/bible.md`. Never film/TV frames or other artists' work.

## Loop (stop after round 3 or when sai approves)
1. Build: `blender -b -P build_from_plan.py -- --plan <plan> --out <dir>`.
2. Look: open the three `check_*.png` stills. Read back the `DIM_*` empties if a size looks wrong.
3. List gaps, at most three, each one concrete ("door reads too tall against the 0.9 m seated Vyasa proxy").
4. Fix the plan file, never the generated mesh by hand. One commit-sized change per gap.
5. Write the round to `round_log.md`: gap, plan field changed, old -> new value, still before/after.
6. After the Blender look is approved: run `ue_place_from_plan.py` in the editor and check the SceneCapture still.

## Never
- Run paid generation or rent a GPU without sai's go (house rules, `studio/pipeline.md`).
- Overwrite `world/hermitage/hermitage_set.blend` or any other lane's file; write to the output folder.
- Swap in downloaded assets that are not CC0 or Fab Standard (log any in `CREDITS.md` via the catalogue lane).

## Round log template
| Round | Gap | Plan field | Old -> new | Stills |
|---|---|---|---|---|
| 1 | | | | check_34_r1.png |
