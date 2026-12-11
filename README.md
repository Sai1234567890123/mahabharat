# Mahabharat

An animated retelling of the Mahabharata, told in story order from Vyasa dictating the epic to Ganesha through Gandhari's curse on Krishna. Source text is the public-domain Ganguli translation. The look is painted, stylised 3D with hand-drawn 2D effects (in the direction of *Baahubali: The Eternal War*, *Arcane* and *Ne Zha 2*), animated by hand in Blender and lit with Unreal Engine plates. Characters follow sai's own concept paintings and are original designs: no real-actor likeness, no gore.

The series may be monetised, so every outside asset must allow commercial use. The first piece is a 90-second Arjuna vs Karna duel ("The Anjalika"). It ships as the series teaser and returns inside episode 21. The first episode proper is S1E01 "The Scribe".

## Where things are

| Folder | What it is | Status |
|---|---|---|
| [`studio/`](studio/README.md) | The production: bible, series plan, 12-step pipeline, 162 character passports and the hero rigs, all 24 episode specs plus the teaser, the India asset pack, FX, tools. | **Live** |
| [`world/`](world/README.md) | Environments built in code: the Kurukshetra battlefield kit and hero models, the Vedic hermitage set, the cities (Dwaraka, Indraprastha, Vrindavan), the forest ruins, the asset showcase, and first builds of the six unbuilt worlds. | **Live** |
| [`mahabharat-research/`](mahabharat-research/README.md) | The 18 parvas as text, a chapter/scene database, annotations and an offline reader. | **Live** (canon source) |
| [`tools/`](tools/) | Repo-wide scripts: the production hub (QA suites, dashboard, progress sheet), the asset-catalogue fetchers, the master asset register and the REA QA checker. | **Live** |
| [`.claude/agents/`](.claude/agents/) | The seven crew roles (showrunner, designer, storyboarder, reviewer, renderer, editor, publisher). | **Live** |
| [`preproduction/`](preproduction/README.md) | The October 2026 pilot "The First Conch": treatment, style bible, characters, concept art, the agent hand-off bus. | Reference. Parts are still read by the crew (`02-style-bible.md`, `03-characters.md`) |
| [`trailer-analysis/`](trailer-analysis/README.md) | Shot-by-shot study of a trailer and the build plan that followed. Timing study only. | Reference |
| [`docs/`](docs/README.md) | Repo map, history, conventions, asset-catalogue guide, open clean-up items. | **Start here** to find anything |
| [`archive/`](archive/README.md) | Finished or abandoned experiments, kept for history: the AI-video trailer pilot and a second studio cut. | Archived |
| [`AGENT_COMMUNICATION.md`](AGENT_COMMUNICATION.md) | Historic blackboard between two agents in October 2026. | Historic |

## Start here

- **New to the project:** read [`docs/OVERVIEW.md`](docs/OVERVIEW.md) for the whole picture in one page, then [`studio/bible.md`](studio/bible.md) (the laws and the look), then [`studio/pipeline.md`](studio/pipeline.md) (the twelve steps and where each episode stands), then [`studio/series_plan.md`](studio/series_plan.md).
- **Looking for a file:** [`docs/repo-map.md`](docs/repo-map.md) lists every folder in the repo and what is in it. [`docs/PROJECT_MAP.md`](docs/PROJECT_MAP.md) covers the other places the project lives: sai's PC, OneDrive, the cloud bucket and the Unreal projects.
- **How a thing is made** (episodes, worlds, models, assets, renders): [`docs/PIPELINES.md`](docs/PIPELINES.md). **What is done and what is next:** [`docs/STATUS.md`](docs/STATUS.md).
- **Working on a character:** `studio/cast/<name>/passport.md` is the locked descriptor; the rig is under `studio/cast/<name>/model/rig/`.
- **Working on assets (scans, sounds, animation clips):** [`docs/asset-catalogue.md`](docs/asset-catalogue.md).
- **Setting up a machine:** [`studio/setup/README.md`](studio/setup/README.md) (cloud container, sai's PC, GPU workstation).

## House rules

These apply to every contributor, human or agent. The full lists are in [`docs/RULES.md`](docs/RULES.md) and [`docs/conventions.md`](docs/conventions.md).

1. Nothing paid happens without sai's own go that names the command, the folder and the cost.
2. Never give film or TV frames, or other artists' work, to any model. Only sai's own paintings and our own sheets, renders and models go to AI tools.
3. No real-actor likeness. No gore.
4. Locked looks are not regenerated (Karna, Arjuna, Krishna and the crownless Arjuna sheets).
5. Every third-party asset must be licensed for commercial use (CC0, CC-BY, or the free-use terms of Fab, Mixamo and Epic). Credits are tracked in [`studio/refs/asset-catalogue/CREDITS.md`](studio/refs/asset-catalogue/CREDITS.md).

## Big files

The repository is about 3 GB. Most of it is `.blend` rigs, TRELLIS `.glb` models and pilot renders. Large new assets (raw scans, sound packs, renders) go to the cloud bucket, not git; see [`docs/asset-catalogue.md`](docs/asset-catalogue.md) and [`docs/conventions.md`](docs/conventions.md).
