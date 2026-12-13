# 06 — AI video and AI-assisted animation tools (status 2026-12-05)

Researcher 6 of 6. Scope: closed and open video models, 2D/anime AI tools, lip-sync and voice, upscaling and interpolation, platform rules, and case studies. Each one is judged against the creator's plan: AI only for B/C shots (wides, crowds, sky, water, slow close-ups), always image-to-video from their own 3D renders or locked key frames, and 3D rigs for all hero action.

Conventions: **[fetched]** means I read the page. **[search]** means I saw it only as a search-result title or snippet, so treat it as weaker. **UNVERIFIED** means the claim comes from a single secondary source or a snippet. Prices are list prices in USD on the date shown and they change often.

---

## 1. Key findings

### 1.1 The landscape has moved since the Veo test
- **Sora is gone.** OpenAI announced on 24 Mar 2026 that the Sora app would be discontinued ([Axios](https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app), [Engadget](https://engadget.com/ai/openai-is-shutting-down-its-sora-video-generation-app-211023358.html), [CBS](https://www.cbsnews.com/news/sora-ai-openai-discontinues)) [search]. A secondary source says Sora 2 and the Videos API shut down on **24 Sep 2026** ([dev.to](https://dev.to/mr_manushukla/sora-2-and-the-videos-api-shut-down-on-24-september-2026-the-migration-and-the-real-cost-per-second-bek)) [search; exact API date UNVERIFIED]. Lesson: don't build a pipeline that depends on one closed vendor. The OpenAI-backed AI feature *Critterz* missed its planned Cannes 2026 debut after the Sora shutdown and went looking for a new tech partner ([TNW](https://thenextweb.com/news/critterz-misses-cannes-openai-sora-shutdown), [Bloomberg Gov](https://news.bgov.com/artificial-intelligence/ai-film-critterz-looks-for-tech-partner-after-openai-correct)) [search].
- **The current closed frontier (Dec 2026):** Kling 4.0 / 4.0 Flash, Kling 3.0 / 3.0 Omni / O1; Seedance 2.0 / 2.5 / 2.5 Flash; Veo 3.1 (Standard / Fast / Lite); Google "Gemini Omni Flash" 1.1 / 1.2; Runway Gen-4.5 and Aleph 2.0; Wan 3.0 / 3 Prime (hosted); MiniMax Hailuo 3 / H3; Grok Imagine 1.5; "HappyHorse 1.0". All of these appear with per-second prices on Runway's API pricing page ([Runway API pricing](https://docs.dev.runwayml.com/guides/pricing/)) [fetched]. That one page is a good single place to compare vendors.
- **Kling official API prices** ([Kling pricing](https://kling.ai/document-api/pricing/base/video.md)) [fetched]:
  - Kling 4.0, no input video: $0.157/s at 720p, $0.235/s at 1080p, $0.549/s at 4K.
  - Kling 4.0 Flash: $0.094/s (720p only).
  - Kling 3.0 without audio: $0.084/s at 720p, $0.112/s at 1080p.
  - Kling 2.6 without audio: $0.042/s at 720p, $0.07/s at 1080p.
  - Motion Control (drive the motion with a reference video) on 3.0: $0.126/s at 720p, $0.168/s at 1080p.
  - Lip Sync: $0.07 per 5 s.
  - Kling 3.0 marketing claims multi-shot "Director mode", 15 s clips and Elements/character references ([Kling 3.0 blog](https://kling.ai/blog/kling-video-3-0-ai-director-features-guide), [15 s blog](https://kling.ai/blog/kling-3-15s-video-narrative-control-duration)) [search].
- **Veo 3.1 (Gemini API)** ([Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)) [fetched]:
  - Standard: $0.40/s at 720p and 1080p, $0.60/s at 4K.
  - Fast: $0.10–0.12/s ($0.30/s at 4K).
  - **Lite:** $0.05/s at 720p, $0.08/s at 1080p.
  - Prices include audio, and you are charged only if a video is generated.
  - Veo 3.1 has first/last-frame and "ingredients" (reference image) modes ([Google dev blog](https://developers.googleblog.com/en/introducing-veo-3-1-and-new-creative-controls-in-the-gemini-api)) [search].
  - The creator has already rejected Veo for action. It may still be fine as a cheap option for B/C shots.
- **Seedance 2.0** launched 12 Feb 2026 ([ByteDance Seed](https://seed.bytedance.com/en/blog/official-launch-of-seedance-2-0?view_from=blog)) [fetched].
  - Up to 15 s, multi-shot, with audio.
  - It accepts **up to 9 images, 3 video clips and 3 audio clips** as references, and it can copy camera movement from a reference video.
  - Using a real person as a reference requires identity verification or legal authorisation.
- **Seedance 2.5** (around Aug 2026) is reported to do 30 s in a single pass with "flexible referencing" ([Seed blog](https://seed.bytedance.com/en/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5), [howaiworks](https://howaiworks.ai/seedance-2-5-launch-2026/)) [search]. Runway price: $0.30/s at 720p, $0.68/s at 1080p, plus charges for input video ([Runway API pricing](https://docs.dev.runwayml.com/guides/pricing/)) [fetched].
- **Runway** (API, 1 credit = $0.01) ([Runway API pricing](https://docs.dev.runwayml.com/guides/pricing/)) [fetched]:
  - Gen-4.5: $0.12/s.
  - Gen-4 Turbo: $0.05/s.
  - **Aleph 2.0** (video-to-video editing and restyle): $0.28/s.
  - **Act-Two** (performance transfer): $0.05/s.
  - There is no "Gen-5" on the page.
- **Luma Ray3 Modify** (Dec 2025) restyles video-to-video. It keeps the source performance and adds start/end keyframes and character references ([TechCrunch](https://techcrunch.com/2025/12/18/luma-releases-a-new-ai-model-that-lets-users-generate-a-video-from-a-start-and-end-frame), [Luma](https://lumalabs.ai/news/ray3-modify)) [search]. Prices not verified.
- **Pika** has changed from a model maker into a studio that routes jobs to other vendors' models, and in Sep 2026 it advertised Seedance generations at cut prices ([AlphaSignal](https://alphasignal.ai/news/pika-rebuilds-into-a-full-creative-studio-routing-across-seven-ai-tools), [Digg](https://digg.com/ai/x3ajyjjf)) [search; UNVERIFIED detail].
- **Midjourney video:** I found only V1 (Jun 2025, image-to-video, about 5 s clips) in search ([TechCrunch](https://techcrunch.com/2025/06/18/midjourney-launches-its-first-ai-video-generation-model-V1)) [search]. I did not find a 2026 V2, so that is UNVERIFIED.
- **Vidu Q3** exists (comparison pages) ([gradually.ai](https://www.gradually.ai/en/ai-video-model-comparison/vidu-q3-vs-pika-2-5/)) [search]. Price not verified.

### 1.2 Open weights you can run on the RTX 5090 (32 GB)
- **The Wan line is mostly closed now.**
  - Wan 2.1 and **Wan 2.2 are Apache 2.0**, still the latest Wan with confirmed official weights ([WaveSpeed check, 25 Aug 2026](https://wavespeed.ai/blog/video-model-access/is-wan-3-0-open-source/)) [fetched].
  - Wan 2.5 weights never shipped, and 2.6 is API-only ([wan27.org](https://wan27.org/blog/wan-3-open-source)) [fetched].
  - **Wan 3.0 (Aug 2026, up to 30 s at 1080p with audio) is hosted only.** WaveSpeed found no Wan 3.0 checkpoint on Wan-AI Hugging Face. wan27.org claims Apache 2.0 open weights at 1.3B and 14B, but it cites only secondary sources. **Treat Wan 3.0 as NOT open** until a Wan-AI Hugging Face card exists.
  - Wan 2.7 being "partially open" is UNVERIFIED (wan27.org only).
- **Wan 2.2 ecosystem: the best fit for render-driven control.**
  - **VACE** handles pose, depth and edge control and reference-to-video. **Wan2.2-Animate** does character animation and replacement driven by a reference video.
  - Both have official ComfyUI templates ([ComfyUI Wan2.2 Animate](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate), [RunComfy VACE pose workflow](https://www.runcomfy.com/comfyui-workflows/wan-2-2-vace-in-comfyui-pose-driven-motion-video-workflow), [Blender to ComfyUI AI Renderer 2.0](https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output)) [search].
  - Clips are about 5 s at 480p or 720p and 24 fps (TI2V-5B: 1280×704) ([InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)) [fetched].
  - The A14B checkpoints need Q4/Q8 GGUF or fp8 with offloading on consumer cards.
- **Wan 2.2 character LoRA on a 5090** (ai-toolkit, 4-bit, one MoE expert at a time):
  - About 1.3 h to a usable checkpoint and about 2.2 h for 2,500 steps, trained on 28 identity-consistent images, trigger word only.
  - Identity held through turns and changes of style or outfit.
  - One anime clip took about 14 min to generate; the clip length was not stated, so I can't give seconds of video per minute.
  - Source: [ai-muninn](https://ai-muninn.com/en/blog/train-character-lora-wan22-rtx5090) [fetched].
- **LTX-2.5** (Lightricks, Aug 2026, about 22B DiT, Gemma-based text encoder) ([HF card](https://huggingface.co/Lightricks/LTX-2.5)) [fetched].
  - Image-to-video with frame-indexed image conditioning, which allows several key frames placed at specific frames.
  - Multi-shot, native audio, and an NVFP4 checkpoint for Blackwell cards (which includes the 5090).
  - Official ComfyUI templates, and LoRA / IC-LoRA training with the LTX-2 Trainer.
  - **Licence:** the LTX-2.x Community License is free for commercial use under $10M annual revenue.
  - Publisher minimum is "32GB+ VRAM" per InsiderLLM, so the 5090 is the only single consumer card that meets it ([InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)) [fetched].
  - LTX-2.3 (Mar 2026) is the legacy, lighter version (NVIDIA guide: 16 GB).
- **HunyuanVideo 1.5** (Nov 2025):
  - 14 GB with offloading, 480p/720p at about 5 s, with step-distilled image-to-video (I2V).
  - Tencent Hunyuan Community License **excludes EU, UK and South Korea**. India is not excluded, but the creator should read the licence before using it.
  - Source: [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/) [fetched], [HF](https://huggingface.co/tencent/HunyuanVideo-1.5) [search].
- **MiniMax H3** (Aug 2026, about 33B) has open weights, but the licence **excludes US, EU, UK and Korea**, and revenue over $20M needs permission. The smallest int8 is 42.5 GB, which **does not fit in 32 GB** without heavy offload ([InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)) [fetched]; [DeepLearning.AI](https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open) [search].
- **Others:**
  - SkyReels-V3: own licence, under 24 GB, 5–30 s extension.
  - Kandinsky 5.0 Lite: MIT, 12 GB.
  - Mochi 1: Apache 2.0, older, 480p.
  - CogVideoX: outdated, 720×480 at 8 fps.
  - Sources: [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/) [fetched].
  - FramePack runs long next-frame I2V in 6 GB, built on HunyuanVideo ([Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/framepack-can-generate-ai-videos-locally-with-just-6gb-of-vram)) [search].
  - Step-Video: not researched (no budget left).

### 1.3 AI for 2D/anime work (brief)
- **ToonCrafter** (2024) does in-betweening between two key frames.
- **ToonComposer** (TencentARC, ICLR 2026) merges in-betweening and colourisation into one "post-keyframing" step that takes sparse key sketches. Weights are on HF ([arXiv](https://arxiv.org/abs/2508.10881), [HF](https://huggingface.co/TencentARC/ToonComposer)) [search]. Its licence was not checked.
- It could be useful for **hand-drawn 2D FX** (fire, astras, smoke): draw key frames and let it fill the in-betweens, then fix them by hand.
- Survey: [Generative AI for Cel-Animation](https://arxiv.org/html/2501.06250v4) [search].
- **Toei Animation** said in its May 2025 financial report that it plans to use AI across production steps (backgrounds, colouring, in-betweening). After backlash it denied current use ([Anime Corner](https://animecorner.me/toei-animation-ai-backlash-denies/), [Cartoon Brew](https://www.cartoonbrew.com/tech/japans-toei-is-using-ai-tools-to-speed-up-animation-production-206801.html)) [search].
- **Netflix Japan's "The Dog & The Boy"** (Jan 2023, WIT Studio / Rinna) used AI backgrounds, said to be because of a "labour shortage". Artists objected strongly ([Vice](https://www.vice.com/en/article/netflix-anime-dog-and-the-boy-ai-generated-art), [Fortune](https://fortune.com/2023/02/02/netflix-japan-ai-anime-backlash-labor-shortage/)) [search].
- **China's AI micro-dramas / "AI manju":**
  - One report counts 490,000 AI micro-dramas in 9 months of 2026 ([Business Today MY](https://www.businesstoday.com.my/2026/11/29/china-releases-490000-ai-micro-drama-in-nine-months-serving-850-million-cumulative-viewers/)).
  - Another says about 470 a day, with "99.9% reach no one" ([Xataka](https://www.xataka.com/streaming/china-se-producen-470-series-hechas-ia-al-dia-99-9-ellas-no-llega-a-nadie)).
  - Caixin covers how AI took over the industry in about 90 days ([Caixin](https://www.caixinglobal.com/2026-06-01/cover-story-how-ai-took-over-chinas-micro-drama-industry-in-90-days-102449814.html)).
  - All [search]. Lesson: volume is cheap, and getting attention is the hard part.
- **"Mahabharat: Ek Dharmayudh"** (JioHotstar, Collective Media Network, premiered 25 Oct 2025, weekly):
  - Viewers mocked anachronistic AI props: a modern bedside table with drawers, a "missing wireless charger" joke, and a framed photo of a man in a suit ([Business Today](https://www.businesstoday.in/trending/entertainment/story/ikea-us-time-bhi-raha-hoga-netizens-on-ai-mahabharat-series-with-modern-props-in-ancient-setting-500640-2025-11-03)) [fetched].
  - Other press reports a mix of backlash and praise, and the producer defends it as "engineering, not mindless prompting" ([THR India](https://www.hollywoodreporterindia.com/features/interviews/vijay-subramaniam-on-ai-mahabharata-anurag-kashyaps-critique-and-future-of-mid-tier-films-they-will-go-into-oblivion), [123telugu](https://www.123telugu.com/mnews/ott-ai-made-mahabharat-on-jio-hotstar-faces-backlash-heres-why-hk.html?amp=1)) [search].
  - JioStar treated AI-made shows as a real business bet as of Jul 2026 ([Startup Fortune](https://startupfortune.com/jiostar-is-turning-ai-made-shows-into-a-real-streaming-bet/)) [search].
  - **Direct lesson:** every AI frame needs a period-accuracy check for props, set dressing and costume. Locked key frames from the creator's own assets largely remove this risk.

### 1.4 Lip-sync, avatars, voice
- **Open lip-sync licences** ([Creative AI News, Sep 2026](https://www.creativeainews.com/articles/open-source-lip-sync-licenses-commercial-use-2026/)) [fetched]:

  | Model | Licence | VRAM / notes |
  |---|---|---|
  | **LatentSync** | Apache 2.0 | 8 GB (v1.5), 18 GB (v1.6 at 512²) |
  | **MuseTalk** | MIT | 4 GB minimum |
  | LongCat-Video-Avatar 1.5 | MIT | — |
  | **Wav2Lip** | **commercial use prohibited** (trained on LRS2 data) | — |

  Also check the dataset terms behind each model's weights, not just the code licence.
- For stylised 3D heroes, **lip-sync in Blender is usually better** (rig visemes driven by audio, for example with Rhubarb). It stays consistent with the painterly render. AI lip-sync on top of a stylised render can smear the paint look; that point is my judgement, not something I verified.
- **Closed avatar and lip-sync tools:** Kling Lip Sync is $0.07 per 5 s ([Kling pricing](https://kling.ai/document-api/pricing/base/video.md)) [fetched]. OmniHuman 1.5 is available via BytePlus and Hedra, and Hedra Character-3 exists ([Hedra](https://www.hedra.com/models/video/bytedance/omnihuman-15)) [search]. Prices not verified.
- **Indic TTS:**
  - **IndicF5** (AI4Bharat): MIT per the HF card. It covers 11 languages including **Hindi and Telugu, but not Sanskrit**, clones a voice from a reference clip, and is gated with a "only clone voices you have permission for" clause ([HF](https://huggingface.co/ai4bharat/IndicF5)) [fetched]. The card points users to "Indic-Speak" (22 languages) as the newer model.
  - **For Sanskrit:** IISc's **Vagdhenu**, a metre-aware shloka-to-chant TTS (2026) ([arXiv](https://arxiv.org/pdf/2608.26146)) [search; licence UNVERIFIED].
  - **svara-TTS** is another open multilingual Indic TTS ([HF blog](https://huggingface.co/blog/kenpath/svara-tts-open-multilingual-speech-for-india)) [search].
  - **IndexTTS 2.5** has a technical report ([arXiv](https://arxiv.org/abs/2601.03888)) [search]. Its licence and Indic support are UNVERIFIED; the IndexTTS2 licence was reportedly custom, so check before using it.
  - **ElevenLabs** has an India push and Hindi voice cloning ([ElevenLabs blog](https://elevenlabs.io/blog/voice-ai-for-india-scale)) [search]. Paid plans include commercial rights (standard practice, not re-verified). Sanskrit quality is unverified, so test it.
  - Recommendation: **record human voices for heroes.** Use TTS only for scratch tracks and animatics.

### 1.5 Upscaling and interpolation for finals
- **SeedVR2** (ByteDance) has a ComfyUI node and is Apache 2.0 per the HF readme snippet ([GitHub numz](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler), [ComfyUI docs](https://docs.comfy.org/tutorials/utility/seedvr2)) [search].
- **RIFE and GIMM-VFI** are available in ComfyUI-Frame-Interpolation and official GIMM templates ([GitHub](https://github.com/Fannovel16/ComfyUI-Frame-Interpolation), [ComfyUI GIMM](https://comfy.org/workflows/utility_gimm_frame_interpolation-268307c5793e/)) [search].
- **Do not interpolate hand-drawn 2D FX or stylised animation that is animated on 2s.** It destroys the timing. Interpolate only AI B-roll if needed, or render 24 fps straight from Blender.
- **Topaz Video:** subscription model, with "Starlight" diffusion upscaling ([Topaz docs](https://docs.topazlabs.com/sales-account-licensing/before-you-buy/is-our-software-a-subscription)) [search]. Price not verified.
- Runway also sells Enhance Frame Rate and a Magnific video upscaler through its API ([Runway API pricing](https://docs.dev.runwayml.com/guides/pricing/)) [fetched].

### 1.6 YouTube rules (status Dec 2026)
- **July 2025:** the "repetitious content" rule was renamed **"inauthentic content"**.
- **July 2026 clarification:** YouTube spelled out three categories that make a channel ineligible for monetisation:
  1. Generic or repetitive content: templated, mass-produced AI with no creator perspective.
  2. "Unsatisfying or off-putting" content: for example, stitched-together unrelated AI clips.
  3. AI personas presented as experts on sensitive topics (health, legal, financial, political).
  - YouTube describes this as a clarification of existing rules, not a new policy ([Tubefilter, 13 Jul 2026](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)) [fetched]; [TechCrunch](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/) [search].
- **AI labels (27 May 2026):**
  - YouTube now **automatically detects and labels** significant photorealistic AI use when the creator does not disclose it.
  - Content that is **animated or unrealistic** does not get the prominent label; its disclosure appears only in the expanded description.
  - A label does not affect recommendations or monetisation, per YouTube.
  - Source: [YouTube blog](https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/?pubDate=20260527) [fetched].
- **Practical takeaway:** a hand-authored animated series with AI B-roll is low risk under these rules. Tick the disclosure box when AI shots are realistic-looking, and keep a production log as proof of original work.

---

## 2. Comparison table

Price notes: "/s" is per second of output. Open-model VRAM is approximate.

| Tool / model | Open / closed | Price or VRAM | Max length / res | Control | Commercial licence | Fit | Source |
|---|---|---|---|---|---|---|---|
| Kling 3.0 / 3.0 Omni | Closed | $0.084/s 720p, $0.112/s 1080p (no audio); Motion Control $0.126–0.168/s | 15 s multi-shot (blog); up to 4K | Start/end frame, Elements (character refs), multi-shot director, motion control | Paid plans; check ToS | **Maybe** (B/C I2V fallback) | [Kling pricing](https://kling.ai/document-api/pricing/base/video.md) [fetched]; [Kling blog](https://kling.ai/blog/kling-video-3-0-ai-director-features-guide) [search] |
| Kling 4.0 / 4.0 Flash | Closed | $0.157/s 720p, $0.235/s 1080p; Flash $0.094/s | Length not stated on price page | Reference video, video character elements | Paid; check ToS | Maybe | [Kling pricing](https://kling.ai/document-api/pricing/base/video.md) [fetched] |
| Veo 3.1 / Fast / Lite | Closed | $0.40 / $0.10–0.12 / $0.05–0.08 per s | 8 s base (from memory, UNVERIFIED); up to 4K (not Lite) | First/last frame, ingredients | Paid API OK | Skip for action (already tested); **Maybe (Lite)** for cheap B-roll | [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing) [fetched] |
| Seedance 2.0 / 2.5 | Closed | 2.0: $0.30/s 720p; 2.5: $0.30/s 720p, $0.68/s 1080p (via Runway) | 15 s (2.0); 30 s reported (2.5) | 9 images + 3 video + 3 audio refs; camera copied from reference video | Real-face refs need verification | **Maybe** (strongest reference control) | [Seed blog](https://seed.bytedance.com/en/blog/official-launch-of-seedance-2-0?view_from=blog), [Runway pricing](https://docs.dev.runwayml.com/guides/pricing/) [fetched] |
| Runway Gen-4.5 | Closed | $0.12/s | — | I2V, references | Paid OK | Maybe | [Runway pricing](https://docs.dev.runwayml.com/guides/pricing/) [fetched] |
| Runway Aleph 2.0 | Closed | $0.28/s (56-credit min) | — | Video-to-video edit and restyle | Paid OK | **Maybe** (restyle Blender clay renders for crowds/env) | same |
| Runway Act-Two | Closed | $0.05/s | — | Performance transfer from video | Paid OK | Skip for heroes (you have rigs); maybe for crowd faces | same |
| Luma Ray3 Modify | Closed | Not verified | — | V2V restyle that keeps performance, start/end keyframes, character ref | Paid plans | Maybe | [Luma](https://lumalabs.ai/news/ray3-modify) [search] |
| Hailuo 3 (MiniMax) | Closed | $0.10/s 768p, $0.15/s 2K (+$0.02 per ref image) via Runway | — | Ref images | Paid | Maybe | [Runway pricing](https://docs.dev.runwayml.com/guides/pricing/) [fetched] |
| Wan 3.0 / 3 Prime | Closed (hosted) | $0.05–0.20/s (Prime $0.068–0.28/s) via Runway | 30 s, 1080p, audio | I2V | Paid API | Maybe | [Runway pricing](https://docs.dev.runwayml.com/guides/pricing/), [WaveSpeed](https://wavespeed.ai/blog/video-model-access/is-wan-3-0-open-source/) [fetched] |
| Pika | Closed, now a reseller studio | — | — | Routes to other models | — | Skip | [AlphaSignal](https://alphasignal.ai/news/pika-rebuilds-into-a-full-creative-studio-routing-across-seven-ai-tools) [search] |
| Midjourney Video | Closed | Not verified | About 5 s per clip (V1) | I2V | Subscription | Skip (weak control) | [TechCrunch](https://techcrunch.com/2025/06/18/midjourney-launches-its-first-ai-video-generation-model-V1) [search] |
| Vidu Q3 | Closed | Not verified | — | Reference-to-video | — | Skip (not evaluated) | [gradually.ai](https://www.gradually.ai/en/ai-video-model-comparison/vidu-q3-vs-pika-2-5/) [search] |
| Sora 2 | **Discontinued** | — | — | — | — | Skip | [Axios](https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app) [search] |
| **Wan 2.2 (TI2V-5B / A14B) + VACE + Animate** | Open | 5B fits about 8–24 GB; A14B fits 32 GB with fp8/GGUF + offload | About 5 s, 480p/720p, 24 fps | I2V, first/last frame, VACE depth/pose/edge, Animate (reference video), LoRA | **Apache 2.0** | **Adopt** | [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/), [WaveSpeed](https://wavespeed.ai/blog/video-model-access/is-wan-3-0-open-source/) [fetched] |
| **LTX-2.5** | Open weights | "32GB+" official; NVFP4 for Blackwell; int8 21.5 GB | 121-frame examples; 1080p, 4K via upscaler | Multi-image frame-indexed conditioning (key frames), IC-LoRA, LoRA, audio | **Free under $10M revenue** | **Adopt** (second engine) | [HF card](https://huggingface.co/Lightricks/LTX-2.5), [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/) [fetched] |
| HunyuanVideo 1.5 | Open weights | 14 GB with offload (24 GB in ComfyUI) | About 5 s, 720p (1080p via SR) | I2V, step-distilled | Tencent licence; excludes EU/UK/KR | Maybe | [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/) [fetched] |
| MiniMax H3 | Open weights (restricted) | 42.5 GB int8 minimum, too big for the 5090 | 4–15 s | Editing/multimodal | Excludes US/EU/UK/KR | Skip | same |
| SkyReels-V3 | Open | Under 24 GB | 720p, 5–30 s extension | I2V, extension | Skywork licence (check) | Maybe | same |
| FramePack | Open | 6 GB | Long I2V | I2V | Based on Hunyuan licence (check) | Skip / test | [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/framepack-can-generate-ai-videos-locally-with-just-6gb-of-vram) [search] |
| CogVideoX / Mochi 1 | Open | Low / under 20 GB | 720×480 at 8 fps / 480p | Basic | — / Apache 2.0 | Skip (outdated) | [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/) [fetched] |
| ToonCrafter / ToonComposer | Open | Not verified | Short | Key frames to in-betweens (+ colour) | Not verified | **Maybe** (2D FX in-betweens) | [arXiv](https://arxiv.org/abs/2508.10881) [search] |
| LatentSync 1.6 | Open | 18 GB | 512² face | Audio-driven lips | Apache 2.0 | Maybe (crowd/minor faces) | [Creative AI News](https://www.creativeainews.com/articles/open-source-lip-sync-licenses-commercial-use-2026/) [fetched] |
| MuseTalk 1.5 | Open | 4 GB minimum | — | Audio-driven lips | MIT | Maybe | same |
| Wav2Lip | Open code | — | — | — | **Commercial prohibited** | Skip | same |
| IndicF5 | Open | — | — | Voice-clone TTS (Hindi, Telugu; not Sanskrit) | MIT (gated, consent clause) | Maybe (scratch VO) | [HF](https://huggingface.co/ai4bharat/IndicF5) [fetched] |
| ElevenLabs | Closed | Not verified | — | TTS, voice clone, Hindi | Paid tiers commercial | Maybe (scratch/temp VO) | [ElevenLabs](https://elevenlabs.io/blog/voice-ai-for-india-scale) [search] |
| SeedVR2 | Open | Not verified | Video upscaling | — | Apache 2.0 (readme snippet) | **Adopt** (B-roll upscaling) | [GitHub](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) [search] |
| RIFE / GIMM-VFI | Open | Low | — | Interpolation | Check each repo | Adopt for AI B-roll only | [GitHub](https://github.com/Fannovel16/ComfyUI-Frame-Interpolation) [search] |
| Topaz Video | Closed desktop | Subscription (price not verified) | — | Upscale, Starlight | Commercial OK | Maybe | [Topaz docs](https://docs.topazlabs.com/sales-account-licensing/before-you-buy/is-our-software-a-subscription) [search] |

---

## 3. Recommended AI stack on the RTX 5090, and where never to use AI

### 3.1 Local stack (main engine, free per shot, licences fine for a solo creator)
1. **ComfyUI** (current portable build with CUDA 12.8+ for Blackwell).
2. **Wan 2.2.** I2V A14B in fp8 or Q8 GGUF, plus TI2V-5B for fast previews. Add the **VACE** module for depth and pose control and **Wan2.2-Animate** for reference-video-driven secondary characters. Licence: Apache 2.0.
3. **LTX-2.5** (NVFP4 or int8 checkpoint). Use it for longer B/C shots, multi-key-frame conditioning (place your own key frames at frame indices) and fast iteration. Licence: free under $10M revenue.
4. **Style and character LoRAs** trained with ai-toolkit or musubi-tuner on 20–30 of your own painterly renders per character or environment. Expect about 1.3–2.2 h per Wan 2.2 LoRA on the 5090 ([ai-muninn](https://ai-muninn.com/en/blog/train-character-lora-wan22-rtx5090)). Also train **one "show-look" style LoRA** on your best painted stills.
5. **Finishing:** SeedVR2 for upscaling, GIMM-VFI or RIFE only on AI B-roll, and grade in Resolve to match the Blender shots.
6. **Optional paid fallback when local fails:** Kling 3.0 I2V with start/end frame at about $0.08–0.11/s, Seedance 2.0/2.5 reference mode, or Veo 3.1 Lite at $0.05/s. Budget **3–5 takes per usable shot** (a rule of thumb, not verified).

### 3.2 ComfyUI workflow outline ("Blender drives, AI paints")
1. **Blender pass export** for the B/C shot: beauty (a rough painterly render), **Z-depth (normalised)**, **OpenPose / skeleton render** for crowds (or Line Art / Freestyle edges), and the camera move baked in. Render at 24 fps and the target aspect ratio, shot length 5 s or less (Wan) or longer (LTX).
2. **Key frame lock:** paint over or approve the first frame (and the last frame if needed) in Krita or Photoshop. This is the "locked key frame".
3. **ComfyUI graph:**
   1. Load Wan 2.2 I2V (fp8) with the style LoRA (+ character LoRA).
   2. **WanVaceToVideo** inputs: control video = depth (and/or pose) image sequence, reference image = locked key frame. Optionally add start and end images.
   3. Prompt: describe atmosphere only (dust, banners, water, clouds). Do not describe the action.
   4. Sampler: about 20–30 steps, or a distilled/lightning LoRA for drafts. Keep the seed fixed for take-to-take variants.
   5. VAE decode, write PNG sequence.
4. **For water, sky and smoke:** plain I2V (no control) from the locked frame often works better. Use LTX-2.5 with first and last frame as conditioning images.
5. **Quality control (QC) checklist, the "Ek Dharmayudh" check:** anachronistic props, extra fingers or limbs, logo or text artefacts, costume drift, and weapon count (bows and arrows) when weapons are in frame. Reject and re-roll any take that fails.
6. **Post:** SeedVR2 upscale to 1080p or 4K, grade, then composite your hand-drawn 2D FX on top in Blender/Krita/AE.

### 3.3 Never use AI for
- **Hero action and choreography:** arrow counts, astras, duels, chariot combat. This is the proven Veo failure; keep it on rigs.
- **Hero faces in dialogue and hero lip-sync:** use rig visemes or shape keys in Blender for consistency.
- **Hand-drawn 2D FX timing:** at most use AI in-betweens as a rough draft, then redraw. Never interpolate shots animated on 2s.
- **Final voices of named characters,** without consent and licensing. Do not clone real actors. Sanskrit shlokas should be voiced by a human or carefully checked.
- **Text, scripture, inscriptions, iconography details** on screen. Models invent symbols and anachronisms.
- **Anything you cannot reproduce:** keep seed, model version, LoRA and prompt in a shot log. Closed models disappear (Sora) or change behaviour without notice.

---

## 4. Sources

### Read (fetched): 14
1. https://kling.ai/document-api/pricing/base/video.md — official Kling API per-second prices (4.0, 3.0, O1, 2.6, lip sync).
2. https://docs.dev.runwayml.com/guides/pricing/ — Runway API credits for Gen-4.5, Aleph 2, Act-Two and third-party models (Seedance 2.5, Wan 3, Hailuo 3, Kling 4).
3. https://seed.bytedance.com/en/blog/official-launch-of-seedance-2-0?view_from=blog — Seedance 2.0 launch (12 Feb 2026): 15 s, 9 images + 3 video + 3 audio refs.
4. https://wan27.org/blog/wan-3-open-source — Wan version history; claims Wan 3.0 open (secondary, contradicted).
5. https://insiderllm.com/guides/local-ai-video-generation/ — local model VRAM, licence and length table (Wan 2.2, LTX-2.5, Hunyuan 1.5, H3 etc.).
6. https://huggingface.co/Lightricks/LTX-2.5 — LTX-2.5 model card: licence (<$10M free), multi-image conditioning, NVFP4, trainer.
7. https://wavespeed.ai/blog/video-model-access/is-wan-3-0-open-source/ — no official Wan 3.0 weights as of 25 Aug 2026; Wan 2.2 is the latest open release.
8. https://www.businesstoday.in/trending/entertainment/story/ikea-us-time-bhi-raha-hoga-netizens-on-ai-mahabharat-series-with-modern-props-in-ancient-setting-500640-2025-11-03 — Ek Dharmayudh anachronistic-prop backlash.
9. https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/ — YouTube July 2026 inauthentic-content clarification (3 categories).
10. https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/?pubDate=20260527 — YouTube May 2026 auto-labelling; animated content exempt from the prominent label.
11. https://huggingface.co/ai4bharat/IndicF5 — IndicF5: MIT, 11 languages (Hindi, Telugu), no Sanskrit, consent clause.
12. https://www.creativeainews.com/articles/open-source-lip-sync-licenses-commercial-use-2026/ — lip-sync licences (LatentSync Apache, MuseTalk MIT, Wav2Lip no commercial use).
13. https://ai-muninn.com/en/blog/train-character-lora-wan22-rtx5090 — Wan 2.2 character LoRA on a 5090: 1.3–2.2 h, 28 images.
14. https://ai.google.dev/gemini-api/docs/pricing — Veo 3.1 Standard/Fast/Lite per-second prices.

### Seen in search results only: 60
(Not opened. Only titles and snippets were used, and these claims are weaker.)
1. https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app
2. https://engadget.com/ai/openai-is-shutting-down-its-sora-video-generation-app-211023358.html
3. https://www.cbsnews.com/news/sora-ai-openai-discontinues
4. https://dev.to/mr_manushukla/sora-2-and-the-videos-api-shut-down-on-24-september-2026-the-migration-and-the-real-cost-per-second-bek
5. https://thenextweb.com/news/critterz-misses-cannes-openai-sora-shutdown
6. https://news.bgov.com/artificial-intelligence/ai-film-critterz-looks-for-tech-partner-after-openai-correct
7. https://www.pcgamer.com/software/ai/openai-discontinues-sora-video-generation-app-disney-pulls-out-of-usd1-billion-investment-deal
8. https://kling.ai/blog/kling-video-3-0-ai-director-features-guide
9. https://kling.ai/blog/kling-3-15s-video-narrative-control-duration
10. https://kling.ai/blog/kling-video-3-omni-multi-shot-native-audio-guide
11. https://developers.googleblog.com/en/introducing-veo-3-1-and-new-creative-controls-in-the-gemini-api
12. https://blog.google/innovation-and-ai/technology/ai/veo-3-1-lite/
13. https://the-decoder.com/googles-gemini-omni-1-1-flash-makes-ai-video-generation-cheaper-and-more-flexible/
14. https://seed.bytedance.com/en/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5
15. https://howaiworks.ai/seedance-2-5-launch-2026/
16. https://techcrunch.com/2025/12/18/luma-releases-a-new-ai-model-that-lets-users-generate-a-video-from-a-start-and-end-frame
17. https://lumalabs.ai/news/ray3-modify
18. https://alphasignal.ai/news/pika-rebuilds-into-a-full-creative-studio-routing-across-seven-ai-tools
19. https://digg.com/ai/x3ajyjjf
20. https://techcrunch.com/2025/06/18/midjourney-launches-its-first-ai-video-generation-model-V1
21. https://www.gradually.ai/en/ai-video-model-comparison/vidu-q3-vs-pika-2-5/
22. https://thenextweb.com/news/alibaba-wan3-video-model-after-share-sale
23. https://huggingface.co/blog/ResterChed/wan-3-0
24. https://docs.comfy.org/tutorials/video/wan/wan2-2-animate
25. https://www.runcomfy.com/comfyui-workflows/wan-2-2-vace-in-comfyui-pose-driven-motion-video-workflow
26. https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output
27. https://docs.comfy.org/tutorials/video/ltx/ltx-2-3
28. https://venturebeat.com/technology/ltx-2-5-can-generate-a-10-second-ai-video-from-an-image-in-just-6-8-seconds-on-nvidia-superchips-and-its-open-weights
29. https://huggingface.co/tencent/HunyuanVideo-1.5
30. https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open
31. https://rits.shanghai.nyu.edu/ai/minimax-ships-h3-weights-with-the-us-and-eu-excluded/
32. https://www.tomshardware.com/tech-industry/artificial-intelligence/framepack-can-generate-ai-videos-locally-with-just-6gb-of-vram
33. https://github.com/kohya-ss/musubi-tuner/discussions/455
34. https://arxiv.org/abs/2508.10881
35. https://huggingface.co/TencentARC/ToonComposer
36. https://arxiv.org/html/2501.06250v4
37. https://github.com/ToonCrafter/ToonCrafter
38. https://animecorner.me/toei-animation-ai-backlash-denies/
39. https://www.cartoonbrew.com/tech/japans-toei-is-using-ai-tools-to-speed-up-animation-production-206801.html
40. https://www.vice.com/en/article/netflix-anime-dog-and-the-boy-ai-generated-art
41. https://fortune.com/2023/02/02/netflix-japan-ai-anime-backlash-labor-shortage/
42. https://www.businesstoday.com.my/2026/11/29/china-releases-490000-ai-micro-drama-in-nine-months-serving-850-million-cumulative-viewers/
43. https://www.xataka.com/streaming/china-se-producen-470-series-hechas-ia-al-dia-99-9-ellas-no-llega-a-nadie
44. https://www.caixinglobal.com/2026-06-01/cover-story-how-ai-took-over-chinas-micro-drama-industry-in-90-days-102449814.html
45. https://www.hollywoodreporterindia.com/features/interviews/vijay-subramaniam-on-ai-mahabharata-anurag-kashyaps-critique-and-future-of-mid-tier-films-they-will-go-into-oblivion
46. https://www.123telugu.com/mnews/ott-ai-made-mahabharat-on-jio-hotstar-faces-backlash-heres-why-hk.html?amp=1
47. https://startupfortune.com/jiostar-is-turning-ai-made-shows-into-a-real-streaming-bet/
48. https://www.hedra.com/models/video/bytedance/omnihuman-15
49. https://github.com/bytedance/LatentSync
50. https://arxiv.org/abs/2601.03888
51. https://arxiv.org/pdf/2608.26146
52. https://huggingface.co/blog/kenpath/svara-tts-open-multilingual-speech-for-india
53. https://elevenlabs.io/blog/voice-ai-for-india-scale
54. https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler
55. https://docs.comfy.org/tutorials/utility/seedvr2
56. https://github.com/Fannovel16/ComfyUI-Frame-Interpolation
57. https://comfy.org/workflows/utility_gimm_frame_interpolation-268307c5793e/
58. https://docs.topazlabs.com/sales-account-licensing/before-you-buy/is-our-software-a-subscription
59. https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
60. https://www.creativebloq.com/3d/3d-animation/will-openais-critterz-make-or-break-ai-filmmaking

Search queries run: 34. Fetches attempted: 14, all of which returned content (some were served from cache).

### Open gaps (not verified)
- Midjourney video in 2026, Vidu Q3, Luma, Hedra and Topaz prices.
- Step-Video and AnimeInbet: not researched.
- ToonComposer, Vagdhenu and IndexTTS licences.
- Real Wan 2.2 and LTX-2.5 speed on a 5090 in seconds of video per minute of compute: no trustworthy published number found. Benchmark it locally.
