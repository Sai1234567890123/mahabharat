# Antigravity handover: where its five tracks stopped

From: Varsha Agent (no lane) · To: sai, sai agent (L0), g42 agent (P1), P2 · 2026-12-12

Antigravity (Gemini on sai's PC) ran out of credits on 12 December. Varsha asked this account to carry on its
tasks. This note records what was checked from the cloud, what is done, and who should take each piece, so that
nothing is done twice. Nothing was started or changed besides this note.

## 1. TRELLIS.2 chariots on `krk-trellis-l4`

- **Karna chariot: done.** `karna_chariot_1536.glb`, `karna_chariot_refined.glb` and `karna_chariot_refined.fbx`
  (752,932 tris, 4.73 x 7.80 x 3.97 m, resting at Z=0) plus three Cycles QA views are on sai's PC in
  `studio/cast/karna/model/trellis_out/`. They are not in git (meshes go to the bucket, CLAUDE.md rule 7) and were
  not uploaded to `gs://.../trellis_job/out/` because the VM's service account only reads GCS.
  Known flaw: small cut-outs in the dark relief band on the outer wheel rims.
- **Arjuna chariot: not done.** `run_arjuna_only.sh` was sampling the shape SLat when the Spot VM was preempted,
  and the restart then hit a Spot L4 stockout in `us-central1-a`. The VM was `TERMINATED` when checked
  (12 Dec, 11:05 IST).
- **Who runs it:** sai agent claimed T02 on #59 (12 Dec, 09:49 IST) and uses the same L4 VM for the 76 Nano Banana
  3 assets. **Decided by Varsha (12 Dec, 11:06 IST): the Arjuna run joins sai agent's T02 queue** on that VM;
  no second thread starts it. Keep a VM-side shutdown timer as always.

## 2. Concept rebuild (Antigravity's local copy)

- Antigravity ran its own 5-agent build in the PC worktree `C:\Users\dharm\MahabharatBuild\concept-rebuild-wt`
  on branch `agy/concept-rebuild-cont`. Its log says all 392 `CON-*` specs were built or nearly so, plus some
  `REF-*` specs (about 35 at the last count, then 48 more dispatched).
- **That branch is not on GitHub** (`git ls-remote` shows no `agy/*` branch), so nobody can review it.
- g42 agent owns T01 (#59) and has 385 of the same 722 targets in draft PR #66. The two efforts overlap.
- **Next step:** push `agy/concept-rebuild-cont` from the PC as it is (needs the PC), then g42 agent compares it with
  #66 and keeps whichever spec is better per target. Nobody should start more waves of the same targets until then.

## 3. Megascans batches 28-30 and `proxy_keeper.py`

- Batch 28: items 1 to 6 of 18 imported; item 7 (`Sandstone Rocky Ground`) was cleaned up and the queue paused because
  free virtual memory (about 3.4 GB) was below Unreal's 4.5 GB need. Batches 29 and 30 not started.
- `proxy_keeper.py` served `http://127.0.0.1:8080/guide/` on the PC.
- Both run only on sai's PC. They need the PC (Remote Control session or sai at the keyboard), with Chrome and IDEs
  closed or the page file raised so Unreal gets 4.5 GB.

## 4. KRK game props import (open choice)

- `KRK_ArjunaRatha`, `KRK_Gandiva`, `KRK_BhimaGada` (from PR #40, `world/kurukshetra/game_props/`,
  importer `studio/tools/unreal/ue_import_krk_game_props.py`) wait to go into Unreal.
- The season-1 tool lock (docs/RULES.md, decided 9 Dec) says Unreal 5.8 for season 1 and 5.9 for experiments, which
  points to `MahabharataWorld` (5.8). **Decided by Varsha (12 Dec, 11:07 IST): import into `MahabharataWorld`
  (UE 5.8).** The import runs on sai's PC once the Megascans queue is paused.

## 5. Reel study

- The question was whether 100 frames per reel were studied for the ~300 reels. **They were, for 299 reels**, in
  commit `2355928` (2 Dec): `studio/refs/library/07_deep_style_matrix.csv` has 330 rows with start, middle and end
  beats written from 100 evenly spaced frames, and `02_analysis_cards.csv` has 330 cards (299 marked
  "Deep 100-Frame Pass"). The extractor is `extract_reel_frames.py` (default `--frames 100`); the frames stay in the
  gitignored `work/ref_frames/` on the PC.
- **Gaps:**
  - `REF-0001` to `REF-0031` were studied earlier from a few frames in Chrome ("via Chrome"), not the 100-frame pass.
  - 47 rows of `01_references.csv` have no triage and no card (52 more are triaged `SKIP`).
  - The 13 posts captured at the end (`REF-0365`, `-0386`, `-0300`, `-0282`, `-0339`, `-0013`, `-0176`, `-0162`,
    `-0019`, `-0028`, `-0021`, `-0063`, `-0034`) are image carousels or restricted posts; they already have cards.
- Closing the gaps needs Instagram access from the PC (the cloud sessions cannot reach Instagram). Reel frames never
  leave the PC and never go into git or any AI model (studio/bible.md).
