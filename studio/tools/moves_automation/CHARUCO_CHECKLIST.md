# ChArUco and filming checklist: the 10 battle moves

For sai's two-phone shoot in [`docs/NEXT_TASKS.md`](../../../docs/NEXT_TASKS.md) ("film the 10 battle moves"). Two phones about 90 degrees apart, 60 fps, landscape, one ChArUco calibration clip, one clap per take. Tick the boxes as you go. The numbers marked *our rule* are this pipeline's own limits, not FreeMoCap's.

What this list does not know for sure: the exact board FreeMoCap expects in the version you install. **Print the board image that ships with your FreeMoCap version, and type the size you measure into FreeMoCap.** Don't use a board from anywhere else.

## 1. The board (the day before)

- [ ] Get the ChArUco board image from the FreeMoCap docs or app for the version you installed. Write down its name (rows x columns of squares) here: `__________`.
- [ ] Print it at 100 % scale ("actual size", no "fit to page") on the largest sheet you can (A3 or two A4 sheets is better than one A4; at 3 m away a small board is hard to see).
- [ ] Glue it flat to stiff card or a cardboard box. A curled or wavy board ruins the calibration.
- [ ] Measure one black square edge with a ruler, in millimetres: `______ mm`. Measure three squares and divide by three. Type this number into FreeMoCap's charuco square size field.
- [ ] Matte paper if you can. Shine on glossy paper hides squares.

## 2. Phones and room (before the first move)

- [ ] Both phones in landscape, **60 fps locked** (not "auto", not slow-motion). Same resolution on both (1080p is enough).
- [ ] Turn off any "auto frame rate", "action mode", stabilisation and HDR video. Stabilisation moves the image and breaks the calibration.
- [ ] Lock focus and exposure on each phone (long-press on the screen until it says AE/AF lock) on the spot where you will stand.
- [ ] Phone A: front three-quarter. Phone B: your side. About 90 degrees apart, both about 3 m away, lens at about chest height (1.2 to 1.4 m). Tripods or books, never handheld.
- [ ] Whole body in frame in both, with a hand's width above the head when your arms are raised (the bow salute, the "wait" palm) and the feet never cut off when you kneel or jump.
- [ ] Mark your standing spot on the floor with tape, so every take starts in the same place.
- [ ] Even light from the front and sides; no window right behind you (silhouettes lose the hands). Plain wall behind you if possible.
- [ ] Fitted clothes, sleeves above the wrist, no loose dupatta or shawl over the hands. Bare feet or flat shoes.
- [ ] The "bow" is a broom or stick held in your **left** hand; you draw with your **right** (the archer convention in `moves.py`). If you film it the other way round, write "mirrored" in the take log and the pipeline flips it.
- [ ] For move 7 (jump down from a step): a stable step about 20 to 30 cm high, inside both frames.
- [ ] Neither phone moves after this point. If one is bumped, film a new calibration clip.

## 3. Calibration clip (once, before move 1, both phones recording)

- [ ] Start both phones, clap once where both can see your hands, then hold the board up.
- [ ] Move the board slowly through the whole space where you will act: high, low, left, right, near, far, and tilted toward each phone. About 30 to 60 seconds.
- [ ] Both phones must see the board **at the same time** for much of the clip (that is what ties the two cameras together).
- [ ] No fast moves (motion blur hides the corners). Fingers off the black-and-white squares.
- [ ] Stop both phones. Name the files `calib_A.mp4`, `calib_B.mp4`.

## 4. Each take (moves 1 to 10, two or three takes each)

- [ ] Start phone A, then phone B.
- [ ] Stand on the tape mark. **One sharp clap**, hands in front of your chest, where both phones see it.
- [ ] Wait one breath, stand still (this still moment is where the pipeline starts the move).
- [ ] Perform the move at the pace in the table below. Hold the end pose for one more breath.
- [ ] Stop both phones. Fill the take log row (section 6) straight away.

## 5. Checks after the shoot (Claude runs these; sai can glance at the numbers)

