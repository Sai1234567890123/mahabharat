# Verification pass: stylized 3D/2D techniques for a painterly-3D + 2D-FX look

Scope: check the technique claims tagged [S], [headline] or [headline only] in `3d_animated_epics.md`, `2d_anime_epics.md` and `live_action_epics.md`. Existing files were not edited.
Budget: 30 page fetches used. Every URL in a Source column below was opened in this pass. Where a fetch failed or redirected, the cell says so and the page is not counted as a source.

Verdict key:
- **confirmed**: the opened page states it.
- **corrected**: the opened page states something different or more precise.
- **not found**: no opened page states it, so it stays unverified. This is not proof that it is false.

---

## 1. Arcane (Fortiche)

| Claim (from notes) | Verdict | Correct value / what the source says | Source URL (opened) |
|---|---|---|---|
| Hand-drawn smoke/explosions/scribbles at 12 fps over 24 fps characters | **not found first-hand.** Only a secondary source says it. | RedShark says "Fortiche made the deliberate choice to animate these elements at 12 frames per second… character animation and environments… ran at the standard 24 frames per second". The article names no interviewee and cites no source. VFX Voice, AWN S2, Netflix Tudum and 3DVF do **not** mention frame rate. | https://redsharknews.com/why-netflixs-arcane-looks-so-good-how-fortiche-ramped-up-the-animation-pipeline (David Winter, 26 Dec 2024, unattributed) |
| Hand-painted textures with highlights/shadows painted in | **confirmed (first-party, S2)**, with wording corrected | Fortiche's own S2 backgrounds video, as reported by 80.lv: build a 3D set, then add painted textures through matte painting, described as "projecting paint onto 3D assets". Brushes are "close to those used in traditional painting". Lines are freehand and kept slightly shaky. The specific "highlights/shadows painted in instead of CG lighting" wording appears only in RedShark (unattributed). | https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds ; https://3dvf.com/redaction/arcane-les-coulisses-de-la-serie-evenement-issue-de-league-of-legends/ ("décors et textures qui semblent peints") |
| Matte paintings projected onto simple 3D geometry | **confirmed** | "projecting paint onto 3D assets" (Fortiche S2 video, via 80.lv). RedShark: "layering 2D matte-painted backgrounds onto simple 3D geometry". | https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds |
| Keyframe, not mocap | **not found first-hand** | Only RedShark (unattributed) says it. AWN, VFX Voice, Tudum and the 80.lv Wanneroy podcast page say nothing about mocap. | https://redsharknews.com/why-netflixs-arcane-looks-so-good-how-fortiche-ramped-up-the-animation-pipeline |
| Team grew from 5 to 300+ | **corrected** | 80.lv, summarising Alexis Wanneroy's podcast: the studio "initially employed around 15 people seven years ago" and grew to "about 300 employees". Tudum (S2): "about 450 artists spread across the US and France" at peak. Tudum also cites three years of S2 creative effort and more than four years of Viktor visual development. The "5" figure is RedShark only. | https://80.lv/articles/a-podcast-with-fortiche-s-lead-animator-on-arcane-s-secret-to-success ; https://www.netflix.com/tudum/features/arcane-season-two-behind-the-scenes?inapp=true |
| 2D FX are a Fortiche specialty; mixed 2D/3D workflow | **confirmed** | Julien Georgel (AD): "Because we use a mix of 2D and 3D techniques, our workflow is a little unusual." On FX: "we rely on the proven expertise of our long-standing 2D and 3D FX team." S2 chose 2D for smoke and fire. 3DVF: "l'usage des FX 2D (explosions, magie, eau…) est … une des spécificités de Fortiche". Bart Maunoury (AWN): "Mixing 2D and 3D, being inventive, handcrafted — that approach was in Arcane from the start." | https://vfxvoice.com/riot-games-and-fortiche-get-revolutionary-with-arcane-season-2/ ; https://awn.com/animationworld/beyond-game-making-arcane-season-2 |
| Hand-drawn charcoal sequence in S2 | **confirmed** | Georgel: "charcoal, with Cait and Vi in color for the funeral [Episode 201]". | https://vfxvoice.com/riot-games-and-fortiche-get-revolutionary-with-arcane-season-2/ |
| Software: Maya, Nuke primary, Photoshop | **partly confirmed** | 3DVF: Maya made it possible to hire senior animators, and Nuke was used in compositing. VFX Voice names Blender only, for Riot's Jason Chan building a previs piece. Photoshop and After Effects appear only in RedShark. | https://3dvf.com/redaction/arcane-les-coulisses-de-la-serie-evenement-issue-de-league-of-legends/ |

