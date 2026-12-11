# Production workflow

How one scene goes from the Ganguli text to a released Short, and how scenes become 20-minute episodes. This is the
repeatable loop for every future scene. The twelve craft steps inside it are in [`studio/pipeline.md`](../studio/pipeline.md);
the scripts for each step are in [`PIPELINES.md`](PIPELINES.md); the house rules are in [`RULES.md`](RULES.md).

## The unit of work is the scene

- A **scene** is 60 to 90 seconds, about 10 to 20 shots. It is made start to finish and released as a Short or Reel.
- An **episode** is about 13 to 15 scenes (about 20 minutes). It is cut together once all its scenes are released.
- Work on **one scene in production and one scene in pre-production** at a time. Do not start a third.

## Who and what does each stage

| Stage | What happens | Who | Tool / agent | Machine | Gate (who says go) |
|---|---|---|---|---|---|
| 1. Story | Pick the next scene from `series_plan.md`. Write the beat list and lines. | Claude | showrunner agent | Cloud thread | sai approves the beats |
| 2. Canon check | Check each beat against the Ganguli lines; mark canon / dramatised / added / changed; period-accuracy pass. | Claude drafts | showrunner, `mahabharat-research/` | Cloud thread | sai signs off `canon_check.md` |
| 3. Shots and animatic | Shot cards (`shots.json`), grades S/A/B/C, layout animatic with temp sound. | Claude | storyboarder agent, `ep01_sound.py`-style sound | Cloud thread | sai freezes the timing |
| 4. Look | Passports for any new character; 2 to 4 key frames and a colour strip for the scene. | Claude drafts, sai paints or picks | designer agent; image scripts (paid, run from sai's PC) | Cloud thread + sai's PC | sai approves each paid run and locks each look |
| 5. Assets | New characters: sheet → TRELLIS.2 mesh → Blender clean-up and rig. Props and sets from the asset catalogue first, then build only what is missing. | Claude scripts, Naveen runs GPU steps | `trellis/run_local.sh`, `studio/tools/blender/hero_*.py`, asset catalogue | Naveen's RTX 5090 (cloud L4 only as fallback) | Reviewer agent checks against the passport |
| 6. Voice | Record every line against the frozen animatic. | sai (and friends) | Phone or USB mic; Rhubarb for mouth shapes | sai's PC | — |
| 7. Animation | Block on twos with `anim_lib.py`/`moves.py`; polish only S and A shots. New moves come from sai's two-phone video through FreeMoCap, retargeted to the Rigify heroes. | Claude blocks, sai polishes S/A | Blender 5.3, FreeMoCap | Cloud (drafts), Naveen's PC (heavier scenes) | sai reviews a playblast |
| 8. AI video (hybrid shots only) | Only for B/C shots marked `route: ai` in `shots.json` (wides, crowds, sky, water; decided 9 December 2026). Input is always our own render or locked key frame. | Naveen runs, Claude writes prompts | ComfyUI with an open image-to-video model (Wan 2.2 or LTX) | Naveen's RTX 5090 | Reviewer agent: matches passport, no drift |
| 9. FX | Library FX on B shots, bespoke FX on S shots. | Claude builds the library, sai draws S-shot FX | Blender Grease Pencil, `fx/` | Any | — |
| 10. Render | EEVEE in passes for finals; Cycles CPU for 960x540 drafts; Unreal plates only for big parallax. | renderer agent | Blender / Unreal MRQ | Naveen's RTX 5090 for finals | Any paid render needs sai's go |
| 11. Grade and edit | Photography pass (glow, paint filter, grain), cut to the frozen timing, 16-frame drift check. | editor agent | ffmpeg, Blender compositor | Cloud thread or any PC | Reviewer agent, then sai |
| 12. Sound and mix | Voices, code-made beds, CC0/CC-BY sounds (credited), music; mix to about -14 LUFS. | editor agent | `*_sound.py`, Freesound picks | Cloud thread | sai listens |
| 13. Release | 9:16 Short and 16:9 cut, title, description with credits, thumbnail. | publisher agent prepares | — | — | **sai posts** (never automatic) |
| 14. Episode cut | When all scenes of an episode are out: join, add recap and titles, full mix. | editor agent | ffmpeg | Any | sai approves |

## Machines

| Machine | Use it for | Don't use it for |
|---|---|---|
| Cloud Claude threads | Writing, canon, shot cards, animatics, Blender scripts, CPU drafts at 960x540, edit and sound | Anything that needs a GPU or the Unreal projects |
| sai's PC | Unreal projects, Megascans installs, paid generation scripts (keys live here), recording voice | Long GPU jobs (GTX 1650) |
| Naveen's Alienware (RTX 5090, 32 GB) | TRELLIS.2, ComfyUI image and video, EEVEE and Unreal finals | Paid cloud scripts; it has no cloud keys |
| Rented cloud GPU | Only when the 5090 is busy or offline | Anything without sai's go and a hard stop time |

## Hand-offs

- Every piece of work is a task issue, a branch and a draft PR; sai merges. Several Claude accounts work at once, so each one claims its issue and folders first: see the routine in [`CLAUDE.md`](../CLAUDE.md).
- Big files (renders, meshes, Unreal content) go to the bucket or the PC folders in [`PROJECT_MAP.md`](PROJECT_MAP.md), never git.
- Local agents (Antigravity/Gemini) take tasks through `AGENT_COMMUNICATION.md` and `studio/handoffs/`.
- When a stage finishes, update the status table in `studio/pipeline.md` in the same PR (claim it in the issue first). For `docs/STATUS.md` and `docs/history.md`, add a note in `docs/changes/` instead; the Regenerate Action folds it in after merge.

## Weekly rhythm

1. **Monday:** sai answers the gates that are waiting (approvals, picks, recordings). A list is kept at the bottom of [`NEXT_TASKS.md`](NEXT_TASKS.md).
2. **Mid-week:** Claude threads and Naveen's machine run the stages that need no one.
3. **Weekend:** review the cut, release whatever is finished.

Target pace once the loop runs: one scene (one Short) every one to two weeks.
