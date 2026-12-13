# Verification pass: tools, render and release claims (solo Blender pipeline)

Checked 26 Nov 2026. This pass checks claims tagged [title only], [H] or unverified in `indie_blender_unreal.md` and `craft_and_release.md`. Every URL in the tables below was opened in this pass: 30 page fetches, including one that failed and one that returned no usable text (both are listed as such). Search-result titles are not cited as evidence. Verdicts:
- **confirmed**: the opened page supports the claim.
- **corrected**: the opened page gives a different value.
- **not found**: the opened page is silent, or no page could be opened within the budget.

User context: GTX 1650 4 GB, about 7.5 GB RAM, CPU-only cloud container, near-zero budget, YouTube release.

---

## 1. EEVEE / Blender hardware requirements and the GTX 1650

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| Blender minimum GPU | confirmed (new detail) | Minimum: 2 GB VRAM, OpenGL 4.3, 8 GB RAM, 4-core SSE4.2 CPU. Recommended: 8 GB VRAM, 32 GB RAM. NVIDIA GeForce 400 series and newer are listed. The page gives no version number and no EEVEE-specific line (read 26 Nov 2026). | https://www.blender.org/download/requirements/ |
| GTX 1650 4 GB can run EEVEE | confirmed, with a caveat (inference) | 4 GB is twice the official 2 GB minimum, but half the 8 GB recommendation. No official EEVEE-specific VRAM figure exists. Expect to need Simplify and a texture limit for heavy scenes. | https://www.blender.org/download/requirements/ ; https://renderjuice.com/gpus/gtx-1650-for-blender |
| GTX 1650 Cycles speed | new | RenderJuice calls it "Not recommended as a GPU purchase for Blender rendering". Blender Benchmark score 353 (Blender 5.3.0, OptiX), 40.3x slower than an RTX 4090. Classroom takes about 245 s per frame. The page has no EEVEE data (updated 23 Nov 2026). | https://renderjuice.com/gpus/gtx-1650-for-blender |
| Blender 5.x requirements | confirmed (secondary source) | Blender 5.0 raised the GPU floor to GeForce 900 and newer (also AMD GCN 4, Intel Kaby Lake), added Vulkan 1.3 with an OpenGL 4.3 fallback, and dropped Intel Mac builds. A Turing card (GTX 1650) remains above the floor. The article is current for 5.2 LTS (5 Sep 2026). | https://www.renderahouse.com/blog/blender-system-requirements |
| Practitioner reports of EEVEE Next on a GTX 1650 | not found | No reliable report was opened. Searches returned only benchmark listing pages. | — |

## 2. Flow (Gints Zilbalodis)

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| Rendered in EEVEE | confirmed | "Flow was made entirely with Blender and rendered with EEVEE." (blender.org interview, about Feb 2025) | https://www.blender.org/?p=93732 |
| 0.5 to 10 s per 4K frame | confirmed | "Each frame took from about 0.5 – 10 seconds to render in 4k." | https://www.blender.org/?p=93732 |
| Rendered on own PC, no render farm | confirmed | "The final render was done on my PC… We didn't use a renderfarm." The GPU model is not named. | https://www.blender.org/?p=93732 |
| No compositing | confirmed | "There was no compositing, all the colors were tweaked and adjusted using shaders." | https://www.blender.org/?p=93732 |
| Team of about 15 to 20, 3 to 5 at a time | confirmed | "around 15 to 20 people… only three to five people working" at any given time. | https://www.blender.org/?p=93732 |
| About 5.5 years | confirmed | "about five and a half years" | https://www.blender.org/?p=93732 |
| Blender versions | new | Production started on 2.8. Animators used 3.3 for most of production, and the last version used was 3.6. | https://www.blender.org/?p=93732 |
| Budget about $3.8M / €3.5M | not re-opened | The blender.org interview says only "limited budget". The Fast Company figure was opened in the earlier session and was not re-fetched here. | https://www.blender.org/?p=93732 |
| Made "on laptops" | partly confirmed | CDM (6 Mar 2025): "an animation done on laptops". The director says the final render ran on his PC. | https://cdm.link/flow-and-blender/ |
| (Failed fetch) | — | The original blender.org user-story URL returned a client error. The `?p=93732` URL is the same article. | https://www.blender.org/user-stories/making-flow-an-interview-with-director-gints-zilbalodis/ (failed) |

