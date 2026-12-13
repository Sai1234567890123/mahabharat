# S1E02-S1E04 scene layout kit (P3, claude, 2026-12-13)

Turns the scene shot cards of S1E02, S1E03 and S1E04 (45 scenes, 591 shots, 60 minutes) into starter Blender
scenes, the same way S1E01 sc01's `layout_sc01.py` does for the hermitage, but shared by every scene so a fix lands
everywhere at once. Nothing here needs a GPU, a paid tool or a network: Blender 5.3 or the `bpy` 5.3.1 wheel is enough.

| File | What it does | Needs |
|---|---|---|
| `sets.py` | The proxy worlds, one per world code on the cards (GNG Ganga bank, HIM Himalaya, CSM cloud court, HST Hastinapura hall, KSH Kashi court, HRM hermitage, MTH Mathura house, HIL Gandhara hill court): staging zones in set space, the UE 5.8 level each will become, look colours. | Python |
| `blockout.py` | Reads each card's `blockout.set / at / stage`, `shot_type`, `lens_mm` and words, and writes `blockout.cam` and `blockout.target` (metres, set space). Reads the pose off the card (standing, seated, kneeling, lying, infant held or put down), pulls close framings in, swings singles to a three-quarter view, puts over-the-shoulder cameras outside the near shoulder, frames gods in the sky over people on the ground from a low angle, then backs every camera off until the heads the shot needs are inside the frame. `--check` projects those heads and lists any outside the frame (today: none). | Python |
| `scene_layout.py` | Builds one scene: opens the built hermitage set read-only for HRM-only scenes, otherwise grey-box proxy sets (one per world the scene visits, 200 m apart), places one proxy per character and pose per shot (red nose = facing, gods glow gold, infants are white bundles), one camera per shot `LAY_<id>_<panel>` animated for its `camera_move`, timeline markers bound to the cameras so the timeline cuts like the edit, 1280x536 (2.39:1). `--render` writes a still per shot and a contact sheet; `--save` saves the `.blend`. | Blender 5.3 / `bpy` 5.3.1 |
| `shots_md.py` | Writes each scene's `shots.md` from its `shots.json` (table plus frames, staging, dialogue and route notes). | Python |
| `index_md.py` | Writes each episode's `scenes.md`: scene table with lines, verdicts, shots, time, routes, grades, sets, links, and every scene's questions for sai. | Python |

Each scene folder has a two-line wrapper, `scNN/layout_scNN.py`, and a `scNN/layout/` folder that git ignores
(stills, contact sheet, `.blend`).

## Run it

```
cd studio/episodes
python3 _series_layout/blockout.py --write --force --check   # cameras from the cards (re-run after editing cards)
python3 _series_layout/shots_md.py && python3 _series_layout/index_md.py
blender -b -P s1e03_three_princesses_three_sons/sc05/layout_sc05.py -- --render --save
python  s1e03_three_princesses_three_sons/sc05/layout_sc05.py -- --render --samples 8 --res 50   # bpy wheel
```

Options after `--`: `--render`, `--save`, `--only S03,S07`, `--samples N` (default 16), `--res PERCENT` (default 100),
`--proxy-set` (use the grey box even where a built set exists).

Checked here with the `bpy` 5.3.1 wheel on 4 CPU cores (Cycles, 8 samples, 640x268): all 45 scenes build and render,
591 stills and 45 contact sheets in about 9 minutes, four scenes at a time.

## Conventions

- Set space as S1E01: set cameras look along +Y, so -X is frame LEFT and +X frame RIGHT. Zone names on the cards:
  `left | centre | right | two_shot | background | ground | gate | sky | throne | water`.
- A character staged LEFT faces screen right, RIGHT faces screen left, anything else faces camera, so the cards'
  screen direction carries into the proxies.
- `blockout.on` names the set the camera was solved on (`proxy set`). When P2 builds the real world, re-aim on it
  and change `on`, as S1E01 kept `set_cam` / `set_target` beside the re-aimed values.

## What this is not yet

- **Worlds are grey boxes.** Only the hermitage exists as a built `.blend`. L_Ganga, L_Himalaya, L_Vishvarupa
  (cloud court), Kashi (a Panchala re-dress), Mathura and the hill kingdoms are proxies with the right zones and
  scale; Hastinapura is a proxy of the marble hall. The zones become marks on the real sets.
- **Cameras are a first pass** solved from lens and framing words, for a layout artist to refine on the built sets.
  Poses come from the cards' words (about 1 shot in 20 read loosely, for example an adult holding a pot read as
  holding an infant); fix the card's words or the stage, not the solved numbers.
- **No props.** Inserts on an object (a lamp, the kalash, the box on the river, the covered shape) aim at the
  object's mark (`blockout.at`) at the height the card's words give (ground, hands, face), but the mark is empty
  until the props from `assets/` are placed there.
- **No animation** beyond the camera moves and per-shot placement. Proxies do not walk within a shot.
- **The `ai` plates** (establishing wides, crowds, sky, water; 75 of 591 shots) render here as their layout still,
  which is the frame our own key frame must match.
