# Next tasks

Snapshot as of 5 December 2026. Ordered by what unblocks the most. Re-write this file when the top block is done.

## Now: finish the teaser as the pipeline proof

The teaser "The Anjalika" (Arjuna vs Karna, 22 shots) is the first scene to go through every stage of
[`WORKFLOW.md`](WORKFLOW.md). Finishing it proves the loop before 24 episodes depend on it.

| # | Task | Who | Blocked by |
|---|---|---|---|
| 1 | Freeze the teaser animatic timing and approve the S/A/B/C grades | sai (about 30 min) | — |
| 2 | Record the 5 Scene 01 "Suryaputra" lines and the teaser lines | sai | — |
| 3 | Lip-sync and release Scene 01 "Suryaputra" as the **first Short** (already rendered) | Claude, then sai posts | 2 |
| 4 | Teaser key frames and colour script (dawn gold, battle haze, darkening sun, cold aftermath) | Claude drafts, sai picks | 1 |
| 5 | Mark each teaser shot `route: 3d` or `route: ai` in `shots.json` | Claude proposes, sai approves | Decision A below |
| 6 | Assemble the 22 shots from the moves library; FX library (arrow streak, sun-fire, lightning, shockwave, dust) | Claude | 1 |
| 7 | Render finals in EEVEE, grade, mix, release the teaser | renderer/editor agents, sai posts | 5, 6, decision B |

## Next: bring the RTX 5090 online

| # | Task | Who | Blocked by |
|---|---|---|---|
| 8 | Run `studio/setup/install_workstation.ps1` on the Alienware and report what fails | Naveen, Claude fixes | Naveen's time |
| 9 | Test local TRELLIS.2 (`run_local.sh`) on one prop | Naveen | 8 |
| 10 | Test image-to-video on 3 teaser C-shots (A03, A09, A22) from our own renders; compare with the 3D version | Naveen + Claude | 8 |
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

- **A. Role of AI video.** Recommended: hybrid. 3D rigs for every hero close-up and action shot; open image-to-video on the 5090 only for wides, crowds, sky and water, always from our own renders. Decide after task 10 shows real results.
- **B. Where finals render.** Recommended: Naveen's RTX 5090 (free, fastest). Alternative: rented cloud GPU, only with sai's go each time.
- **C. Release cadence.** Recommended: Scene 01 as Short 1, the teaser as Short 2, then one S1E01 scene every one to two weeks.

## Gates waiting on sai (tick off on Mondays)

- [ ] Teaser timing freeze and grades (task 1)
- [ ] Voice recordings (task 2)
- [ ] Series plan and S1E01 grades (task 12)
- [ ] Decisions A, B, C