## 3. SheepIt render farm

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| Free | confirmed | "everything will be free". It is funded by donations and ads and runs on points. | https://www.sheepit-renderfarm.com/faq |
| Supports EEVEE | confirmed | The home page says "Cycles, Eevee, and Workbench included" (26 Nov 2026). | https://www.sheepit-renderfarm.com/home |
| GPU support | corrected / updated | The FAQ says AMD support stopped in Jan 2023 and one GPU is supported per session. A news post dated 10 Aug 2026 says AMD and Apple GPUs were merged back into one pool with NVIDIA as a "large-scale test" that may be reverted by year end. No minimum VRAM is stated. | https://www.sheepit-renderfarm.com/faq ; https://api.sheepit-renderfarm.com/news/1786381217 |
| Contributor requirements | new | Contributors must be able to run Blender 5.1 (from 10 Aug 2026). Older machines can use the final v7 client. Client minimums: 8 GB RAM installed with 2 GB free, 2 cores, 40 GB disk. | https://www.sheepit-renderfarm.com/faq ; https://api.sheepit-renderfarm.com/news/1786381217 |
| Limits | new | 2,048 MB per project. Up to 3 projects render at once (cut to 1 during floods). EXR output up to 4096x2160, full-frame animations only. No NSFW. Owners cannot run their own scripts. Rendering your own frames earns 30% of the points. | https://www.sheepit-renderfarm.com/faq |
| Points | new | Ordering costs 10 points per reference-minute (CPU). Rendering earns 38 per minute (CPU), and GPU earnings are scaled 18x (684 per minute). | https://www.sheepit-renderfarm.com/faq |
| Frames are publicly visible to volunteers | not found | The FAQ and home page don't address frame visibility. They say only "The owner of the project will have all rights reserved." | https://www.sheepit-renderfarm.com/faq |
| Status 2026 | confirmed active | On 26 Nov 2026: 554 clients connected, 82 active projects, about 13.5k frames per hour. | https://www.sheepit-renderfarm.com/home |

## 4. Cloud GPUs and free notebooks

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| RunPod L4 $0.69/hr | confirmed | $0.69/hr (page "Updated November 12, 2026"). | https://www.runpod.io/pricing |
| RunPod RTX 4090 $0.34/hr (conflicting card) | corrected | RTX 4090 is $0.89/hr, RTX 3090 $0.50/hr, RTX 5090 $1.39/hr. The page shows no spot rates (12 Nov 2026). | https://www.runpod.io/pricing |
| Vast.ai spot RTX 3090 $0.04/hr, 4090 $0.20/hr | corrected / not confirmed | The Vast pricing page loads its prices dynamically, and no figures were captured. It says interruptible is "50%+ cheaper" than on-demand. A third-party tracker gives RTX 3090 on-demand at $0.136 minimum and $0.161 median per GPU-hour (25 Nov 2026). The $0.04 spot figure is unconfirmed. | https://vast.ai/pricing ; https://computeprices.com/providers/vast/gpus/rtx3090 |
| Blender is easy to run on Vast or RunPod | not found | Neither pricing page mentions a Blender template. | https://vast.ai/pricing ; https://www.runpod.io/pricing |
| Kaggle terms limit use to ML/non-commercial | not found | The AUP page returned only its intro text. The claim rests on the earlier DEV post, not on Kaggle's own text. | https://kaggle.com/aup (no usable content) |
| Colab bans non-ML use such as rendering | corrected | Rendering is not named. On all runtimes, Colab bans crypto mining, file or media serving, multiple accounts, deepfakes and similar uses. On the free tier it also bans remote desktop/SSH, bypassing the notebook UI for a web UI, and distributed-computing workers. It "prioritizes interactive compute". Headless batch rendering is a gray zone, not an explicit ban. | https://research.google.com/colaboratory/faq.html |

## 5. Azure for Students

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| Azure for Students credit doesn't allow GPU VMs | confirmed (moderator answer, not official docs) | A Microsoft Q&A moderator said upgrading to a paid plan "will grant you access to GPU-based VMs" and may still need a quota request. The student-subscription user saw "Insufficient quota - family limit" (13 to 18 Feb 2025). | https://learn.microsoft.com/en-us/answers/questions/2157302/clarification-on-gpu-access-after-upgrading-azure |

