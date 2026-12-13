# Indie / solo pipelines for stylized animated films with Blender, Unreal and open-source AI 3D on modest hardware

> Research status note (25 Nov 2026): the session's shared WebFetch budget ran out (100 fetches/hour, shared by all agents) after 14 page reads. Facts below marked with a citation come from pages actually read. Where a source appears only as a search-result title (page not opened), it is marked **[title only]**: the title itself is the evidence and nothing more is claimed. Many requested sub-topics (Blender Studio log details, Indian YouTube creators, QuickMagic/Plask/FreeMoCap pricing, Hunyuan3D VRAM, TTS) could not be verified and are listed under Gaps. About 22 distinct pages were read or quoted from search titles. The full list of 40+ URLs found appears under the relevant sections, but not all were opened.

## 1. Flow (2024) and Away: the reference case for a tiny team on Blender + EEVEE

### Takeaway
Flow is the strongest evidence that a small team using free tools can make a feature that wins an Oscar. Budget was about €3.5M / $3.8M, the core team was about 20 people, only 2 to 5 worked at any one time, and the director worked alone for the first years. It was rendered in EEVEE on the director's own PC (0.5 to 10 s per 4K frame), with no render farm and no compositing. Its lesson for this project is the render strategy (real-time engine, grading inside the shaders), not the budget.

