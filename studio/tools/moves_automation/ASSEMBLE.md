# assemble_shot.py: layout + captured move -> one shot .blend (task 6b)

The render queue's `ASM_<shot>` jobs run this script. It takes the layout scene (`layout.blend`, built once by
`PREP_layout` with `studio/tools/layout_blender.py --blend`) and the filmed moves that the retarget wrote to the captures
folder, and writes `<out_root>/jobs/ASM_<shot>/<shot>_scene.blend`. The shot's render job (`<shot>_eevee`,
`<shot>_cycles`, `..._916`) then renders that file.

## The command line (the dispatcher's `settings.assemble.command`)

```
blender -b --factory-startup --python assemble_shot.py -- --shot A04 --layout <layout.blend>
    --captures <captures_dir> --moves move02_full_draw --capture-files <captured/move02_full_draw.json>
    --heroes arjuna --frames 0-95 --fps 24 --size 1920x1080 --out <out_root>/jobs/ASM_A04/A04_scene.blend
```

- `--moves` are move folders, comma separated, in moves_map.py order; `--capture-files` are the matching
  `captured/<folder>.json` files, separated by the system's path separator (`;` on Windows, `:` on Linux). A move not
  in `--capture-files` is looked up in `--captures` (`captured/`, or one sub-folder per hero).
- `--heroes`: the heroes of those moves (moves_map.py `heroes`). `--frames`: `START-END`, the dispatcher gives
  `0-(dur x fps - 1)`.
- Extra, not in the template: `--rig auto|captured|hero|standin` (default auto, below) and `--no-bake`.
- The same arguments work without Blender's own flags when bpy is a Python module:
  `python3 assemble_shot.py -- --shot A04 ...` (that is how the tests run it).
- Exit code 0: the .blend was written. Exit code 2: an input is missing, and the message says which (no layout, no
  `SHOT_<shot>` collection in it, no captured JSON, unknown move).

## What it does

1. **Layout.** Opens `layout.blend`, deletes every other `SHOT_*` collection, un-hides `SHOT_<shot>` and keeps `BASE`
   (ground, armies, sun). `CAM_<shot>` becomes the scene camera. The sky, sun and fill light are set back to the shot's
   own values: layout.blend keeps only the sky of the last shot it built, so `shot_sky()` reads the `st.sky(...)` call
   of `layout_blender.shot_<shot>()` with `ast` (A11/A12 red sky, A20 the dark sun, ...).
2. **Which move each hero plays.** For each hero, the first move in `--moves` whose moves_map.py `heroes` names him
   (A07: Arjuna plays move02, Karna move03).
3. **The rig and its action**, with `--rig auto`, first that works:
   - `<captures>/<hero>_moves_captured.blend` (the retarget run in Blender): its `<HERO>_rig` and the action
     `MOV_<folder>`, baked there;
   - the hero's real Rigify rig, the newest `studio/cast/<hero>/model/rig/<hero>_hero_v*.blend`, with
     `captured/<folder>.json` baked onto it here by the retarget's own `bake_action()` (this is the case after a
     numpy-only retarget, which is all the dispatcher needs to call a move captured);
   - the stand-in armature with the Rigify FK names (`retarget_freemocap_10moves.build_standin_rig`), baked the same
     way (a warning says so).
   The captured rotations are proportion-free (world swing per FK bone), so a move retargeted onto Arjuna can play on
   Karna; the report warns when it does.
4. **Placement.** The rig goes where the layout's mannequin `FIG_<hero>_*` stands in `SHOT_<shot>` (on his chariot),
   and the mannequin is hidden. Turn: a mannequin faces its opponent along +X; for the archery moves (move01-04,
   move10) the hero's left (+X, the target in moves_map) points at the opponent, so the rig is not turned further; for
   the others (palm, reins, falls) his front (-Y) does, a further 90 degrees. No mannequin: a default spot, with a
   warning.
5. **Timing.** The action plays at its own speed on an NLA strip that starts on the shot's first frame. `SHOT_PLAY` in
   the script says which part of the move each shot shows: from the start, or from a phase that the retarget report
   found (`reports/<folder>.json` `phases`, in capture frames) minus a lead-in, e.g. A19 starts 1 s before the hold,
   A13 1 s before the foot press. Outside the clip the first / last pose holds (a warning when the move is shorter
   than the shot). The strip is then baked to one plain action `ASM_<shot>_<hero>` on the rig (the source action's
   bones, every frame), so the render file needs nothing else; `--no-bake` leaves the strip.
6. **Scene.** Frame range, fps and size from the arguments; saved compressed to `--out`, with
   `<out>.assemble.json` next to it: camera, sky, per hero the move, phase, start second, rig source, location, turn,
   strip frames, and every warning.

## Test

`tests/test_assemble_shot.py` (about 15 s on 4 CPU cores, bpy module): synthetic session (`synth_session.py`) ->
retarget CLI `--no-blender` for move02 into a temp captures folder -> the dispatcher's `rows()` shows `ASM_A04` and
`A04_eevee` go from `waiting_on_capture` to `pending` -> the dispatcher's own resolved `ASM_A04` command line runs
`assemble_shot.py` on a small stand-in layout.blend (same structure as layout_blender's) -> two 96x54 Cycles CPU frames
(4 samples) into `/tmp/asm_test_<pid>/`: the rig is keyed, its draw hand moves more than 10 cm, the head projects
inside the camera frame, the frames are not flat. It also checks that auto takes the retarget's .blend when there is
one, that Arjuna v4's real rig is used from the JSON when the checkout has it, the per-shot sky, and exit code 2.

```
python3 -m pytest studio/tools/moves_automation/tests/test_assemble_shot.py -q
```

## Not done yet

- Props: the bow, arrows and quiver are not attached to the rig's hands (the hidden mannequin carried a bow).
- Camera moves: the layout cameras are still (no push-in, orbit, shake or whip); the shot card's camera move is a
  later pass.
- Root motion: when baked here from the JSON, travel (move05, move06, move07) is on the torso, not the root bone; on a chariot the
  hero may step off the deck (A16's jump down is meant to).
- Two heroes in one move (A20/A22 move10, A07 move03) play the same take; there is no second performer.
- Facial animation and the FX of the shot cards (static on the bow, lightning rings, meteors) are not added here.