## 6. Mocap

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| Cascadeur free for indie use under $100K; Pro $200/yr | corrected | Free is "Only non-commercial use", exports only .casc (no FBX/DAE), and caps at 300 frames and 120 joints per scene. Indie is $19/mo or $96/yr, under $100k/yr, with "limited" commercial use. Pro is $49/mo or $396/yr. Prices are shown during an early Black Friday promo (Nov 2026). | https://cascadeur.com/plans |
| Rokoko Video: Plus $20/mo, Pro $40/mo | corrected | Starter is free. Plus is $20/mo annual ($28 monthly). Pro is $50/mo annual ($70 monthly). The page's lower cards conflict with these figures. Starter includes 30 s of Vision AI processing per month, FBX output, and default meshes only (custom characters need a paid plan). Blender live streaming needs Plus. | https://rokoko.com/pricing/ |
| QuickMagic pricing | new (secondary source) | Free: 30 s max per video, 50 MB upload, FBX only, 15-day storage. Basic $11.90/mo, Pro $39.90/mo, billed yearly (checked 20 Sep 2026). Commercial-use terms are not stated. | https://www.itechguides.com/products/quickmagic/pricing/ |
| Move.ai is credit-based with no free tier | corrected | Move One (iPhone, 1 person, 60 s cap, FBX/USD export) starts at [removed]/month. Move Pro (multi-cam) is custom-priced. The page mentions no free credits or trial (Nov 2026). | https://www.move.ai/pricing |
| FreeMoCap (open source) | not found | Not opened (budget). | — |
| Retargeting to Rigify | not found | No retargeting page was opened. Rokoko's own retargeting to custom characters needs a paid plan, per the pricing page. | https://rokoko.com/pricing/ |

## 7. Image-to-3D

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| TRELLIS.2 needs at least 24 GB VRAM, Linux | confirmed | "An NVIDIA GPU with at least 24GB of memory is necessary", verified on A100/H100. "Tested only on Linux". CUDA 12.4. | https://cdn.jsdelivr.net/gh/microsoft/trellis.2@main/README.md |
| TRELLIS.2 is MIT | confirmed | "This model and code are released under the MIT License". The nvdiffrast and nvdiffrec dependencies have their own licences. Output is PBR GLB. On an H100 it takes about 3 s at 512³ and about 60 s at 1536³. | same |
| Hunyuan3D 2.1 VRAM | new | "10 GB VRAM for shape generation, 21GB for texture generation and 29GB… in total". Released 13 Jun 2025. | https://raw.githubusercontent.com/Tencent-Hunyuan/Hunyuan3D-2.1/main/README.md |
| Hunyuan3D 2.1 licence excludes EU/UK/South Korea; over 1M MAU needs a licence | confirmed | Tencent Hunyuan 3D 2.1 Community License: the territory excludes the EU, UK and South Korea. Over 1M MAU requires a licence from Tencent. "Tencent claims no rights in Outputs". Outputs may not be used outside the Territory or to improve other AI models. | https://gitserver.onethingai.com/ai-models/Hunyuan3D-2.1/raw/branch/main/LICENSE |
| Hunyuan3D 3.x licence/VRAM | not found | Not opened. | — |
| Meshy free tier is "CC-BY only", unfit for a monetized series | corrected | Free-plan models are CC BY 4.0, which "still allow[s] commercial use". You must credit Meshy in the project description. Paid plans give "full private ownership". | https://intercom.help/meshy/en/articles/16102098-can-i-use-meshy-assets-commercially |
| Tripo free models are public and non-commercial | confirmed (secondary source) | Free: "Public models; non-commercial use", "CC BY 4.0" per CostBench. Monthly credits conflict on the page (200 vs 300). Pro is $19.90/mo (verified Aug to Oct 2026). Tripo's own terms were not opened. | https://www.costbench.com/software/ai-3d-generation/tripo-ai/free-plan/ |

## 8. Free sound and music

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| Freesound licences vary per file (CC0, CC BY, CC BY-NC) | confirmed | Uploaders choose CC0, CC BY or CC BY-NC. The legacy Sampling+ licence is being removed. Under CC BY-NC "you can't earn any money" with the work. | https://freesound.org/help/faq |
| Sonniss GDC bundle is royalty-free and commercial | not re-opened | This was [F] in `craft_and_release.md` (Bedroom Producers Blog, 16 Mar 2026). It was not re-fetched here. | — |
| BBC SFX RemArc licence is non-commercial | not re-opened | This was [F] in `craft_and_release.md`. It was not re-fetched here. | — |
| YouTube Audio Library terms | not found | Not opened (budget). | — |
| Free Indian classical instrument samples | not found | Not searched or opened (budget). | — |