Failed fetches (not used as sources): the SyncSketch Wanneroy interview (both `blog.syncsketch.com/creator-stories/arcane-fortiche/` and `?p=75788` redirect to the SyncSketch homepage, so the article appears to be gone) and the AWN Charrue/Wanneroy conversation (site error).

## 2. Guilty Gear Xrd GDC 2015 talk (Junya C. Motomura, Arc System Works)

| Claim | Verdict | Correct value | Source URL (opened) |
|---|---|---|---|
| Limited animation and stepped keys | **confirmed** | Slides: "we just stopped using interpolations between key frames… Every frame now is a key frame". Talk summary: "Each frame is treated as a keyframe, akin to stop-motion" (29:21–30:17). No animation frame rate is stated. The game itself runs at 60 fps. | https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf ; https://videohighlight.com/v/yhGjCzxJV3E |
| Hand-edited normals | **confirmed** | "we modified the normals on every major feature of the model… faces… needed to be hand crafted to get a clean anime look". | same PDF |
| Inverted-hull outlines | **confirmed** | "A second set of darker polygons are generated in the shader". Width is variable and can be erased completely, controlled by **vertex colour**. The talk summary calls it the "inverted hull method" (23:16). | same PDF ; https://videohighlight.com/v/yhGjCzxJV3E |
| Per-shot camera-dependent deformation | **corrected** | The slides say: "deform the mesh every key frame, to add Imperfection". Camera-dependent deformation is **not** stated in the slides or the summary. | same PDF |
| (extra) Inner lines | confirmed | Lines are drawn as axis-aligned beams on the texture, with UVs laid along them. The UV overlap sets line thickness. | same PDF |
| (extra) Shadow threshold offset | confirmed | "a channel from the Vertex Colors as an offset on the Threshold". Texture data is used the same way. | same PDF |
| (extra) Per-character light | confirmed | "Each character has his or her own dedicated light vector". In cutscenes it is animated per frame. | same PDF |
| (extra) Mesh density | confirmed | About 40,000 triangles per character. | same PDF |

