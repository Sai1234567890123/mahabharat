# Facial Animation Guide (studio method, applied to our heroes)

Written 2026-12-13 for the Mahabharata series. Season-1 locked tools: Blender 5.3 and Unreal Engine 5.8. Free tools only, and only assets whose licence allows commercial use (CC0, CC-BY; MIT/BSD/Apache/GPL tools are fine as tools). Where a fact could not be confirmed it says so.

## 1. How the big studios do it, in order

### 1.1 FACS is the shared language
The Facial Action Coding System (Ekman and Friesen) splits every visible face movement into numbered Action Units (AU1 inner brow raiser, AU12 lip corner puller, AU26 jaw drop, and so on). Studios use it so that scanners, riggers, capture solvers and animators all name the same muscle action the same way. Weta FX built its faces on FACS puppets from Gollum through the first Avatar. For Avatar: The Way of Water Weta found the limits of pure FACS: a FACS rig could need around 900 shapes for believable dialogue, and FACS was designed for isolated expressions, not speech. Weta replaced it with APFS (published as "Animatomy"), which drives the face with 178 muscle "strain" curves and keeps results on-model with a neural autoencoder trained on thousands of scans. That is a research-grade system we will not copy, but the lesson is useful: start from FACS, then add speech-specific and combination shapes.

### 1.2 Scan and capture the actor's expressions
High-end shows scan each actor (or a sculpt for a creature) holding a list of FACS poses plus speech. The scans become the target shapes for the rig, and give ground truth for later solving. Weta also matches each actor's sclera, cornea and iris for the eyes, and limits the jaw to the real human range of motion (Posselt's envelope).

### 1.3 Rig type: blendshapes, bones, or hybrid
- **Blendshapes (Blender: shape keys; Unreal: morph targets).** Each key stores a sculpted end pose. Best quality for lips and cheeks; costly to build; linear in-betweens can look mechanical.
- **Bone/joint rigs.** Joints for jaw, lips, lids, brows. Cheap, game friendly, easy to export; less precise skin sliding and creasing.
- **Hybrid (the film and MetaHuman norm).** Joints for big rigid motion (jaw rotation, eyeballs, head) plus blendshapes for skin detail, plus **corrective / combination shapes** that fire only when two keys are on together (for example jawOpen plus mouthSmile), so mixes do not collapse or double-move.

### 1.4 The layered face rig
Studios build controls by region so animators can work in passes: jaw, lips (corners, upper/lower, funnel, pucker, press, roll), cheeks (puff, squint), nose (sneer), eyes and lids, brows (inner, outer, down), tongue, upper and lower teeth. Each region is mirrored left/right so asymmetry is always available.

### 1.5 Eye rig
Eyes are where audiences look first. A film eye rig has: a look-at target per eye plus a shared target; upper and lower lids that follow the eyeball (lid follow) so the lid edge stays on the iris; blinks with a fast close and slower open; small saccades (quick eye jumps between points of interest); and a wet, glossy look from a separate cornea and a thin tear line where lid meets eye.

### 1.6 Lip sync: phonemes to visemes
Dialogue audio is split into phonemes (sounds), which are grouped into visemes (mouth shapes that look the same, such as M/B/P). Tools time the visemes to the audio; animators then soften them (drop fast shapes, hold closed lips on M/B/P, let the jaw carry the rhythm).

### 1.7 Performance capture vs keyframe polish
Weta, ILM and similar houses record actors with head-mounted cameras (stereo pairs at Weta) and solve the video onto the rig, then animators polish every shot. Pixar and Disney feature animation are known for keyframe-led faces (no capture), which shows that strong posing and timing matter more than capture. Epic's MetaHuman Animator brings capture to individuals: since UE 5.6 it accepts iPhone depth, stereo head-mounted cameras, mono video including webcams, and audio-only lip sync.

### 1.8 What makes a face read as alive
- **The eyes lead.** Eyes move first, then head, then brows and mouth a few frames later.
- **Asymmetry.** Never keep left and right identical; offset one side by a frame or two and a few percent.
- **Micro-expressions.** Brief (a few frames) flickers of the true emotion under a held one.
- **Holds and settles.** No dead freezes: a held pose keeps drifting a tiny amount and overshoots slightly into place.
- **Breathing.** Nostrils, lips and shoulders move with breath, and breath lines up with dialogue phrases.
- **Blinks with meaning.** Blink on thought changes and head turns, not on a timer.

