# 04 — Animation software landscape (open-source / free / paid), checked 2026-12-05

Scope: tools for a solo, India-based creator making a stylised-3D Mahabharata web series (Blender + Unreal, Rigify hero rigs, painterly "Baahubali: The Eternal War" look, Grease Pencil 2D FX over 3D). Hardware: RTX 5090 32 GB / 64 GB RAM main box + GTX 1650 / 8 GB RAM secondary.

Labels: **[V]** = verified on a page I fetched (cited). **[S]** = only seen as a search-result title/snippet, not opened. **[U]** = unverified or from background knowledge, so check before relying on it. I add no price that a fetched page did not show.

---

## 1. Key findings

### Blender (core DCC)
- **The current release is Blender 5.3**, out 11 Nov 2026 [V] ([CG Channel](https://www.cgchannel.com/?p=180007)). Headline items:
  - **EEVEE gains six new "Material Lighting" nodes** that control how materials respond to light. CG Channel calls this the main NPR feature, and Blender Studio is using them on its anime-style open movie **"Cowboi"** [V]. This is directly relevant to a painterly or toon look.
  - Vulkan is now the default backend on Windows and Linux [V].
  - New **Layered Compositor** with an effects stack [V].
  - DLSS denoiser for the Cycles viewport (RTX 20-series or newer, driver 620+), so the 5090 can use it and the GTX 1650 cannot [V].
  - Native Gaussian Splat import and rendering [V].
  - **Animation:** world-space copy/paste of animation between bones or objects, and conversion between rotation modes [V].
  - **Grease Pencil:** new selection tools in Draw mode and a Carver (Boolean cut) tool [V].
- **Blender 5.2 is the LTS** [V] ([5.2 Animation & Rigging notes](https://developer.blender.org/docs/release_notes/5.2/animation_rigging/)). It brings many animator quality-of-life fixes:
  - In-Between tools now work in Object Mode and with X-mirror.
  - Duplicate-and-Rename for bones, plus Copy Constraints in Ctrl+L.
  - Dope Sheet select-by-key-type, and Graph Editor channel isolation.
  - Five playback loop modes, including Bounce.
  - Pose Library converts between rotation modes.
  - "Only Insert Available" is now on by default.
- **No native animation layers in core yet.** The 5.2 notes don't mention layered actions or animation layers [V]. Slotted Actions, the multi-datablock action system, arrived in Blender 4.4 and is the foundation for the planned layered system [S] ([4.4 Slotted Actions feedback](https://devtalk.blender.org/t/blender-4-4-slotted-actions-feedback/38906), [layered animation design doc](https://developer.blender.org/docs/features/animation/animation_system/layered/)). For now you still need an add-on for animation layers (see table).
- **Release history for context:** Blender 5.0 came out Nov 2025 [S] ([CG Channel](https://www.cgchannel.com/2025/11/blender-5-0-is-out-check-out-its-5-key-features)) and 5.1 in Mar 2026 [S] ([CG Channel](https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1)). Phoronix reports that Blender is "adjusting its release cycle" [S] ([Phoronix](https://phoronix.com/news/blender-5.1-raycast-nodes)).
- **A Kuwahara painterly filter is built into Blender's compositor** (manual pages exist for 5.0 and 5.2) [S] ([manual](https://docs.blender.org/manual/en/dev/compositing/types/creative/kuwahara.html)). Combined with the 5.3 Material Lighting nodes, you can get a painterly or NPR look without a fork.
- **Goo Engine**, the anime NPR fork of Blender (Patreon), is still around. Its developers worked with the Blender Foundation on an NPR prototype, and a community thread covers "Porting Goo Engine and NPR prototype to Blender 5.1" [S] ([80.lv](https://80.lv/articles/goo-engine-devs-team-up-with-blender-foundation-on-blender-npr-prototype), [BlenderArtists](https://blenderartists.org/t/porting-goo-engine-and-npr-prototype-to-blender-5-1/1635806)). Now that vanilla 5.3 has Material Lighting nodes, a fork matters less.

### Unreal Engine
- **UE 5.8 is the current version, and Epic says it is the *last planned major UE5 release*** while work moves to UE6 [V] ([UE 5.8 announcement](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available)). UE 5.8 and UE6 were announced around State of Unreal, June 2026 [S] ([gamedev.net](https://gamedev.net/news/everything-you-need-to-know-from-state-of-unreal-2026-unreal-engine-6-unreal-engine-58-and-1bn-paid-to-uefn-devs-r4002/)). **I found no evidence of a UE "5.9".** The brief mentions 5.8/5.9, so the main session should treat 5.9 as unconfirmed.
- **UE 5.8 animation features** [V]:
  - Control Rig Physics (Beta).
  - Control Rig Dynamics, a particle solver Epic says is 5× faster.
  - Direct Mesh Controls (Experimental): drag controls directly on the skin, useful for faces.
  - Sculpt-driven facial and shot-sculpting tools.
  - One-click animation baking.
  - Unified Sequencer and Curve Editor selection and filtering.
  - Retarget Override Sets for characters with different proportions.
  - MetaHuman Animator can capture **face and body from a single camera** (markerless, Windows plugin).
  - Mesh to MetaHuman can now conform bodies.
  - **Chaos Cloth is Production-Ready**, with a Dataflow Cloth Panel Editor.
  - **Experimental Toon Shader**, built on Substrate, for 2D, stylised, hand-drawn and anime looks. This matters for matching the Blender NPR look.
  - The announcement does not mention ML Deformer, Groom, or Motion Matching.
- **Licence for linear content (film, animation, YouTube):** free for companies with under **$1M** annual gross revenue. Above that it costs **$1,850 per seat per year**, and **no 5% royalty** applies to linear content [V] ([Epic pricing post](https://www.unrealengine.com/en-US/blog/we-are-updating-unreal-engine-twinmotion-and-realitycapture-pricing-in-late-april)). **A solo YouTube creator pays $0.**

### Paid DCCs
- **Maya Indie:**
  - Available in India; the India e-store needs manual renewal [V] ([Autodesk IN](https://www.autodesk.com/in/campaigns/me-indie/maya-indie)).
  - The revenue cap is unclear. The same page says both "< USD 50,000/yr" and "USD 100,000" (varies by country) [V]. A third-party guide (updated 30 Nov 2026) says <$100k gross, and that Autodesk now shows the Indie price **only at checkout after eligibility** [V] ([SuperRendersFarm](https://superrendersfarm.com/article/autodesk-indie-license-guide-2026)).
  - Full Maya or 3ds Max: **$2,010/yr**, measured 3 Sep 2026 [V] (same source).
  - **The Indie price could not be verified.** Older articles quote about $305/yr [U].
- **Houdini:**
  - Apprentice is free but **non-commercial only**, with watermarked renders [V].
  - Indie is "Limited Commercial", <$100k/yr revenue, up to 3 licences per studio. Prices were "adjusted with Houdini 21"; the page mentions H22 [V] ([SideFX buy](https://sidefx.com/buy/)).
  - **Price not shown on the fetched page** [U].
- **Cinema 4D / Maxon One:** prices not verified. Digital Production reports "Maxon turns 40, subs get lighter" (Jun 2026) [S] ([link](https://digitalproduction.com/2026/06/24/maxon-turns-40-subs-get-lighter/)). Skip for this project.

### Animation helpers
- **Cascadeur** [V] ([plans](https://cascadeur.com/plans)):
  - **Free:** non-commercial only. Limits are 300 frames and 120 joints per scene, and it exports only Cascadeur's own .casc format. The page contradicts itself with a <$100k eligibility line.
  - **Indie:** **$19/mo or $96/yr**, <$100k revenue, exports FBX/USD/glTF.
  - **Pro:** $49/mo or $396/yr.
  - **Indie at $96/yr is the best paid upgrade under $100** for AI-assisted physics posing on battle shots.
- **Reallusion:**
  - **iClone Personal (free, June 2026)** has the full feature set, **can be used on commercial projects**, and allows **30 lifetime exports** to other DCCs/engines. RTX Render output is personal use only [V] ([CG Channel](https://www.cgchannel.com/2026/06/reallusion-releases-free-animation-tool-iclone-person/)).
  - iClone perpetual is $599; iClone 365 is $59/mo or $199/yr [V].
  - AccuRig 2.0 is a free auto-rigger [S] ([80.lv](https://80.lv/articles/reallusion-launches-free-rigging-tool-accurig-2-0)). Its licence terms were not verified [U].
- **Mixamo:** still online. Adobe community threads in 2025-26 report login and download breakages ("Mixamo is not end-of-life, it's broken and fixable") [S] ([Adobe Community](https://community.adobe.com/questions-696/mixamo-is-not-end-of-life-it-s-broken-and-fixable-589870)). Unreliable, so use it only as a backup source of mocap clips.

### 2D, compositing and production tracking
- **Toon Boom Harmony** (per year) [V] ([shop](https://shop.toonboom.com/en/products/harmony)):
  - Essentials: **$30/mo or $252/yr**
  - Advanced: $77/mo or $588/yr
  - Premium: $139/mo or $1,128/yr
  - Too expensive for this project, and Grease Pencil already covers 2D FX.
- **Krita 5.3.0 / 6.0.0** (Mar 2026; 5.3.x point releases after that) [S] ([krita.org](https://krita.org/en/posts/2026/krita-5.3.0-released/)). Free (GPL), good for paintovers, matte paintings and texture painting.
- **Clip Studio Paint 5.0** released Mar 2026 [S] ([clipstudio.net](https://www.clipstudio.net/en/news/202603/11_01/)). EX price not verified [U].
- **Tahoma2D 1.4/1.3** and **OpenToonz** are free [S]. Moho Pro 14 and TVPaint prices are not verified [U].
- **DaVinci Resolve 21** (Jun 2026; 21.1 in Sep, 21.2 in Nov) has a free version that includes the Fusion page [S] ([PetaPixel](https://petapixel.com/2026/06/03/davinci-resolve-21-officially-released-with-new-photo-editing-ai-tools/), [Digital Production 21.2](https://digitalproduction.com/2026/11/05/davinci-resolve-21-2-new-touches-more-fixes-and-one-tired-news-writer/)). **Natron** shows little or no active development (community forks only) [S]. Skip it and use Blender's compositor plus Resolve or Fusion.
- **Kitsu (CGWire)** is open source and still active ("Build in Public: June 2026" posts) [S] ([blog](https://blog.cg-wire.com/build-in-public-june-2026-update)). Blender Studio uses Kitsu with a Blender add-on, plus Flamenco (a free, open-source render manager) [S] ([Blender Studio pipeline](https://studio.blender.org/blog/the-blender-studio-pipeline), [Flamenco](https://flamenco.blender.org)). Flow Production Tracking (ShotGrid) and ftrack are paid per user, and prices were not verified [S/U]. Overkill for a solo creator.

### AI 3D generation
- **TRELLIS.2-4B** (Microsoft) [V] ([HF](https://huggingface.co/microsoft/trellis.2-4b)):
  - **MIT licence.**
  - Needs **≥24 GB VRAM** (tested on A100/H100, Linux, CUDA 12.4).
  - Outputs a PBR GLB at 512³–1536³ voxels. The paper is dated Dec 2025.
  - Fits the **RTX 5090 (32 GB)**; Windows may need community forks [S].
- **Hunyuan3D-2 licence** [V] ([LICENSE](https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE)):
  - **Territory excludes the EU, UK and South Korea, so India is allowed.**
  - A separate licence is needed above 1M MAU.
  - Tencent claims no rights in outputs.
  - Outputs may not be used to improve other AI models.
  - Hunyuan3D 3.0 / 3.x is mainly cloud and API [S].
- **Hosted generators** (third-party comparison by a competitor, prices checked 1 Nov 2026) [V] ([3D AI Studio](https://www.3daistudio.com/3d-generator-ai-comparison-alternatives-guide/ai-3d-generator-pricing-compared)):
  - **Meshy:** Pro $20/mo; free tier 100 credits/mo with output under **CC BY 4.0** (attribution needed).
  - **Tripo:** Pro $20/mo billed yearly ($240); **free tier is non-commercial**.
  - **Rodin:** Creator $30/mo; free tier is preview only.
  - **Hunyuan3D API:** $15 per 1,000 credits.
- **Use AI meshes only for props, kitbash and blocking.** Hero characters still need clean topology for Rigify.

### Cloth
- **Marvelous Designer:**
  - Introduced an **Indie tier** (Jan 2026) for companies <$500k revenue with **≥2 employees and legal registration**. A solo creator likely doesn't qualify, and the price is shown only after you apply [V] ([CGPress](https://cgpress.org/archives/marvelous-designer-introduces-indie-pricing.html)).
  - MD went rental-only [S]; MD 2026.0 added 3D Pencil and lacing [S]; 2026.1 came out Aug 2026 [S].
  - Personal price not verified [U].
- **Free alternatives:** Blender cloth sim, Blender hair curves, and UE 5.8 Chaos Cloth, which is Production-Ready with a Panel Editor [V] and can replace MD for dhotis, angavastrams and banners.

### Blender Studio lessons
- **Overgrown** is Blender Studio's feature-film project (co-directed by Hjalti Hjálmarsson and Rik Schutte), funded by subscriptions from €11.50/mo. It promises open-source pipeline tools, documentation and project files aimed at small teams [V] ([Digital Production](https://digitalproduction.com/2026/07/09/overgrown-targets-an-open-feature-pipeline-for-blender/)).
- **Cowboi** is an anime-style open movie using the 5.3 NPR nodes [V].
- **Singularity** and **Wing It!** have public production logs [S] ([Singularity logs](https://studio.blender.org/projects/singularity/production-logs/), [Wing It logs](https://studio.blender.org/projects/wing-it/production-logs/?page=4)).
- Lessons drawn from these (my synthesis; details mostly [S]):
  1. Link assets from library .blend files rather than appending them, so hero rigs live in one file.
  2. Track shots in Kitsu with the Blender Kitsu add-on.
  3. Render on Flamenco across machines.
  4. Version files in SVN/Git-LFS.
  5. Keep shot length and character count small.
  6. Do the stylised look in shaders and the compositor rather than in post.
  7. Release studio tools (Blender Studio Pipeline / "Blender Studio Tools", Rigify extensions, CloudRig) for reuse.

---

## 2. Big table (as of 2026-12-05)

| Tool | Category | Open/Free/Paid | Price (Dec 2026) | Commercial use on free tier? | Best for | Fit | Source |
|---|---|---|---|---|---|---|---|
| Blender 5.3 (5.2 LTS) | 3D DCC | Open (GPL) | $0 | Yes | Everything: modelling, Rigify, animation, GP 2D FX, EEVEE NPR | **Adopt** | [V] cgchannel 5.3; 5.2 notes |
| Grease Pencil v3 (in Blender) | 2D-in-3D | Open | $0 | Yes | Hand-drawn FX over 3D (fire, astras, dust) | **Adopt** | [V] 5.3 GP tools |
| EEVEE + Material Lighting nodes, Kuwahara node | NPR render | Open | $0 | Yes | Painterly/toon look | **Adopt** | [V]/[S] |
| Unreal Engine 5.8 | Real-time engine | Free <$1M rev | $0; $1,850/seat/yr above $1M | Yes (linear, no royalty) | Big environments, crowds, Chaos Cloth, Sequencer, Toon Shader (exp.) | **Adopt** (environments, layout, final render of wide shots) | [V] Epic |
| MetaHuman / MH Animator (UE 5.8) | Face/body capture | Free with UE | $0 | Yes (UE terms) | Single-camera face+body capture to drive hero rigs | **Maybe** (realistic MH style may clash with painterly look; use for reference/retarget) | [V] UE 5.8 |
| Maya / Maya Indie | 3D DCC | Paid | Full $2,010/yr; Indie price only at checkout (~$305 [U]) | n/a | Industry-standard animation | **Skip** | [V] Autodesk IN; SuperRendersFarm |
| 3ds Max / Indie | 3D DCC | Paid | Same structure as Maya [U] | n/a | Arch-viz, games | **Skip** | [V] SuperRendersFarm (generic) |
| Houdini Apprentice / Indie | Procedural/FX | Free (NC) / Paid | Indie price not shown [U] | **No** (Apprentice is non-commercial) | Destruction, crowds, pyro | **Maybe later** (Indie for battle FX) | [V] SideFX |
| Cinema 4D | 3D DCC | Paid | Not verified [U] | n/a | Motion graphics | **Skip** | [S] |
| Unity 6 | Engine | Free tier | Not verified [U] | Personal tier has a revenue cap [U] | Games | **Skip** (UE better for linear) | [S] |
| Cascadeur | AI/physics posing | Free (NC) / Paid | Indie $19/mo or **$96/yr**; Pro $49/mo or $396/yr | **No** (free = non-commercial, .casc export only) | Fast physically plausible body animation, AutoPosing | **Adopt Indie** ($96/yr) | [V] cascadeur.com/plans |
| iClone Personal / iClone 8 | Real-time animation | Free tier / Paid | Free; $599 perpetual; $199/yr | **Yes**, but only 30 lifetime exports; RTX render personal-only | Quick mocap clean-up, crowds | **Maybe** | [V] CG Channel |
| Character Creator 5 + AccuRig 2 | Character / auto-rig | Paid / Free | CC5 not verified; AccuRig free [S] | AccuRig licence [U] | Auto-rigging background characters | **Maybe** (AccuRig for crowd extras) | [S] |
| Daz Studio | Characters | Free app, paid assets | [U] | Asset licences vary [U] | Realistic stock humans | **Skip** | [S] |
| Mixamo | Auto-rig + mocap library | Free (Adobe ID) | $0 | Yes (historically royalty-free [U]) | Background extras' mocap | **Maybe** (unreliable service) | [S] Adobe Community |
| Rigify | Blender rigging | Open | $0 | Yes | Hero rigs | **Adopt** | built-in |
| Auto-Rig Pro | Blender rigging + retarget | Paid | Not verified (~$40 [U]) | n/a | Retargeting mocap to rigs, UE export | **Maybe** (good if retargeting a lot) | [S] Superhive |
| BlenRig | Blender rigging | Open | $0 [U] | Yes | Advanced body/face rig | **Skip** (Rigify enough) | [U] |
| Animation Layers / AniML layers add-ons | Blender anim | Paid [U] | Not verified | n/a | Non-destructive layering until native layers land | **Maybe** | [S] Superhive "Animl Animation Layers" |
| AnimAll | Blender anim | Open (bundled extension) | $0 | Yes | Keying mesh/GP points | **Adopt** as needed | [U] |
| Faceit | Facial shape keys/ARKit | Paid | Not verified [U] | n/a | Face rigs + iPhone capture | **Maybe** | [S] Superhive |
| Rokoko add-on | Mocap/retarget | Free add-on | $0 | Yes [U] | Retargeting any mocap in Blender | **Adopt** | [S] Rokoko support |
| Expy Kit / Wiggle Bones / AnimAide | Blender anim utils | Free (extensions.blender.org) | $0 | Yes | Rig conversion / jiggle / curve tools | **Adopt** (Wiggle Bones for jewellery, hair, banners) | [S] extensions.blender.org |
| Goo Engine | NPR Blender fork | Patreon | Not verified [U] | [U] | Anime shading | **Skip** (5.3 vanilla nodes) | [S] |
| Malt / Lightning Boy Shader / Toon Kit | NPR shaders | Free/Paid [U] | Not verified | [U] | Toon shading presets | **Maybe** | [U] |
| Flamenco | Render manager | Open | $0 | Yes | Render queue across 5090 + 1650 PC | **Adopt** | [S] flamenco.blender.org |
| Toon Boom Harmony | 2D | Paid | Essentials $252/yr; Adv $588; Prem $1,128 | n/a | Pro 2D rigging/cut-out | **Skip** | [V] Toon Boom shop |
| TVPaint | 2D raster | Paid | [U] | n/a | Hand-drawn 2D | **Skip** | [U] |
| OpenToonz / Tahoma2D | 2D | Open | $0 | Yes | Traditional 2D | **Maybe** (only if a 2D-only episode) | [S] |
| Krita 5.3/6.0 | Paint/2D anim | Open | $0 | Yes | Concept art, mattes, texture paint | **Adopt** | [S] krita.org |
| Clip Studio Paint EX 5.0 | Paint/2D anim | Paid | [U] | n/a | Storyboards, line art | **Maybe** | [S] |
| Moho Pro 14 | 2D rig | Paid | [U] | n/a | Cut-out 2D | **Skip** | [S] |
| Synfig / Pencil2D | 2D | Open | $0 | Yes | Simple 2D | **Skip** | [U] |
| Spine / Live2D | 2D rig for games | Paid/Free tiers | [U] | [U] | Game sprites | **Skip** | [S] |
| Adobe After Effects / Animate | Compositing/2D | Paid (CC) | [U] | n/a | Motion graphics | **Skip** | [U] |
| DaVinci Resolve 21 (free) + Fusion | Edit/grade/comp | Free / Studio paid | $0 free | Yes | Edit, grade, final comp | **Adopt** | [S] PetaPixel |
| Natron | Compositing | Open | $0 | Yes | Node comp | **Skip** (stagnant) | [S] |
| Kitsu | Production tracking | Open (self-host) / hosted paid | $0 self-host | Yes | Shot/asset tracking, Blender add-on | **Maybe** (light use, or a spreadsheet) | [S] CGWire |
| Flow PT (ShotGrid) / ftrack | Production tracking | Paid | [U] | n/a | Studios | **Skip** | [S] |
| Prism Pipeline | Pipeline | Free/Paid tiers [U] | [U] | [U] | File/version management | **Skip** | [U] |
| TRELLIS.2-4B | AI image-to-3D | Open (MIT) | $0 (local) | Yes | Prop/blocking meshes, PBR GLB | **Adopt** on the 5090 (≥24 GB) | [V] HF |
| Hunyuan3D-2.x (local) / 3.x (cloud) | AI 3D | Open-weight (Tencent licence) / API | $0 local; API $15 per 1k credits | Yes in India (not EU/UK/KR) | Props, textured meshes | **Maybe** | [V] HF licence; 3daistudio |
| Meshy | AI 3D (cloud) | Freemium | Pro $20/mo | Free tier CC BY 4.0 (attribution) | Fast props | **Maybe** | [V] 3daistudio |
| Tripo | AI 3D (cloud) | Freemium | Pro $20/mo (annual $240) | **No** (free = public, non-commercial) | Props | **Skip** (TRELLIS.2 is free) | [V] 3daistudio |
| Rodin (Hyper3D) | AI 3D (cloud) | Paid | Creator $30/mo | Preview only | High-quality props | **Skip** | [V] 3daistudio |
| Marvelous Designer | Cloth | Paid (rental) | Indie (<$500k, ≥2 staff) price on application; Personal [U] | n/a | Costume patterns | **Skip/Maybe** | [V] CGPress |
| Blender cloth + hair curves | Cloth/hair | Open | $0 | Yes | Dhotis, hair | **Adopt** | built-in |
| UE Chaos Cloth / Groom | Cloth/hair | Free with UE | $0 | Yes | Production-ready cloth (5.8), banners, flags | **Adopt** for UE shots | [V] UE 5.8 |

---

## 3. Recommended minimal toolset

### Free core (₹0)
1. **Blender 5.2 LTS for production** (stable); try **5.3** for the Material Lighting NPR nodes and the Layered Compositor, then move to 5.3 once a .1 patch lands. Uses:
   - Rigify for hero rigs.
   - Grease Pencil for 2D FX.
   - EEVEE with Material Lighting nodes plus the Kuwahara compositor node for the painterly look.
   - Cloth and hair curves.
   - Free extensions: Wiggle Bones, AnimAll, Rokoko retargeting / Expy Kit.
2. **Unreal Engine 5.8** for large environments (Kurukshetra, Hastinapura), crowds and Chaos Cloth banners, plus the Sequencer. Try the Experimental Toon Shader to match Blender. Free under $1M revenue, with no royalty on linear content.
3. **Krita 5.3/6.0** for concept art, matte paintings and texture paintovers.
4. **DaVinci Resolve 21 (free)** for editing, grading and Fusion compositing.
5. **Flamenco** to render on both PCs. The GTX 1650 box is only good for light EEVEE/Workbench previews or compositing jobs, and it has no DLSS denoise.
6. **TRELLIS.2 (MIT) locally on the 5090** for props and set-dressing blockouts. Hunyuan3D-2 is also fine for India.
7. Optional: **Kitsu self-hosted**, or just a spreadsheet, for shot tracking. Mixamo or iClone Personal for background extras' motion (watch the 30-export cap).

### Paid upgrades worth it under ~$100/year
- **Cascadeur Indie at $96/yr** [V]: AI and physics-assisted posing speeds up fight choreography for a solo animator, and it exports FBX/USD to Blender and UE. **Top pick.**
- **Auto-Rig Pro** (one-time, price [U], historically about $40): only if you do a lot of mocap retargeting or Blender→UE rig export. Rigify plus free retarget tools may be enough.
- **An animation-layers add-on** (price [U]) until Blender ships native layers.
- Everything else (Maya, Houdini Indie, Harmony at $252/yr, Marvelous Designer, Meshy/Tripo subscriptions) is **over budget or unnecessary**.

---

## 4. Sources

### Read (fetched): 15
1. https://www.cgchannel.com/?p=180007 — Blender 5.3 (11 Nov 2026) key features: Material Lighting NPR nodes, Vulkan, GP tools, world-space anim copy, Cowboi.
2. https://www.autodesk.com/in/campaigns/me-indie/maya-indie — Maya Indie available in India; conflicting $50k/$100k cap; no price shown.
3. https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available — UE 5.8 animation features, Toon Shader, Chaos Cloth production-ready, last major UE5 release.
4. https://www.unrealengine.com/en-US/blog/we-are-updating-unreal-engine-twinmotion-and-realitycapture-pricing-in-late-april — linear content free <$1M, $1,850/seat, no royalty.
5. https://superrendersfarm.com/article/autodesk-indie-license-guide-2026 — Autodesk Indie price only at checkout; full $2,010/yr; <$100k cap (updated 30 Nov 2026).
6. https://sidefx.com/buy/ — Houdini Apprentice non-commercial/watermark; Indie <$100k, 3 licences; no prices shown.
7. https://cascadeur.com/plans — Free (NC, 300 frames/120 joints, .casc only); Indie $19/mo, $96/yr; Pro $49/mo, $396/yr.
8. https://www.cgchannel.com/2026/06/reallusion-releases-free-animation-tool-iclone-person/ — iClone Personal free, commercial OK, 30 lifetime exports; iClone $599 / $199/yr.
9. https://digitalproduction.com/2026/07/09/overgrown-targets-an-open-feature-pipeline-for-blender/ — Blender Studio's Overgrown feature, subscriber-funded, open pipeline promise.
10. https://shop.toonboom.com/en/products/harmony — Harmony Essentials $252/yr, Advanced $588/yr, Premium $1,128/yr.
11. https://huggingface.co/microsoft/trellis.2-4b — TRELLIS.2 MIT licence, ≥24 GB VRAM, PBR GLB, 512³–1536³.
12. https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE — Hunyuan3D-2 territory excludes EU/UK/KR (India OK), 1M MAU clause, output ownership.
13. https://cgpress.org/archives/marvelous-designer-introduces-indie-pricing.html — MD Indie: <$500k, ≥2 employees, price on application (Jan 2026).
14. https://developer.blender.org/docs/release_notes/5.2/animation_rigging/ — Blender 5.2 LTS animation/rigging changes; no layered-animation mention.
15. https://www.3daistudio.com/3d-generator-ai-comparison-alternatives-guide/ai-3d-generator-pricing-compared — Meshy/Tripo/Rodin/Hunyuan pricing and free-tier terms (checked 1 Nov 2026; written by a competitor).

### Seen in search results only (not opened): 40
- https://developer.blender.org/docs/release_notes/5.0/animation_rigging/ (Blender 5.0 anim notes)
- https://developer.blender.org/docs/release_notes/5.3/animation_rigging/ (Blender 5.3 anim notes)
- https://developer.blender.org/docs/release_notes/5.0/grease_pencil/
- https://developer.blender.org/docs/release_notes/5.0/eevee/
- https://developer.blender.org/docs/features/animation/animation_system/layered/
- https://devtalk.blender.org/t/blender-4-4-slotted-actions-feedback/38906
- https://www.cgchannel.com/2025/11/blender-5-0-is-out-check-out-its-5-key-features
- https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1
- https://phoronix.com/news/blender-5.1-raycast-nodes (release-cycle adjustment)
- https://phoronix.com/news/Blender-5.3-Released
- https://docs.blender.org/manual/en/dev/compositing/types/creative/kuwahara.html
- https://80.lv/articles/goo-engine-devs-team-up-with-blender-foundation-on-blender-npr-prototype
- https://blenderartists.org/t/porting-goo-engine-and-npr-prototype-to-blender-5-1/1635806
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- https://gamedev.net/news/everything-you-need-to-know-from-state-of-unreal-2026-unreal-engine-6-unreal-engine-58-and-1bn-paid-to-uefn-devs-r4002/
- https://dev.epicgames.com/documentation/metahuman/metahuman-5-7-release-notes
- https://www.creativebloq.com/3d/maya-indie-could-save-you-hundreds-of-dollars-but-is-it-worth-it
- https://www.sidefx.com/faq/question/what-are-indie-licenses
- https://digitalproduction.com/2026/06/24/maxon-turns-40-subs-get-lighter/
- https://superrendersfarm.com/article/what-3d-software-costs-2026
- https://unity.com/products/pricing-updates
- https://cascadeur.com/blog/general/cascadeurs-new-licensing-structure-comprehensive-faq
- https://80.lv/articles/reallusion-launches-free-rigging-tool-accurig-2-0
- https://www.cgchannel.com/2026/01/reallusion-switches-up-iclone-and-character-creator-licensing/
- https://community.adobe.com/questions-696/mixamo-is-not-end-of-life-it-s-broken-and-fixable-589870
- https://superhivemarket.com/products/auto-rig-pro/faq
- https://superhivemarket.com/products/faceit
- https://superhivemarket.com/products/animl-animation-layers
- https://extensions.blender.org/add-ons/wiggle-bones/versions/
- https://support.rokoko.com/hc/en-us/articles/4410463481489
- https://krita.org/en/posts/2026/krita-5.3.0-released/
- https://www.clipstudio.net/en/news/202603/11_01/
- https://tahoma2d.readthedocs.io/en/latest/whats_new.html
- https://moho.lostmarble.com/upgrade
- https://petapixel.com/2026/06/03/davinci-resolve-21-officially-released-with-new-photo-editing-ai-tools/
- https://digitalproduction.com/2026/11/05/davinci-resolve-21-2-new-touches-more-fixes-and-one-tired-news-writer/
- https://studio.blender.org/blog/the-blender-studio-pipeline
- https://flamenco.blender.org
- https://blog.cg-wire.com/build-in-public-june-2026-update
- https://studio.blender.org/projects/singularity/production-logs/

(Also seen but not individually used: Marvelous Designer 2026.0/2026.1 news on digitalproduction.com and cgchannel.com; ftrack/Flow Studio pricing pages; Natron forks on GitHub; Daz/Spine/Live2D licence pages; Meshy docs pricing; Tencent Hunyuan 3D 3.0 press.)
