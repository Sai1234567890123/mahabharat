# Next tasks

Snapshot as of 9 December 2026 (first written 5 December). Ordered by what unblocks the most. Re-write this file when the top block is done.

## Decided on 9 December 2026

sai approved these picks ("go with your picks"). They hold for season 1 unless sai changes them.

| # | Decision | What it means in practice |
|---|---|---|
| A | **AI video is hybrid, and narrow.** | Open image-to-video (Wan 2.2 + VACE, LTX) only for wides, crowds, sky and water, marked `route: ai` in `shots.json`, and always driven by our own render or locked key frame. Every hero close-up and action shot stays `route: 3d`. |
| B | **Finals render on Naveen's RTX 5090.** | Claude prepares install notes and scripts only. Nobody touches Naveen's PC without his go. Rented GPU only as a fallback with sai's go each time. |
| C | **Keep the current pace.** | Scene 01 is Short 1, the teaser is Short 2. Prove the loop with the teaser, then decide any scope cuts. |
| D | **No paid tools yet.** | No Cascadeur, no Move One. Motion comes from phone video through free FreeMoCap, cleaned up by hand in Blender. |
| E | **Tool lock for season 1.** | Blender 5.3 and Unreal Engine 5.8. Don't open season-1 files in newer versions. Unreal 5.9 stays for experiments only. |

## sai's task now: film the 10 battle moves

Film each move from two phones at once, about 90 degrees apart (one front-three-quarter, one side), 60 fps, landscape,
whole body in frame with a little space above the head. Clap once at the start of every take so the two clips can be
synced, and film one calibration clip of the printed ChArUco board (from the FreeMoCap docs) in front of both phones
before the first move. Use a stick or broom as the bow. Two or three takes each are plenty.

| # | Move | Used in teaser shots |
|---|---|---|
| 1 | Bow salute: touch the bow to the forehead, then look up and to the left | A03 |
| 2 | Full draw to the cheek and hold for 2 s, then release | A04, A07, A19 |
| 3 | Fast volley: draw, release, reach back, draw, release (three in a row) | A06, A07 |
| 4 | Draw to the ear (long, slow, heavy arrow), then release | A10, A11 |
| 5 | Hit on the head: snap the head back, stagger half a step, drop to one knee | A14 |
| 6 | Rise from one knee, push the hair back with one hand, lift the bow again | A15 |
| 7 | Jump down from a step, grab a low "wheel" and heave it up with the whole body | A16 |
| 8 | Raise an open palm to say "wait", bow held low in the other hand | A17 |
| 9 | Charioteer: hold reins in both hands, flick them, lean forward; then press one foot down hard | A05, A13 |
| 10 | Lower the bow slowly after a shot and stand still, no celebration | A20, A22 |

Copy the clips to the PC folder in [`PROJECT_MAP.md`](PROJECT_MAP.md), one folder per move (`move01_salute/`, ...).
Claude then runs FreeMoCap, retargets to the Rigify heroes and adds each clean move to `moves.py`.

## Now: finish the teaser as the pipeline proof

The teaser "The Anjalika" (Arjuna vs Karna, 22 shots) is the first scene to go through every stage of
[`WORKFLOW.md`](WORKFLOW.md). Finishing it proves the loop before 24 episodes depend on it.

| # | Task | Who | Blocked by |
|---|---|---|---|
| 1 | Freeze the teaser animatic timing and approve the S/A/B/C grades | sai (about 30 min) | — |
| 2 | Record the 5 Scene 01 "Suryaputra" lines and the teaser lines | sai | — |
| 3 | Lip-sync and release Scene 01 "Suryaputra" as the **first Short** (already rendered) | Claude, then sai posts | 2 |
| 4 | Teaser key frames and colour script (dawn gold, battle haze, darkening sun, cold aftermath) | Claude drafts, sai picks | 1 |
| 5 | Mark each teaser shot `route: 3d` or `route: ai` in `shots.json`. Proposed 9 Dec: `ai` for A02 (armies wide), A08 (arrow sky plate), A21 (light into the sun); the other 19 `3d` | sai approves | — |
| 6a | FX library (arrow streak, sun-fire, lightning, shockwave, dust, sacred ring, impact cards): first version in [`studio/fx/`](../studio/fx/README.md) with an FX-only draft of A01; and a 90 s FX layout pass of all 22 shots placed in the layout cameras (`teaser_fx.py`) | Claude | — (done 9 Dec) |
| 6b | Assemble the 22 shots from the moves library | Claude | 1, the 10 filmed moves |
| 7 | Render finals in EEVEE on the 5090, grade, mix, release the teaser | renderer/editor agents, sai posts | 5, 6, 5090 online |

## Next: bring the RTX 5090 online

| # | Task | Who | Blocked by |
|---|---|---|---|
| 8 | Run `studio/setup/install_workstation.ps1` on the Alienware and report what fails | Naveen, Claude fixes | Naveen's time |
| 9 | Test local TRELLIS.2 (`run_local.sh`) on one prop | Naveen | 8 |
| 10 | Test image-to-video on the 3 `route: ai` teaser shots (A02, A08, A21) from our own renders; compare with the 3D version | Naveen + Claude | 8 |
| 11 | Benchmark EEVEE on teaser shot A06 | Naveen | 8 |

## Then: S1E01 "The Scribe", scene 1

| # | Task | Who | Blocked by |
|---|---|---|---|
| 12 | Approve the series plan and S1E01 sc01-sc03 grades | sai | — |
| 13 | Lock the looks of Vyasa, Ganesha and Brahma (sheets, then 3D on the 5090, then rigs) | Claude + Naveen | 8 |
| 14 | Hermitage colour script; voice for sc01; animate and release sc01 as Short 3 | everyone | 12, 13 |

## Ongoing, in the background

- Megascans batches 9 to 43 (Antigravity on sai's PC, one at a time).
- Housekeeping from [`cleanup-notes.md`](cleanup-notes.md): stale branches, old rig versions to the bucket, the stopped GPU disk.

## Decisions waiting on sai

None open. A to E were decided on 9 December 2026 (top of this file). Scope cuts get decided after the teaser ships.

## Gates waiting on sai (tick off on Mondays)

- [ ] Teaser timing freeze and grades (task 1)
- [ ] Voice recordings (task 2)
- [ ] Series plan and S1E01 grades (task 12)
- [x] Decisions A to E (9 December 2026)
- [ ] Film the 10 battle moves
