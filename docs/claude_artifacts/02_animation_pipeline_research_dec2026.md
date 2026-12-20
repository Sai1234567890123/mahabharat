# Animation pipeline research for the Mahabharat series

**Date:** Dec 5, 2026 · **Author:** @sai (Claude Research Artifact)  
**Source:** Pasted by user into Antigravity session (20 Dec 2026)  
**Builds on:** `01_epic_mythological_film_pipelines_nov2026.md` and `docs/WORKFLOW.md`

> **Short answer.** Keep the pipeline we already have, and change three things about how we run it. Every production studied that ships on time designs the action in rough 3D first, spends hand effort only on a few "S" shots, and reuses assets, moves and effects every week. No studio, from Toei to Tencent to Sony, gets quality from one tool.

For us that means stylized 3D in Blender, animated on twos, with hand-drawn Grease Pencil effects and a painterly EEVEE render on **Naveen's RTX 5090**. Unreal stays for big environment plates. Motion comes from a reusable moves library built from phone video of sai plus cheap mocap, cleaned up by hand. AI video is only for wides, crowds, sky and water, always driven by our own renders.

### The three changes
1. Use **Blender 5.3**'s new stylized-shading tools (EEVEE "Material Lighting" nodes and built-in Kuwahara painterly filter) for the *Eternal War* painted look.
2. Add a **commercially safe motion source**. Most free AI mocap (GVHMR, WHAM, 4D-Humans, TRAM, SMPLer-X, CameraHMR) outputs **SMPL**, which forbids commercial use. Use **FreeMoCap** (free) and optionally **Cascadeur Indie ($96/yr)**.
3. **Plan for pace honestly.** At one 60–90 s scene every 1–2 weeks, a 20-minute episode (~14 scenes) takes roughly **3–7 months**. Reuse has to cut that, or the series needs helpers.

**Running cost:** ₹0 to ₹13,000/yr in tools, plus ₹0 to ~₹1,000/scene if a paid AI clip or rented GPU is ever needed.

## How the big productions animate

