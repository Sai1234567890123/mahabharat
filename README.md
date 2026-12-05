# Mahabharat: an animated series

A long-form animated retelling of the Mahabharata in story order, from Vyasa dictating the epic to Ganesha through to Gandhari's curse. The plan is 24 episodes of about 20 minutes, in 7 seasons. Scenes are released one by one as Shorts and Reels while the full episodes are built. The series may be monetised, so every outside asset must allow commercial use.

The source text is the Ganguli prose translation (1883–1896, public domain). Everything is made with Blender, Unreal Engine 5, procedural scripts, free-licence asset libraries and AI tools for concepts, under the house rules in [docs/RULES.md](docs/RULES.md).

## Start here

| If you want to… | Read |
|---|---|
| Know where everything is: this repo, sai's PC, the cloud bucket, the Unreal projects | [docs/PROJECT_MAP.md](docs/PROJECT_MAP.md) |
| Know how a thing is made: episodes, worlds, models, assets, renders | [docs/PIPELINES.md](docs/PIPELINES.md) |
| Know what is done and what is next | [docs/STATUS.md](docs/STATUS.md) |
| Know the rules every person and agent follows | [docs/RULES.md](docs/RULES.md) |
| Coordinate with the other agent (Claude ↔ Antigravity) | [AGENT_COMMUNICATION.md](AGENT_COMMUNICATION.md) |

## The repo at a glance

| Folder | What it holds |
|---|---|
| [`studio/`](studio/README.md) | The production studio: series plan, 12-step episode pipeline, bible, cast passports, episodes, Blender/Unreal/TRELLIS tools, reference library, asset catalogue. Most current work is here. |
| [`world/`](world/README.md) | Scripts that build the sets and cities: Kurukshetra, the Vedic hermitage, Dwaraka, Indraprastha, Vrindavan, the forest ruins and the asset showcase. |
| [`mahabharat-research/`](mahabharat-research/README.md) | The canon: Ganguli text for all 18 parvas, a chapter/scene/shot database, annotations and an offline reader. |
| [`tools/`](tools/asset_catalogue/README.md) | The asset-catalogue scripts: Megascans batch installer, open-licence fetchers (ambientCG, Poly Haven, Smithsonian, Quaternius, Sketchfab, Freesound) and the credits generator. |
| [`preproduction/`](preproduction/README.md) | The first pilot, "The First Conch" (October 2026): treatment, style bible, 18-shot list, prompt pack, concept art and the Krishna rebuild kit. |
| [`trailer-analysis/`](trailer-analysis/README.md) | Research on how a top-tier animated Indian epic teaser is built, and our build plan from it. |
| [`docs/`](docs/) | Project-wide documentation (this set) and setup notes. |
| [`archive/`](archive/README.md) | Finished or superseded work kept for reference. |
| `index.html`, `shots/`, `manga_sketches/`, `shots_data.js`, `PROMPTS.md` | The pilot-trailer dashboard (open `index.html` in a browser): 170 shots with frames, sketches and Veo prompts. |
| `.claude/agents/` | The seven crew roles: showrunner, designer, storyboarder, reviewer, renderer, editor, publisher. |

Big binary work (Unreal projects, asset libraries, renders) lives outside git. [docs/PROJECT_MAP.md](docs/PROJECT_MAP.md) says where.