## 2. ARKit 52: the open standard we use
Apple's ARKit face tracking reports 52 named blendshape coefficients (eyeBlinkLeft, jawOpen, mouthSmileLeft, browInnerUp, tongueOut, and so on), each from 0 to 1. Each is close to one FACS Action Unit or a left/right half of one, so it is a practical, documented FACS subset. It has become the common format because:
- the free **Live Link Face** iPhone app streams these 52 curves live to Unreal through Live Link, and records them to CSV;
- **MediaPipe Face Landmarker** (Google, code under Apache 2.0) outputs the same 52 blendshape scores from an ordinary webcam when `outputFaceBlendshapes` is on;
- many Blender add-ons and Unreal Live Link setups map curves to morph targets by these exact names.

MetaHuman uses its own richer control rig, but it accepts ARKit-style Live Link Face data and MetaHuman Animator. For a non-MetaHuman character (ours), the simple route is: name the morph targets exactly like the ARKit curves, and Unreal can drive them by name from Live Link or from Sequencer animation curves.

## 3. Free tools that fit Blender 5.3 + UE 5.8

| Tool | What it gives us | Licence / cost | Allowed? |
|---|---|---|---|
| Rigify face rig (ships with Blender) | Bone-based face controls (jaw, lips, lids, brows) | GPL, free | Yes (tool) |
| Blender shape keys and drivers | ARKit keys, emotion keys, correctives | Built in, GPL | Yes |
| ARKit Blendshape Tools (extensions.blender.org) | Adds the 52 key names, splits L/R, drives secondary meshes | GPL-3.0-or-later, free; listed for Blender 4.2+, check on 5.3 | Yes |
| Rhubarb Lip Sync (Daniel Wolf) | Mouth-shape timing A-H plus X from a WAV and optional script | Free open source; we understand it as MIT, but the repo lists its LICENSE.md as "other", so recheck the file before the release build | Yes (tool) |
| Blender Rhubarb add-ons (scaredyfish and forks) | Run Rhubarb inside Blender | Free, open source; check each fork's licence | Yes if GPL/MIT |
| Live Link Face (iPhone) | 52 ARKit curves live or recorded | Free app from Epic | Yes |
| MetaHuman Animator (in UE) | High-quality solve from iPhone, stereo HMC, webcam or audio | Free under the standard UE EULA for creators under 1M USD yearly revenue; output is framed for MetaHuman characters, so retargeting to our rigs is not confirmed | Yes, with care |
| MediaPipe Face Landmarker | 52 blendshape scores from a webcam video | Apache 2.0 | Yes |
| BlendArMocap (cgtinker) | Webcam face/hand/body capture onto Rigify via MediaPipe | GPL, free (last major release 2022; may need fixes on 5.3) | Yes (tool) |
| Faceit | Auto ARKit keys, mocap import | Paid (about 78 to 289 USD) | **No, paid** |
| FaceKeys, ARKit Magic, Mimika, LipSync Studio, Rhubarb Lipsync NG (Superhive versions) | Similar automation | Paid listings | **No, paid** |

A free Faceit-like path already exists in our repo (face_rig.py, below). For webcam capture, a small script of our own (MediaPipe in Python writing a CSV of 52 curves, then keyframing shape keys by name) is the cleanest free route; no maintained free add-on doing exactly that was confirmed in this research.

## 4. How we apply this here

`studio/tools/blender/production/face_rig.py` already builds, on the hero rigs (Karna, Arjuna, Arjuna bare-headed, Krishna, Shalya):
- the ARKit 52 shape keys, plus an inner mouth, teeth, tongue and lid shells;
- an emotion layer: custom properties `emotion_<name>` (0 to 1) on the rig drive keys `emo_<name>` (joy, anger, rage, grief, fear, surprise, disgust, contempt, resolve, pain, serenity, love, shame, neutral);
- Rhubarb A-H and X visemes as mixes of ARKit keys (`visemes.json`).

