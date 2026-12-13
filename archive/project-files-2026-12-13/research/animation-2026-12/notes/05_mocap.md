# 05 — Motion capture options and getting mocap onto Rigify rigs

Researched 2026-12-05. Notation: **[verified]** means I read the number on a page fetched today or in a recent stored copy, and the link is given. **[seen]** means it appeared only in a search-result title. **[unverified]** means it comes from prior knowledge and must be checked before you spend money. Prices are USD unless stated. INR conversions assume about Rs 88–90 per USD. **That rate is not verified.** Indian GST/customs is not included.

---

## 1. Key findings

### A. The licence trap matters more than quality
- **SMPL / SMPL-X licence = non-commercial.** The SMPL-X model licence allows only "non-commercial scientific research, education, or artistic projects". It says "any use for commercial … purposes is prohibited". Its definition of "Model & Software" includes "animations", and it bans "production of other artifacts for commercial purposes". Commercial licences come via Meshcapade or [removed] ([SMPL-X licence, fetched](https://smpl-x.is.tue.mpg.de/modellicense.html)). Almost every strong open-source monocular method outputs SMPL/SMPL-X: 4D-Humans/HMR2, WHAM, GVHMR, TRAM, SMPLer-X, CameraHMR, PromptHMR, and the ComfyUI wrappers such as [ComfyUI-MotionCapture](https://github.com/PozzettiAndrea/ComfyUI-MotionCapture) [seen]. **A monetised YouTube web series is commercial.** So these are safe only as *visual reference you then key by hand*, unless you buy a Meshcapade/SMPL commercial licence (price not checked). The legal status of baked bone curves retargeted off an SMPL body is a grey area. Treat it as **not cleared**.
- GVHMR README (fetched) gives no licence or SMPL terms in the README itself. It was trained on 2×4090 and credits WHAM, 4D-Humans and ViTPose ([GVHMR README](https://raw.githubusercontent.com/zju3dv/GVHMR/HEAD/README.md)). My recollection is that the GVHMR code licence is ZJU "all rights reserved / non-commercial". **[unverified]** Check the LICENSE file.
- **OpenPose**: free for non-commercial use only. CMU sells a commercial licence (historically about $25k/yr). **[unverified; seen [OpenPose licence copy](https://huggingface.co/OzzyGT/openpose/blob/main/LICENSE)]**. Skip it.
- **MediaPipe / BlazePose**: Apache-2.0 **[unverified; seen [Google Pose Landmarker docs](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python)]**. This is the commercially clean base layer. **FreeMoCap** builds on it. FreeMoCap is AGPL-3.0 software, and the data you capture is yours **[unverified; seen [PyPI freemocap 1.2.1](https://pypi.org/project/freemocap/1.2.1/), [FreeMoCap FAQ](https://freemocap.github.io/documentation/frequently-asked-questions-faq.html)]**. It uses 2–4 webcams or phones with a ChArUco calibration board and exports to Blender. It is the only fully free **and** commercially clean multi-camera option found.
- **Bandai Namco Research motion dataset = CC BY-NC 4.0** (non-commercial). It includes "fighting" and "dancing" in 15 styles as BVH: 36,673 frames in Dataset 1 and 384,931 in Dataset 2. Blender scripts are MIT ([README, fetched](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md)). Use it as reference only.
- AMASS, HumanML3D and therefore MoMask/MDM pretrained weights inherit non-commercial dataset terms. The MoMask/MDM code is MIT, but the weights come from AMASS-derived data **[unverified; seen [MoMask paper](https://arxiv.org/pdf/2312.00063)]**. Reference only.

### B. Commercial AI video mocap: current prices (verified where fetched)
- **Move.ai** ([pricing docs, fetched](https://docs.move.ai/knowledge/move-ai-pricing-plans-credits)):
  - Move One (single camera, iPhone or Web): Free = view only, 0 credits.
  - Personal $15/mo ($10.50 annual), 2,250 credits ≈ 375 s, **non-commercial**, Gen 1 only.
  - **Standard $50/mo ($35 annual), 7,500 credits ≈ 1,250 s, commercial**, Gen 1.
  - **Advanced $250/mo ($175 annual), 37,500 credits ≈ 6,250 s, commercial, Gen 2 (s2)**. s1 costs 6 credits/s and s2 costs 12 credits/s.
  - Move Pro multi-camera trial: $995 for 30 days, 1,000 s, up to 4 cameras, **finger tracking**, commercial.
  - Export: FBX, BVH, USD, BLEND, JSON. Overage $0.0067/credit. No rollover.
- **Rokoko** ([pricing, fetched](https://rokoko.com/pricing/)): Starter $0 with **Vision 30 s/month**. Basic $10/m annual or $12 monthly with 600 s/month. Plus $20/$28 with 3,000 s. Pro $50/$70 with 15,000 s. The page is internally inconsistent: a second table shows Basic at $20 and Plus at $50. Vision exports FBX from the browser. The pricing page states no commercial-use terms for Vision output. Motion Library clips may be used "including commercial". Vision 3.0 has single and dual camera modes ([Vision page](https://rokoko.com/products/video) [seen]).
- **DeepMotion Animate 3D** ([pricing page, fetched](https://deepmotion.com/pricing-animate3d)): Freemium gives 60 s/month, **personal non-commercial**. 1 credit = 1 s. Face and hand tracking each add +0.5 credit/s. Exports FBX, BVH, MP4 and GLB. Multi-person is supported. Commercial use needs a paid plan. **Paid dollar prices did not render**, so they are unverified. The SayMotion text-to-motion pricing page also rendered empty ([fetched](https://deepmotion.com/pricing-saymotion)).
- **QuickMagic** (third-party directory, prices checked 20 Sep 2026; [iTechGuides, fetched](https://www.itechguides.com/products/quickmagic/pricing/)): Free has 30 s max per clip, FBX only, 15-day storage. Basic $11.90/mo yearly. Pro $39.90. Max $143.90. Studio $399.90. Paid plans export FBX/BVH/Unreal/Mixamo and more. Commercial terms and hand tracking are **not stated**, so check quickmagic.ai.
- **Autodesk Flow Studio** (ex-Wonder Studio) ([compare page, fetched](https://www.autodesk.com/ca-en/products/flow-studio/compare); [India page, fetched](https://www.autodesk.com/in/products/flow-studio/compare)):
  - Credits: Free 300 credits/mo (15 s live-action or 30 s AI MoCap), Lite 2,100, Standard 6,000, Pro 12,000 (up to 20 min AI MoCap).
  - Actors per project: 1, 2, 3 or 4 respectively.
  - Exports FBX mocap "with detailed body and hand tracking data", plus Blender and USD scene export.
  - **Dollar prices and tier watermark/commercial flags did not render.** CGChannel reported a price cut in Aug 2025 ([CGChannel](https://www.cgchannel.com/2025/08/autodesk-cuts-prices-of-flow-studio-subscriptions/) [seen]).
- **Cascadeur** ([plans, fetched](https://cascadeur.com/plans)):
  - Free: **non-commercial, CASC-only export, 300 frames and 120 joints per scene.**
  - **Indie $19/mo or $96/yr (under $100k revenue/funding), FBX/DAE/USD/GLTF export.** Pro $49/mo or $396/yr.
  - "Animation unbaking (for mocap … editing)" is in all tiers. AutoPosing for fingers exists (tier unclear).
  - Video-to-animation is not on the plans page. A Dec 2026 article title mentions "Cascadeur 2026.3 … MetaHuman … mocap" ([Digital Production](https://digitalproduction.com/2026/12/01/cascadeur-2026-3-creature-ik-metahuman-mocap/) [seen]), so check it.
- **Plask, RADiCAL, Kinetix**: I could not confirm their current status. A CGChannel post from April 2026 appeared in a search about them ([CGChannel](https://www.cgchannel.com/?p=175200) [seen]). Kinetix pivoted to UGC emotes **[unverified]**. Skip unless re-checked.
- **Meshcapade MoCapade** (video → SMPL motion) is SMPL-native, and commercial use needs their licence. Price not checked.
- **Reallusion Video Mocap** for iClone appeared in a Nov 2025 article ([Digital Production](https://digitalproduction.com/2025/11/03/video-mocap-reallusions-ai-gets-moving/) [seen]). Price not checked.

### C. Epic / NVIDIA tools (free)
- **MetaHuman 5.8** ([release notes, fetched](https://dev.epicgames.com/documentation/metahuman/metahuman-5-8-release-notes-in-unreal-engine)):
  - **Experimental single-camera body capture (or face+body) for one actor from webcams/phones.** It is a standalone *Markerless Motion Capture* plugin on Fab and also built into MetaHuman Animator. Body is Windows-only.
  - Live Link Face (iOS **and Android**) now does body capture and RTSP streaming. There is a new real-time audio-driven face model.
  - OpenRigLogic (RigLogic + DNA) is MIT.
  - Mono-video face animation has existed since 5.6 ([docs](https://dev.epicgames.com/documentation/metahuman/animation-from-mono-video) [seen]). Audio-driven animation also exists ([docs](https://dev.epicgames.com/documentation/en-us/metahuman/audio-driven-animation) [seen]).
  - This is very relevant because you already use UE 5.8/5.9. Quality on fast sword or archery motion is untested. Body output targets the UE/MetaHuman skeleton, which you then retarget, e.g. FBX export then a Blender retarget.
  - Commercial terms for using MetaHuman-derived animation outside UE are **[unverified]**. Read the MetaHuman/UE EULA.
- **NVIDIA Audio2Face** was open-sourced on 24 Sep 2025 ([NVIDIA blog, fetched](https://developer.nvidia.com/blog/nvidia-open-sources-audio2face-animation-model)). The release covers the SDK, training framework v1.0, regression v2.2 and diffusion v3.0 lip-sync models, Audio2Emotion models, a Maya plugin and a UE 5.5/5.6 plugin. The blog **does not name the licence**. The HF model card says "license: other" ([HF](https://huggingface.co/nvidia/Audio2Face-3D-v2.3-Mark/blob/main/README.md) [seen]), probably the NVIDIA Open Model License **[unverified]**. Output is face-pose/blendshape weights. Faceit can import A2F blendshape caches **[unverified]**.

### D. Hardware
- **SlimeVR** (IMU, DIY-friendly; [Crowd Supply, fetched](https://crowdsupply.com/slimevr/slimevr-full-body-tracker)): Lower-Body $195 (5 trackers), Core $225, Enhanced Core $275, **Full-Body $350 (7 trackers)**. It ships worldwide via Mouser. India customs is unknown. The page does not confirm BVH export. SlimeVR Server can record BVH **[unverified]**. Butterfly trackers (2026, nRF52833, 48 h battery) are listed separately ([CNX](https://www.cnx-software.com/2026/02/12/slimevr-butterfly-trackers-nrf52833-based-ultra-slim-full-body-vr-trackers-offer-up-to-48h-battery-life/) [seen]). It has no fingers and drifts in yaw, but costs the least.
- **Sony mocopi**: 6 IMUs, with a PC app that exports BVH ([mocopi PC](https://xyn.sony.net/en/products/mocopi_pc) [seen]). The 12-sensor Pro Kit came out in 2025 ([Sony press](https://sony.mediaroom.com/2025-03-18-Sony-Electronics-mocopi-Pro-Kit-Now-Available-to-Order) [seen]). US launch price about $449 **[unverified]**. The B&H fetch failed, and no Indian price was found.
- **Rokoko Smartsuit Pro II**: a search title says a "$1000 reduction … making the Full Performance Capture bundle $3495" ([Rokoko insights](https://www.rokoko.com/insights/major-price-reduction-of-rokokos-full-performance-capture-bundle-same-quality-unbeatable-value) [seen]). There is a "Creator Bundle 2026" ([store](https://store.rokoko.com/pages/creator-bundle-2026) [seen]). Smartgloves II exist ([store](https://us.store.rokoko.com/products/smartgloves-ii) [seen]). Exact 2026 prices are not verified.
- **Xsens/Movella MVN (Link/Awinda), Perception Neuron 3, Manus, StretchSense, OptiTrack, Vicon**: all far above budget. Prices are quote-based or roughly $3k to $15k+ **[unverified]** ([Movella shop](https://shop.movella.com/us/product-lines/motion-capture/products/xsens-mvn-animate) [seen]). Skip.
- **HTC Vive Tracker 3.0 + SteamVR base stations**: roughly $129/tracker plus about $149+/station **[unverified]**. You need 3–6 trackers plus 2 stations, which is over Rs 50k with no headset needed via tools like VirtualMotionCapture. Not recommended.
- **Azure Kinect** was discontinued (2023). Orbbec Femto is the successor **[unverified]**. Single depth cameras occlude badly. Skip.

### E. Indian mocap studios
- Optical stages exist in Hyderabad and elsewhere: Apple Arts Studios calls itself "India's largest" ([blog](https://motioncaptureservicesindia.blogspot.com/2026/03/inside-indias-largest-motion-capture.html) [seen]). There is an Animatrik partner stage in Hyderabad ([Animatrik](https://www.animatrik.com/blog/animatrik-partners-on-hyderabad-mocap-stage) [seen]). Mumbai studios exist (Famous Studios, the historic Mobility Art Vicon stage) [seen]. **No public Indian hourly or day rates were found.** All rates are unverified. Ask for quotes for a half-day "shoot + cleaned FBX" package, and for a stunt or Kalari performer. A generic rate guide also exists ([Animost](https://animost.com/ideas-inspirations/motion-capture-studio-rates/) [seen]).

### F. Face
- **Live Link Face** (free, iOS and now Android) produces ARKit 52 blendshape CSV or MetaHuman Animator takes.
- **iFacialMocap** (iOS, a few USD **[unverified]**) streams ARKit 52 to Blender.
- **Faceit** (Blender, paid on Superhive, roughly $100+ **[unverified]**) generates ARKit-52 shape keys on a *custom* stylized head. It imports Live Link Face CSV, iFacialMocap, Rokoko Face and Audio2Face ([Faceit docs](https://faceit-doc.readthedocs.io/en/latest/mocap_general/) [seen]). **This is the bridge from any capture to a custom Blender face rig.**
- **Rhubarb Lip Sync** (MIT, Blender add-on) gives cheap phoneme-to-viseme blocking for dialogue **[unverified licence]**.
- **MetaHuman Animator** solves to the MetaHuman face board. To get it onto a custom Blender face you need either an ARKit-curve route or a MetaHuman head, so prefer the ARKit-52 path for stylized heroes.

### G. Hands
- Video AI gives fingers only on premium tiers: Move Pro multi-camera, the DeepMotion hand add-on at +0.5 cr/s, and Flow Studio "hand tracking data". Quality on bow draw and release is unknown.
- Gloves (Rokoko Smartgloves II, Manus, StretchSense) cost far above budget.
- **For archery, pose fingers by hand.** Use Rigify finger controls or Cascadeur finger AutoPosing over body mocap, because bow grip and string draw are a handful of held poses.

### H. Free libraries (commercial status)
- **CMU Graphics Lab mocap**: free, and commercial use is allowed as long as you don't resell the raw data **[unverified]**. Truebones offers a free "CMU fixed hands conversion" ([Gumroad](https://truebones.gumroad.com/p/free-cmu-motions-fixed-hands-conversion) [seen]). Includes some martial arts and sword-ish clips.
- **Mixamo**: free with an Adobe ID, royalty-free in commercial projects **[unverified]**. Includes sword, bow and great-sword packs.
- **Rokoko Motion Library**: free clips plus a paid marketplace, commercial OK ([Rokoko pricing FAQ, fetched](https://rokoko.com/pricing/)).
- **ActorCore** (Reallusion) has a free sample set. Commercial terms are **[unverified]**.
- **Bandai Namco**: CC BY-NC, so non-commercial (fetched).
- **AMASS**: non-commercial **[unverified]**.
- **100STYLE**: believed CC BY 4.0 **[unverified]**.
- **Kalaripayattu**: a "KalariSena" project page appeared in search ([pragyaai](https://pragyaai.github.io/pragya_ai/pages/kalarisena.html) [seen]). Licence and contents unknown. Plan to **capture your own Kalari/archery with a local practitioner** (Kerala) using phones plus FreeMoCap or Move One.

### I. Text-to-motion
- **Uthana** ([pricing](https://uthana.com/pricing) [seen], Text-to-Motion 3.0), **DeepMotion SayMotion**, Motorica, **MDM/MoMask** (non-commercial weights), and **Cascadeur AutoPosing/AutoPhysics** (on Indie, commercial).
- Treat these as fillers for crowd soldiers and idles, not hero acting.

### J. How stylized productions use mocap
- Chinese 3D donghua (xianxia/wuxia CG series) lean heavily on mocap. Hangzhou reports mocap "revolutionising" its animation industry ([eHangzhou](https://ehangzhou.gov.cn/2024-10/16/c_291262.htm) [seen]). Mocap is then exaggerated and keyed on top for fights.
- Japanese anime-look CG often uses mocap only as reference or base, then poses to "limited" timing. Cygames does run a big mocap stage ([Creative Bloq](https://www.creativebloq.com/3d/i-visited-cygames-massive-mocap-studio-in-japan-and-im-in-awe) [seen]). These are general observations, not verified per studio.
- Suggestion for this project: **mocap for dialogue body language, walk/ride, crowd and chariot-ride secondary motion; key by hand (pose-to-pose, then mocap reference) for hero archery shots and impacts.** Smear frames and holds read as "stylized".

---

## 2. Comparison table

| Option | Type | Price Dec 2026 | Free tier | Commercial OK? | Quality notes | Fit | Source |
|---|---|---|---|---|---|---|---|
| Move One (Move.ai) | 1-cam AI video | Std $50/mo ($35/yr-billed); Adv $250/mo for Gen 2 | View-only (0 credits) | Std/Adv yes; Personal no | Gen 2 better on fast motion; no fingers on Move One | **Adopt** (1-month bursts) | [fetched](https://docs.move.ai/knowledge/move-ai-pricing-plans-credits) |
| Move Pro | Multi-cam AI | $995 / 30 days trial (1,000 s) | — | Yes | 4 cams, fingers | Skip (budget) | same |
| Rokoko Vision | 1/2-cam AI video | Basic $10–12/mo (600 s) | 30 s/mo | Unclear on page | Mid quality; dual cam helps occlusion | Maybe | [fetched](https://rokoko.com/pricing/) |
| DeepMotion Animate 3D | 1-cam AI | Paid prices not rendered | 60 s/mo, non-commercial | Paid only | Hands/face +0.5 cr/s; multi-person | Maybe | [fetched](https://deepmotion.com/pricing-animate3d) |
| QuickMagic | 1-cam AI | $11.90–$399.90/mo (3rd-party, Sep 2026) | 30 s clips, FBX | Not stated | Popular with indies; verify | Maybe | [fetched](https://www.itechguides.com/products/quickmagic/pricing/) |
| Autodesk Flow Studio | AI mocap + VFX | Not rendered | 300 credits (30 s mocap) | Not stated | Body + hands FBX, up to 4 actors | Maybe | [fetched](https://www.autodesk.com/ca-en/products/flow-studio/compare) |
| MetaHuman Animator / Markerless MoCap 5.8 | Webcam/phone face + body (exp.) | Free with UE | Free | UE EULA (check outside-UE use) | Face excellent; body experimental | **Adopt** (face, test body) | [fetched](https://dev.epicgames.com/documentation/metahuman/metahuman-5-8-release-notes-in-unreal-engine) |
| Cascadeur | Keyframe/physics + mocap cleanup | Indie $96/yr; Pro $396/yr | Free non-commercial, CASC only | Indie <$100k yes | Best cleanup/AutoPhysics | **Adopt** (Indie) | [fetched](https://cascadeur.com/plans) |
| FreeMoCap | Open-source multi-webcam | Free (AGPL) | Full | Yes (your data) | Needs 2–4 cams + calibration; jittery, filter needed | **Adopt** | [seen](https://pypi.org/project/freemocap/1.2.1/) |
| GVHMR / WHAM / 4D-Humans / TRAM / SMPLer-X / CameraHMR / PromptHMR | Open-source mono (SMPL) | Free code | Full | **No** (SMPL NC) | GVHMR/WHAM best world-grounded; runs fine on 5090 | Reference only | [SMPL-X licence fetched](https://smpl-x.is.tue.mpg.de/modellicense.html) |
| MediaPipe BlazePose | Library | Free | Full | Yes (Apache-2.0, unverified) | 33 landmarks, weak depth | Via FreeMoCap | [seen](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python) |
| OpenPose | Library | Commercial licence paid | NC only | No (without licence) | Old | Skip | [seen](https://huggingface.co/OzzyGT/openpose/blob/main/LICENSE) |
| SlimeVR Full-Body | IMU suit | $350 (7 trackers) + ship/customs | — | Yes | Drift, no fingers, ground contact weak | Maybe (<Rs 50k) | [fetched](https://crowdsupply.com/slimevr/slimevr-full-body-tracker) |
| Sony mocopi | IMU 6-pt | ~$449 (unverified) | — | Yes | Light, BVH; lower-body weak | Maybe | [seen](https://xyn.sony.net/en/products/mocopi_pc) |
| Rokoko Smartsuit Pro II (+gloves) | IMU suit | FPC bundle $3,495 (search title) | — | Yes | Pro-ish, magnetics issues | Skip | [seen](https://www.rokoko.com/insights/major-price-reduction-of-rokokos-full-performance-capture-bundle-same-quality-unbeatable-value) |
| Xsens / PN3 / Vive trackers / OptiTrack / Vicon | Suit/optical | Quote / far above budget | — | Yes | Best | Skip (rent studio instead) | [seen](https://shop.movella.com/us/product-lines/motion-capture/products/xsens-mvn-animate) |
| Indian optical studio (Hyd/Mumbai) | Service | **No public rates** | — | Yes (contract) | Best for hero fights | Maybe (one day) | [seen](https://motioncaptureservicesindia.blogspot.com/2026/03/inside-indias-largest-motion-capture.html) |
| Live Link Face + Faceit | Face (ARKit-52) | LLF free; Faceit paid (~$100, unverified) | LLF free | Yes | Works on custom stylized heads | **Adopt** | [seen](https://faceit-doc.readthedocs.io/en/latest/mocap_general/) |
| NVIDIA Audio2Face (open) | Audio→face | Free | Full | Licence not stated on blog | Good lip-sync; UE 5.5/5.6 + Maya plugins | Maybe | [fetched](https://developer.nvidia.com/blog/nvidia-open-sources-audio2face-animation-model) |
| Rhubarb Lip Sync | Audio→visemes | Free (MIT, unverified) | Full | Yes | Blocking quality | Adopt (blocking) | — |
| Bandai Namco dataset | Library | Free | — | **No** (CC BY-NC) | Styled fights/daily | Reference only | [fetched](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md) |
| CMU / Mixamo / Rokoko library | Library | Free | — | Yes (CMU/Mixamo unverified) | Generic; good for crowds | **Adopt** | [seen](https://truebones.gumroad.com/p/free-cmu-motions-fixed-hands-conversion) |
| MDM / MoMask | Text-to-motion | Free code | — | Weights effectively NC | Research quality | Skip | [seen](https://arxiv.org/pdf/2312.00063) |
| Uthana / SayMotion | Text-to-motion SaaS | Not verified | Some free | Check | Fillers | Maybe | [seen](https://uthana.com/pricing) |

---

## 3. Recommended setups

### Rs 0 (commercially clean)
1. **FreeMoCap** with 2–3 cameras you own (webcams or old phones as IP/USB cams), a printed ChArUco board, and the RTX 5090 for processing. Use it for dialogue body, walks and blocking of fights.
2. **MetaHuman Animator / Live Link Face** (free, UE 5.8) for face. Test the 5.8 single-camera body plugin too.
3. Free tiers for spot use: Rokoko Vision (30 s/mo) and Flow Studio (30 s) for one-off hard shots. **Check commercial terms first.**
4. Libraries: CMU (plus Truebones hand fix), Mixamo and Rokoko free clips for crowds and soldiers.
5. Run GVHMR/WHAM locally as **reference video overlays only**, then key by hand.
6. Retarget with **Rokoko Blender add-on (free)** or **Expy Kit (free)**, and clean up in Blender with Graph Editor smoothing and the Butterworth/Gaussian filters.

### Under about Rs 10,000
- **Cascadeur Indie $96/yr (≈Rs 8.6k)** for commercial FBX export, mocap unbaking, AutoPhysics and finger AutoPosing. This is the best value for stylizing and exaggerating mocap.
- *Or* **one month of Move One Standard at $50 (≈Rs 4.5k)**. Batch-record all the month's shots on a phone first, then process about 20 min in that month. QuickMagic Basic is another option if its commercial terms check out.
- Keep the Rs 0 stack for everything else.

### Under about Rs 50,000
- Cascadeur Indie (≈Rs 8.6k) **plus** one of these:
  - (a) **SlimeVR Full-Body $350** (≈Rs 31k plus shipping and customs, likely Rs 40k+; **unverified landed cost**). Use it for dialogue and long takes where video struggles, such as a seated charioteer, and reconstruct contacts in Cascadeur.
  - (b) **Move One Advanced for 1 month at $250** (Gen 2, ≈Rs 22k) for a batch of fight and archery shots, plus Faceit (~$100, unverified) for ARKit faces.
  - (c) **One half-day at an Indian optical stage** with a Kalari or stunt performer for a reusable library of hero sword, mace and archery moves. Quotes are needed.
- My pick is **(b) plus Faceit**, then (c) later when revenue allows. IMU suits don't solve fast weapon motion or hands.

### Workflow: capture → cleanup → retarget to Rigify
1. **Plan.** Write a shot list. Record the actor's T-pose or A-pose at the start of every take. Lock the camera on a tripod, use 60 fps if possible, light evenly, wear tight contrasting clothes, and use a clear floor. Stand in props (broom for mace, stick bow) so body mechanics are real. Keep an audio clap for sync.
2. **Capture.** Video tools: full body in frame and no motion blur (fast shutter, 1/500+). FreeMoCap: calibrate with ChArUco each session. Face: Live Link Face separately, or simultaneously on a helmet or tripod phone.
3. **Solve.** Use FreeMoCap, Move One, or another service, and export **FBX (or BVH)**. Keep the raw files.
4. **Import to Blender.** Fix scale and orientation, and set scene fps to match.
5. **Retarget onto Rigify.** Generate your Rigify rig, then choose one route:
   - Rokoko add-on: map source bones to the Rigify **FK controls** (or ORG/DEF via an intermediate), and save a bone-mapping preset.
   - Expy Kit: convert or bind to Rigify.
   - Auto-Rig Pro Remap (paid, if ARP is used) also works.
   - Bake to FK, then use Rigify's FK→IK snap and bake for the legs so feet become IK.
6. **Clean up.**
   - **Foot locking**: key IK foot contacts flat during plants (or use the Rokoko/Cascadeur contact tools).
   - **Filter jitter**: Graph Editor → Smooth / Butterworth smoothing on the noisy channels only.
   - Fix hip height, run Euler filter / quaternion cleanup, and decimate keys.
7. **Stylize.** Add NLA layers (additive) for pose exaggeration, holds, overshoots and silhouette fixes. Hand-key fingers on bow and sword grips. Re-time to stepped or "on twos" where it suits the look. Optionally pass through Cascadeur (Indie) for AutoPhysics and unbaking.
8. **Face.** Use ARKit-52 CSV → Faceit on the stylized head. Use Rhubarb/Audio2Face for lip-sync passes, then hand-polish the expressions.
9. **Export.** Send to UE 5.8/5.9 as FBX (Rigify DEF bones only, or a game-rig export), or render in Blender. Keep a reusable clip library: draws, release, mace swings, chariot sway.

---

## 4. Sources

### Read (fetched): 14 succeeded, 1 failed
1. https://docs.move.ai/knowledge/move-ai-pricing-plans-credits: Move One/Pro plans, credits, commercial terms, export formats.
2. https://rokoko.com/pricing/: Rokoko plans and Vision seconds per month. The page is internally inconsistent.
3. https://www.itechguides.com/products/quickmagic/pricing/: QuickMagic plan prices (third-party, checked Sep 2026).
4. https://www.autodesk.com/ca-en/products/flow-studio/compare: Flow Studio credits and limits. Prices not rendered.
5. https://www.autodesk.com/in/products/flow-studio/compare: India page. Same result, no INR prices rendered.
6. https://smpl-x.is.tue.mpg.de/modellicense.html: SMPL-X non-commercial licence clauses.
7. https://crowdsupply.com/slimevr/slimevr-full-body-tracker: SlimeVR set prices.
8. https://developer.nvidia.com/blog/nvidia-open-sources-audio2face-animation-model: Audio2Face open-source contents. Licence not named.
9. https://dev.epicgames.com/documentation/metahuman/metahuman-5-8-release-notes-in-unreal-engine: MetaHuman 5.8 single-camera body, Android LLF, audio model.
10. https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md: CC BY-NC 4.0, BVH, fighting styles.
11. https://deepmotion.com/pricing-saymotion: rendered no plan data.
12. https://deepmotion.com/pricing-animate3d: freemium 60 s non-commercial, credit costs, export formats.
13. https://raw.githubusercontent.com/zju3dv/GVHMR/HEAD/README.md: README only, no licence or output-format statement.
14. https://cascadeur.com/plans: Free/Indie/Pro/Teams prices, limits, commercial rules.
15. FAILED: https://www.bhphotovideo.com/c/product/1794690-REG/sony_qmss1_uscx_mocopi_mobile_motion_capture.html/reviews (client error).

### Seen in search results only: 38 (titles/URLs, not read)
- https://rokoko.com/products/video (Vision 3.0)
- https://deepmotion.com/faq
- https://www.cgchannel.com/2025/08/autodesk-cuts-prices-of-flow-studio-subscriptions/
- https://digitalproduction.com/2025/11/03/video-mocap-reallusions-ai-gets-moving/
- https://digitalproduction.com/2026/12/01/cascadeur-2026-3-creature-ik-metahuman-mocap/
- https://meshcapade.com/smpl
- https://github.com/zju3dv/GVHMR
- https://github.com/PozzettiAndrea/ComfyUI-MotionCapture
- https://pypi.org/project/freemocap/1.2.1/
- https://freemocap.github.io/documentation/frequently-asked-questions-faq.html
- https://xyn.sony.net/en/products/mocopi_pc
- https://sony.mediaroom.com/2025-03-18-Sony-Electronics-mocopi-Pro-Kit-Now-Available-to-Order
- https://www.cnx-software.com/2026/02/12/slimevr-butterfly-trackers-nrf52833-based-ultra-slim-full-body-vr-trackers-offer-up-to-48h-battery-life/
- https://www.crowdsupply.com/slimevr/slimevr-butterfly-trackers
- https://huggingface.co/nvidia/Audio2Face-3D-v2.3-Mark/blob/main/README.md
- https://dev.epicgames.com/documentation/metahuman/animation-from-mono-video
- https://dev.epicgames.com/documentation/en-us/metahuman/audio-driven-animation
- https://www.rokoko.com/insights/major-price-reduction-of-rokokos-full-performance-capture-bundle-same-quality-unbeatable-value
- https://store.rokoko.com/pages/creator-bundle-2026
- https://us.store.rokoko.com/products/smartgloves-ii
- https://shop.movella.com/us/product-lines/motion-capture/products/xsens-mvn-animate
- https://humanoid.guide/product/perception-neuron-3/
- https://extensions.blender.org/add-ons/retarget/
- https://www.blendernation.com/2022/06/04/blender-expy-kit-addon-easy-mixamo-to-rigify-retargeting/
- https://superhivemarket.com/products/auto-rig-pro/versions
- https://huggingface.co/OzzyGT/openpose/blob/main/LICENSE
- https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python
- https://www.cgchannel.com/?p=175200 (April 2026, Plask/RADiCAL context, unread)
- https://uthana.com/pricing
- https://pragyaai.github.io/pragya_ai/pages/kalarisena.html
- https://arxiv.org/pdf/2312.00063 (MoMask)
- https://faceit-doc.readthedocs.io/en/latest/mocap_general/
- https://ehangzhou.gov.cn/2024-10/16/c_291262.htm
- https://www.creativebloq.com/3d/i-visited-cygames-massive-mocap-studio-in-japan-and-im-in-awe
- https://motioncaptureservicesindia.blogspot.com/2026/03/inside-indias-largest-motion-capture.html
- https://www.animatrik.com/blog/animatrik-partners-on-hyderabad-mocap-stage
- https://animost.com/ideas-inspirations/motion-capture-studio-rates/
- https://truebones.gumroad.com/p/free-cmu-motions-fixed-hands-conversion

Searches run: 22 WebSearch calls.
