# Series plan: Mahabharat as a feature-quality web series

Status: draft for Sai's decisions. Numbers marked (est.) are my estimates, not measured or billed figures. Prices change, so confirm them before committing credits.

Scope assumption: "full feature web series" means episodic releases on the web, each episode built to the quality bar of the pilot (painterly 2D/3D hybrid, canon-faithful), not a single feature film. If you meant one feature-length film, see section 8.

## 1. What exists today

| Asset | State |
|---|---|
| Source and database | All 18 parvas of Ganguli (about 14.4 MB of text), 2,065 chapters, 3,434 scenes, 11,771 paragraph-shots (no scene summaries or character tags yet) |
| Bible and style | Series bible (25 characters from Adi Parva), pilot style bible, 6 hero character designs |
| Pilot "The First Conch" | 18 shots, about 84 s, painted keyframes done, 0 of 8 hero shots pass canon yet |
| Pipeline | Blender blockout scripts, `compose.py`, `paint_over.py` (Nano Banana on Vertex), Gemini QA loop, Veo prompts, Blender and Unreal MCP |
| 3D character proxies | TRELLIS.2 test meshes for Krishna (512 and 1024), L4 VM build notes |
| Motion, edit, sound, voice | Not started |

Honest read: the method is not yet proven. The series must not start until the pilot passes canon and style review (the rule already in `COMMS/VISION_PLAN.md`).

## 2. The production unit

A web-series episode is the unit of cost and schedule. Working assumption: **8 minutes per episode** (est.).

| Quantity | Per episode (est.) | Notes |
|---|---|---|
| Final shots | 120 to 160 | Average 3 to 4 s per shot, with a few long establishing shots |
| Hero shots (top-tier model, human approval) | 15 to 25 | About 15% |
| Generations including rejected takes | 500 to 900 | 3 to 5 takes per shot plus keyframes |
| Human review decisions | 400 to 700 | The main bottleneck, not GPU time |
| Characters at hero detail | 3 to 8 | Others as crowd or mid-ground |

The single biggest risk is human review time. Plan the schedule around review capacity, not compute.

## 3. Season structure (recommended)

Do not plan 100+ episodes at once. Plan seasons, each with a gate.

| Season | Arc | Parvas | Episodes (est.) | Why |
|---|---|---|---|---|
| 0 | Pilot and trailer | Bhishma Parva (Gita moment) | 1 short (about 90 s) | Proves the method; becomes the trailer |
| 1 | The war begins | Bhishma and Drona Parvas, opening of the war | 8 to 10 | Highest-impact material, most spectacle, already researched |
| 2 | Origins | Adi and Sabha Parvas | 10 to 12 | Many characters and episodes of court drama; lower spectacle |
| 3 | Exile and the road to war | Vana, Virata, Udyoga | 10 to 12 | Many self-contained tales (Nala, Savitri) suit anthology episodes |
| 4 | Aftermath | Karna, Shalya, Sauptika, Stri, Shanti onward | 10 to 12 | Tragedy and teaching; Shanti and Anushasana are largely didactic and need a different treatment |

Why not start at the beginning: Adi Parva is character-heavy and low on spectacle, so it would test casting and consistency before the audience sees the showpiece. A web series gets its audience from Season 1's war material. Release order can differ from story order; use a title card or framing device.

Total if everything is made: about 40 to 50 episodes (est.), roughly 6 to 7 hours of finished animation. That is a multi-year project for a small team. Treat Seasons 2 to 4 as options, not commitments.

## 4. Pipeline per episode (from `trailer-analysis/03-build-plan.md`)

1. **Adapt:** pick the episode's source range; write a beat sheet with citations to Ganguli line numbers; build the `must` and `must_not` canon checklists.
2. **Shot list:** structured data in `shots.json` (id, act, duration, characters, camera, lens, palette, FX, status).
3. **Characters and assets:** turnarounds and expression sheets from the bible; LoRAs only on approved sheets; 3D proxy meshes (TRELLIS or Hunyuan3D, cleaned in Blender, auto-rigged with Rigify).
4. **Layout and animatic:** Blender (or Unreal for environments) with cameras and blocking; temp music; lock timing here.
5. **Control passes:** depth, line art, IDs, pose.
6. **Keyframes:** AI paint-over, Gemini QA against the style bible and the canon checklist, human approval of hero shots.
7. **Motion:** Veo first-and-last-frame for slow shots; Wan video-to-video from the animatic for action.
8. **2D FX and impact frames:** Grease Pencil, Krita, procedural yantras and mandalas.
9. **Composite and finish:** Blender compositor or Natron, lens pass, upscale, grade.
10. **Edit, sound, voice:** Resolve or Kdenlive; temp score and voice, then real voices.

