# How epic mythological films are made, and the pipeline for EP01

**Date:** Nov 26, 2026 · **Author:** @sai (Claude Research Artifact)  
**Source:** Pasted by user into Antigravity session (20 Dec 2026)

> **Short answer.** The big epics in every medium follow the same order of work. They lock the film as pictures first: 3,500 boards on *Fury Road*, previs on *Game of Thrones*. They write one style guide that every artist follows. They spend most of their effort on a few hero moments and keep the rest simple. Then they finish the look in compositing. The stylized 3D hits that sai's look comes from (*Arcane*, *Spider-Verse*, *Puss in Boots*, *Baahubali: The Eternal War*) break CG on purpose. They use stepped keys, painted textures, hand-drawn 2D effects and deliberate imperfection. The Mahabharata adaptations that lasted, above all B.R. Chopra's 1988 serial, won on performance, iconography and clear staging, not effects. The ones that failed (the 2013 animated film, the 2025 AI series) failed on caricature faces, lip sync, dull battles and period errors that viewers screenshotted.

sai's repo already runs the right family of pipeline: painted 3D characters, Blender, Grease Pencil effects and Unreal plates. It is close to *Arcane*, *Schirkoa* and *Flow*. Five changes matter most:
1. Grade every shot S/A/B/C before animating.
2. Move final rendering off CPU-only Cycles to EEVEE, with the free SheepIt farm or a $0.50 an hour rented GPU as backup.
3. Build a reusable 2D effects library.
4. Add a colour script and a period-accuracy pass.
5. Keep AI video out of EP01.

**Evidence.** The research notes cite 635 distinct web sources across live action, 3D, 2D and anime, AI-made series, Mahabharata adaptations, craft and release; about 190 pages were opened and read in full, the rest come from search results. A second pass re-checked the weak claims. Where it changed a claim, this report uses the corrected version. Claims that only one unnamed source supports are marked "reported" or "unconfirmed". The full notes are in `/mnt/project-files/research/notes/`.

## How the big productions are made, step by step

Every production below, whether live action, 3D, 2D or AI, goes through the same eleven steps.

