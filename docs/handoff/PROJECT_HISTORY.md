# Project history, October to 13 December 2026

A dated review of the Mahabharata animated series project for new Claude accounts that only see this repo.
Written 13 Dec 2026 from the docs in `docs/handoff/`, `docs/`, the merge log of `main` and the GitHub PR list.
PR numbers are GitHub pull requests. Items marked "(unverified)" could not be checked against a commit or PR.
Read [`HANDOFF_2026-12-13.md`](HANDOFF_2026-12-13.md) and [`PICKUP_GUIDE.md`](PICKUP_GUIDE.md) next.

## Where the project stands today

The series is a hand-animated 3D Mahabharata in story order: 24 episodes over 7 seasons, about 20 minutes each.
The first proof piece is a 90-second Arjuna vs Karna teaser. Its canon and layout animatic are done, and it has
66 key frames, an FX layout pass and four hero rigs (Arjuna, Karna, Krishna, Shalya). Voices, final animation and the
grade are not started. All 24 episodes have draft specs and 162 cast passports exist, but sai has not yet reviewed the
series plan. Worlds exist in Blender and Unreal 5.8 for Kurukshetra, Hastinapur (pieces), the Vedic hermitage,
Dwaraka, Indraprastha and Vrindavan, and Kurukshetra and Hastinapur are now dressed with TRELLIS.2 props (PR #77).
A free asset library (Megascans, Sketchfab, Freesound, Mixamo and more) is in a cloud bucket. The Megascans import is
at batch 29 of 43. The concept rebuild has a spec for every one of its 722 targets once PR #74 merges. Five Claude
lanes work in parallel through GitHub issues #54, #59 and #60. On 13 Dec sai's main Claude account ended and
everything was backed up into the repo (PR #79). Cloud work is moving from an old GCP account to a new one.

## Timeline

### October 2026: AI trailer and the pilot "The First Conch"

- **Early Oct (unverified exact dates).** First plan: a photoreal trailer made with AI video. Shot analysis of a
  reference trailer, 170 Veo prompts and 170 black-and-white manga keyframes made with Gemini image models and graded
  by a Gemini evaluator, plus a web studio to compare them. Now in `archive/ai-trailer-2026-10/`.
- **9-10 Oct, PR #1.** Pilot "The First Conch" preproduction in `preproduction/`: treatment, style bible, characters,
  18 shots (about 84 s, 4 acts, Bhishma Parva conches to the Vishvarupa), procedural Blender concept art with control
  passes, painted takes, Veo clips, an animatic and vertical Shorts. `data/shots.json` is the single source of truth.
- **10 Oct, PR #2.** Canon source: the full Ganguli translation split into 18 parvas, with a database, annotations
  and a reader, in `mahabharat-research/`.
- **10 Oct.** Veo image-to-video pipeline and paint-over refinements merged with PR #1's branch. Seven later commits
  for a vertical Short stayed on branch `claude/project-thread-0l2fba` (not merged).
- **12 Oct, PR #3.** REA QA checks (`tools/rea_qa.py`). The first run found a broken gallery and fake evaluator scores.
- **13 Oct.** Cloud rule set by sai: stop the L4 GPU VM whenever it is not generating 3D models.
- **14 Oct, PR #4.** Krishna design lock: approved reference sheets and the TRELLIS rebuild kit
  (`preproduction/krishna-rebuild-kit/`). Krishna is blue.
- **October (unverified).** Hastinapur palace and TRELLIS hero pieces built and assembled in Unreal
  (`/Game/Hastinapur`). On 1 Nov sai said Hastinapur was done and asked for the next world with the same method.

### November 2026, first half: Kurukshetra and first 3D tests

- **1 Nov.** Kurukshetra battlefield started (bible priority 1), using `world/ASSEMBLY_METHOD.md`.
- **13 Nov.** Old cloud allowance ran out. A move to Azure for Students was planned, then dropped the next day.
- **13-14 Nov.** 25 Kurukshetra hero models scripted in Blender (chariots, soldiers, elephants, horses, props) in
  `world/kurukshetra/hero/`. Imported into Unreal 5.8 on sai's PC: `L_Kurukshetra` with 49,551 instances.
- **14-15 Nov.** GPU work moved to a newer GCP account. First TRELLIS.2 runs on an L4 VM: 8 hero models.
  Setup fixes are in `memory/trellis-vm-setup-gotchas.md`.
- **15 Nov, PR #5.** Kurukshetra world merged: kit, army layout, Unreal assembly script, Blender hero models.
- **15 Nov, PR #6.** Arjuna vs Karna 90-second battle plan, passports and animatic.

### November 2026, second half: hand-animated 3D studio

- **16 Nov.** AI video dropped after four Veo tests. Veo could not be directed (it shrank a seven-arrow fan to one
  arrow and lifted a stuck wheel). The studio became a hand-animated 3D pipeline in `studio/`.
- **17 Nov.** Look decided: painted oil surfaces on stylised 3D, sacred-geometry divine weapons, ink contours, flat 2D
  anime FX. Gates 1 to 4 done the same day: concept look, Karna model sheets, Karna TRELLIS.2 model at 1536 with a
  Rigify rig, and the A06 volley proof shot.
- **20 Nov.** A GPU run overran because the stop timer lived on sai's PC, which went to sleep. New rule: every GPU
  run sets a VM-side shutdown deadline.
- **22 Nov.** Series-look Arjuna built at 1536 with TRELLIS.2 and rigged (up to `arjuna_hero_v4`).
- **25-26 Nov.** GCP flagged the account under its Acceptable Use Policy (AUP). The flag was cleared on 26 Nov.
- **26 Nov, PRs #7 to #12.** Concept-art look, character sheets and 3D layout of all 22 teaser shots (#7). Old-look
  Arjuna 1536 run scripts (#8). Twelve-step studio pipeline and EP01 canon check (#9, `studio/pipeline.md`). Series
  plan in story order, tech stack and S1E01 canon check (#10). Shalya v1, Ganesha's tusk, Shakuntala lines (#11).
  Temp-sound teaser animatic, canon sign-offs and the S1E01 sc01 shot plan (#12).
- **26 Nov, PRs #13 to #16.** Instagram reference library: CSV templates, ingestor, all 189 saved reels logged.
- **27 Nov.** Unreal 5.9 Preview installed next to 5.8. A misty forest ruins level was built in a 5.9 copy of the
  project (5.9 was later uninstalled to free disk). sai gave PC threads full permission to act on his PC.
- **28 Nov, PRs #17 to #22.** Hastinapur TRELLIS white horse (#18). Karna's chariot with a TRELLIS horse team, gallop
  rig, reins, Karna v4 and Shalya aboard (#19). Reference batch 1 and production asset DB (#17, #20). S1E01 sc01 Vedic
  hermitage set in `world/hermitage/` (#21). Triage of 229 pending reels (#22).
- **29-30 Nov.** Free asset catalogue: link lists for all 18 parvas, Option B chosen by sai. Megascans install script
  v2.1 working on sai's PC; batch 1 started 30 Nov.

### December 2026, week 1: assets, reorganisation, workflow

- **1 Dec, PR #25.** Naveen's RTX 5090 workstation joined. Windows setup script and local TRELLIS.2 runner added.
  Rule: that PC gets no cloud keys and nobody touches it without his go.
- **3 Dec.** Megascans batch 1 done and verified (50 assets). sai runs later batches himself.
- **4 Dec, PRs #23, #24.** Reel stage 2 analysis. Asset catalogue link lists and polite page saver.
- **5 Dec, PRs #26 to #28.** Sketchfab picks and credits (#26). Repo reorganisation: October trailer and
  `studio-cut-b/` moved to `archive/`, new docs set (#27). Project map, pipelines, status, rules, and the Dwaraka,
  Indraprastha, Vrindavan city builds, forest and showcase code brought into `world/` (#28). The city builds
  themselves were made in late November (unverified exact date).
- **5 Dec.** Animation pipeline research report (anime, donghua, Hollywood, India, tools, mocap licences).
- **7 Dec, PR #29.** `docs/WORKFLOW.md` (scene = unit, 14 stages) and `docs/NEXT_TASKS.md`.

### December 2026, week 2: decisions, key frames, research, lanes

- **9 Dec, PR #30. Season-1 decisions A to E** (sai: "go with your picks"):
  A. AI video only for wides, crowds, sky and water, driven by our own renders; hero shots stay 3D (teaser shots
  A02, A08, A21 route to AI). B. Finals render on Naveen's 5090. C. Keep pace; prove the loop with the teaser first.
  D. No paid tools; motion from free FreeMoCap using sai's phone video. E. Blender 5.3 and Unreal 5.8 locked for
  season 1 (5.9 only for experiments). Also the FX library v1 and the 10-move filming list.
- **9 Dec, PRs #31 to #33.** Nano Banana 3 plus Gemini 4 Neon key-frame loop (#31). Teaser FX layout pass (#32).
  66 Nano Banana 3 key frames over the 22 teaser shots, contact sheets and colour script (#33).
- **10 Dec, PR #34.** TRELLIS.2 resolution test for the 5090. Decision: stay on TRELLIS.2 (max official grid 1536).
- **10 Dec, PR #35.** Nano Banana 3 world concept prompts for 22 worlds and the master asset register.
- **10 Dec.** Master asset sheet page built (about 10,000 assets, over 5,000 with pictures). Its scripts PR #36 was
  closed unmerged by sai; the code stays on branch `asset-sheet-58uc6h`.
- **By 10 Dec.** The Antigravity (Gemini) agent on sai's PC finished the 330-reel style study: style matrix, 392
  concepts and the Master Style Bible in `studio/refs/library/`. Reel frames never go into git.
- **10-11 Dec, PR #37.** Concept rebuild started: cloud Blender builds of 392 concepts plus 330 reels (722 targets),
  each scored for closeness against its original.
- **11 Dec, PRs #38 to #46.** India pack: 282 period assets, six world blockouts (Hastinapur city, Mathura, Panchala,
  hill kingdoms, exile camps, Vishvarupa) and Dwaraka water FX (#38, #43). Game-ready chariot, Gandiva and mace for
  Unreal (#39, #40). Production hub with QA suites, dashboard, FreeMoCap retargeting and the 5090 queue (#41, #45).
  Specs for S1E01 sc02-03 and S1E02 to S7E24, 157 new passports (#42). Concept rebuild waves 2 to 5 (#44, #46).
- **11 Dec, PRs #47 to #65.** One-page overview and repo map (#47). Code guide (#48). **Team workflow: five lanes for
  five Claude accounts** with `lane_guard.py` and PR templates (#49). CI tests and auto-regenerated dashboard (#51).
  Working-on board, issue #54 (#55). AI-video prompts for A02, A08, A21 (#57). Onboarding page, task queue #59 and
  agent messages #60 (#61). Dashboard kept under 3 MB (#62). S1E01 sc01-sc03 layouts (#58, #63, #65). S1E02 sc01
  shot cards (#64). Concept rebuild wave 3 and the NB3 prompt pack (#50).
- **12 Dec, PRs #66 to #73.** Concept rebuild waves 6 to 13, 394 of 722 built (#66). Scorer grid fix (#67). NB3 asset
  prompts batch 2, A101-A200 (#68). Handoff of where Antigravity's five tracks stopped (#69). Import of Antigravity's
  234 specs (#70). NB3 TRELLIS.2 turntable previews (#71). Production pipeline WIP: retopo, textures, rigs, face (#72).
  The 189 never-built ids (#73).
- **12-13 Dec.** TRELLIS.2 batch of 171 NB3 asset images ran overnight on a cloud L4 VM. 169 worked. A048 Mandapa and
  A061 Ruined shrine failed twice and need new images.
- **12 Dec, PRs #75, #76.** 52 more reel specs (#75). Production pipeline stages and Karna chariot refine (#76).

### 13 December 2026: account switch

- **PR #77.** Set dressing: NB3 TRELLIS.2 props on Kurukshetra (246 props) and Hastinapur (48 props) in Unreal 5.8.
- **PR #78.** Hero masters for Arjuna, Krishna, Shalya and bare-chested Arjuna.
- **PR #79.** Backup before the account switch: handoff notes, sanitized memory, repo state, small project files
  (`archive/project-files-2026-12-13/`) and a large-media manifest.
- **Open.** PR #74, concept rebuild waves 15-18 (last 125 reels). Check duplicate REF ids against #75 before merge.
- **Running.** Megascans batch 29 of 43 on sai's PC.

### Character rigs and versions (summary)

| Character | Versions | Where |
|---|---|---|
| Krishna | Design lock 14 Oct (PR #4); hero rig v2; hero master 13 Dec (PR #78) | `studio/cast/krishna/` |
| Arjuna | Gold-armour 1536 prep (PR #8, superseded); series look at 1536, rig up to v4 (22 Nov); "Arjuna v2" hero rig; crownless sheet v4; masters 13 Dec (PR #78) | `studio/cast/arjuna/`, `studio/cast/arjuna_bare/` |
| Karna | Model sheet v2 and TRELLIS.2 take 3 (17 Nov); rig v3; v4 on the chariot (PR #19) | `studio/cast/karna/` |
| Shalya | v1 approved 26 Nov (PR #11), built from the Krishna rig; master 13 Dec (PR #78) | `studio/cast/shalya/` |
| Horses and chariot | 4 rigged TRELLIS horses, gallop rig, reins (PR #19); own chariot design v1 awaits TRELLIS; refine in PR #76 | `studio/cast/`, `world/kurukshetra/game_props/` |

Version numbering across notes is not fully consistent (unverified which file is newest for Arjuna). Check the
latest `.blend` names in `studio/cast/` before using a rig.

## GCP / cloud history

Events only. Amounts, IDs of billing accounts and contacts are kept out of this public repo on purpose.

- **October.** GPU and Gemini work ran on sai's first GCP account. TRELLIS ran on an L4 VM (g2-standard-4). Rule
  from 13 Oct: stop the VM when it is not generating. Org policy blocked service-account keys, so sai ran paid
  scripts from his own PC login.
- **13 Nov.** The first account's allowance was used up. An Azure for Students plan was written, then superseded.
- **14 Nov.** GPU work moved to a newer GCP account (development project). GPU quota had to be raised from 0 by
  Google support, and external IPs had to be allowed on that project.
- **14-17 Nov.** TRELLIS.2 runs on L4 VMs, some on Spot. Spot VMs were reclaimed quickly and us-central1 had L4
  stockouts. VM `krk-trellis-l4` was kept stopped, not deleted.
- **20 Nov.** A run overran because the stop timer was on a sleeping PC. Since then: a VM-side shutdown deadline is
  set before every GPU run.
- **25-26 Nov.** The account got an AUP flag. It was cleared on 26 Nov and the L4 was usable again. Rule: keep image
  generation on the approved development project only, never on other projects.
- **1 Dec.** The old account's default project was reinstated pending compliance fixes (unverified current state).
  Avoid GPU or image jobs there.
- **12 Dec.** sai decided to migrate to a new account. The new account had GPU quota 0, so the 171-model TRELLIS
  batch finished on the old account (VM `krk-trellis-l4-b`, us-west1-a). The VM switched itself off afterwards.
- **13 Dec.** Old account shutdown in progress. TRELLIS disks were saved as images, two small side apps were
  redeployed, and Megascans uploads now go to the new bucket `mahabharat-af5-archive`. One old Megascans bucket is
  left; delete it only after batch 29 finishes and only with sai's go. sai closes the old account himself. No agent
  touches billing.
- **Standing rules.** Nothing paid, no new VM and no deletion of disks, snapshots or buckets without sai's explicit go.
  One VM at a time. Stop any VM when idle. Never write cost, credit or billing details in GitHub.

## What works

- Canon text and database for all 18 parvas (`mahabharat-research/`).
- Series plan, 24 episode specs, 162 passports (drafts for review).
- Teaser: canon lock, layout animatic with temp sound, FX library v1, FX layout pass, 66 key frames, colour script.
- Hero rigs for Arjuna, Karna, Krishna, Shalya; Karna's chariot with rigged horses.
- Kurukshetra and Hastinapur levels in Unreal 5.8, dressed with TRELLIS.2 props; Dwaraka, Indraprastha, Vrindavan
  levels; hermitage set in Blender.
- TRELLIS.2 on a cloud L4 (known setup fixes) and a local runner for the 5090.
- Megascans import loop on sai's PC with pause flag; free assets in the bucket with a credits file.
- Concept rebuild kit with checker and closeness scorer in cloud Blender (CPU Cycles).
- QA hub, CI on PRs, lane guard, QA gate (`tools/studio_hub/qa_gate.py --changed-only`).

## What is unfinished

- Megascans batches 29 to 43, then the last old-account bucket.
- 11 more cleaned TRELLIS models to import, then re-dress and redo Hastinapur close-ups (`run_import_loop.ps1 -Dress`).
- PR #74 review and merge.
- Teaser: timing freeze, voices, final animation, grade (all need sai). sai still has to film the 10 battle moves.
- Arjuna chariot TRELLIS run (needs a GPU VM and sai's go).
- Next 1000 TRELLIS models in batches of 100 (only on sai's go and an account with GPU quota).
- New images for A048 Mandapa and A061 Ruined shrine.
- Hastinapur as a full city, Mathura, Panchala, hill kingdoms, exile camps, Vishvarupa: first blockouts only, not in
  Unreal.
- 5090 setup on Naveen's PC (waits on him). Sharing the Unreal project with Naveen (task T07, sai picks the route).
- Style reference sheet frames (waits on sai zipping a folder; private page only).
- 9 branches with unmerged work and no PR (see `REPO_STATE.md`).

## Known problems

- QA rule bug: `TARGET_CELL = None` / `TARGET_CELL missing` shows as a failure (P4 to fix).
- REF-0054, REF-0076, REF-0218 have no `VISUAL` field.
- The PC session cannot run Unreal (PC permission check), so set dressing must be run by sai by hand.
- sai's laptop (7.5 GB RAM, 4 GB GTX 1650) sleeps on battery and stops long runs; Unreal editor often runs out of RAM.
- The new GCP account had GPU quota 0 on 12 Dec.
- Kurukshetra hero models have flat colours only, no UVs or textures (game props in PR #39/#40 are the exception).
- Cloud Blender: Freestyle and GPU crash headless; use CPU Cycles and post ink lines.
- Branches `hastinapur-asset-images` and `krishna-design-lock` carry `docs/GCP_*` files; review before merging
  anything from them into this public repo.
- The repo is public and still holds 170 film/TV frames in `archive/ai-trailer-2026-10/shots/` (kept for now).
- The Megascans chain script and `hold.flag` logic live only on sai's PC, not in git.

## Where things live

| What | Where |
|---|---|
| Handoff, pickup guide, repo state, memory | `docs/handoff/` |
| Status, next tasks, workflow, overview | `docs/STATUS.md`, `docs/NEXT_TASKS.md`, `docs/WORKFLOW.md`, `docs/OVERVIEW.md` |
| Team lanes | `docs/TEAM_WORKFLOW.md`, `.github/lanes.json`, issues #54, #59, #60 |
| Studio (cast, episodes, FX, tools) | `studio/` (pipeline in `studio/pipeline.md`, bible in `studio/bible.md`) |
| Reel research and style bible | `studio/refs/library/` |
| Concept rebuild | `studio/tools/blender/concept_rebuild/` |
| Worlds | `world/` (kurukshetra, hermitage, cities, forest, showcase, unbuilt_worlds, concepts_nb3, set_dressing) |
| Canon text | `mahabharat-research/` |
| October trailer and old cut | `archive/` |
| Asset bucket (catalogue, renders) | `gs://mahabharat-ue-render-07zg` (old account); new Megascans bucket `mahabharat-af5-archive` |
| sai's PC | `C:\Users\dharm\OneDrive\Desktop\claude projects\` (concept-rebuild-nb3, concept-rebuild-originals, style-reference-local, asset-thumbs); `C:\Users\dharm\MahabharatBuild\` (Unreal project MahabharataWorld, backups, `megascans_state\`); `C:\Users\dharm\krk_build\` (Kurukshetra builds) |
| Naveen's RTX 5090 | His own Windows 11 PC (32 GB GPU, 64 GB RAM). Repo clone planned at `C:\dev`. Runbook `docs/NAVEEN_5090_RUNBOOK.md`. No cloud keys; do not touch without his go. |
| Big media | `docs/handoff/LARGE_MEDIA_README.md` and `LARGE_MEDIA_MANIFEST.csv` |