## 5. People and what they own

You can run this solo with AI, but it will be slow. Roles to fill, in priority order:

| Role | Why it matters |
|---|---|
| Director and approver (Sai) | Canon, taste, every hero-shot approval |
| Canon and script editor | Keeps adaptations faithful to Ganguli; owns the checklists |
| Art director / painter | Owns the style bible paintings and fixes AI failures by hand |
| Layout artist (Blender/Unreal) | Camera and blocking; Claude Code can script, a person should check |
| Editor and sound | Rhythm and sound carry more of the effect than the paint |
| Voice cast | Final voices must be people; no real actor's likeness or cloned voice without consent |

Claude Code's role: pipeline engineer. It maintains the data, writes Blender and API scripts, runs batches, logs cost, builds review reels. It does not replace review.

## 6. Budget model

Replace the placeholders once real prices and credit amounts are confirmed.

| Cost driver | How to estimate |
|---|---|
| Video generation | final seconds x takes per shot (3 to 5) x price per second. Use cheap tiers for exploration and the top tier only for approved hero shots |
| Images and QA | small relative to video; keep count per episode |
| GPU VM (LoRA training, Wan, TRELLIS) | hours x hourly rate; one L4 is about [removed]/hour (est.); stop VMs when idle |
| Storage | one bucket per stage with lifecycle rules for rejected takes |

Controls: budget alerts at 50%, 75%, 90% of credits; per-episode cost log written by the pipeline; hero shots only on the top tier.

Known today: you have about [removed] of GCP credits and a Veo allowance through your account. That covers a pilot and probably a short first episode, not a season. Seasons will need more funding or a lower generation count.

## 7. Phases and gates

| Phase | Deliverable | Gate to pass |
|---|---|---|
| A. Prove the method | Pilot of 18 shots passing canon and style, 2 hero shots in motion | Sai approves the look; canon review passes 8 of 8 hero shots |
| B. Trailer | Cut from approved pilot shots, with temp score | Trailer is good enough to show people |
| C. Episode 1 | One 8-minute episode, end to end | Measured hours and cost per finished minute |
| D. Season 1 | 8 to 10 episodes at the measured cost | Funding and review capacity confirmed |
| E. Later seasons | As above | Audience and budget justify it |

Do not start D until C gives a real cost and time per finished minute.

## 8. If you want one feature film instead

- Runtime about 90 minutes means roughly 1,500 to 2,000 final shots (est.). At the same per-shot effort, that is 10 to 12 episodes' worth of work in one release.
- A tighter scope helps: one arc (for example the Kurukshetra war's first day) at feature length is more realistic than the whole epic.
- The same gates apply; the pilot and Episode 1 results decide whether the film is feasible.

## 9. Decisions needed from Sai

1. Episode length: 5, 8 or 10 minutes?
2. Which arc is Season 1: the war (recommended) or the origins?
3. Who reviews: only you, or can others help with canon and art direction?
4. Funding beyond the [removed] credits: is there a budget, or is this credit-limited?
5. Release plan: platform, cadence, and whether the trailer goes out first?
6. Language and voice: English only, or also Telugu/Hindi dubs? (changes the voice and sound plan)

## 10. Risks

| Risk | Mitigation |
|---|---|
| Character drift across episodes | LoRAs on approved sheets, color-ID passes, character-sheet QA |
| Canon errors | Source-line citations per shot, canon checklists, reviewer reads the passage |
| Review becomes the bottleneck | Cap hero shots per episode; auto-reject below a QA score |
| Credits run out | Pilot-first, cheap tiers, budget alerts, one episode at a time |
| Likeness or copyright problems | Original faces only, no reference-frame input from other films, voices by consenting people |
| Model churn | Keep each model as a swappable step in `shots.json` |
| Scope creep | Season gates; no season starts before the previous gate passes |