| Check | Good | Redo if | Where it shows |
|---|---|---|---|
| Both clips 60 fps and constant frame rate | 60.00 fps, same on both | any 59.94/variable, or a 30 fps clip | `ffprobe` per clip |
| Sync clap found | `sync.clap_s` set in the report (it stays empty when a `take.json` sets the start by hand), and each phone's offset found with confidence over 0.6 *our rule* | no clap found, or a phone's confidence under 0.6 | report `sync`, `cameras.offsets` (`freemocap_io.camera_offsets`) |
| Cameras in sync after trimming (or FreeMoCap's audio sync) | every `offset_frames` 0 +- 1 | more than 1 frame: trim with the report's `cameras.ffmpeg_trim` lines, then re-run FreeMoCap | report `cameras` (only when FreeMoCap wrote its 2-D file) |
| Calibration reprojection error (FreeMoCap prints it) | under 1 px *our rule* | over 3 px *our rule* (1 to 3 px: usable, check the bone lengths) | FreeMoCap calibration log |
| Board square size in 3-D matches the ruler | within 2 % *our rule* | over 5 % | spot check in the FreeMoCap 3-D view |
| Body tracked in both views | `clean.gap_pct` under 5 % *our rule* | over 15 %, or any entry in `clean.long_gaps` (a gap over 0.2 s, which also makes the status `warn`) | report `clean.gap_pct`, `clean.long_gaps` |
| Rigid bones stay rigid | upper arm, forearm, thigh, shin length varies under 5 % | over 10 % | report `bone_length_cv_pct` |
| Feet planted where they should be | `slide_max_cm_before` under 2 cm | over 5 cm (a camera moved, or bad sync) | report `feet` |
| The move itself | `status` is `pass` (all checks pass) | `fail`, or a `warn` you don't like: look at which check failed | report `status`, `checks` (one line per move in `session_report.md`) |

The acceptance checks for each move (in `moves_map.py`) include, for example: draw hand within 12 cm of the cheek at the hold of move 2, a hold of at least 1.5 s, bow arm straight (elbow at least 155 degrees) and pointing at the target, a knee on the floor at the end of move 5.

## 6. Take log

Copy this table into a `takes.md` next to the clips. One row per take; mark the take to keep. Times are seconds from the start of the synced recording, as FreeMoCap plays it back (the same clock `take.json` uses).

| Move | Folder | Teaser shots | Pace to perform | Take | Clap at (s) | Move starts (s) | Move ends (s) | Whole body in both? | Bow in left hand? | Notes | Keep |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Bow salute | `move01_salute` | A03 | 3 to 4 s: bow to forehead, then look up and to your left |  |  |  |  |  |  |  |  |
| 2 Full draw, hold 2 s, release | `move02_full_draw` | A04, A07, A19 | about 5 s: draw by 1.5 s, hold 2 s, release, hold the follow-through |  |  |  |  |  |  |  |  |
| 3 Fast volley x3 | `move03_volley` | A06, A07 | 4 to 5 s: draw, release, reach back, three times |  |  |  |  |  |  |  |  |
| 4 Slow draw to the ear | `move04_ear_draw` | A10, A11 | 5 s: slow heavy draw (2 s), hold, release |  |  |  |  |  |  |  |  |
| 5 Hit on the head, to one knee | `move05_head_hit_kneel` | A14 | 2 to 3 s: head snaps back, half step, right knee down |  |  |  |  |  |  |  |  |
| 6 Rise, hair back, bow up | `move06_rise_hair_bow` | A15 | 3 s: start on one knee, right hand through the hair, bow up |  |  |  |  |  |  |  |  |
| 7 Jump down, heave the wheel | `move07_jump_wheel_heave` | A16 | 4 s: from the step, land, grab low, heave up |  |  |  |  |  |  |  |  |
| 8 Open palm "wait" | `move08_wait_palm` | A17 | 3 s: right palm up and forward, bow low in the left |  |  |  |  |  |  |  |  |
| 9 Charioteer: reins, flick, lean, stamp | `move09_charioteer_reins` | A05, A13 | 4 s: both hands forward, flick, lean, right foot stamps |  |  |  |  |  |  |  |  |
| 10 Lower the bow, stand still | `move10_lower_bow` | A20, A22 | 4 to 5 s: slow lowering (2 s), then still |  |  |  |  |  |  |  |  |

## 7. Folders on the PC

One folder per move, named as in the table (only `move01_salute/` is spelled out in NEXT_TASKS; the others follow it, and the pipeline also accepts any folder starting with `move02`, `move03`...). Inside each: the two phone clips of the take you keep (`A.mp4`, `B.mp4`), and after FreeMoCap has run, its session output (`output_data/mediapipe_body_3d_xyz.npy`; the retarget looks for it anywhere inside the move folder, so FreeMoCap's own session subfolder is fine). Keep only the session of the take you keep in each move folder: if there are several, the retarget takes the first one in name order. The calibration clips go in a `calibration/` folder next to them. If you want to fix the start or end of a take by hand, add a `take.json` in the move folder: `{"start_s": 1.2, "end_s": 6.0, "mirror": false, "notes": "take 2"}`.
