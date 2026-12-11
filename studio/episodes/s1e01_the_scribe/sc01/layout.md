# S1E01 `sc01` layout v1 (prasanna agent, 2026-12-11)

Layout pass for "The Scribe" scene 01 (story scenes 01-06, 12 shots, 72 s) on the built hermitage set. It answers
"do the set cameras, the staging and the timing hold up once there are bodies in the frame?" before the looks of
Vyasa, Ganesha and Brahma are locked (NEXT_TASKS task 13). Nothing here needs a GPU or a paid tool.

- **Script:** [`layout_sc01.py`](layout_sc01.py). Opens `world/hermitage/hermitage_set.blend` read-only, adds
  collection `SC01_Layout` (proxies, 12 animated cameras `LAY_<id>_<panel>`, timeline markers bound to the cameras,
  frames 1-1728), renders one still per shot plus a contact sheet. Run: `blender -b -P layout_sc01.py -- --render`.
  Checked here with the `bpy` 5.3.1 wheel (Cycles on the CPU, 16 samples, 640x268): 12 stills in about 50 s.
- **Outputs:** `layout/` (ignored by git: stills, `contact_sheet.png`, and `layout_sc01.blend` with `--save`, 32 MB).
- **Data:** `shots.json` now carries, per shot, `scene`, `shot_type`, `lens_mm`, `camera_move`, `route`, `dialogue`
  and `blockout` (`at`, `cam`, `target`). `cam`/`target`/`lens_mm` are the as-built set cameras from
  [`set_cameras.md`](set_cameras.md), except the three re-aimed below. Top level gained `scenes`, `route_status`,
  `layout_status` and `screen_direction`.

## Staging (set space, metres; -X is frame left)

| Who | Where | Shots | Notes |
|---|---|---|---|
| Vyasa | mat `(-1.45, 0.08)`, seated, facing +X | S01-S02, S04-S12 | |
| Vyasa, standing | `(-0.95, -0.15)`, facing Brahma | S03 | He rises, bows and walks round Brahma. |
| Brahma | lotus seat `(0.0, 1.25, 0.55)`, floating above and behind the altar, facing camera | S03-S05 | In the gap the set keeps free of smoke. Four faces. |
| Ganesha | mat `(1.45, 0.08)`, seated, facing -X, scribe board at `(0.96, -0.24)` | S06-S12 | |

Screen direction holds in every shot: Vyasa left facing right, Ganesha right facing left, altar and Brahma centre.

## What the layout found, and what changed

1. **Set cameras aimed at the chest of a seated figure.** The set was built before there were bodies in it, so
   close shots aimed about 0.4 m low. Re-aimed in `shots.json` (old values kept as `set_cam`/`set_target`):
   - S02 Vyasa close-up: target z 0.36 to 0.74 (head and shoulders).
   - S09 tusk: target to Ganesha's head, `(1.36, 0.02, 0.78)`.
   - S10 the knots: camera pulled back from y -3.95 to -5.2 so both Vyasa and Ganesha are in frame at 48 mm (at the
     set position they sat on the frame edges).
   The worlds lane may want the same fix in `build_hermitage.py`'s own cameras (handoff note in the PR, not edited here).
2. **Lens differs from the cards** on 7 shots (the set used what framed the set; the cards were written first):
   S02 85 to 46, S05 50 to 40, S07 50 to 45, S08 100 to 85, S09 50 to 42, S10 50 to 48 (S04, S11, S12 named none).
   `lens_mm` follows the set. For a true close-up S02 wants 85 mm with the camera moved in; decide when the Vyasa
   look is locked.
3. **S07 is one camera, the card wants two.** "Over-the-shoulder two-shot alternating" needs a reverse on Vyasa
   (camera about `(1.9, -1.8, 0.96)` looking at `(-1.4, 0.05, 0.74)`). Left for the next pass, after the timing call
   below, because it changes the cut count.
4. **S09 is not symmetrical yet.** The card asks for a locked symmetrical frame; the set camera sits slightly off
   Ganesha's axis with the fire on the left. Fine for layout; for the S-grade shot, square the camera to his mat.
5. **Brahma sits in the smoke column in S04.** The altar smoke rises through the lotus seat from the S04 angle. Either
   lean the smoke further left in the set, or keep it: smoke through divine light reads well. sai's call.
6. **Dialogue does not fit three shots** (see `dialogue_cues.md`): S04, S06 and S07 are 2-4 s short for the full
   Ganguli lines. The cue sheet uses trimmed lines that fit 72 s.

## Proposed (sai decides; nothing changed yet)

| # | Proposal | Effect |
|---|---|---|
| a | Route: S01 `ai` (establishing wide, driven by our S01 render), the other 11 `3d`. The three 1.5 s painted flashes inside S04 (stars, ocean, war) can be `ai` sky/water plates. | Decision A. |
| b | Keep the 72 s cut with trimmed lines, **or** lengthen S04 to 10 s, S06 to 8 s, S07 to 10 s for the full lines (80 s). | Short 3 is still under 90 s either way. |
| c | Add 4-6 seated disciples as background silhouettes in S03-S05 (Ganguli 422, "surrounded by all the tribes of Munis"). | Canon question 1 in `canon_check.md`. |

## Next steps after sai's calls

Grades and the calls above (task 12), then the colour script ([`colour_script.md`](colour_script.md)) and the locked
looks (task 13) replace the proxies; then voice, Rhubarb and animation (task 14).