- **Japan (One Piece / TV anime):** 2D over 3D layout; 2–3 mo/ep concurrent. Toei capped *One Piece* at 26 eps/yr from Apr 2026 ([ANN](https://www.animenewsnetwork.com/news/2025-10-28/one-piece-anime-reduces-annual-production-schedule-to-26-episodes-starting-in-april-2026-following-/.230401)). *One Piece Fan Letter*: 500+ cuts in ~24 min, 3-person core team ([ANN](https://www.animenewsnetwork.com/newtype/2025-02-04/exclusive-interview-with-creators-behind-one-piece-fan-letter-part-1/.220540)). MAPPA blocked *Chainsaw Man – Reze* fight in Blender 3D then drew over it ([80.lv](https://80.lv/articles/see-how-denji-vs-reze-fight-animation-sequence-from-chainsaw-man-the-movie-reze-arc-was-turned-from-3d-to-2d)). Khara moving to Blender. ufotable's look = compositing.
- **China (Soul Land / 3D donghua):** Real-time 3D + heavy mocap + A/B teams. Xuanji 2026 IPO filing: RMB 402M revenue, 803 staff ([10jqka](https://news.10jqka.com.cn/20260917/c680022645.shtml)). *A Mortal's Journey*: UE4 → UE5 upgrade paused show ~6 months (**never upgrade engine mid-season**). *Ne Zha 2*: 4,000+ people, 138 teams, graded FX S–D, director acted ~70% of shots. *Black Myth: Wukong* 2D ending: core team of 3, ~6 min, 85 shots, >1 year.
- **Hollywood & West:** *Arcane* ~$8–10M/ep production ([GamesRadar](https://www.gamesradar.com/entertainment/animation-shows/league-of-legends-co-creator-reveals-the-ballpark-number-for-arcanes-real-budget-and-its-not-even-close-to-the-reported-usd250-million-figure)). *KPop Demon Hunters* (Sony, 2025): Maya + Katana + UE layout + manga expressions over 3D ([Creative Bloq](https://www.creativebloq.com/art/animation/how-kpop-demon-hunters-animation-process-was-changed-by-unreal-engine-5)). *Wild Robot* & *Puss in Boots*: brush texture where light hits, loosen at frame edge. *Super Giant Robot Brothers*: UE virtual camera, 1 ep / 2 wks.
- **India:** *Baahubali: The Eternal War* Part 1 (late 2027, ₹120 crore, 8 studios led by 88 Pictures, Khara 2D seq). *Mahavatar Narsimha* (2025, ~₹20 crore, 4.5 yrs, ₹300+ crore worldwide). Gamitronics claims 65% Unreal TV cost cut; Charuvi made a film in ~48 days w/ MetaHuman. JioStar's AI *Mahabharat* has S2 — period checks mandatory.

## Tools matrix (Dec 2026)

| Tool | Cost | Commercial (free tier) | Verdict |
|------|------|------------------------|---------|
| **Blender 5.3** (11 Nov 2026; 5.2 LTS) | Free (OSS) | Yes | **Core.** EEVEE Material Lighting nodes, built-in Kuwahara, GP cutting tools. |
| **Unreal Engine 5.8** | Free (<$1M/yr linear) | Yes | **Environments & plates.** Last planned UE5 release; keep 5.9 to copies. |
| Krita | Free | Yes | Paint-overs, colour scripts, textures |
| DaVinci Resolve | Free | Yes | Edit, grade, Fusion |
| Flamenco | Free | Yes | Share renders across 5090 + other PCs |
| Kitsu | Free (OSS) | Yes | Optional shot tracker |
| **TRELLIS.2** | Free (MIT), 24 GB+ VRAM | Yes | New props & characters on 5090 |
| **Cascadeur Indie** | Free NC; **Indie $96/yr** | Paid yes (<$100k rev) | **Best paid pick:** physics posing & mocap clean-up |
| iClone Personal | Free (30 export cap) | Yes | Skip |
| Maya / 3ds Max | $2,010/yr | No | Skip |
| Toon Boom Harmony | From $252/yr | No | Skip (Grease Pencil covers 2D) |
| Houdini Apprentice | Non-commercial | No | Skip |
| Marvelous Designer | Indie needs 2+ staff | No | Skip |
| Meshy / Tripo free | Free | Meshy yes (credit); Tripo no | Meshy backup only |

## Motion capture (licence trap warning)

> **Critical trap:** GVHMR, WHAM, 4D-Humans, TRAM, SMPLer-X, CameraHMR output **SMPL**, which forbids commercial use including animations ([SMPL-X licence](https://smpl-x.is.tue.mpg.de/modellicense.html)). OpenPose and Bandai Namco motion dataset are also non-commercial. Use them for **reference only**.

| Option | Cost | Commercial? | Verdict |
|--------|------|-------------|---------|
| **FreeMoCap** (2–3 phones/webcams) | Free | Yes (OSS; re-check licence) | **Adopt** for blocking moves |
| **Rhubarb lip-sync** | Free | Yes | **Keep** for mouth shapes |
| MetaHuman 5.8 / Live Link Face | Free in UE | Yes | Face ref only |
| Move.ai Move One | Standard $50/mo (~20 min); Adv $250/mo | Paid yes | Maybe: 1-mo batch |
| Rokoko Vision | 30s/mo free; Basic ~$10–12/mo | Check | Maybe |
| DeepMotion | 60s/mo free | Free no | Skip free |
| Autodesk Flow Studio | 30s/mo free | Check | Test only |
| SlimeVR trackers | ~$350 | Yes | Later |
| Rokoko / Xsens suits | $thousands | Yes | Skip |

**Capture → Rigify steps:** Film 2–3 angles → FreeMoCap FBX → Rokoko Blender add-on / Expy Kit → Bake FK, snap IK, lock feet, filter jitter → Push poses on 2s in NLA, hand-key bow/arrow/sword contacts → Save in `moves.py`.

## AI video (Dec 2026)
- **Sora discontinued** 24 March 2026 ([Axios](https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app)) — avoid single closed-vendor lock-in.
- Closed per-second pricing: Kling 3.0 `$0.084` (720p) / `$0.112` (1080p); Veo 3.1 `$0.40` (Standard) / `$0.05–0.08` (Lite); Runway Gen-4.5 `$0.12`, Act-Two `$0.05`.
- **Open models on RTX 5090:** **Wan 2.2 (Apache 2.0) + VACE** (driven by Blender depth/pose renders) and **LTX-2.5** (open weights, free <$10M rev, lists 32 GB min).
- Voices: **IndicF5** (MIT — Hindi/Telugu, not Sanskrit). Commercial lip-sync: **LatentSync**, **MuseTalk** (avoid Wav2Lip).
- **Never use AI for:** hero action, hero lip-sync, timing of drawn FX, final hero voices, text/symbols on screen.

## Picked 14-stage pipeline summary

| Stage | Tool | Machine | Cost |
|-------|------|---------|------|
| Story, canon, shot cards, grades | Claude agents, Ganguli DB | Cloud | Free |
| Layout animatic + temp sound | Blender blockout, ffmpeg | Cloud | Free |
| Look (key frames, colour strip) | Krita paint-over; approved image runs | sai's PC | Free–few ₹ |
| Assets | Asset catalogue → TRELLIS.2 → Rigify | Naveen's 5090 | Free |
| Voice | Phone/USB mic, Rhubarb | sai's PC | Free |
| Motion source | Phone video, FreeMoCap, `moves.py` (+ opt. Cascadeur) | Any | Free / $96/yr |
| Animation | Blender on 2s, 1s on hits; polish S/A only | Cloud / 5090 | Free |
| AI shots (B/C only) | ComfyUI: Wan 2.2 + VACE; LTX-2.5 sky/water | 5090 | Free |
| FX | Grease Pencil library; drawn impact frames (S) | Any | Free |
| Render | EEVEE Blender 5.3 NPR passes; UE plates | 5090 | Free |
| Photography & grade | Blender compositor (Kuwahara, glow, wrap, grain), Resolve | Any | Free |
| Sound, edit, release | ffmpeg, Resolve, CC0/CC-BY sounds | Any | Free |

## Cost & start-here checklist
- **Free route:** ₹0/yr · **Recommended route:** ~₹13,000/yr (`$96` Cascadeur + optional `$50` Move One month, at ~₹88/USD) + 5090 electricity.
- **Immediate steps:** Lock Blender 5.3 + UE 5.8 → freeze teaser timing & S/A/B/C → benchmark A06 in Blender 5.3 EEVEE NPR → film 10 moves from 2 angles → FreeMoCap + retarget to `moves.py` → ComfyUI Wan 2.2 + VACE / LTX-2.5 test on A03/A09/A22 → build GP FX library → release teaser & measure stage times.
- **Decisions for sai:** Cascadeur Indie (`$96/yr`)? Paid Move One month (`$50`)? Pace vs scope (3–7 mo/ep)? Hybrid AI role after test? Season lock (Blender 5.3 + UE 5.8)?
