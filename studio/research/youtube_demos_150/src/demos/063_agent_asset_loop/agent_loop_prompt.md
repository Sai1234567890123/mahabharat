# Agent build prompt template (one prop, closed loop)

Copy, fill the <> fields, and give to the coding agent working in sai's Blender/Unreal setup.

---
Build or fix ONE prop: <name, e.g. brass kamandalu for S1E01 sc01 S08>.

Context to read first: `studio/bible.md` (painted 3D, gold key, blue shadow, period accuracy), the shot card
`studio/episodes/s1e01_the_scribe/sc01/shots.md` row <Sxx>, and `world/hermitage/LICENSES.md`.

Rules:
1. Allowed sources: our own repo assets, Poly Haven / CC0 only. No game or film assets, no "1:1 recreation" of
   anything, no likeness of real actors. Log every outside file in LICENSES.md.
2. Real scale in metres; expected height <0.22> m; origin at the base centre; scale and rotation applied.
3. Triangle budget <8000>; UVs on every mesh; materials painted-look (no glossy plastic).
4. Never model a hero character from primitives. Heroes come from TRELLIS.2 + repair (step 5).
5. No paid service or API call.

Loop (at most 3 rounds):
a. Build or edit the prop with a Blender Python script saved under <path you own in your lane>.
b. Run: `blender -b <file.blend> -P youtube-study/demos/063_agent_asset_loop/asset_check.py -- --object <name> --expect-height <h> --tri-budget <n> --out <dir>`
c. Read `report.json` and look at `check_sheet.png`. Fix every failed check and anything off-model.
d. Stop when `"pass": true` and the sheet matches the shot, or after round 3; then hand the sheet and report
   to the reviewer agent (`.claude/agents/reviewer.md`) and write what is still wrong.
---
