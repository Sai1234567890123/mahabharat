# How the world animates, and the pipeline we pick for the Mahabharat series

Research run of 5 December 2026. It builds on the earlier report "Epic mythological film pipelines" (26 Nov) and on docs/WORKFLOW.md and docs/NEXT_TASKS.md (draft PR #29), and does not repeat them.

## The short answer

Keep the pipeline we already have, and change three things about how we run it. Every production we studied that ships on time does the same thing: it designs the action in rough 3D first, spends hand effort only on a few "S" shots, and reuses assets, moves and effects every week. No studio, from Toei to Tencent to Sony, gets quality from one tool.

For us that means: **stylized 3D in Blender, animated on twos, with hand-drawn Grease Pencil effects and a painterly render pass in EEVEE on Naveen's RTX 5090**. Unreal stays for big environment plates. Motion comes from a reusable moves library built from phone video of sai plus cheap mocap, cleaned up by hand. AI video is used only for wides, crowds, sky and water, always driven by our own renders.

The three changes:
1. **Use the new Blender 5.3 stylized-shading tools** (EEVEE "Material Lighting" nodes and the built-in Kuwahara painterly filter) for the Eternal War painted look, instead of extra shader forks.
2. **Add a commercially safe motion source.** Most free AI mocap is licensed for non-commercial use only. Use FreeMoCap (free) and, if sai agrees, Cascadeur Indie ($96 a year) for clean-up.
3. **Plan for pace honestly.** At one 60 to 90 s scene every one to two weeks, a 20-minute episode takes roughly 3 to 7 months. Reuse and the moves library have to cut that, or the series needs helpers.

Running cost: about **Rs 0 to Rs 13,000 a year** in tools, plus **Rs 0 to about Rs 1,000 per scene** if a paid AI clip or rented GPU is ever needed. Details below.

## How the big productions animate

### Japan: One Piece and TV anime (2D, with 3D layout underneath)

- **The pipeline** is storyboard → layout → key animation (genga) → in-betweens (douga) → correction (sakkan) → paint → backgrounds → 3DCG → "photography" compositing → edit and dub. One episode takes about 2 to 3 months, with many episodes in flight at once ([Sakugabooru blog](https://blog.sakugabooru.com/2021/11/28/anime-production-schedules/)).
- **Outsourcing is normal.** In-betweens and paint usually go abroad. Toei's Philippine studio carried about 70% of Toei's workload in a 2021 estimate.
- **Even One Piece could not keep a weekly pace.** Toei paused it in late 2024, took a January to March 2026 production break, and since April 2026 caps it at 26 episodes a year with the Elbaph arc ([Anime News Network](https://www.animenewsnetwork.com/news/2025-10-28/one-piece-anime-reduces-annual-production-schedule-to-26-episodes-starting-in-april-2026-following-/.230401)).
- **Small teams can hit top quality.** *One Piece Fan Letter* (2024) packed over 500 cuts into about 24 minutes with a three-person core team, and the director drew the storyboards herself ([ANN interview](https://www.animenewsnetwork.com/newtype/2025-02-04/exclusive-interview-with-creators-behind-one-piece-fan-letter-part-1/.220540)).
- **Money:** a standard 30-minute TV episode costs about ¥30 million; key animators averaged just under ¥4 million a year in 2023. The industry hit a record ¥4.49 trillion in 2025, but studios kept only a small share ([Screen Daily](https://www.screendaily.com/news/japanese-anime-industry-hits-record-28-5bn-led-by-overseas-growth/5221915.article)).
- **3D under 2D is now standard.** MAPPA blocked the *Chainsaw Man – Reze* fight in rough Blender 3D, then drew over it ([80.lv](https://80.lv/articles/see-how-denji-vs-reze-fight-animation-sequence-from-chainsaw-man-the-movie-reze-arc-was-turned-from-3d-to-2d)). Khara (Evangelion) is moving to Blender. Ufotable's look in *Demon Slayer* comes mostly from compositing: graded shadows, glow, and one dark corner in every bright frame.

### China: Soul Land and 3D donghua (real-time 3D, mocap, weekly)

- **Soul Land** (Tencent Video, made by Xuanji/Sparkly Key) has run since January 2018 and went year-round weekly after season 1. That rested on two alternating A/B teams, Tencent's producer system, and Xuanji's own real-time renderer, in development since 2016.
- **Xuanji's 2026 IPO filing** gives hard numbers: RMB 402 million revenue in 2025, 803 staff, Tencent owns 19% and supplies about half of revenue, and animation is heavily outsourced ([10jqka](https://news.10jqka.com.cn/20260917/c680022645.shtml)). Soul Land's per-episode cost is not public.
- **The industry in 2024:** about 140 series aired, over 60% of them 3D, about 18 months per series on average.
- ***A Mortal's Journey*** uses a 66-camera mocap stage and moved from UE4 to UE5, which paused the show for about six months (secondary source). Lesson: never upgrade the engine mid-season.
- ***Ne Zha 2*** used 4,000+ people in 138 teams and graded every FX shot S to D. The director acted out about 70% of shots himself as reference.
- ***Black Myth: Wukong*'s 2D ending short** came from a core team of three: about 6 minutes, 85 shots, more than a year, storyboards redrawn six times, all cut to one music track.
- **AI micro-dramas** now sell for RMB 650 to 3,000 a minute, but producers say AI still fails on subtle faces. Xuanji calls AI "a supplement".

### Hollywood and the West (3D, increasingly painterly)

- **Arcane** is reported at $250 million including marketing; Riot's co-founder puts production at 60 to 75% of that, roughly $8 to 10 million an episode ([GamesRadar](https://www.gamesradar.com/entertainment/animation-shows/league-of-legends-co-creator-reveals-the-ballpark-number-for-arcanes-real-budget-and-its-not-even-close-to-the-reported-usd250-million-figure)).
- ***KPop Demon Hunters*** (Sony, 2025) animated in Maya, lit in Katana, and used Unreal for layout and previs. Its anime faces come from drawn manga-style expressions placed over the 3D heads ([Creative Bloq](https://www.creativebloq.com/art/animation/how-kpop-demon-hunters-animation-process-was-changed-by-unreal-engine-5)). Its crowds use one body with swappable parts.
- ***The Wild Robot*** and ***Puss in Boots: The Last Wish*** get their painted look by adding brush texture only where light hits, roughening edges and loosening detail toward the frame edge ([AWN](https://www.awn.com/animationworld/puss-boots-last-wish-returns-its-fairy-tale-illustration-roots)).
- ***Super Giant Robot Brothers*** shot in Unreal with a virtual camera, a couple of hundred shots a day, about one episode every two weeks ([AWN](https://awn.com/animationworld/super-giant-robot-brothers-milestone-virtual-animation-production)).
- A Pixar-scale feature still needs hundreds of people over years; that is an estimate, not a verified figure.

### India: Baahubali: The Eternal War and Mahavatar Narsimha

- ***Baahubali: The Eternal War*** is not out yet. Part 1 aims for theatres in late 2027. Its budget is reported at ₹120 crore, and it uses eight studios across Scotland, France, India and Japan, led by 88 Pictures in Mumbai, with Arcane and Spider-Verse artists from Alcyde and one 2D sequence by Studio Khara ([Hollywood Reporter India](https://www.hollywoodreporterindia.com/features/interviews/exclusive-ishan-shukla-on-prabhas-starring-animated-epic-baahubali-the-eternal-war-and-working-with-ss-rajamouli); [Primetimer](https://www.primetimer.com/features/baahubali-the-eternal-war-part-1-to-release-in-2027-with-animation-by-top-artists-from-arcane-and-spider-verse)). The look we are copying is painterly 3D with anime-style fights for the gods. Its team size and software are not public.
- ***Mahavatar Narsimha*** (2025) cost about ₹20 crore, took about 4.5 years, and earned ₹300 crore or more worldwide ([Wikipedia](https://en.wikipedia.org/wiki/Mahavatar_Narsimha)). Mythology in 3D has a large Indian audience.
- **Unreal is cutting Indian costs.** Gamitronics claims a 65% cost cut on a TV series ([Unreal spotlight](https://www.unrealengine.com/spotlights/gamitronics-cuts-the-cost-of-animation-production-by-65)); Charuvi made a mythology film in about 48 days with MetaHuman tools ([HR India](https://www.hollywoodreporterindia.com/features/insight/how-charuvi-design-labs-created-narasimha-awakens-the-legend-of-prahlad-using-epic-games-unreal-engine-5)).
- **Competition:** besides Netflix's *Kurukshetra*, an AI-generated Mahabharat from JioStar has a second season. It was mocked for modern props in ancient scenes, so every AI frame we use needs a period check.

### What all of them have in common

| Pattern | Who does it | How we copy it |
|---|---|---|
| Rough 3D layout before final animation | MAPPA, Sony, Super Giant Robot Brothers | Blender layout animatic per scene (already step 3) |
| Grade shots; hand effort only on the best | Ne Zha 2, One Piece Fan Letter | S/A/B/C grades; 1 to 2 S shots per scene |
| Stepped animation and held poses | All anime, Spider-Verse | Twos by default, ones for hits, long holds |
| Drawn effects and faces over 3D | KPop Demon Hunters, Arcane, Eternal War | Grease Pencil FX library; drawn impact frames |
| Compositing makes the look | ufotable, Puss in Boots | Glow, light wrap, Kuwahara, grain, edge softening |
| Reuse assets and moves every week | Soul Land, all TV anime | Locked rigs, moves library, FX library, sets |
| Lock the tools for the season | A Mortal's Journey (bad example) | One Blender and one Unreal version per season |
| Director acts out the shots | Ne Zha 2 | sai is filmed acting each move, as reference or mocap |

## Tools: open-source, free and paid

| Tool | Cost (Dec 2026) | Commercial use free? | Verdict for us |
|---|---|---|---|
| Blender 5.3 (released 11 Nov 2026; 5.2 is LTS) | Free, open source | Yes | **Core.** New EEVEE Material Lighting nodes, built-in Kuwahara filter, Grease Pencil cutting tools ([CG Channel](https://www.cgchannel.com/?p=180007)). Still no native animation layers. |
| Unreal Engine 5.8 | Free under $1M revenue a year for linear content | Yes | **Environments and plates.** Experimental toon shader, production Chaos Cloth, MetaHuman single-camera capture ([Epic](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available)). Epic calls 5.8 the last planned UE5 release. |
| Krita | Free | Yes | Paint-overs, colour scripts, textures |
| DaVinci Resolve (free) | Free | Yes | Edit, grade, Fusion compositing |
| Flamenco | Free | Yes | Share renders between the 5090 and other PCs |
| Kitsu | Free, open source | Yes | Optional shot tracker (Blender Studio uses it) |
| TRELLIS.2 | Free (MIT), needs 24 GB+ VRAM | Yes | New props and characters on the 5090 |
| Cascadeur | Free plan non-commercial; Indie $96/yr | Indie: yes, under $100k revenue | **Best paid pick.** Physics-aware posing and mocap clean-up ([plans](https://cascadeur.com/plans)) |
| iClone Personal | Free, 30 lifetime exports | Yes | Skip; export cap |
| Maya, 3ds Max | $2,010/yr (Indie price unverified) | — | Skip |
| Toon Boom Harmony | From $252/yr | — | Skip; Grease Pencil covers our 2D |
| Houdini | Apprentice non-commercial | No | Skip |
| Marvelous Designer | Indie needs 2+ employees | — | Skip; use Blender or Chaos Cloth |
| Meshy free / Tripo free | Free | Meshy: yes with credit (CC BY); Tripo: no | Meshy only as a backup |

Full table with sources: notes/04_tools.md.

## Motion capture: what is free, what is safe, what is worth it

**The biggest finding is a licence trap.** The best free single-video mocap research tools (GVHMR, WHAM, 4D-Humans, TRAM, SMPLer-X, CameraHMR) all output the SMPL body model, whose licence forbids commercial use and names animations ([SMPL-X licence](https://smpl-x.is.tue.mpg.de/modellicense.html)). A monetised YouTube series is commercial. Use them only to make reference, never final motion. OpenPose and the Bandai Namco motion dataset are also non-commercial.

| Option | Cost | Commercial? | Verdict |
|---|---|---|---|
| FreeMoCap with 2–3 phones or webcams | Free | Yes (open source; licence not re-checked today) | **Adopt** for blocking moves |
| MetaHuman 5.8 / Live Link Face | Free in Unreal | Yes | **Maybe** for face reference; maps poorly to our custom face rigs |
| Rhubarb lip-sync | Free | Yes | **Keep** for mouth shapes |
| Move.ai Move One (one phone) | Free view-only; Standard $50/mo (~20 min); Advanced $250/mo | Paid: yes | **Maybe**, one month, batch all fight moves ([Move.ai](https://docs.move.ai/knowledge/move-ai-pricing-plans-credits)) |
| Rokoko Vision | 30 s/month free; Basic about $10–12/mo | Unclear on the page | Maybe |
| DeepMotion | 60 s/month free, non-commercial | Free: no | Skip free tier |
| Autodesk Flow Studio | 30 s/month free, hands included | Check | Maybe for tests |
| SlimeVR trackers | About $350 full body | Yes | Later, if mocap becomes daily work |
| Rokoko / Xsens suits | Thousands of dollars | Yes | Skip |
| Indian mocap studio half-day | Not published; needs quotes | Yes | Later, for a Kalaripayattu or stunt performer |

Free motion libraries: Mixamo and the CMU library work as starting points; check each clip's terms. Anime and donghua both treat mocap as raw material: Chinese 3D shows use it heavily, then key over it, while Japanese anime uses it as reference only.

**Capture to Rigify, step by step:** film the move (sai, or a friend in a dhoti with a stick as a bow) from 2 to 3 angles → FreeMoCap or Move One → FBX → retarget with the free Rokoko Blender add-on or Expy Kit onto the Rigify metarig → bake to FK, snap IK for feet and bow hand → lock feet and filter jitter → push poses on twos in an NLA layer → hand-key bow, arrow and sword contacts. Each clean move goes into moves.py so it is never captured twice.

## AI video: where it fits now

- **Sora is gone.** OpenAI shut the app on 24 March 2026 ([Axios](https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app)). Do not depend on any one closed vendor.
- **Closed prices per second:** Kling 3.0 $0.084 (720p) to $0.112 (1080p); Veo 3.1 from $0.40 (Standard) to about $0.05–0.08 (Lite); Runway Gen-4.5 $0.12 and Act-Two $0.05 ([Kling](https://kling.ai/blog/kling-video-3-0-ai-director-features-guide); [Runway](https://docs.dev.runwayml.com/guides/pricing/)).
- **Open models on the 5090:** Wan 2.2 (Apache 2.0) with VACE lets our Blender depth or pose render drive the shot ([ComfyUI docs](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate)); LTX-2.5 has open weights, is free under $10M revenue, takes several key frames, and lists 32 GB as its minimum ([model card](https://huggingface.co/Lightricks/LTX-2.5)). Newer Wan 2.6 and 3.0 are hosted only.
- **Voices:** IndicF5 (MIT) speaks Hindi and Telugu, not Sanskrit ([Hugging Face](https://huggingface.co/ai4bharat/IndicF5)). LatentSync and MuseTalk allow commercial lip-sync; Wav2Lip does not.
- **YouTube:** the July 2026 update clarified the "inauthentic content" rule rather than tightening it ([Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)). Hand-made animation with some AI B-roll is low risk.
- **Never use AI for** hero action, hero lip-sync, timing of drawn effects, final hero voices, or text and symbols on screen.

## The pipeline we pick

This is WORKFLOW.md's 14 stages with the tools now fixed. The scene (60 to 90 s, 10 to 20 shots) stays the unit of work.

| Stage | Tool | Machine | Cost |
|---|---|---|---|
| Story, canon check, shot cards, grades | Claude agents, Ganguli database | Cloud | Free |
| Layout animatic with temp sound | Blender blockout, ffmpeg | Cloud | Free |
| Look: key frames, colour strip | Krita paint-over of Blender grabs; image model only for sai-approved runs | sai's PC | Free to a few rupees |
| Assets | Asset catalogue first; TRELLIS.2 for new pieces; Blender clean-up and Rigify | Naveen's 5090 | Free |
| Voice | sai and friends on a phone or USB mic; Rhubarb | sai's PC | Free |
| Motion source | Phone video reference → FreeMoCap → moves library; optional Cascadeur clean-up | Any PC | Free or $96/yr |
| Animation | Blender, stepped on twos, ones on hits; polish only S and A shots | Cloud drafts, 5090 | Free |
| AI shots (B/C only, `route: ai`) | ComfyUI: Wan 2.2 + VACE from our renders; LTX-2.5 for long sky or water | 5090 | Free (power only) |
| FX | Grease Pencil library; drawn impact frames on S shots | Any | Free |
| Render | EEVEE with Blender 5.3 NPR nodes, in passes; Unreal plates for big parallax | 5090 | Free |
| Photography and grade | Blender compositor (Kuwahara, glow, light wrap, grain), Resolve | Any | Free |
| Sound, edit, release | ffmpeg, Resolve, credited CC0 or CC-BY sounds | Any | Free |

## Cost estimate

| Item | Free route | Recommended route |
|---|---|---|
| Software | Rs 0 | Cascadeur Indie, $96/yr (about Rs 8,500) |
| Mocap | Rs 0 (FreeMoCap, phones) | One month of Move One Standard, $50 (about Rs 4,400), only if FreeMoCap is too rough |
| Rendering | Rs 0 on the 5090 | Rented GPU only as a fallback, about $0.50 an hour |
| AI clips | Rs 0 (open models on the 5090) | A paid Kling clip as fallback: about Rs 10 a second at 1080p |
| Per scene | Rs 0 | Under about Rs 1,000 even with a few paid clips |
| First year total | **Rs 0** | **About Rs 13,000** plus electricity on the 5090 |

Time is the real cost. Our target is one scene every one to two weeks; a 20-minute episode is about 14 scenes, so roughly 3 to 7 months an episode at that pace. Even One Piece cut its schedule. The moves library, FX library and locked sets are what bring this down, and the first three scenes will be the slowest.

## Start here

1. **This week, Naveen:** run the workstation install, then install Blender 5.3 and lock it as the season version on every machine (cloud, sai's PC, the 5090).
2. **sai, 30 minutes:** freeze the teaser timing and S/A/B/C grades (NEXT_TASKS task 1).
3. **Claude:** build a one-shot look test of teaser shot A06 in Blender 5.3 EEVEE with Material Lighting nodes, Kuwahara and the photography pass, and compare it with the current Cycles render.
4. **sai, one afternoon:** film yourself doing 10 moves from two phone angles (bow draw, release, block, dodge, run, chariot brace, kneel, point, pray, fall). Side and front, plain background, full body in frame.
5. **Claude and Naveen:** run those clips through FreeMoCap on the 5090, retarget to the Rigify heroes, and add the clean ones to moves.py. Compare with the hand-keyed versions.
6. **Naveen:** install ComfyUI with Wan 2.2 + VACE and LTX-2.5; test teaser shots A03, A09 and A22 from our own renders (NEXT_TASKS task 10).
7. **Claude:** build the Grease Pencil FX library (arrow streak, sun-fire, lightning, shockwave, dust, impact-frame templates).
8. **Everyone:** finish and release the teaser through the full 14 stages, then time every stage. That number tells us the real pace per scene.
9. **After the teaser:** decide on Cascadeur and Move One based on what FreeMoCap actually gave us.

## Decisions only sai can make

1. **Cascadeur Indie ($96 a year).** Buy it for faster physics-correct fight moves, or stay fully free?
2. **Paid mocap month.** Is FreeMoCap enough, or is one $50 Move One month worth testing after the teaser?
3. **Pace versus scope.** At 3 to 7 months an episode, do we shorten episodes, recruit helpers (for example a second animator or students), or accept a slower release?
4. **AI video role (decision A).** The research supports the hybrid: open models on the 5090 for B/C shots only. Confirm after the step 6 test.
5. **Season tool lock.** Agree to stay on Blender 5.3 and Unreal 5.8 for the whole first season (5.9 only in copies)?

## How this research was done

Six researchers worked in parallel on Japan, China, Hollywood and India, tools, mocap and AI video. sai asked for about 2,000 sources and the top 500 studies. That was not possible here: the web goes through a proxy with about 100 page reads an hour shared by all researchers. In this run, **92 pages were read in full**, about **240 more were looked at in search results and listed**, from about **180 searches**. The earlier report adds about 570 more cited links. Things that could not be verified (One Piece's budget, Soul Land's cost per episode, Eternal War's software and team size, Maya Indie and several add-on prices, Indian mocap studio rates) are marked as gaps in the notes rather than guessed.

Notes, with every source listed: /mnt/project-files/research/animation-2026-12/notes/ (01_japan_anime, 02_china_donghua, 03_hollywood_india, 04_tools, 05_mocap, 06_ai_video).
