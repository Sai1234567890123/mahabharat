# History

How the repo got to its current shape. Dates are 2026. PR numbers are from GitHub; all 25 pull requests are merged.

## Era 1. AI-video trailer pilot (October)

The first plan was a photoreal trailer made with AI video.

- Research and plan: `trailer-analysis/` (shot analysis of a reference trailer, production research, build plan).
- 170 Veo prompts (`PROMPTS.md`), 170 black-and-white manga keyframes made with Gemini image models and graded by a Gemini evaluator, and a web studio to compare them with the reference frames. Now in `archive/ai-trailer-2026-10/`.
- Canon source: the 18 parvas ingested into `mahabharat-research/` (PR #2).
- The 90-second pilot "The First Conch" in `preproduction/` (PR #1): treatment, style bible, characters, 18 shots, concept art, Blender control passes, painted takes, Veo clips, an animatic and vertical Shorts. Two agents (Claude and Antigravity) coordinated through `AGENT_COMMUNICATION.md` and `preproduction/COMMS/`.
- REA QA tooling (PR #3) and the approved Krishna design lock with the TRELLIS rebuild kit (PR #4, `krishna-rebuild-kit/`).

## Era 2. Kurukshetra world and the first 3D tests (November, first half)

- Kurukshetra battlefield kit, army layout, Unreal assembly script and Blender hero battle models (PR #5, `world/kurukshetra/`).
- First TRELLIS.2 runs on a rented L4 GPU for eight hero models. The setup gotchas are recorded in the project notes.

## Era 3. Hand-animated 3D studio (mid to late November)

On 16 Nov the AI-video route was dropped after four Veo tests: the model could not be directed (it shrank a seven-arrow fan to one arrow and lifted a stuck wheel). The studio became a hand-animated 3D pipeline.

- Arjuna vs Karna plan, passports and animatic (PR #6). Concept-art look, character sheets and a 3D layout of all 22 shots (PR #7). The look was decided on 17 Nov: painted oil surfaces on stylised 3D, colossal divine-weapon forms with sacred geometry, ink contours and flat 2D anime effects.
- `studio/`: bible, passports, TRELLIS.2 hero models, Blender rigs and a hand-keyed moves library, the A06 volley proof shot.
- The twelve-step pipeline and the research behind it (PR #9). The series plan in story order, tech stack setup and the S1E01 canon check (PR #10). Shalya, Ganesha's tusk and the Shakuntala lines (PR #11).
- Karna's chariot with a TRELLIS horse team, gallop rig and reins (PR #19, #18).
- The Instagram reference library (PRs #13 to #17, #20, #22, #23): 945 saved reels triaged into `studio/refs/library/` CSV files.
- S1E01 sc01 Vedic hermitage set (PR #21, `world/hermitage/`). GPU workstation setup and a local TRELLIS.2 runner (PR #25).

## Era 4. Free-asset library (late November to December)

A licence-checked library of free assets for all 18 parvas, stored in a cloud bucket (PR #24 and follow-ups): about 2,100 Megascans picked and installed in batches, plus CC0 and CC-BY material from ambientCG, Poly Haven, Sketchfab, Smithsonian, Quaternius, Freesound and Mixamo, and a credits file. See [`asset-catalogue.md`](asset-catalogue.md).

## 5 Dec 2026 reorganisation

The root of the repo held the October trailer experiment next to the live studio. The self-contained October files and `studio-cut-b/` moved to `archive/` (see [`../archive/README.md`](../archive/README.md)), and this documentation set was added. No file was deleted, and the move kept git history.