### 1. Development and adaptation: one image, one arc, one canon keeper
*Baahubali* writer K.V. Vijayendra Prasad starts from a single vivid image (*Baahubali* grew from an injured woman holding a baby above rough water), checks a complete beginning/middle/end by telling it aloud, and splits writers into teams arguing for and against the script ([Film Companion](https://www.filmcompanion.in/features/inside-the-mind-of-kv-vijayendra-prasad-the-writer-of-baahubali-and-the-much-awaited-rrr-ss-rajamouli-telugu-movies)). *The Eternal War* hired a mythology consultant, Vinay Varanasi ([HR India](https://www.hollywoodreporterindia.com/amp/story/features/interviews/exclusive-ishan-shukla-on-prabhas-starring-animated-epic-baahubali-the-eternal-war-and-working-with-ss-rajamouli)). *Ek Dharmayudh*'s maker stressed that its team of ~130–140 included writers, directors and sketch artists, "not mindless prompting" ([THR India](https://www.hollywoodreporterindia.com/features/interviews/vijay-subramaniam-on-ai-mahabharata-anurag-kashyaps-critique-and-future-of-mid-tier-films-they-will-go-into-oblivion)). For sai, the Ganguli database is the canon keeper. EP01's image is already chosen: Karna's light entering the sun while Arjuna does not celebrate.

### 2. Look development: one style bible, a few "key frames"
On *300*, VFX art director Grant Freckelton wrote a Photoshop style guide for every vendor and flagged "Frank frames" ([American Cinematographer](https://theasc.com/articles/few-against-many-300)). Pixar plans colour as a "colour script" (reported, [Pixar in a Box](https://pixar.com/pixar-in-a-box)). *The Eternal War*'s director calls his look "painterly 3D" and avoids hyper-realism because "that ages really fast" ([HR India](https://www.hollywoodreporterindia.com/features/interviews/exclusive-ishan-shukla-on-prabhas-starring-animated-epic-baahubali-the-eternal-war-and-working-with-ss-rajamouli); [Cartoon Brew](https://www.cartoonbrew.com/feature-film/baahubali-the-eternal-war-rajamouli-annecy-263875.html)). *The Bandits of Golak* took its oil-paint look from Raja Ravi Varma ([Film Companion](https://www.filmcompanion.in/interviews/hollywood-interview/star-wars-how-the-first-indian-entry-to-the-franchise-was-made-star-wars-visions-season-2-disney-hotstar-the-bandits-of-golak)). Missing: written bible + 6–8 painted colour-script frames.

### 3. Previs and layout: the action is designed before anyone animates it
George Miller and Brendan McCarthy drew ~3,500 storyboards for *Fury Road* ([No Film School](https://nofilmschool.com/mad-max-fury-road-was-filmed-without-finished-script)). *Game of Thrones* "Battle of the Bastards": "The sequence was all in the preplanning" ([The Conversation](https://theconversation.com/how-game-of-thrones-emmy-award-winning-battle-scene-was-made-65235)). MAPPA built the ~5s cut in *Chainsaw Man – Reze Arc* as 3D at layout stage, replaced by 2D ([80.lv](https://80.lv/articles/see-how-denji-vs-reze-fight-animation-sequence-from-chainsaw-man-the-movie-reze-arc-was-turned-from-3d-to-2d)). *Schirkoa* used Unreal 3D layout ([befores & afters](https://beforesandafters.com/2020/08/31/schirkoa-director-ishan-shukla-on-moving-to-a-real-time-workflow/)). sai already has `shots.json`, HTML animatic, `layout.blend`, `cameras.json`. Add: lock edit with temp sound before final animation.

### 4. Models and rigs: few heroes, many cheap copies
*Chainsaw Man* CG team made 3 detail levels per main character; hero model took 4–5 weeks ([CGWorld](https://cgworld.jp/article/202303-chainsawman1.html)). *RRR* (Makuta VFX) ran its whole 3D pipeline except FX in Blender with Geometry Nodes ([Blender.org](https://www.blender.org/?p=83163)). Hair was hardest on *The Eternal War* ([Cartoon Brew](https://www.cartoonbrew.com/feature-film/baahubali-the-eternal-war-rajamouli-annecy-263875.html)). Cautionary case: 2013 animated *Mahabharat* designed characters like star voice actors ([Wikipedia](https://en.wikipedia.org/wiki/Mahabharat_%282013_film%29)). sai's hero rigs + ~14,000 instances fit "few heroes, many copies"; weak spots are hands, faces, and realist TRELLIS surface (repaint/repair, not rebuild).

### 5. Animation: frame rate is a creative choice
*Into the Spider-Verse* ran mostly on 2s; *Across the Spider-Verse* used 1s, 2s, 3s up to 6s ([Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html); [befores & afters](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/)). *Puss in Boots: The Last Wish*: mostly 1s, big action 2s/4s, smears in ~10 shots ([befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)). *Guilty Gear Xrd* turned interpolation off and deformed mesh per key ([GDC slides](https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)). *Demon Slayer*: most action on 2s, strikes often 1 frame, "prepare long, strike short, relax long" ([Siraudin](https://jbsiraudin.github.io/blog/demon-slayer-visual-grammar)). *Arjun: The Warrior Prince* ran a 2-week Kalaripayattu and Thang-Ta workshop ([Wikipedia](https://en.wikipedia.org/wiki/Arjun:_The_Warrior_Prince)). Push only release frames to 1s; hold anticipations longer.

### 6. FX: hand-drawn energy over 3D bodies
*Arcane* S2 chose 2D for smoke and fire ([VFX Voice](https://vfxvoice.com/riot-games-and-fortiche-get-revolutionary-with-arcane-season-2/)). *Puss*: wolf fight dust/impacts were all-2D ([befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)). *Across the Spider-Verse*: 6 animators in Toon Boom Harmony; first film used a reusable FX library ([Toon Boom](https://www.toonboom.com/?p=16859)). *The Eternal War*: sakuga-style anime for god fights + Studio Khara 2D sequence ([Cartoon Brew](https://www.cartoonbrew.com/feature-film/baahubali-the-eternal-war-rajamouli-annecy-263875.html)). *Dune*: blue = deflected, red = penetrated ([befores & afters](https://beforesandafters.com/2021/11/06/the-dune-visual-effects-team-used-sandscreens-instead-of-bluescreens/)). Counter-example: *Ne Zha 2* waterfall fight = 32 hr/frame on 50 workstations ([Shenzhen Daily](http://www.szdaily.com/content/2025-03/03/content_31477678.htm)).

### 7. Lighting and render: real-time engines won the small productions
*Flow* (Oscar winner): entirely Blender + EEVEE, 0.5–10s per 4K frame on director's PC, no render farm, ~$3.8M, 15–20 people over ~5.5 years ([blender.org](https://www.blender.org/?p=93732); [Fast Company](https://www.fastcompany.com/91232740/flow-movie-turned-a-4-million-budget-into-an-animated-work-of-art)). *Super Giant Robot Brothers*: entirely Unreal, 1 ep every 2 weeks ([AWN](https://www.awn.com/animationworld/super-giant-robot-brothers-milestone-virtual-animation-production)). *Kalki 2898 AD* (Granite Imagery): Cycles passes + Cryptomatte ([BlenderNation](https://blendernation.com/2024/09/14/behind-the-scenes-of-kalki-how-we-used-blender-to-create-stunning-vfx-in-our-first-major-project)). *Klaus*: up to 8 drawn lighting layers ([befores & afters](https://beforesandafters.com/2019/11/14/heres-what-made-the-2d-animation-in-klaus-look-3d/)).

### 8. Compositing ("photography"): the cheapest place to unify a look
ufotable's Yuichi Terao: lighting blends characters and backgrounds regardless of style ([ANN](https://www.animenewsnetwork.com/feature/2018-01-10/interview-yuichi-terao-chief-of-ufotable-digital-team/.125658)). *Arcane*: 3D set painted over and projected back for parallax ([80.lv](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds)). *Spider-Verse*: color-offset process instead of DoF ([Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html)). *300*: "the Crush" ([American Cinematographer](https://theasc.com/articles/few-against-many-300)). Blender compositor Kuwahara filter ([Blender manual](https://docs.blender.org/manual/en/dev/compositing/types/creative/kuwahara.html)).

### 9. Sound and music: the voice is the theme
Hans Zimmer (*Dune*), M.M. Keeravani (*Baahubali* / *Eternal War*), *Legend of Hanuman* (recorded against animatics), *Arjun* (stage play). Star Plus 2013 score was criticized as too loud. Conch = natural leitmotif.

### 10. Edit: edit while you make it
*Ponniyin Selvan* spot editor (reported, [DT Next](https://www.dtnext.in/amp/story/entertainment/cinema/spot-editor-of-ponniyin-selvan-opens-up-on-mani-ratnam-reaction-to-a-war-scene-edit)); *Baahubali 2* warning on unshot sequences ([The News Minute](https://www.thenewsminute.com/flix/baahubali-2-high-emotions-not-just-visual-effects-tnm-exclusive-films-vfx-supervisor-60898)).

### 11. Release: a free pilot first, then growth
*Hazbin Hotel*, *Amazing Digital Circus* (350M+ views), *Hanu-Man* early creative, Ishan Shukla (*Schirkoa* → ₹120 crore *Eternal War*).

## Mahabharata adaptations table

| Work | Format | Scale | Reception / Lesson |
|------|--------|-------|--------------------|
| B.R. Chopra *Mahabharat* | TV, 94 eps, 1988–90 | ~₹9 crore total, ₹6.5–7 lakh/ep | 145.8M impressions (2020 re-run); performance & stillness beat effects |
| Star Plus *Mahabharat* | TV, 267 eps, 2013–14 | Reported ₹510 crore | "Exaggerated", too loud; ~10 of 22 eps/mo |
| *Kurukshetra* (Kannada) | Film, 2019 | ₹75 crore / grossed ₹81–90 crore | Vyuha VFX praised; voice sync criticised |
| *Mahabharat* (animated) | Film, 2013 | ₹50 crore / ₹1.5 crore opening | Star-likeness, bad lip sync, "immature" |
| *Arjun: The Warrior Prince* | 2D film, 2012 | ₹7.5 crore / ₹2.44 crore; ~300 crew | RT 67%; good style, confused adult tone |
| *The Legend of Hanuman* | Series, 2021–25 | 6 seasons, 52 eps | Serious consistent style works (8.5M S2 in 10d) |
| *Mahavatar Narsimha* | 3D film, 2025 | ~₹40 crore (unofficial), 120+ crew, 4+ yrs | ₹300–325 crore worldwide |
| Netflix *Kurukshetra* | Animated series, 2025 | 18 eps, 2 parts | Closest competitor; weak dubbing, uneven animation |
| *Mahabharat: Ek Dharmayudh* | AI series, 2025 | 130–140 crew (mocap → AI) | 6.5M day-1 views; **IMDb 1.4/10**; modern bedside table in Hastinapur |
| *Baahubali: The Eternal War* | Painterly 3D, Part 1 late 2027 | ₹120 crore, 8 studios | sai's look target |

### Karna duel (1988 serial ep. 89, 10 June 1990)
1988 serial used a fire arrow, not Ganguli's serpent arrow, and showed the death directly. sai's serpent arrow (A10) is more faithful and distinct; "no gore" light/silhouette staging (A19–A21) is deliberate.

### Seven lessons from Indian adaptations
1. Divinity through stillness (1988 Vishwaroop locked camera + layered passes).
2. Avoid star-likeness and bad lip sync.
3. Avoid wall-to-wall FX and loud scoring.
4. Respect iconography (*Adipurush* backlash).
5. Check every frame for period errors (*Ek Dharmayudh*).
6. Keep scope finite.
7. Do not whitewash Karna (Krishna's rebuke listing Draupadi & Abhimanyu = payoff of A17).

## AI-made series & rules
- Hybrid worked only inside a human pipeline (*Ancestra*, *House of David*, *Ek Dharmayudh* mocap).
- Failures: *Air Head* (~300 gens per usable shot), OpenAI Sora shutdown 2026 (*Critterz* missed Cannes), *Ek Dharmayudh* modern bedside table, *On This Day… 1776* backlash.
- Hardware: no local AI video on 4 GB VRAM (6 GB floor for FramePack/Wan2GP).
- YouTube disclosure: fully animated/fantastical exempt unless realistic; AI music as main focus needs disclosure.
- YouTube inauthentic content rules (July 2025 / July 2026): hand-animated episodes safe.
- Copyright: US requires human expressive choices; Ganguli text is public domain.

## EP01 shot-by-shot effort grade (5 S, 8 A, 6 B, 3 C)

| Shot | Beat | Grade | Technique |
|------|------|-------|-----------|
| A01 | Blue lightning & gold sun-fire arrowheads meet & burst | **S** | Close 3D on 1s (2–4f), hand-drawn burst, 2-tone impact frame, 6f snap zoom out |
| A02 | Two chariots face across ring; armies watch | B | Painted/Unreal far ground, GeoNodes armies, library banners/dust |
| A03 | Karna touches bow to forehead; eyes lift screen left | C | Locked symmetrical frame, sun behind Karna, slow push-in |
| A04 | Arjuna draws Gandiva; blue static crawls up bow | A | Hand-keyed draw, held anticipation, library blue static |
| A05 | Krishna flicks reins; white horses surge | B | Low wheel camera, gallop on 2s, motion-blur wheel card |
| A06 | Karna looses fan of 7 arrows in one draw | **S** | Release on 1s, 7 drawn gold streaks, impact flash, cam bump |
| A07 | Arjuna's arrows split Karna's mid-air | A | Library white-blue vs gold, drawn split sparks on 7 beats, impact frames |
| A08 | Sky fills with arrows blotting sun | B | Sky plate, instanced arrow cards, light dims in comp |
| A09 | Split screen: exhausted warriors look at each other | C | Two held close-ups, blink/breath on 2s |
| A10 | Macro: serpent-headed arrow; eye opens | A | Eyelid shape key, rack focus, small drawn glint |
| A11 | Karna draws snake arrow; meteors fall from red sky | A | 90° orbit around held draw, red sky plate + drawn meteors |
| A12 | Snake arrow tears across sky with fire line | **S** | Whip pan, bespoke drawn fire trail & serpent coil |
| A13 | Krishna presses foot; chariot sinks; horses kneel | A | Locked low frame, drop on 1s, dust ring, ground crack |
| A14 | Snake arrow strikes Arjuna's crown off | **S** | 3D layout, speed ramp 100–10–100%, crown on 1s, 1–3f impact, sparks |
| A15 | Arjuna rises bare-headed, pushes hair back, lifts Gandiva | B | Crownless web-look Arjuna, simple hair, slow push-in |
| A16 | Karna's left wheel sinks; leaps down & heaves | A | Painted mud, struggle on 2s, mud splash, horizon tilt |
| A17 | "Partha, wait"; Krishna's look recalls Abhimanyu | B | One subtitled line, Rhubarb visemes, 12f Abhimanyu painted still |
| A18 | Razor arrow cuts Karna's gold banner across sun | B | Pre-keyed banner fall on 2s (no cloth sim), small spark |
| A19 | Arjuna draws Anjalika; lightning rings ripple | **S** | Continuous push wide → ECU, bespoke lightning + sacred geometry, rising tone |
| A20 | Anjalika flies; Karna silhouette as sun darkens | A | Impact frames, locked silhouette vs darkening sun; no gore |
| A21 | Column of light rises from Karna into sun | A | Drawn light column + compositor glow, crane up |
| A22 | Arjuna lowers Gandiva, does not celebrate; Krishna watches | C | Locked medium wide, held final pose, far conch |

*Totals: 5 S, 8 A, 6 B, 3 C. Drop A07 and A13 to B first if short on time.*

## Render costs & hardware (Nov 26 baseline)
- sai GTX 1650 (4 GB VRAM, ~7.5 GB RAM): lookdev / EEVEE benchmark first.
- Cloud CPU Cycles: drafts only (~2h10m for 48s @ 960x540, 16 samples).
- SheepIt render farm: free (EEVEE/Cycles, 2,048 MB limit, contributors need 8 GB RAM w/ 2 GB free).
- RunPod (Nov 12, 2026): L4 $0.69/hr, RTX 3090 $0.50/hr, RTX 4090 $0.89/hr.
- Vast.ai: RTX 3090 ~$0.16/hr median on-demand.
- Estimate for EP01 (2,160 frames @ 24 fps, 10s/frame EEVEE): ~$3 on RunPod 3090, ~$1 on Vast, $0 on SheepIt.
- Sound licences: Sonniss GDC 2026 royalty-free commercial; avoid Freesound CC BY-NC & BBC RemArc.
- YouTube upload spec: 8 Mbps 1080p SDR, H.264 High, AAC 48 kHz, ~−14 LUFS.

## Open questions for sai
1. Grades: keep 5 S shots (`A01, A06, A12, A14, A19`)? Promote `A21` to S?
2. Horses: rig scripted horse teams for A05/A13 or keep mostly wide/dust?
3. Render path: SheepIt vs ~$3 rented GPU night (superseded by RTX 5090 in Dec 5 report)?
4. Serpent arrow (`A10`) kept vs 1988 fire arrow?
5. Unreal vs painted projected mattes for backgrounds?
6. Thin ink outlines vs pure paint?
7. AI close-ups (`A09, A22`): hand-animated vs later Wan test?
8. Language for "Partha, wait" + future multi-language tracks?
9. Release order: teaser animatic → Scene 01 → EP01?
10. Human canon/period reviewer before release?
