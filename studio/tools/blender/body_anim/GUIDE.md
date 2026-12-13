# Body animation guide: the film-studio process on our free pipeline

Scope: body animation only (face rigs belong to another thread). Pipeline: Blender 5.3 (authoring, Cycles renders),
Unreal Engine 5.8 (layout, real-time shots, crowds), Rigify hero rigs in `studio/cast/<hero>/model/rig/`,
and `studio/tools/blender/production/anim_library.py` (clips authored by code, pose by pose, measured on bake).

Research date: 2026-12-13. Every licence and tool claim has a source link; anything not confirmed on a primary page
is marked **[unverified]**. Licence terms change: re-check the linked page before any asset ships in an episode.

---

## 1. The studio process, step by step, mapped to our pipeline

Feature studios split a shot into passes, and each pass has a gate (a review) before the next one starts. Nobody
polishes a pose the director has not approved. The order below is the industry norm (it is how the classic
"blocking -> blocking plus -> spline -> polish" workflow is taught and run); the right-hand column says what it means here.

### 1.1 Rig layers (built once per character, before any shot)

| Layer | What studios do | Ours |
|---|---|---|
| Deform skeleton | Clean joint hierarchy that skins the mesh; never keyed by animators; this is what exports to engines | Rigify `DEF-*` bones. glTF/FBX exports carry DEF bones only (anim_library already does this) |
| Mechanism (MCH) | Hidden helper bones, constraints, drivers that turn controls into deformation | Rigify `MCH-*` / `ORG-*`; never key them |
| Control rig | The only thing animators touch: body/COG, hips, chest, head, FK chains, IK hands/feet, poles | Rigify `torso`, `hips`, `chest`, `head`, `upper_arm_fk.L`, `hand_ik.L`, `foot_ik.L`, poles |
| IK/FK switch + snap | Arms FK for swings/arcs, IK when a hand is planted (on a chariot rail, a bow, the ground). Snap the other mode to match before switching so nothing pops | Rigify `IK_FK` slider on `upper_arm_parent.L/R`, plus IK<->FK snap buttons with "Action" (bake over a range) and "Clear" variants. Source: [Rigify generated rig features](https://docs.blender.org/manual/en/5.2/addons/rigify/rig_features.html) |
| Space (parent) switching | A hand control can follow world, root, torso, chest or a prop; switch with a world-position-preserving snap and key the switch | Rigify "IK Parent Switch" and "Pole Parent Switch", with a dropdown that keeps world position and a bake-over-range button (same source) |
| Stretch / limits | Stretch off for realistic humans; limits stop knees and elbows bending backwards | Rigify "IK Stretch" slider set to 0; anim_library also drops the pelvis when a foot target is out of reach and counts over-stretch frames |
| Prop rigs | Each prop gets `root` at grip/base + one bone per moving part; weapons get a parent-switch between hand and world | Brief section 1 (wheel.L/R, limb_upper/lower, string, flag chain ...) |
| Engine control rig | UE Control Rig for in-engine keying on top of imported clips | UE "Layered Control Rig Track" in Sequencer layers controls over an Animation Sequence without baking. Source: [Animating with Control Rig](https://dev.epicgames.com/documentation/en-us/unreal-engine/animating-with-control-rig-in-unreal-engine) |

### 1.2 Shot workflow (per shot, per character)

| Pass | Studio practice | Gate to pass | Ours |
|---|---|---|---|
| 0. Brief + reference | Animator reads the shot, records or finds reference video (often acts it out), thumbnails the key poses on paper | Lead agrees the acting choice | Pick reference per move; store a short note of the reference in the shot folder. Agents: name which anim_library clip(s) are the base |
| 1. Blocking (stepped) | Key poses only (storytelling poses: anticipation, contact, extreme, recoil), stepped/constant interpolation so timing reads without computer in-betweens. Pose-to-pose for acting and fights | Silhouettes read; timing reads; director approves | anim_library clips are written as key lists `K(t, [(time, value, ease)])`; preview them stepped by sampling only at key times (`--preview` contact sheets are the blocking review) |
| 2. Blocking plus | Add breakdowns (the in-between that defines the arc and the spacing), still stepped; feet contacts and hand contacts locked | Arcs and weight shifts read; no new acting changes after this | Add the breakdown keys to the key list; check IK foot plants |
| 3. Spline | Switch to Bezier; fix floaty curves, overshoots, gimbal flips; set tangents for slow-in/slow-out | Graph editor curves are clean; nothing pops; contacts still hold | Our ease kinds: `i` (ease in, strikes), `o` (ease out, follow-through), `s` smooth. Bake keeps Bezier |
| 4. Polish | Overlap and drag (1-3 frame offsets down chains), follow-through and settle, moving holds (never a dead freeze), finger and toe detail, secondary motion, final contact cleanup | Lead/director final; tech check passes (section 4) | anim_library already lags chest/arm/hand/head behind hips; add 1-3 frame offsets to new clips; add spring/secondary per section 1.4 |
| 5. Tech/finaling | Cloth and hair sim or keyed secondary, interpenetration fixes, export | Renders clean; numbers in report | Bake, measure (foot slide, ground penetration, hand-in-body, over-stretch) via `_measure`, export glTF/FBX to UE |

**Pose-to-pose vs straight-ahead.** Pose-to-pose (plan key poses, fill between) is the default for acting, fights
and anything with a clear storytelling pose; it is what our key lists are. Straight-ahead (frame after frame, no
plan) suits chaotic or fluid motion: fire, a collapsing body, cloth flick, a banner whipping. In practice studios
mix: pose-to-pose for the body, straight-ahead-like layering (or simulation) for hair, cloth, tails and banners.

### 1.3 The 12 principles in 3D body work, and how we check each one

| Principle | 3D body meaning | Check / ours |
|---|---|---|
| Squash and stretch | On realistic humans: flesh compression, spine compress/extend, not rubber limbs | Spine/chest scale keys stay subtle; IK stretch off |
| Anticipation | Wind-up opposite to the action before every heavy move | Every strike clip has a counter-move key 4-10 frames before the strike |
| Staging | The pose and silhouette read from the shot camera | Check silhouette from camera (solid black render) |
| Straight ahead / pose to pose | See above | Key lists = pose to pose |
| Follow-through and overlapping action | Parts stop at different times; heavy parts drag and settle | Hips lead, chest +1-2 f, arm +2-3 f, hand/head +3 f; weapons and cloth settle after the body |
| Slow in / slow out | Spacing bunches near extremes | Ease kinds `i`, `o`, `s` |
| Arcs | Hands, head, weapon tips travel on curves | Plot motion paths (Blender: Motion Paths on hand/weapon bones); FK arms make arcs naturally |
| Secondary action | A smaller action supporting the main one (breath, hand tightening on a bow) | Breath on idles; finger curls |
| Timing | Frame counts carry weight and mood | Heavy gada strikes slower in, faster through; light chakra throw fast |
| Exaggeration | Push poses past reference, then dial back for a realistic style | Lead's call in blocking |
| Solid drawing | 3D: balanced, weighted, non-twinned (left and right not mirror copies) poses | Avoid symmetry: offset L/R timing and angles |
| Appeal | Clear, readable, pleasing poses | Lead's call |

### 1.4 Weight, contact, balance, secondary motion

- **Balance:** the centre of mass sits over the support polygon (standing foot or both feet); in a weight shift the
  hips travel over the standing foot before the free foot lifts. anim_library does this in its stance helpers.
- **Contact:** a planted foot or hand does not slide. IK feet are placed in world space per footfall. We measure
  foot slide as speed of a planted ball of foot; anim_library counts frames above 0.25 m/s as slide frames and
  reports the peak (target: 0 slide frames; peak under about 0.05 m/s is invisible at our sizes).
- **Wheels and props:** wheel rotation = distance / radius per frame (brief rule); report wheel slip.
- **Impacts:** ease in to the hit, 1-2 frame hold or recoil, heavy settle.
- **Secondary motion (cloth, hair, jewellery, banners, tassels, bowstring):**

| Approach | When studios use it | Ours |
|---|---|---|
| Keyed by hand | Hero beats, close-ups, where the director wants control | Offset keys on a bone chain |
| Procedural spring baked to keys | Medium shots, many props; deterministic | Damped oscillation `A*exp(-t/tau)*sin(2*pi*f*t + phase*i)` per chain bone, baked to keys (works in headless `python3 -I`, no add-on) |
| Bone-physics add-on, then bake | Fast jiggle on many bones | Wiggle 2 or Jiggle Physics (section 2), then bake to keys before render |
| Full cloth/hair simulation | Final dhoti/uttariya/sash/hair on hero shots | Blender cloth sim on a proxy mesh, cached; expensive on CPU (section 5) |

### 1.5 Mocap pipeline (studio norm, mapped to us)

1. **Capture or source**: optical or inertial capture, or a licensed library (section 3). We have no capture stage;
   we can only use libraries whose licence allows a commercial series.
2. **Clean-up**: fill marker gaps, filter jitter (Butterworth / low-pass on rotation curves), fix foot sliding with a
   **foot lock** (detect contact by low foot height + low velocity, pin the foot in world space with IK for those
   frames), fix floor penetration, remove pops.
3. **Retarget** to the hero rig: match rest poses (T vs A pose), map bone chains, scale root/pelvis motion by leg
   length ratio, re-plant feet with IK. Blender: free "Retarget" extension (Expy Kit fork) or a custom
   copy-rotation script; UE: IK Rig + IK Retargeter (chains, retarget pose, Set Pelvis for proportional root motion,
   IK goals on feet, batch export). Source: [IK Rig retargeting](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine).
4. **Animator layer on top**: keep the mocap on the base layer and key offsets above it (Blender NLA track with
   Combine/Add blend; UE Layered Control Rig Track). Push poses, fix hands on props, add acting the actor lacked.
5. **Reduce keys** so it stays editable, then normal spline/polish gates.

Blender note: Blender 4.4 shipped Slotted Actions, but an Action still has only one layer and one strip; real
layering is still done with the NLA. Source: [Blender layered animation design doc](https://developer.blender.org/docs/features/animation/animation_system/layered/).
NLA manual: [Blender 5.3 NLA](https://docs.blender.org/manual/en/latest/editors/nla/introduction.html).

### 1.6 Crowd animation basics

- A crowd is a small library of looping, root-aligned clips (idle variants, walk, run, cheer, fight cycles, death)
  played by many instances with **random time offsets, speed jitter (about +-10%), and mirrored variants** so no two
  neighbours move in sync. Hero characters are never crowd agents.
- Agents are LOD-ed: full rig near camera, baked vertex animation or cheaper skeletons far away.
- UE path: Motion Matching (Pose Search plugin: a Pose Search Schema plus a Pose Search Database used by the Motion
  Matching anim node) picks poses at runtime. Some channels and modes are marked experimental.
  Source: [Motion Matching in UE](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine).
  The UE 5.8 Game Animation Sample adds multi-character motion matching (Pose Search Interaction Assets) and powered
  ragdoll. Source: [GASP for UE 5.8](https://www.unrealengine.com/tech-blog/download-the-latest-game-animation-sample-project-now-updated-for-ue-5-8).
- Blender path: linked duplicates of a few rigged soldiers, NLA strips with offset start frames and scale, or
  geometry-nodes instancing of baked meshes for the far field.

### 1.7 Review and dailies

- Studios review every pass in dailies: a playblast with shot name, pass, version, frame counter burned in; notes are
  drawn over frames; a version only moves to the next pass when the note list is cleared.
- Ours: viewport/Workbench or low-sample Cycles preview on twos, `<shot>_<pass>_v###.mp4` with drawtext overlay of
  shot, pass, version and frame number; a contact sheet of key poses (anim_library `--preview`); notes go in a
  `<shot>_notes.md` next to the clip. Optional free tracker: Kitsu by CGWire, AGPL-3.0
  ([licence page, secondary source](https://www.mintlify.com/cgwire/kitsu/resources/license); **[unverified on CGWire's own repo]**).

---

## 2. Free tool picks (Blender 5.x + UE 5.x)

| Tool | What for | Licence | Link | Verdict |
|---|---|---|---|---|
| Rigify | Body control rig: IK/FK slider + snap, parent switch, pole switch, IK stretch | GPL, bundled with Blender | [manual](https://docs.blender.org/manual/en/latest/addons/rigging/rigify) / [features](https://docs.blender.org/manual/en/5.2/addons/rigify/rig_features.html) | **Use** (already our hero rig) |
| CloudRig (Blender Studio) | Free Auto-Rig Pro alternative used on Blender Studio's open movies; metarig based, regenerates, generation log | Licence not stated on the pages read **[unverified]** (Blender extensions are GPL-compatible as a platform rule, not checked here) | [extension](https://extensions.blender.org/add-ons/cloudrig) / [intro](https://studio.blender.org/tools/addons/cloudrig/introduction) | **Watch**: only if Rigify limits bite; switching rigs costs re-weighting every hero |
| Retarget (fork of Expy Kit + AnimAide) | Retarget Mixamo/UE/other rigs onto Rigify inside Blender; action manager | GPL-3.0-or-later; Blender 5.0+ only | [extension](https://extensions.blender.org/add-ons/retarget/) | **Use** for any library mocap brought into Blender |
| Blender NLA | Layer animator offsets over mocap/base clips; reels; crowd offsets | GPL (core Blender) | [manual](https://docs.blender.org/manual/en/latest/editors/nla/introduction.html) | **Use** |
| Slotted Actions (4.4+) | One Action drives rig + props together; still single layer | GPL (core) | [design doc](https://developer.blender.org/docs/features/animation/animation_system/layered/) | **Use** for rig+prop clips; do not expect action layers yet |
| Wiggle 2 | Spring/jiggle bone physics for hair, tassels, banners, dense chains | GPL-3.0-or-later; Blender 4.2+, updated for 5.0/5.1 | [extension](https://extensions.blender.org/add-ons/wiggle-2/) | **Use** interactively; bake before render. Baking not described on the page **[unverified]** |
| Jiggle Physics | Verlet jiggle with squash/stretch and limited collision | GPL-3.0-or-later; Blender 4.2+ | [extension](https://extensions.blender.org/add-ons/jiggle-physics/) | **Alternative** to Wiggle 2; page says jiggles must be baked before render |
| Procedural spring baked by script | Deterministic secondary motion in headless agent runs | ours | (no add-on) | **Default for agents** (no UI, no add-on install) |
| UE Control Rig + Sequencer | Key in engine; Layered Control Rig Track over imported clips (Order, Weight) | UE EULA | [docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/animating-with-control-rig-in-unreal-engine) | **Use** for in-engine fixes on UE shots |
| UE IK Rig + IK Retargeter | Retarget between skeletons, pelvis scaling, foot IK goals, batch export | UE EULA | [docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine) | **Use** for crowds and library clips in UE |
| UE Pose Search / Motion Matching | Runtime pose selection for crowds/game-style locomotion | UE EULA; some parts experimental | [docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine) | **Use for crowds only**, not hero acting |
| Game Animation Sample (GASP) | 500+ locomotion/traversal animations + motion matching setup | Free; Epic Content licence (see section 3) | [blog](https://www.unrealengine.com/en-US/blog/game-animation-sample) | **Use for UE crowds** (check UE-Only flag on Fab) |
| Kitsu | Shot tracking + review | AGPL-3.0 (secondary source) | [licence page](https://www.mintlify.com/cgwire/kitsu/resources/license) | **Optional** |

Not free, so not picked: Auto-Rig Pro (paid on Superhive), Cascadeur paid tiers, Rokoko paid capture.

---

## 3. Mocap and animation library licences (for a commercial series)

| Library | Format | Licence / terms (quoted from source) | Commercial series? | Source |
|---|---|---|---|---|
| CMU Graphics Lab Motion Capture Database | ASF/AMC (BVH/FBX conversions exist) | "free for all uses"; "You may include this data in commercially-sold products, but you may not resell this data directly, even in converted form." Acknowledgement requested in publications | **Yes**, inside the finished episode; do not redistribute the raw/converted files | [mocap.cs.cmu.edu](https://mocap.cs.cmu.edu/) |
| CMU FBX conversion (4TU.ResearchData) | FBX | Repeats the CMU notice; no separate CC licence named on the page | Same as CMU **[conversion's own licence unverified]** | [data.4tu.nl](https://data.4tu.nl/datasets/0448aab2-3332-449f-a8e2-d208cb58c7df/1) |
| Mixamo (Adobe) | FBX | "You can use both characters and animations royalty free for personal, commercial, and non-profit projects", including "Create films." Not available for Enterprise/Federated IDs | **Yes** (needs a personal Adobe ID) | [Adobe Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) |
| Bandai Namco Research Motiondataset 1 and 2 | BVH (36,673 and 384,931 frames) | CC BY-NC 4.0 (data); MIT (Blender visualisation scripts) | **No** (NonCommercial) | [GitHub README](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md) |
| Ubisoft La Forge LAFAN1 | BVH | CC BY-NC-ND 4.0 | **No** | [GitHub](https://github.com/ubisoft/ubisoft-laforge-animation-dataset) |
| 100STYLE (Mason, Starke, Komura) | BVH, 4M+ frames, 100 locomotion styles | Creative Commons Attribution 4.0 International | **Yes**, with attribution in credits | [Zenodo](https://zenodo.org/record/8127870) |
| AMASS (MPI) | SMPL parameters | "sole purpose of performing non-commercial scientific research ... non-commercial education, or non-commercial artistic projects"; commercial use prohibited | **No** | [AMASS licence](https://amass.is.tue.mpg.de/license.html) |
| UE Game Animation Sample | UE assets (Mannequin skeleton) | Free; "You're free to use all these animations". Epic Content Licence: Standard content may be distributed "incorporated into rendered linear media products"; content marked **UE-Only** may only be used with Unreal Engine | **Yes in UE renders**; for Blender use, first confirm on Fab that GASP is not tagged UE-Only **[unverified]** | [blog](https://www.unrealengine.com/en-US/blog/game-animation-sample), [Epic Content Licence](https://www.unrealengine.com/en-US/eula/content) |

Rules for us: keep a `LICENCES.csv` row for every imported clip (library, file, licence, link, date); credit
CMU / 100STYLE in end credits; never commit raw library files to the repo (CMU forbids resale/redistribution of
converted data, and repo size); NC/ND datasets (Bandai Namco, LAFAN1, AMASS) may be used only for private study of
motion, never in a delivered shot.

---

## 4. Per-shot checklist (pass gates for animators and agents)

Each gate must be ticked, with numbers, in the shot's report before the next pass.

**Gate 0: setup**
- [ ] Rig is the highest `<hero>_hero_vN.blend`; Rigify controls present; DEF bones not keyed
- [ ] Reference noted (video, library clip id + licence row, or anim_library clip name)
- [ ] 24 fps, frame 1 start, metres, Z up, facing -Y; one Action per clip named `<category>_<move>`

**Gate 1: blocking (stepped)**
- [ ] Key poses only, interpolation CONSTANT; contact sheet rendered
- [ ] Every heavy move has an anticipation pose; every strike has contact + recoil poses
- [ ] Silhouettes read from the shot camera; no twinned (mirror) poses
- [ ] Arms: IK where a hand is planted, FK for swings; switch frames snapped (no pop)

**Gate 2: blocking plus**
- [ ] Breakdowns set the arcs; motion paths on both hands and weapon tip are smooth arcs
- [ ] Weight shifts: hips over standing foot before the free foot lifts

**Gate 3: spline**
- [ ] Interpolation Bezier; no overshoot through the floor; no gimbal flips (Euler discontinuity filter run)
- [ ] Ease: `i` into impacts, `o` out of follow-throughs; no linear segments on body controls except mechanical props
- [ ] Foot slide: 0 slide frames (>0.25 m/s while planted), peak reported; wheel slip reported for vehicles
- [ ] Ground penetration <= 0.5 cm; over-stretch frames 0; hand-in-body frames 0

**Gate 4: polish**
- [ ] Overlap: chest/arm/hand/head offsets 1-3 frames behind hips; weapons settle after the body
- [ ] Moving holds: no bone fully frozen for more than ~12 frames in a hold (breath, small drift)
- [ ] Secondary: cloth/hair/banners/strings have spring or sim, baked to keys or cache
- [ ] Fingers: grips closed on props, no fingers through props

**Gate 5: finaling / delivery**
- [ ] Bake to DEF, export glTF/FBX, re-import test in UE (IK Retargeter if skeleton differs)
- [ ] Demo render: 3-point light, ground plane, asset id overlay, H.264 yuv420p, file > 10 KB checked
- [ ] Report: clips, frame ranges, measured numbers, render time, licence rows for any library motion

---

## 5. What still needs a human or a GPU

| Item | Why | Needs |
|---|---|---|
| Acting choices, exaggeration level, appeal | Taste and story judgement; the director's call | Human lead/director in dailies |
| Reference video | Acting out the move; no camera here | Human |
| Final approval at each gate | Agents can measure contacts but not whether a pose "reads" emotionally | Human |
| Real motion capture | No suit/cameras; only libraries | Hardware + performer (or commercial-OK libraries above) |
| Full cloth/hair simulation of dhotis, sashes, long hair on hero shots | CPU cloth on 4 shared cores is slow and must be iterated | GPU workstation (or long overnight CPU runs) + a human to art-direct |
| Final-quality Cycles renders (high samples, motion blur, full resolution) | Our budget is 8-16 samples, 480x640, threads=1 | GPU render node |
| UE Control Rig, IK Retargeter, Motion Matching, Sequencer work | UE editor not available headless here | UE 5.8 workstation (GPU) |
| Installing Wiggle 2 / Jiggle Physics / Retarget extensions | Extensions need the Blender UI or the extensions platform; agents should use the scripted spring instead | Human at a Blender workstation |
| Fab UE-Only flag check for GASP, Kitsu licence on CGWire's repo, CloudRig licence | Not confirmed on primary pages | Human to read the Fab listing / repos |

Marked unverified in this guide: CloudRig licence; Wiggle 2 bake behaviour; CMU 4TU conversion's own licence;
Kitsu licence on a primary page; whether the Game Animation Sample is tagged UE-Only on Fab.
