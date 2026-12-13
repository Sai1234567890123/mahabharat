# Local agents: next tasks (27 Nov 2026)

Paste each block into the named agent. Rules that apply to all of them:
- Do not touch Megascans or the Fab forest scene: the "Build misty forest ruins with Fab assets" thread owns those.
- Do not touch the horse / chariot / Karna rig work or PR #19: the "Plan the series in story order" thread owns those.
- Never merge a PR. Open draft PRs against `main` only.
- Stop and report on any 429 / RESOURCE_EXHAUSTED instead of retrying in a loop.

---

## 0. sai, by hand (2 minutes, do this instead of relaunching the Fab agent)

In your normal signed-in browser, open fab.com, check your avatar shows top right (not "Sign in"), then open each pack and press "Add to my library" (free, choose the personal licence):
1. Absorption FX
2. Post-Apocalyptic Factory
3. Advanced Companion Drone System

Deadline: Mon 1 Dec, 8:29 PM IST. Once claimed they stay in your library forever.
Worth having: Absorption FX (Niagara energy-pull effects, useful as a base for astra moments). The factory and the drone don't fit a Mahabharata look, but they are free, so claim them anyway.

---

## 1. Antigravity / Gemini coordinator

```
Housekeeping task, no generation, no paid API calls.

1. PR #17 was merged into branch feat/ig-refs-all-189 AFTER that branch had already
   been merged to main, so REF-0002..0021, S1E01 sc02-03 and the production DB are
   NOT on main. PR #20 has the same problem (its base is feat/ig-refs-all-189).
   Fix: change PR #20's base branch to main (GitHub "Edit" next to the PR title),
   check it still shows the #17 commits plus the new ones, and that it is conflict-free.
   Do not merge it. Report the final file count and whether any binaries (PNG/MP4/blend
   over 5 MB) are in the diff.
2. Never again open a PR whose base is a feature branch that has already merged.
   Always base on main.
3. Stop sending handoffs to "claude" through the Agent Mesh inbox: the cloud Claude
   threads cannot read it. Put handoffs in a file
   studio/handoffs/YYYY-MM-DD_<agent>.md on your PR branch, or ask sai to paste it in
   the project chat.
4. Report back in one short list: what is on main, what is open, what is blocked.
```

---

## 2. Browser agent 2 (Instagram reels): replace the 229-reel batch with a triage pass

```
Do NOT run full analysis on the 229 pending reels. Do a cheap triage instead.

For each pending REF in studio/refs/library/01_references.csv, use only the caption,
account name and the thumbnail (no video download, no model calls on video):
  - tag one of: LOOK (style we want: Baahubali Eternal War / painted stylized 3D),
    STAGING (camera, choreography, action beats), FX (fire, astra, energy, dust),
    STORY (Mahabharata scene we will make), SKIP (off-topic, meme, duplicate)
  - score 1-3 for usefulness to the current scenes: S1E01 "The Scribe" (Vyasa,
    Ganesha, hermitage) and EP01 Arjuna vs Karna.
Write triage_status, tag, score into the CSV. Then fully analyse ONLY the
reels scored 3, at most 20, same card format as REF-0001..0031.
Stop at the first 429 and report how far you got.
Rules: reel frames are study only. Never use them as model input, never commit the
video or frames, and never copy a shot one to one.
Commit the CSV and new cards on a new branch from main, open a draft PR to main.
```

---

## 3. Browser agent 1 (Fab): retarget, after sai has claimed the 3 packs

```
Fab task, read-only research, no purchases, do not touch Megascans.

1. Confirm the 3 limited-time packs (Absorption FX, Post-Apocalyptic Factory, Advanced
   Companion Drone System) now show "Owned" / "In library". If any doesn't, stop and
   tell sai.
2. Search Fab for FREE (price 0, permanent, not Megascans) assets that fit an ancient
   Indian epic in the painted stylized look. Targets, in order:
   a) fire, smoke, embers, dust, energy/beam Niagara FX (astra moments)
   b) stylized foliage: banyan, peepal, palms, kusa grass, lotus pond
   c) ancient Indian / South-Asian temple or village architecture pieces
   d) bows, arrows, quivers, chariot wheels, banners
   Skip anything sci-fi, modern, or with a non-commercial / editorial licence.
3. For each candidate write one row to studio/refs/library/fab_matrix.csv:
   name, url, creator, licence, Unreal/Blender formats, which scene it serves, 1-3 fit.
   Max 25 rows. Do not click "Add to library" on anything; sai decides.
```

---

## Why the reels are being cut down

31 reels gave 93 concepts already, more than the current scenes can use. The remaining
229 would cost a large slice of the shared Gemini quota (the same quota that hit 429
today and that image generation for the heroes also needs) and mostly repeat what
the first batch found. The real gap is not more references; it is the look of our
own renders (see feedback in the thread).
