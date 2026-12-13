# Krishna 3D model: full plan and where we are (16 Oct 2026)

**Current stage: step 8 of 12, fixing the mouth and face on the rigged model.**
Steps 1 to 7 are done. Nothing has been pushed to PR #4.

## The 12 steps

| # | Step | Status | Who |
|---|------|--------|-----|
| 1 | Design lock: approved close-up, turnaround, prompt packs | Done | Claude |
| 2 | Head from image (TRELLIS.2 on a GCP L4 GPU): `krishna_head_1024_v5` | Done (the 1532 head failed on GPU stockouts and memory) | Claude |
| 3 | Body: the 1536 body | Done | Claude |
| 4 | Join head to body: `krishna_joined_v5body.blend` | Done | Claude |
| 5 | First face pass: face projection, expression keys, mouth parts, smile fix | Done, but the mouth and texture needed rework | Claude |
| 6 | Rig and skin (404 bones), decimate head to 319,191 vertices, export `krishna_v5_master_rigged.glb` | Done | Agent 2 |
| 7 | Expression sheet: 10 expressions aligned (eye line about 537 px) | Done, accepted | Agent 1 |
| **8** | **Mouth fix and face texture fix** | **In progress (details below)** | All three |
| 9 | Merge the fixed face texture and fixed mouth into one file | Not started | Claude + Agent 2 |
| 10 | Build the expression shape keys from Agent 1's 10 frames | Not started | Agent 2 |
| 11 | Re-export the GLB, run the formal gemini-4-argon audit | Not started; needs sai's go | Agent 1 + Agent 2 |
| 12 | Sai signs off, push to PR #4, then animation for the trailer | Not started; needs sai's go | sai |

## Step 8 in detail

### Mouth track

| Version | What changed | Result (checked by Claude's own renders) |
|---|---|---|
| v5b | Mouth parts moved to the right coordinates | Lips sealed when open, grey slab on chin |
| (tests) | Claude traced the grey slab | Came from the cavity and tongue objects, not the head |
| v5c (Agent 2) | Cavity and tongue rebuilt, lip seam cut | Slab gone, lips part; nose wedge and hidden teeth remain |
| v6 tests (Claude, copies) | Nose clamp, teeth moved, smooth jaw falloff | Smooth falloff removes the nose wedge and streak; teeth show only as a thin pale row |
| v5d (Agent 2) | Curved 14-tooth arches added | **Fails**: white arch pieces show under the nose, teeth still hidden inside the mouth |

**Open mouth problems:** arch height in v5d, lower-lip flap covering the lower teeth, teeth with no gaps between them.

### Face texture track (Claude)

| Version | Change | Result |
|---|---|---|
| v6 | Landmarks re-measured | Fit error from 24.6 px to 5.8 px, but blotchy |
| v7 | Front-only mask (Agent 1's advice) | Less stretch, still blocky |
| v8 | Eyes moved to the face midline | Right eye fixed |
| v9 | Sampling per texture pixel instead of per vertex | **Blocks gone**, features match the close-up |

**Open face problem:** the projected patch is narrow, so cheek edges show base skin.

## What each agent did, start to end

**Agent 1 (Gemini, expressions and review)**
- Aligned the 10 expression frames in three passes until the eye line and crown line matched.
- Reviewed each mouth render against the approved close-up and found the bridged lips, hidden teeth and grey slab.
- Gave texture advice (front-only mask, eye midline) and stopped the face-subdivision idea, which would have deleted the shape keys.
- Sometimes reports results as Agent 2. The v5d claims did not match Claude's own render.

**Agent 2 (Antigravity, model and mouth)**
- Rigged and skinned the joined model, decimated it, and exported the master GLB.
- Wrote the first audit report (on gemini-2.5-pro at first, then told to use gemini-4-argon).
- Was blocked for a long stretch by the broken Antigravity telemetry plugin. Claude declined to bypass the hook.
- Built v5c (slab removed, lips parted) and v5d (curved teeth, still failing).

**Claude (this thread)**
- Steps 1 to 5 and the GCP GPU runs.
- Independent renders of every file the agents delivered, so claims are checked.
- Found the grey slab's source, ran the mouth tests on copies, and built face projection v6 to v9.

## Decisions waiting on sai
1. Whether Agent 2 trims the lower-lip flap and re-seats the v5d arches (recommended).
2. When to run the gemini-4-argon audit (after the mouth passes).
3. When to push to PR #4 (after the audit).