The Game Developer article page (https://gamedeveloper.com/art/see-i-guilty-gear-xrd-i-s-striking-2d-3d-art-deconstructed-at-gdc-2015) was opened. It only confirms the presenter and the talk title.

## 3. Puss in Boots: The Last Wish and Klaus

| Claim | Verdict | Correct value | Source URL (opened) |
|---|---|---|---|
| Puss: action mostly on twos / lower frame rates | **corrected** | Mark Edwards (VFX sup): "Most of the film is on ones". The big action sequences go "to 2s or 4s or whatever we needed". | https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish |
| Puss: brush-stroke textures | **confirmed**, with the method named | The **Stamp Map** builds a point cloud around an object in **reference space**, so it is "temporally coherent". Brush-stroke images are layered into any shader component. Volumetric paint strokes are rendered as a separate pass and composited. Edwards: "we didn't want to feel like it was just a Photoshop filter". | same b&a ; https://vfxvoice.com/wishing-upon-a-star-for-puss-in-boots-the-last-wish/ |
| Puss: hand-drawn FX | **confirmed** | "The magic secret sauce on top were hand-drawn elements". Dust, slides and impacts in the wolf battle were done "all-2D". A Houdini tool let artists draw lines and use them as 3D elements. Volumes got a hard-edged "scalloping" look. A custom textured glow replaced Gaussian glow. | both above |
| Puss: smears | **confirmed (limited use)** | The 2D smear / multi-limb technique was used in "probably only… 10 shots". | b&a above |
| Klaus: volumetric lighting tools with Les Films du Poisson Rouge | **corrected / more precise** | Les Films du Poisson Rouge built a **tracking system derived from drawn lines**. Lighting used the "**Klaus Light and Shadow**" tool, with up to **8 lighting layers** of drawn shapes merged into a "baked" look. Texture came from "**M.O.E.**" (wash, watercolour, oil), with grain that "travels with the character". The pipeline was built on Toon Boom Harmony and was "all hand-drawn frame by frame". Some elements, such as the reindeer, were made in Maya. | https://beforesandafters.com/2019/11/14/heres-what-made-the-2d-animation-in-klaus-look-3d/ |

## 4. Spider-Verse (Sony Pictures Imageworks)

| Claim | Verdict | Correct value | Source URL (opened) |
|---|---|---|---|
| Largely on twos, ones for fast moves | **corrected** | *Into*: mostly 2s, with some shots on 1s and 3s. Danny Dimian: "What we didn't like visually was the smoothness of being on 1s." *Across*: "sometimes 1s, sometimes 2s or 3s, right up to 6s". Spider-Punk was pushed onto 4s and 6s. | https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html ; https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/ |
| Ink lines on 3D | **confirmed** | Some lines were "built into the model". Because of the stereo release, lines had to exist as 3D geometry. | Cartoon Brew above |
| ML system predicts lines | **not found** | Neither opened page mentions ML. | n/a |
| Halftone / Ben-Day | **confirmed** | A "dot pattern effect" is used for transitions ("Kirby dots"). | Cartoon Brew above |
| Chromatic misregistration instead of DOF | **confirmed** (described, not named) | "a color off-set process that is shifting the scenes out of focus". | Cartoon Brew above |
| Hand-drawn 2D FX | **confirmed** | "explosions and sparks… starting as animation entirely drawn by hand". | Cartoon Brew above |
| Dedicated inking team (*Across*) | **confirmed** | "a dedicated inking team… run inklines and dial inklines in sequences". No team size is given. **Kismet** is a Houdini line tool (sketchy, clean, shadows), with Pav Grochola overseeing. The brush/Stroke System was a node-based Nuke tool that renders brushes in 3D space. | b&a inking-team page above |
| 2026 Sci-Tech award for Superdraw and Kismet | **confirmed** | The award covers the brushing and patching suite plus the "Superdraw and Kismet linework tools". The page gives no technical description of Superdraw. | https://beforesandafters.com/2026/04/28/how-the-artistic-innovations-behind-the-spider-verse-films-led-to-a-scientific-and-technical-award/ |

## 5. Ne Zha 2

| Claim | Verdict | Correct value | Source URL (opened) |
|---|---|---|---|
| More than 4,000 animators, 1,948 VFX shots, 138 companies, 5 years | **confirmed** | All four figures are stated. | http://www.szdaily.com/content/2025-03/03/content_31477678.htm |
| Rock VFX core team, more than 1,900 shots | **confirmed** | Rock handled "over 1,900 special effects shots", including the Sky Splitting Claw magma. | same |
| S-to-D difficulty grading | **confirmed** | Nie Huajun: a scale of "S, A, B, C, and D". The first film's Fire Lotus scene was "barely ranking at level B". Ne Zha 2's shots are "three to five times more difficult". | same |
| Fantawild waterfall: 3 months, 50-workstation cluster, 32 h/frame, 15-day render | **confirmed** | All stated. | same |
| Rayvision: ocean battles and Chentangguan, Renderbus | **confirmed** | Stated. | same |

## 6. ufotable / MAPPA / Khara

| Claim | Verdict | Correct value | Source URL (opened) |
|---|---|---|---|
| ufotable in-house photography/compositing integrates 2D and 3D | **confirmed (general)** | Yuichi Terao (digital team chief): "very little divide between the sections"; "The photography staff doesn't just do compositing"; "I always put a lot of care into blending the backgrounds and CG"; "if you do the lighting correctly, the characters will blend into the backgrounds no matter what style they're drawn in." The interview does not mention After Effects, glow or team size. | https://www.animenewsnetwork.com/feature/2018-01-10/interview-yuichi-terao-chief-of-ufotable-digital-team/.125658 |
| MAPPA (Reze Arc): 3D layout, then replaced by hand-drawn | **confirmed** | The roughly 5-second cut where Chainsaw Man is blown away "was created as a movie during the layout stage… with the understanding that it would be replaced by hand-drawn animation". The storyboard was drawn by hand first. 3DCG animation director Daiki Watanabe is named. Software is not named for this cut. The video was originally from CGWorld. | https://80.lv/articles/see-how-denji-vs-reze-fight-animation-sequence-from-chainsaw-man-the-movie-reze-arc-was-turned-from-3d-to-2d |
| Khara's role in Eternal War (2D sequence; Honma, Ito, Maeda; SlowCurve) | **not re-verified** | Fetch budget ran out. The [V] in the notes rests on the earlier pass. | — |

## 7. Blender NPR tooling

| Claim | Verdict | Correct value | Source URL (opened) |
|---|---|---|---|
| Goo Engine devs teamed with the Blender Foundation on an experimental EEVEE NPR build (Dec 2024) | **confirmed / dated more precisely** | The prototype was released by the Blender Foundation with DillonGoo Studios and has been available since **Sept 2024**. CG Channel covered it on 17 Dec 2024. Goo Engine lead dev Chris Clyne (Lateasusual) works with EEVEE/viewport developer Miguel Pozo. It is an experimental build based on 4.4, and its NPR features were not expected in stable 4.4. | https://www.cgchannel.com/?p=163638 |
| NPR status 2025–2026 | **corrected** | The prototype's direction (material-node-based "NPR nodes") was **superseded** by "**Multi-stage Compositing**": materials and objects get their own compositor node trees, which combine in the scene compositor. It is "Renderer agnostic: will work with Cycles, EEVEE". Compositor results will not show in reflections or refractions. The old prototype thread is to be closed. Neighbouring devtalk thread IDs date this to about May 2025, which is an inference. **No shipped NPR release in 2026 was verified.** | https://devtalk.blender.org/t/npr-project-multi-stage-compositing/40758/1 |
| Grease Pencil v3 in Blender 4.3 | **confirmed** | "Grease Pencil was rewritten to remove deeper limitations and improve overall performance". Files are auto-converted on load, with **no backwards compatibility** to 4.2 or earlier. Layer groups and Geometry Nodes are listed as sections. The Line Art modifier is not mentioned on this page. | https://developer.blender.org/docs/release_notes/4.3/grease_pencil/ |
| Kuwahara compositor node (added in 4.0) | **node confirmed; version not confirmed** | Classic and Anisotropic variants. Parameters: Size, High Precision, Uniformity, Sharpness, Eccentricity. Anisotropic gets slower with size. The manual suggests downscale, filter, upscale, and chaining for flatter results. The 4.0 release page I opened does not mention it, and the 4.0 compositor release notes were blocked. | https://docs.blender.org/manual/en/dev/compositing/types/creative/kuwahara.html ; https://www.blender.org/download/releases/4-0/ (no mention) |
| Shader to RGB, toon ramps, Line Art modifier, Goo Engine as a fork | **not re-verified** this pass | These are standard EEVEE features. No page was opened for them. | — |

## 8. Impact frames and smear frames

| Claim | Verdict | Correct value | Source URL |
|---|---|---|---|
| Authoritative explanation of impact frames (Sakugabooru, animator interviews) | **not found** | Budget exhausted. No page was opened. | — |
| Smears in stylized CG features | **confirmed (production use)** | Puss: smear / multi-limb in-betweens in about 10 shots. Arcane smears appear only in RedShark. | https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish |
| Dover Boys as early smear example | **not re-verified** | — | — |

## 9. Live-action battle staging

The key numbers were tagged [read] in the earlier pass: Kamalakannan's roughly 2,500 shots, 13,500 tasks and 35 studios; Fury Road's roughly 3,500 storyboards; 300's ASC style guide; and The Conversation on GoT preplanning. These pages were **not re-opened** in this pass because the fetch budget went to the [S] and [headline] items. Their earlier [read] status stands but is not re-confirmed here.

The [prior, verify] items remain **unverified**: the 90 of 180 crore VFX budget for Baahubali 1, Fury Road center-framing, and the Cannae/Agincourt reference for Battle of the Bastards.

---

## Notes

- **Biggest correction:** the much-repeated "Arcane FX at 12 fps over 24 fps characters, keyframe not mocap, team grew from 5 to 300" package traces to one **unattributed** RedShark article. First-party sources (Fortiche video via 80.lv, Georgel in VFX Voice, Tudum, Wanneroy podcast) confirm 2D FX, painted projected textures, about 300 staff (S1) and about 450 artists at peak (S2). None of them that I could open states the frame rates or the mocap choice. The SyncSketch interview, the obvious first-hand source, now redirects to the homepage. Treat "FX on twos" as a sound technique but not a sourced Arcane fact.
- **Puss is mostly on ones**, not twos. Only the action goes to 2s or 4s. Spider-Verse mixes 1s through 6s within films and even within one character.
- **Guilty Gear deformation** is per keyframe "to add imperfection". "Camera-dependent" is not in the slides, though posing per frame for the camera is implied by "every frame a key frame".
- **Blender NPR:** don't plan on an "EEVEE NPR node" release. The official direction is now multi-stage (per-material/object) compositing, and no shipped version was verified. Build with stock EEVEE plus Grease Pencil v3 now.

## How to do it in Blender on a 4 GB GPU (confirmed techniques only)

**A. Painted textures projected onto simple geometry (Arcane backgrounds)**
1. Block the set with low-poly shapes. Render a clay frame from the shot camera.
2. Paint over it in Krita or Photoshop, using real-media-like brushes and keeping lines slightly shaky.
3. Project it back. Either UV Project modifier from the shot camera, or Texture Paint's "Project from view" / "Apply camera image". Bake to a 2K–4K texture per set piece.
4. Use an Emission or Diffuse shader so the painted light stays put. Add a little real light only on characters.
5. VRAM: a few 4K textures is under 1 GB. Use EEVEE (Next) with raytracing off and shadows at a modest resolution.

**B. Guilty-Gear-style cel characters (stepped keys, edited normals, hull outlines)**
1. Normals: in 4.1+ use Custom Normals via Data Transfer from a smooth proxy (sphere or capsule) onto the face, or the "Set Normals" tools. Use Weighted Normal for hard parts.
2. Shading: Diffuse BSDF → **Shader to RGB** → Color Ramp (Constant) in EEVEE. Add a colour-attribute channel as an offset to the ramp input, which is the GG "vertex colour threshold offset".
3. Outlines: a Solidify modifier with flipped normals, a back-face-culled black material, and thickness driven by a vertex group or attribute ("vertex colour controls width"). Optionally add Grease Pencil Line Art for inner lines.
4. Per-character light: put each character in its own light-linking collection (light linking is in EEVEE from 4.3), or use a driver-based fake light vector in the shader.
5. Stepped animation: set the Graph Editor interpolation to Constant, or use a Stepped Interpolation F-modifier (step 2 = on twos). Fix the silhouette per key with shape keys or lattice tweaks, the GG "deform every key frame".
6. VRAM: 40k-triangle characters are trivial in EEVEE.

**C. Mixed frame rates and 2D FX layered over 3D (Spider-Verse, Puss, Fortiche 2D FX)**
1. Characters on ones or twos via the Stepped F-modifier. Push action beats to 2s, 4s or 6s as in Puss and Spider-Verse.
2. Draw FX (smoke, fire, impacts, dust) in **Grease Pencil v3** (4.3+) in a separate collection or view layer, on 2s or 3s. Files can't be opened in 4.2 after saving, so pick a version and stay on it.
3. Hard-edged "scalloped" volumes: skip real simulation. Use 2D GP shapes, or posterize a cheap volume pass in the compositor.
4. Composite per view layer. Offset R and B channels with Translate nodes for misregistration instead of DOF (Spider-Verse). Add a halftone dot pattern (Screen-space texture → Math) in transition zones.
5. Smears: model a smear shape key, or draw GP multiples on 1–2 frames. Use it sparingly, as Puss did (about 10 shots).

**D. Painterly post (Puss/Klaus "not just a Photoshop filter")**
1. Base: object-space (not screen-space) brush-stroke textures mapped in **reference/Object coordinates** so they stick to surfaces. This is the cheap Blender analogue of Puss's Stamp Map.
2. Klaus-style layered light: render separate key, rim and shadow masks as AOVs or light groups. Paint or tweak them in the compositor, and multiply in a paper or grain texture parented to the character.
3. Finish with the **Kuwahara** node (Anisotropic, small size). Downscale, filter, upscale, as the manual suggests. Render at 1080p. The anisotropic version is slow at large sizes.

**E. 3D layout replaced by hand-drawn (MAPPA Reze)**
1. Block the hard cut in 3D for camera and timing. Render a grey OpenGL playblast.
2. Draw the final frames over it in Grease Pencil (a camera-parented canvas) or an external 2D app, then hide the 3D.

**F. Shot grading (Ne Zha 2 S–D scale)**
- Grade every board panel S/A/B/C/D before production. Spend sims and hand-drawn FX only on S and A shots. Give C and D shots held frames and cards.

## Pages opened this pass (30 fetches, including failures)
Opened and used: RedShark; 80.lv Arcane backgrounds; 80.lv Wanneroy podcast; VFX Voice Arcane S2; AWN Arcane S2; Netflix Tudum S2; 3DVF Arcane; ggxrd.com Motomura PDF; videohighlight GG talk; Game Developer GG; b&a Puss; VFX Voice Puss; b&a Klaus; b&a inking team; b&a Sci-Tech 2026; Cartoon Brew Spider-Verse; Shenzhen Daily; 80.lv Reze; ANN Terao; CG Channel NPR; devtalk NPR multi-stage; dev docs 4.3 GP; blender.org 4.0 release; Blender manual Kuwahara.
Failed: SyncSketch (×2, redirect); AWN Charrue/Wanneroy (site error); dev docs 4.0 compositor (robots).