Recommended pipeline per shot:
1. **Face rig.** Run face_rig.py on the hero; check the QA contact sheet.
2. **Emotion layer.** Key the `emotion_<name>` sliders for the beat of the scene (base mood, then changes on story beats). Keep it below about 0.8 so lip sync still reads.
3. **Lip sync.** Run Rhubarb on the dialogue WAV (with the script text for accuracy), map A-H/X through `visemes.json` onto the ARKit keys, then thin it: hold closed lips on M/B/P, remove one-frame shapes, ease into vowels.
4. **Eye, blink and micro layer.** Add blinks on thought changes, eye-lead timing, small brow and cheek asymmetry, breathing on nostrils, and a few micro-expressions.
5. **Keyframe polish.** Animator pass on silhouettes, holds and settles, overlap with head and neck.
6. **Export to UE 5.8.** FBX with shape keys exported as morph targets (keep the ARKit names), import into the skeletal mesh, and drive the curves either from baked animation curves in Sequencer or live from Live Link Face for previs.

**Limit of the current heroes.** Their eyes are painted into the face texture. Painted eyes cannot rotate: the `eyeLook*` keys only shift lids and skin around the eye, which is an approximation. Real gaze (look-at targets, saccades, lid follow, wet cornea highlights) needs **separate eyeball meshes** (sclera, iris, cornea) parented to eye bones, with the painted eye area replaced by a proper socket.

## 5. What is left / next upgrades
1. **Real eyeballs** per hero: eye bones, look-at controls, lid-follow drivers, cornea shader in Blender and UE.
2. **Corrective shapes** for common combinations (jawOpen + smile, jawOpen + funnel, blink + squint, brow down + sneer).
3. **Wrinkle maps** (normal-map blends for brow, eye corners, nasolabial fold) driven by the same curves in UE materials.
4. **Performance capture with a phone**: Live Link Face recordings (CSV) or MediaPipe from a webcam, applied by name to the ARKit keys, then polished by hand.
5. **Final renders on Naveen's RTX 5090**: the cloud box is CPU only, so lookdev and final face renders move to that GPU.
6. Open check: whether MetaHuman Animator output can be retargeted onto non-MetaHuman characters in UE 5.8 (not confirmed in the docs read).

## Sources
- fxguide, Joe Letteri on Weta FX's new facial pipeline for Avatar 2: https://www.fxguide.com/?p=287134
- Weta FX, Animatomy paper (PDF): https://www.wetafx.co.nz/assets/Uploads/PDFs/animatomy.pdf
- University of Toronto DGP, Animatomy project page: https://www.dgp.toronto.edu/projects/animatomy/
- befores & afters, muscle strains in Avatar: https://beforesandafters.com/2023/06/16/going-deep-on-muscle-strains/
- Apple ARKit blendShapes documentation: https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapes
- Apple ARKit BlendShapeLocation: https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation
- Live Link Face on the App Store: https://apps.apple.com/us/app/-/id1495370836
- Epic, MetaHuman Animator in Unreal Engine: https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-animator-in-unreal-engine
- Epic, MetaHuman 5.6 release: https://metahuman.com/news/metahuman-leaves-early-access-with-a-feature-packed-new-release
- CG Channel, MetaHuman licensing change (June 2025): https://www.cgchannel.com/2025/06/you-can-now-sell-metahumans-or-use-them-in-unity-or-godot/
- Google, MediaPipe Face Landmarker guide: https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker
- Rhubarb Lip Sync releases: https://github.com/DanielSWolf/rhubarb-lip-sync/releases
- Rhubarb project metadata: https://awesome.ecosyste.ms/projects/github.com%2FDanielSWolf%2Frhubarb-lip-sync
- Blender Rhubarb add-on: https://github.com/scaredyfish/blender-rhubarb-lipsync
- ARKit Blendshape Tools (Blender Extensions): https://extensions.blender.org/add-ons/arkit-blendshape-tools/
- Blender manual, Rigify face rig types: https://docs.blender.org/manual/en/dev/addons/rigify/rig_types/face.html
- CG Channel, BlendArMocap and BlendArTrack: https://www.cgchannel.com/2022/02/get-free-blender-add-ons-blendartrack-and-blendarmocap/
- Superhive, Faceit (paid): https://superhivemarket.com/products/faceit