### Cited Findings
- Budget was €3.5 million. Production ran from 2019, about 5.5 years. Premiere was Cannes Un Certain Regard on 22 May 2024. — [Wikipedia: Flow (2024 film)](https://en.wikipedia.org/wiki/Flow_(2024_film))
- Flow won the Academy Award and the Golden Globe for Best Animated Feature, plus Annecy's Jury, Audience and Gan Foundation awards. It grossed over €50M worldwide by June 2025. — [Wikipedia](https://en.wikipedia.org/wiki/Flow_(2024_film))
- Zilbalodis switched to Blender in 2019, partly because of EEVEE. His 2019 debut feature *Away* was the last film he animated in Maya. — [Wikipedia](https://en.wikipedia.org/wiki/Flow_(2024_film))
- Animation was completed in France and Belgium. Take Five and Sacrebleu Productions joined in 2022 for character animation and sound. — [Wikipedia](https://en.wikipedia.org/wiki/Flow_(2024_film))
- Budget was "around $3.8 million", about 50 times that of his previous solo film (Away). — [Fast Company](https://www.fastcompany.com/91232740/flow-movie-turned-a-4-million-budget-into-an-animated-work-of-art)
- Fewer than 50 creatives worked on Flow, including brief contributors. The core team was about 20. Most of the time only 2 to 3 people were in the studio, and Zilbalodis worked alone for the first few years. — [Fast Company](https://www.fastcompany.com/91232740/flow-movie-turned-a-4-million-budget-into-an-animated-work-of-art)
- He could work on the film from a laptop, without a high-end workstation. — [Fast Company](https://www.fastcompany.com/91232740/flow-movie-turned-a-4-million-budget-into-an-animated-work-of-art)
- Rendering facts:
  - Flow was rendered in EEVEE, at 0.5 to 10 seconds per 4K frame.
  - No render farm was used. The final render ran on Zilbalodis's own PC.
  - Compositing was skipped, and color adjustments were made in the shaders.
  — [80.lv](https://80.lv/articles/award-winning-flow-s-director-breaks-down-how-blender-made-the-film-possible)
- The studio had about 15 to 20 people, with 3 to 5 working at a time. Two people worked on water. Martins Upitis built a water add-on that is now public. — [80.lv](https://80.lv/articles/award-winning-flow-s-director-breaks-down-how-blender-made-the-film-possible)
- Add-ons used: GeoScatter, Animation Layers, Cell Fluids, FLIP Fluids, Baga Pie, Baga Rain Generator and Copy Global Transform. — [80.lv](https://80.lv/articles/award-winning-flow-s-director-breaks-down-how-blender-made-the-film-possible)
- Workflow tips from the same article:
  - Keep one big file with all assets imported, so materials and lighting can be adjusted per shot.
  - Avoid linked libraries and overrides when switching machines, because links broke between his PC and MacBook.
  - Set up custom shortcuts.
  - For previz, make quick rough sketches, then have artists rebuild them in Blender at correct proportions.
  — [80.lv](https://80.lv/articles/award-winning-flow-s-director-breaks-down-how-blender-made-the-film-possible)
- Further coverage, not opened: [blender.org user story "Making Flow"](https://www.blender.org/user-stories/making-flow-an-interview-with-director-gints-zilbalodis/) (fetch failed), [Reverse Shot interview](https://reverseshot.org/archive/entry/3284/flow_gints), [CineD "The Making of Flow"](https://www.cined.com/the-making-of-flow-a-journey-of-self-learning-and-courage/), [Animation Magazine](https://www.animationmagazine.net/2024/08/flow-director-gints-zilbalodis-sets-adventure-adrift-in-an-animal-waterworld/), [VIVE blog: 5 lessons](https://blog.vive.com/us/flow-5-free-lessons-from-an-award-winning-blender-animation/) **[title only]**

### Inferences
- Flow's render numbers (seconds per 4K frame in EEVEE) are why the "Cycles CPU in a cloud container" step in the current pipeline is the biggest outlier. A 90 s duel at 24 fps on twos is 2,160 frames, or about 1,080 unique poses. The cost of the CPU path scales with samples. EEVEE on any GPU, even a free Kaggle T4 or the user's GTX 1650 at 1080p with simple scenes, is likely 10 to 100 times faster per frame. This is an estimate and was not benchmarked.
- "No compositing, grade in shaders" fits a painterly look well. Bake the stylization into materials (shader-to-RGB, ramps, painted textures) instead of a heavy comp stage.
- Flow's pacing (one person for years, then a small studio at a feature budget) suggests a solo creator should plan for short episodes and reuse sets and characters heavily.

### Gaps
- No verified numbers were found for Away. Background knowledge says it was made solo over about 3.5 years in Maya, about 75 minutes, with no dialogue, but this was not verified this session.
- Flow's exact EEVEE settings and the director's GPU model were not verified. Its animation method (keyframe vs mocap) is not stated in the sources read.

## 2. Blender Studio open movies, Grease Pencil, Goo Engine / stylized NPR

### Takeaway
Blender Studio publishes production logs for Sprite Fright, Charge, Wing It! and Singularity on studio.blender.org. The fetch budget ran out before those pages could be read, so only their URLs are recorded. Goo Engine, DillonGoo's custom Blender build for anime NPR, is verified, and DillonGoo has partnered with the Blender Foundation on NPR features since December 2024.

### Cited Findings
- Goo Engine was released in 2022 as "a custom build of Blender designed specifically for use in 3D anime production", DillonGoo Studios' in-house Blender. — [Wikipedia: DillonGoo](https://en.wikipedia.org/wiki/DillonGoo)
- In December 2024 DillonGoo partnered with the Blender Foundation to help with releases and NPR features. — [Wikipedia: DillonGoo](https://en.wikipedia.org/wiki/DillonGoo)
- The studio has made commissioned anime-style 3D shorts for HoYoverse, Yostar (Arknights), Kuro Games and Gryphline, plus the fan series *Progenitor* (2023 to 2025). It released the "Emily" anime rig in Nov 2023. — [Wikipedia: DillonGoo](https://en.wikipedia.org/wiki/DillonGoo)
- Blender Studio production log index pages exist for [Wing It! production logs](https://studio.blender.org/projects/wing-it/production-logs/), [Wing It! Production Log #8](https://studio.blender.org/projects/wing-it/production-log/222/), [Charge production logs](https://studio.blender.org/projects/charge/production-logs/), [Singularity project page](https://studio.blender.org/projects/singularity/), [Sprite Fright production logs](https://studio.blender.org/projects/sprite-fright/production-logs/), [bcon22 Sprite Fright production notes](https://studio.blender.org/blog/bcon22-sprite-fright-production-notes), [Andy Goralczyk on "Blender's most ambitious movie yet"](https://studio.blender.org/blog/a-big-short-film-art-director-andy-goralczyk-on-blenders-most-ambitious-movie-yet) and [Sprite Fright about page](https://studio.blender.org/projects/sprite-fright/pages/about/). **[title only. Not read because the fetch budget was exhausted.]**

### Inferences
- Goo Engine is a stylized-look option. Blender 4.2+ EEVEE Next plus the NPR work Blender has upstreamed is the low-risk default. A Goo Engine build only makes sense if the creator wants anime-style line and shadow control. Its licensing and price were not verified.
- For Arcane / Baahubali-style painterly 3D, Blender Studio's production logs are the best free primary source for asset-library structure, shot files and render settings. The report writer should point the user to them directly.

### Gaps
- Team sizes, durations, render engine and render times for Sprite Fright, Charge, Wing It! and Singularity were not verified. The Blender Studio pages could not be fetched.
- Grease Pencil 3 productions and the Goo Engine price or license were not verified.

## 3. Unreal Engine series and shorts, MetaHuman Animator, Unreal on low VRAM

### Takeaway
*Super Giant Robot Brothers* (Netflix, Reel FX) was the first series made entirely in Unreal. It shot an episode every two weeks with a crew Andrews estimates at a third to a half of a traditional one. For a solo creator, Unreal's benefits are fast layout and virtual camera work and free MetaHuman facial capture. Its costs are VRAM, which a GTX 1650 4 GB cannot really provide for UE5 Lumen/Nanite, and a stylized-character look that is harder to get than in Blender.

### Cited Findings
- *Super Giant Robot Brothers* is described as the first series produced entirely in Unreal Engine. A two-minute proof of concept came first. EXR frames were exported from the engine and delivered as final pixels to post. — [AWN](https://www.awn.com/animationworld/super-giant-robot-brothers-milestone-virtual-animation-production)
- Production pace and crew:
  - Director Mark Andrews: "We had an episode filmed every two weeks," about six weeks ahead of a typical schedule.
  - Traditional TV storyboarding takes 6 to 8 weeks per episode.
  - A traditional approach would need 4 to 5 directors and a crew 2 to 3 times larger.
  — [AWN](https://www.awn.com/animationworld/super-giant-robot-brothers-milestone-virtual-animation-production)
- The virtual camera let the crew shoot "a couple hundred shots a day". Most compositing moved into the engine. A rigging tool that works directly in Unreal was built by Ozone and Kitestring. — [AWN](https://www.awn.com/animationworld/super-giant-robot-brothers-milestone-virtual-animation-production)
- Epic ran a first Unreal "Shorts India Program" (3 months, concluded Dec 2021). Technicolor's *Devmasa* won. Runners-up were Holocraft (*Karu*) and Manhole Collective at IIT Bombay (*Manhole*). Over 100 professionals took part from studios including Greengold, Toonz, Viga, Zebu, Holocraft and Tilt Labs. Bharat Bala mentored, and the jury included Ayan Mukherjee and Dibakar Banerjee. — [PCQuest](https://www.pcquest.com/unreal-engine-concludes-first-ever-shorts-challenge-india-shorts-india-program/)
- MetaHuman Animator is free with Unreal Engine. It gives excellent facial quality with an iPhone TrueDepth camera, strong audio-driven lip sync, weaker webcam input, and no body capture (article dated 24 Mar 2026). — [StraySpark](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)
- Not opened:
  - MetaHuman left early access and Animator was integrated into UE 5.6, including phone capture **[title only]**: [MetaHuman.com 5.6 release news](https://metahuman.com/news/metahuman-leaves-early-access-with-a-feature-packed-new-release), [PC Gamer on MetaHuman Animator with just your phone in UE 5.6](https://www.pcgamer.com/hardware/unreals-metahuman-animator-can-generate-surprisingly-lifelike-animation-with-just-your-phone-and-its-now-integrated-directly-into-unreal-engine-5-6), [Creative Bloq "MetaHuman just broke free from Unreal Engine 5"](https://www.creativebloq.com/3d/metahuman-just-broke-free-from-unreal-engine-5-why-everyone-can-now-create-lifelike-characters), [Epic docs: animation from mono video capture](https://dev.epicgames.com/documentation/metahuman/metahuman-animation-from-mono-video-capture-in-unreal-engine?lang=ja), [community tutorial on at-home mocap in UE 5.6](https://forums.unrealengine.com/t/community-tutorial-no-studio-required-at-home-mocap-for-metahumans-in-unreal-engine-5-6/2680615).
  - Short-film coverage: [AWN: 16 finalists of the Unreal Engine Short Film Challenge](https://www.awn.com/news/16-finalists-unreal-engine-short-film-challenge-revealed), [Unreal spotlight: three animated shorts from Fortnite's film festival](https://www.unrealengine.com/en-US/spotlights/explore-three-animated-shorts-from-fortnite-s-film-festival), [Unreal: award-winning animated short NEW IDEA](https://www.unrealengine.com/developer-interviews/exploring-creators-block-in-award-winning-animated-short-new-idea), [forum: "The Last Wish" award-winning UE short](https://forums.unrealengine.com/t/the-last-wish-award-winning-unreal-engine-cinematic-short-film/2149010), [forum: first solo short film (student)](https://forums.unrealengine.com/t/cinematic-short-film-my-first-solo-short-film-student/2605745), [forum: "Chengbeng" (iClone/Character Creator to UE)](https://forums.unrealengine.com/t/chengbeng-an-unreal-engine-short-fim-reallusion-iclone-character-creator/1703811), [Deadline video on Reel FX's game-engine series](https://deadline.com/video/reel-fx-super-giant-robot-brothers-unreal-video-game-engine-animation/). **[title only]**
  - Indian Unreal short: [YouTube "Making of INDIAN SAMURAI", Unreal + MetaHuman](https://www.youtube.com/watch?v=C_Vy2dk36GY). **[title only]**

### Inferences
- With the user's GTX 1650 4 GB and 8 GB RAM, the existing Kurukshetra Unreal level is best used to render background plates on a rented GPU (Vast.ai RTX 3090/4090, see section 6) via Movie Render Queue as EXR or PNG. Composite those plates behind Blender character renders. This is the "final pixels from engine" idea from SGRB, scaled down.
- MetaHuman Animator's facial solve needs MetaHuman-topology heads. Transferring it to TRELLIS-generated Blender characters with Rhubarb shape keys is not straightforward. Its main value here would be if the series moved its characters into Unreal. This is an inference; the license terms for MetaHuman use outside UE were not verified.

### Gaps
- No source was found for the specific films "The Ancient" or "Rebirth" named in the brief. *Rebirth* is a Quixel/Epic real-time short as far as background knowledge goes, but this was not verified.
- Measured UE5 performance or VRAM numbers on a 4 GB GPU were not found.

## 4. Indian indie / solo mythology animation

### Takeaway
Searches found Indian Unreal and Blender mythology and historical shorts on YouTube. None could be opened, so creator names, team sizes and outputs are unverified. Epic's Shorts India Program shows that established Indian studios (Greengold, Toonz, Viga, Zebu, Holocraft) adopted Unreal for shorts by 2021.

### Cited Findings
- Shorts India Program participants and winners are listed in section 3. — [PCQuest](https://www.pcquest.com/unreal-engine-concludes-first-ever-shorts-challenge-india-shorts-india-program/)
- YouTube results, not opened **[title only]**:
  - ["Epic Mahabharata 3D Animation"](https://www.youtube.com/watch?v=zt-WdaRol4g)
  - ["Chaava: the last stand"](https://www.youtube.com/watch?v=Y4BQoD2Iqkw)
  - [Xandra 3D channel](https://www.youtube.com/@Xandra3D)
  - ["Making of INDIAN SAMURAI", Unreal + MetaHuman](https://www.youtube.com/watch?v=C_Vy2dk36GY)
  - ["Making a real-time short using Blender and Unreal"](https://www.youtube.com/watch?v=9jB6hxFXDvg)
- Earlier commercial precedents: [Mahabharat (2013 film)](https://en.wikipedia.org/wiki/Mahabharat_(2013_film)) and [Kurukshetra: The Great War of Mahabharata](https://en.wikipedia.org/wiki/Kurukshetra:_The_Great_War_of_Mahabharata) **[title only]**

### Gaps
- Channel names, subscriber counts, tools and team sizes for Indian solo mythology creators are unverified. The report writer should not name specific creators as solo without checking.
- Indian small-studio budgets or timelines for mythology series were not found.

## 5. Free or cheap mocap, AI keyframe tools and retargeting

### Takeaway
For a sword-and-bow chariot duel, the most useful cheap tools are Cascadeur (free for indie use under $100K revenue, physics-assisted keyframing) and a video-to-mocap service for body blocking. Rokoko Video is $20 to $40 per month and DeepMotion has a limited free tier. Move.ai's multi-camera capture gives the best quality without hardware, but it is credit-priced with no free tier listed. Expect cleanup on fast, occluded combat moves.

### Cited Findings (StraySpark, 24 Mar 2026; pricing changes often)
- Cascadeur is free for personal or indie use under $100K revenue, and Pro is $200/year for commercial use. Exports FBX. It is strong as a cleanup and physics-refinement tool rather than a pure capture tool. — [StraySpark](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)
- DeepMotion's free tier has limited monthly animation minutes, and paid plans start "in the low double digits" per month. Exports FBX, BVH and GLB. Body motion is good for locomotion, but complex moves produce more artifacts and hand output is coarse. — [StraySpark](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)
- Rokoko Video: Plus is $20/month and Pro is $40/month. The free tier limits recording length and export quality. Occlusion and poor lighting hurt results. — [StraySpark](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)
- Move.ai is credit-based (per second of video per tracked person), with no free tier listed. Its multi-camera body capture is the strongest no-hardware option the article covers. — [StraySpark](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)
- Other comparisons, not opened **[title only]**: [Viggle: AI mocap for Blender/Unreal](https://viggle.ai/blog/best-ai-motion-capture-tools-blender-unreal), [mimem.ai: best mocap software 2026](https://www.mimem.ai/guides/best-mocap-software), [Film Threat: 10 video-to-motion tools](https://filmthreat.com/features/10-best-ai-tools-for-turning-video-into-3d-character-motion/), [Kreatli: 11 suitless mocap tools](https://kreatli.com/blog/best-ai-powered-motion-capture-tools), [Littlewolf Labs: AI mocap compared, Oct 2026](https://news.littlewolflabs.com/posts/2026-10-18-ai-mocap-compared) (robots blocked), [aimocapfree.com](https://aimocapfree.com/), [Neolemon](https://www.neolemon.com/blog/best-ai-motion-capture-tools-for-character-animation/)

### Inferences
- Suggested workflow: record yourself (or a friend) with a phone doing sword, bow-draw and charioteer motions, then run it through a free-tier video-mocap service for blocking. Import into Cascadeur for physics-plausible weight in jumps, falls and arrow recoil. Export FBX and retarget onto Rigify with a retargeting add-on (e.g. Rokoko's free Blender plugin or Auto-Rig Pro's remap). Then key on twos over the top. The motion for an Arjuna vs Karna duel is mostly upper body on a moving platform, which suits capture-then-stylize well.
- Mocap on ones will clash with "hand keyframes on twos". Bake the mocap, then decimate it to twos (stepped interpolation) to keep a consistent style.

### Gaps
- Current pricing and free tiers for QuickMagic, Plask, FreeMoCap (open source), MediaPipe and Mixamo were not verified. Rokoko Vision's free tier specifics are also unverified, though the article covers "Rokoko Video".
- No verified write-up of Rigify retargeting was found.

## 6. Image-to-3D (TRELLIS.2, Hunyuan3D, Tripo, Meshy, Rodin)

### Takeaway
TRELLIS.2 is MIT-licensed and self-hosted. Upstream asks for a GPU with at least 24 GB VRAM, so the user's rented-L4 approach is about right (L4 is 24 GB). Hosted options trade money for convenience:
- Tripo Pro: $20/month equivalent, includes rigging.
- Rodin Creator: $30/month.
- Meshy's free tier is untextured and CC-BY only.

Hunyuan3D 2.1's open-weights license excludes EU, UK and South Korea users.

### Cited Findings (Cinevva guide, checked 8 Nov 2026)
- TRELLIS / TRELLIS.2 (Microsoft): self-hosted image input. Upstream requires an NVIDIA GPU with "at least 24 GB memory" and is tested on Linux. Model and code are MIT. Outputs textured PBR GLB. — [Cinevva](https://app.cinevva.com/guides/ai-3d-model-generators)
- Hunyuan3D 2.1 open weights:
  - Generates shape and PBR texture.
  - Uses the Tencent Hunyuan3D Community License, which excludes the EU, UK and South Korea, and requires a separate license above 1M MAU.
  - The hosted HunyuanTo3D 2.5 API ended service on 20 Oct 2026. Tencent points users to HY-3D-3.1 via TokenHub.
  — [Cinevva](https://app.cinevva.com/guides/ai-3d-model-generators)
- Tripo:
  - Free tier is 200 credits/month and 15 exports, H2.5 only, with public, non-commercial models.
  - Pro is $240/year (about $20/month) for 3,000 credits/month, private models and commercial use.
  - Rigging is a listed feature.
  — [Cinevva](https://app.cinevva.com/guides/ai-3d-model-generators)
- Meshy:
  - Free tier is 100 credits/month and 10 untextured Meshy 6 Lite downloads/month.
  - Free output is licensed CC BY 4.0 (attribution required).
  - Formats include GLB, FBX, OBJ and BLEND.
  — [Cinevva](https://app.cinevva.com/guides/ai-3d-model-generators)
- Rodin Gen-2.5 (Hyper3D):
  - Input is text or up to 5 images.
  - Creator is $30/month or $288/year with unlimited export. Business is $120/month.
  - Has quad mode output.
  — [Cinevva](https://app.cinevva.com/guides/ai-3d-model-generators)
- Hugging Face hosts the official [microsoft/TRELLIS.2-4B](https://huggingface.co/microsoft/TRELLIS.2-4B/blob/main/README.md) (a 4B-parameter model) and community GGUF/quantized ports such as [ChrisColeTech/TRELLIS.2-4B-GGUF](https://huggingface.co/ChrisColeTech/TRELLIS.2-4B-GGUF). There is also a Windows/low-VRAM-oriented fork, [IgorAherne/TRELLIS.2-stableprojectorz](https://github.com/IgorAherne/TRELLIS.2-stableprojectorz). **[title only]**
- Other comparisons, not opened **[title only]**: [Scenario: comparing generative 3D models](https://help.scenario.com/articles/1263568892-comparing-generative-3d-models), [3D AI Studio: 10 best image-to-3D 2026](https://www.3daistudio.com/3d-generator-ai-comparison-alternatives-guide/best-image-to-3d-tools-2026), [ai-game.dev comparison](https://ai-game.dev/blog/best-ai-3d-model-generators-for-games), [imageto3dapp: 7 models on one photo](https://www.imageto3dapp.com/blog/ai-image-to-3d-models-compared), [triposr.org: free image-to-3D 2026](https://triposr.org/blog/free-image-to-3d)

### Inferences
- An L4 on RunPod costs $0.69/hr (see section 7), so a TRELLIS.2 session of a few hours costs a few dollars. Vast.ai RTX 3090 or 4090 spot instances (24 GB) are cheaper still, at $0.04 to $0.20/hr on the date checked.
- No generator outputs animation-ready character topology. Hero characters (Arjuna, Karna, Krishna) will still need retopology or a base-mesh-and-wrap approach for clean face shape keys and deformation at the elbows and shoulders. AI meshes are best for props, the chariots, armor pieces and background soldiers.
- Meshy's free tier has CC-BY and untextured limits, and Tripo's free models are public and non-commercial. Neither fits a monetized YouTube series. Self-hosted TRELLIS.2 under MIT is the cleanest choice for licensing.

### Gaps
- Hunyuan3D 2.x/3 VRAM needs and TRELLIS.2's exact VRAM, speed and release date were not verified. There is also no head-to-head character-quality benchmark.

## 7. Low-spec render strategy: render farms, cloud GPUs, Colab/Kaggle, Azure for Students

### Takeaway
The cheapest realistic upgrade is to move from Cycles on CPU to EEVEE (or low-sample Cycles with denoising) on a GPU:
- SheepIt is free, points-based and supports both EEVEE and Cycles. Frames are visible to volunteers, which is fine for a public web series.
- Kaggle gives about 30 GPU hours a week on 2x T4, but its terms say personal and non-commercial, ML-related use.
- Vast.ai spot RTX 3090/4090 cost $0.04 to $0.20/hr (25 Nov 2026).

Azure for Students free credit generally does not allow GPU VMs.

### Cited Findings
- SheepIt (pricing checked 24 Apr 2026):
  - Costs €0, "the only render farm in this list that costs absolutely nothing".
  - Peer-to-peer: users earn points by contributing compute.
  - Blender only, supports Cycles and EEVEE, CPU and GPU.
  - Frames are visible to volunteers, so it is not for NDA work.
  — [Drop & Render 2026 comparison](https://dropandrender.com/en/blog/ultimate-render-farm-comparison-2026)
- Paid farm benchmark (500 frames at 5 min/frame on a single RTX 4090, 24 Apr 2026): Drop & Render €190, GridMarkets €201, Fox €205, GarageFarm €230, Ranch €467, RebusFarm €486. Drop & Render, GarageFarm and Ranch list EEVEE support. — [Drop & Render](https://dropandrender.com/en/blog/ultimate-render-farm-comparison-2026). Note that Drop & Render authored this comparison, so treat its own top ranking with caution.
- Cloud GPU prices, refreshed 25 Nov 2026, 05:10 UTC:
  - Vast.ai spot: RTX 3090 $0.04/hr, RTX A4000 $0.08/hr, RTX 4090 $0.20/hr, RTX 5090 $0.28/hr.
  - RunPod secure L4: $0.69/hr.
  - The same page's "popular" cards show RTX 4090 at $0.34/hr on RunPod, which conflicts with the table.
  — [MadeByAgents GPU rental prices](https://www.madebyagents.com/hardware/gpu-rental-prices)
- Kaggle (6 Nov 2026):
  - About 30 GPU hours/week ("or sometimes higher"), on 2x T4. The P100 was retired 15 Sep 2026.
  - 12 h sessions, about 29 GB RAM, 20 GB of /kaggle/working storage. Free, with no paid plan.
  — [Fastero: Kaggle vs Colab 2026](https://fastero.com/blog/kaggle-vs-colab)
- Colab (6 Nov 2026):
  - Free tier is one T4, with an unpublished quota and up to 12 h sessions.
  - Pay-as-you-go is $9.99 per 100 compute units, Pro is $9.99/month and Pro+ is $49.99/month.
  — [Fastero](https://fastero.com/blog/kaggle-vs-colab)
- Headless Blender on Kaggle (tested 7 Nov 2026):
  - Setup: Blender 4.2 LTS Linux build, run with `-b`, OptiX/CUDA on 2x T4 (15 GB each).
  - Speed: one 1080p 128-sample Cycles still took about 30 s including kernel load.
  - A second concurrent job on the same account was cancelled. EEVEE was not tested.
  - The author notes that Kaggle terms limit use to personal, non-commercial, ML/data-science-related activity, and advises against client work. The author sells rendering services.
  — [DEV Community (Amrendra Singh)](https://dev.to/amrendra_singh_c700783152/render-blender-online-free-headless-on-a-kaggle-gpu-21jo)
- Azure for Students / free-credit GPU restrictions, Microsoft Q&A threads not opened **[title only]**: ["Free credits do not allow launching GPU-accelerated instances"](https://learn.microsoft.com/en-us/answers/questions/1616602/free-credits-do-not-allow-launching-gpu-accelerate), ["Why am I unable to deploy not even a single GPU in Azure?"](https://learn.microsoft.com/en-us/answers/questions/693791/why-am-i-unable-to-deploy-not-even-a-single-gpu-in), ["Clarification on GPU access after upgrading Azure Student subscription"](https://learn.microsoft.com/en-us/answers/questions/2157302/clarification-on-gpu-access-after-upgrading-azure), [Tech Community: SKU quota and policy restrictions on Azure for Students](https://techcommunity.microsoft.com/discussions/microsoft-learn-for-educators/sku-quota-and-policy-restrictions-on-azure-for-students-and-free-subscriptions/4525160)
- More render-farm guides, not opened **[title only]**: [RenderJuice: best Blender render farms 2026](https://www.renderjuice.com/blog/best-blender-render-farms-2026), [RadarRender guide](https://radarrender.com/blender-render-farms/), [SheepIt home](https://www.sheepit-renderfarm.com/home)

### Inferences (concrete recommendation for this setup)
- **Primary: render on SheepIt.**
  - Make the PC earn points while the user is away. A GTX 1650 can render others' frames, and SheepIt lets the GPU contribute.
  - Submit per-shot .blend files with packed textures.
  - It is public content anyway, and the cost is €0.
- **Burst rendering: Vast.ai RTX 3090/4090 spot at $0.04 to $0.20/hr.**
  - Run headless Blender (`blender -b shot.blend -a`) with EEVEE, which needs a GPU and works headless on Linux with EGL in Blender 4.2+.
  - Alternatively, run Cycles at 32 to 64 samples with OptiX denoise.
  - Rough illustration: if a stylized EEVEE 1080p frame takes about 2 to 5 s on a 4090, 2,160 frames for the duel is about 1.5 to 3 GPU-hours, or about $0.30 to $1 at spot prices. This is an extrapolation, not measured, and spot instances can be preempted.
- **Kaggle**: technically workable and free, but its terms frame it as ML-related and non-commercial. Treat it as a gray zone for a monetized series. Keep the TRELLIS/ML work there and avoid using it for production renders.
- **Local PC (GTX 1650 4 GB, 8 GB RAM)**:
  - Use it for EEVEE lookdev and playblasts at reduced texture sizes, with simplify enabled and the texture limit at 1K to 2K.
  - Avoid final Unreal UE5 Lumen renders on it.
  - 8 GB system RAM is the bigger bottleneck. Split the duel into per-shot files with linked or proxy environments.
- **Unreal Kurukshetra plates**: render on a rented 24 GB card. A Vast.ai 3090 with Windows is not always available; RunPod or Vast Linux with UE's Linux build is possible but adds setup.
- **Azure Students**: don't count on any GPU. Use the CPU credit only for ffmpeg, the Rhubarb batch, or as a SheepIt CPU contributor if that is permitted, which was not verified.

### Gaps
- No measured EEVEE-vs-Cycles frame times on a GTX 1650 or T4 for stylized scenes were found. SheepIt's current points/queue speed and its VRAM limits for GPU jobs were not verified. Azure Student GPU policy text was not read.

## 8. Lip sync, voice and music

### Takeaway
Rhubarb Lip Sync remains the standard free lip-sync engine in Blender through maintained add-ons, including the "NG" fork on GitHub and on Superhive/Blender Market. Free Hindi/Indian TTS and music libraries could not be verified this session.

### Cited Findings
- Rhubarb Blender add-ons exist: the original [scaredyfish/blender-rhubarb-lipsync](https://github.com/scaredyfish/blender-rhubarb-lipsync), the maintained [Premik/blender_rhubarb_lipsync_ng](https://github.com/Premik/blender_rhubarb_lipsync_ng) (also listed on [Blender Market/Superhive](https://blendermarket.com/products/rhubarb-lipsync-ng)), and an updated fork [AidanCaruso/blender-rhubarb-lipsync-update](https://github.com/AidanCaruso/blender-rhubarb-lipsync-update). The Blender Extensions platform also has an [iocgpoly Lip Sync add-on](https://extensions.blender.org/add-ons/iocgpoly-lip-sync/), and there is a [DEV post on auto lip sync in Blender 5 (2026)](https://dev.to/codeideal/auto-lip-sync-inside-blender-5-2026-for-3d-2d-287g). **[title only]**
- MetaHuman Animator's audio-driven lip sync is "strong", but it is Unreal/MetaHuman only. — [StraySpark](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)

### Gaps
- Open-source Hindi/Sanskrit TTS (e.g. AI4Bharat IndicTTS, Coqui XTTS, Kokoro) quality and licenses, and free music libraries (YouTube Audio Library, Pixabay, Free Music Archive), were not verified this session.

## 9. Real numbers: team sizes, timelines, minutes per month

### Takeaway
The only hard numbers verified are Flow's (about 20 core people, 2 to 5 at a time, about 5.5 years, about $3.8M, about 84 minutes per background knowledge) and SGRB's (one episode filmed every two weeks with a crew roughly a third to a half of traditional). No verified source gives "minutes per month" for a solo creator.

### Cited Findings
- Flow: core team about 20, 2 to 3 people in the studio most of the time, and solo for the first years. — [Fast Company](https://www.fastcompany.com/91232740/flow-movie-turned-a-4-million-budget-into-an-animated-work-of-art). Also 3 to 5 at a time. — [80.lv](https://80.lv/articles/award-winning-flow-s-director-breaks-down-how-blender-made-the-film-possible). Production began 2019 and took about 5.5 years. — [Wikipedia](https://en.wikipedia.org/wiki/Flow_(2024_film))
- SGRB: an episode filmed every two weeks, and a traditional pipeline would need 4 to 5 directors and 2 to 3 times the crew. — [AWN](https://www.awn.com/animationworld/super-giant-robot-brothers-milestone-virtual-animation-production)

### Inferences
- Rough planning numbers derived from the above, not sourced:
  - If Flow's roughly 84 minutes took roughly 5.5 years with about 3 people on average, that is about 1.3 finished minutes per month for the team, or about 0.4 minutes per person-month, at feature quality.
  - A solo creator using AI-generated assets and rougher animation on twos might reach 1 to 2 minutes per month. Episode 1 (90 s duel plus 45 s of story, about 2.25 min) is then about 1.5 to 3 months of focused work.
- Plan the duel's 22 to 24 shots around reuse:
  - one chariot rig
  - a looping wheel and horse cycle
  - an Unreal plate per camera angle
  - Grease Pencil arrows and astra FX
  - heavy use of holds and speed-ramps (a stylized-anime action grammar)

### Gaps
- No verified per-minute cost or monthly output data from solo YouTube animators or Indian small studios was found. Reddit practitioner threads were not reached.