## 9. YouTube

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| YPP ad tier: 1,000 subs plus 4,000 hours in 12 months or 10M Shorts views in 90 days | confirmed | Exactly as stated. The page also says updated YPP terms take effect 1 Feb 2027 and must be accepted by 31 Jan 2027 (read 26 Nov 2026). The lower fan-funding tier is not on this page. | https://support.google.com/youtube/answer/72851?hl=en |
| Multi-language audio rolled out to all creators (Sept 2025) | corrected / refined | The help page says it is "available to creators with access to Advanced features". It is added in YouTube Studio on desktop (Languages > Add language > Dub). It does not auto-generate dubs, and any existing auto dub must be deleted first. | https://support.google.com/youtube/answer/13338784?hl=en |
| AI/altered content disclosure for animation | confirmed exempt | The page is now titled "Disclosing use of GenAI content". Disclosure is required only for realistic AI or altered content. Fully animated or fantastical content is exempt; examples include an "AI-generated… animation of a missile in a fully animated video". AI-generated music that is the main focus does need disclosure. Cloning your own voice for dubs is exempt. Persistent non-disclosure can mean a forced label, removal or YPP suspension. | https://support.google.com/youtube/answer/14328491?hl=en |
| July 2025 "inauthentic content" policy | not re-opened | This was [F] in `craft_and_release.md`. The YPP eligibility page opened here doesn't mention it. | https://support.google.com/youtube/answer/72851?hl=en |

## 10. Blender Studio open movies

| Claim | Verdict | Correct value (date) | Source URL (opened) |
|---|---|---|---|
| Wing It! render engine and timeline | partly confirmed | "EEVEE as render engine for the entire production", using an in-development Blender. Premiere article dated 12 Sep 2023. Team size and duration are not on the page. | https://studio.blender.org/blog/wing-it-premiere/ |
| Sprite Fright timeline | partly confirmed | Final animation wrapped by 4 Oct 2021, and the online premiere was 29 Oct 2021. A render farm was used for final shots. The index has 17 pages of logs. Team size is not stated; 15 names appear in the last 4 logs (a count, not a headcount). | https://studio.blender.org/projects/sprite-fright/production-logs/ |
| Charge, Singularity team and timeline | not found | Not opened (budget). | — |

---

## Notes

- **The render plan needs to change.**
  - Flow's EEVEE numbers are now confirmed from the primary interview: 0.5 to 10 s per 4K frame on one PC, no farm, no compositing.
  - Officially, the GTX 1650 4 GB is above Blender's 2 GB minimum and above the Blender 5.x GPU floor. EEVEE locally is legitimate for stylized work.
  - No first-hand EEVEE-on-1650 timings were found. Treat speed as unknown and benchmark one shot.
- **SheepIt.**
  - Free, supports EEVEE, and active in Nov 2026.
  - Caveat: the client asks for "8GB of ram installed and 2GB free". A machine with about 7.5 GB usable on 8 GB physical probably qualifies as a contributor, but this is untested.
  - Contributors must be able to run Blender 5.1.
  - The 2 GB project cap matters for heavy texture sets.
- **Cloud prices.**
  - RunPod RTX 4090 is $0.89/hr, not $0.34. RTX 3090 is $0.50/hr.
  - Vast's on-demand RTX 3090 median of about $0.16/hr makes it the cheapest verified 24 GB option.
  - The earlier $0.04/hr spot figure was not reproduced.
- **Colab** does not ban rendering by name, but the free tier prohibits remote desktops, web-UI bypass and distributed workers, and prioritizes interactive use. Kaggle's own AUP text could not be read.
- **Mocap.**
  - The biggest correction is Cascadeur. The free tier is non-commercial and cannot export FBX, so commercial YouTube use needs Indie at about $96/yr.
  - Rokoko's free Starter allows only 30 s of video mocap per month.
  - QuickMagic's free tier (30 s clips, FBX) is the most generous free video-mocap option found, but its commercial terms are unverified.
- **3D generation licences.**
  - Meshy's free tier is usable commercially with credit (CC BY 4.0). This reverses the earlier note.
  - Tripo's free tier is non-commercial per a secondary source.
  - Hunyuan3D 2.1 needs 29 GB for shape plus texture (10 GB for shape only), and its licence excludes the EU, UK and South Korea.
  - TRELLIS.2 needs 24 GB or more and is MIT-licensed. Neither runs on a 4 GB card.
- **YouTube.**
  - Fully animated content is exempt from GenAI disclosure.
  - Multi-language audio needs Advanced features access, which in practice means phone verification and channel history.
  - YPP terms change on 1 Feb 2027.
- **Not done within the 30-fetch budget:** FreeMoCap, Hunyuan3D 3.x, YouTube Audio Library, Indian instrument samples, Charge and Singularity, Kaggle terms, and re-checks of Sonniss, BBC and inauthentic content.
