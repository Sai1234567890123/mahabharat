Demonstrates the video's "agent reads a dimensioned plan, builds it in Blender, ports it to Unreal, then improves it over feedback rounds" workflow, rebuilt free with a written plan for Vyasa's thatched kusa hut (S1E01 sc01 S01 hermitage wide, hut at (-4.9, -2.0)) and a Claude skill draft for the loop.

# 106 plan -> Blender -> Unreal agent loop (from study 106, Bad Decisions Studio "GPT-6 + Blender & Unreal ... HOUSE listing")

In the video an agent (Codex with GPT-6 Astra, computer use) reads a real-estate listing's floor plan and photos,
models the house room by room in Blender, lights it, swaps in CC0 plants after close-up checks, and imports it to
Unreal. The hosts stress the first pass is not usable; it gets good only through "this part is wrong, fix it"
rounds. We do not need computer use or a paid model for this: our plans are text, our builders are scripts, and
Claude crew agents already drive them. This demo makes the plan a file and the rounds explicit.

## Files
- `hut_plan.json` the plan: footprint, wall height, door and window openings, roof pitch and overhang, posts, the
  fire-pit and mat props, every value in metres, with material slots from `world/ASSEMBLY_METHOD.md`.
- `build_from_plan.py` Blender 5.x. Builds the hut from the plan (walls with boolean openings, posts, hip roof with
  overhang, floor, props), names objects `HUT_*`, adds `DIM_*` empties at each wall so the agent can read sizes
  back, renders 3 check stills (front, three-quarter, interior) and exports `SM_kusa_hut.fbx` with the house FBX
  rules (selection only, units applied, forward -Y, up Z).
- `ue_place_from_plan.py` Unreal 5.9 editor Python. Imports the FBX to `/Game/Hermitage/Proc/`, maps slots to
  existing master materials by name, places it at the plan position with label `HMTP_kusa_hut`, adds a check camera
  and writes a SceneCapture still (HighResShot does not work in the background, `docs/PIPELINES.md` section 3).
- `SKILL.md` a Claude skill draft: plan -> build -> check stills -> list gaps -> fix plan -> rebuild, at most 3 rounds,
  with a round log so sai sees what changed.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\106_plan_to_set_agent_loop\build_from_plan.py -- ^
   --plan youtube-study\demos\106_plan_to_set_agent_loop\hut_plan.json --out demo106
```
Then in the Unreal 5.9 editor: Tools > Execute Python Script > `ue_place_from_plan.py` (edit `FBX` at the top to
`C:\Users\dharm\MahabharatBuild\demo106\SM_kusa_hut.fbx`).
- Free, offline, no paid model. Blender build plus 3 EEVEE stills: about a minute.

## What the result should look like
`demo106/check_front.png`, `check_34.png`, `check_interior.png`: a 4.2 x 3.2 m mud-walled hut with a low door
facing -Y, one small window each side, a thatch-coloured hip roof overhanging 0.5 m, four corner posts, a fire pit
and a mat inside. In Unreal: the same hut at (-4.9, -2.0) in the hermitage level with a still from `CHK_kusa_hut`.
Edit a number in `hut_plan.json` (for example `door.width`) and rebuild: only that changes, which is the whole point.
