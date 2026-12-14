# Concept rebuild: brief for each builder agent

Goal: rebuild every style-research target in cloud Blender (Cycles CPU, free) as close as possible to its
research text and its original, then score it. 722 targets: 392 concepts (CON-xxxx, 16:9) and 330 reels
(REF-xxxx, 9:16). `python3 targets.py` lists who owns what (agent 1..5).

## Hard rules
- Reel contact sheets and cells are third-party frames. You MAY look at them to compare (sai allowed this on
  2026-12-11). NEVER copy them into the repo, /mnt/project-files or any page. Crops go to /home/user/scratch/cells/ only.
- Reel rebuilds are Mahabharata scenes that match the reel's framing, light, palette and motion beat. Do not
  recreate another film's or artist's characters, logos, text or recognisable designs. Use our heroes and kit.
- Do not edit kit.py, check.py, similarity.py, build.py or targets.py (5 agents share them). Put helpers in your
  own spec, or in `specs/_agentN.py` (N = your number) and import it. Report kit bugs in your final message.
- Do not git commit or push. The lead commits.
- Spend no money. Cloud CPU only. Never start VMs.

## Loop for one target (budget: about 3 preview renders, then move on)
1. `python3 targets.py --show CON-0007`: research text, art style, ref sheet path, old frame path.
2. Look at the originals with Read: the old frame (`old_frame`, concepts only: our own earlier EEVEE render,
   generic, usually a weak match to its text) and the reel contact sheet (`ref_sheet`, 10 columns x ~10 rows of the
   reel's frames in order). Pick the cell that best shows what the target describes:
   `python3 -c "import similarity as s; s.save_cell(SHEET, (row, col), '/home/user/scratch/cells/ID.png')"` and Read it.
3. Write `specs/ID.py` (copy the shape of specs/CON-0001.py):
   - `TITLE`, `TARGET_CELL = (row, col)`
   - `CHECKLIST`: 5 to 8 items, each one thing the research asks for, with `src` naming the field
     (description, camera, lighting, vfx, animation, assets, style, palette). Use `tags` + `min` (+ `where`) for
     things that must be visible, `cam` for lens / height / pitch / dof, `visual=True` for looks (light, palette, mood).
   - `VISUAL = {index: "pass|partial|fail: short reason"}` for every visual item, filled in after you look at the render.
   - `build(k)`: render_setup, world, lights, set, heroes, VFX, camera, post. Tag every element the checklist names.
4. `python3 build.py ID --preview` (half size, 8 samples; waits for a free render slot). Read the PNG at
   `/mnt/project-files/concept-rebuild/renders/preview/ID.png` and the JSON next to it: checklist auto results,
   `vs_target_cell` / `vs_reel` closeness (0-100; unrelated images score ~15-45), `old_vs_reel` (the old frame's score).
5. Fix what fails, re-run (max ~3 previews). Aim: all auto checks pass, visuals honest, and `vs_target_cell` above the
   old frame's `old_vs_reel` where the reel and concept agree. Do not chase the number at the cost of the research text:
   the concept text wins over the reel when they disagree (say so in VISUAL).
6. Leave the spec in place. The lead runs final renders (full size, 20 samples).

## Quality bar (from wave 1 review)
- Match the TARGET_CELL's light and colour first: overall brightness, where the bright and dark masses sit, the
  dominant hues. That is what `vs_target_cell` measures (colour 35 %, light layout 35 %, structure 30 %).
- Never ship an empty or abstract frame: the subject the research names must read at thumbnail size, with a ground,
  sky or set behind it. No floating geometry, no giant flat discs, no white void floors.
- Keep scale believable (people ~1.8 m, chariots ~5 m long, statues as the text says); frame with the lens the text gives.
- Target: all auto checks pass, `vs_target_cell` >= 45 and above `old_vs_reel`. If you can't, say why in VISUAL.
- Be economical: read files once, keep notes short, at most 3 previews per target. Shared usage limits apply.

## Wave 2+ notes (11 Dec, fresh container)
- The originals (reel contact sheets, old concept frames) are NOT mounted in this container, so `vs_target_cell`,
  `vs_reel` and `old_vs_reel` come back empty. Skip step 2 and the TARGET_CELL pick (set `TARGET_CELL = None`).
  Work from the research text only: `targets.py --show ID` plus `studio/refs/library/REF-xxxx_analysis.md` when it exists.
- Every build now prints `sanity` and `gate`. `gate pass` = all auto checks pass AND the frame-sanity check is ok
  (not black/white/flat, no white void floor, named subjects cover >= 2 % of the frame, tags cover >= 6 %, real edges).
  A target is only DONE when its gate passes AND you judged the visuals honestly in VISUAL. Never ship a gate fail
  as done: fix it, or list it as failed with the reason.
- Kit meshes live in /home/user/krk_blend (rebuilt from world/kurukshetra/hero/build_hero.py); kit.py finds them.
- Renders are slow on this 4-core box (~50 s per preview, 2 render slots shared by 5 agents). Budget 2 previews per
  target, 3 at most. Avoid volume_box / cloud_blobs unless the shot needs them (they triple render time).
- Heroes cost ~3 GB RAM and ~15 s to load: use at most 2 per scene, silhouettes or kit soldiers for the rest.

## Checker fixes after wave 3 (11 Dec)
- The ID pass now follows the frame's aspect (reels: 180x320), so tags near the top/bottom of a 9:16 frame count.
- See-through glows (glow_falloff halos, anything with a Transparent BSDF) are scored in the second pass like volumes:
  they no longer hide a hero standing inside or behind them. Solid emission objects (sun discs, embers) still occlude.
- Each build writes its own ID-pass file (no more cross-agent overwrites).
- `python3 build.py ID --preview --check-only` rebuilds the scene and re-scores the existing PNG without rendering.
- Known traps: `k.wheel` faces along X (use face=90 to face a camera looking along -Y); `k.displace` moves its modifier
  to index 0, so call it before adding a Subdivision and then move the Subdivision to index 0. No female or Hanuman
  rig exists: build those figures from primitives and say so in VISUAL.
- Memory: the box OOM-killed builds with 2 rigged heroes while 5 agents rendered. Use ONE rigged hero per scene; extra
  figures are kit soldiers, silhouettes or primitives.

## Kit cheat sheet (kit.py; `k` in build)
- Setup: `k.render_setup(samples=20, style="3d"|"anime"|"painterly"|"photoreal", exposure=0)`;
  `k.post(mist=(start, depth, rgb, amount), bloom=0.6, posterize=10, kuwahara=6, ink=1.0, vignette=0.3,
  tint=(r,g,b,amount), saturation=1.1, contrast=10)`. Anime = style "anime" + post(posterize=8-12, ink=0.8-1).
  Painterly = post(kuwahara=4-8). Freestyle is NOT available (needs a GPU).
- World/light: `k.world_sky(zenith, horizon, ground, strength, sun_dir, sun_color, sun_glow, glow_size, stars)`,
  `k.sun(azimuth, elevation, color, strength)` (azimuth 180 = backlight toward a camera at -Y),
  `k.light("AREA"|"POINT"|"SPOT", loc, color, energy, size, target, spot)`,
  `k.volume_box(size, center, density, color)` (real god rays, slow), `k.cloud_blobs(...)`, `k.dust_kick(...)`.
- Set: `k.ground(...)`, `k.pillar`, `k.arch`, `k.hall(...)` (pillared hall along +Y), `k.guardian_statue`,
  `k.spire`, `k.stepwell`, `k.city_blocks`, `k.tree(...)` (banyan with roots=40), `k.fern_card`, `k.grass`,
  `k.mountains`, `k.box/cyl/sphere/torus/disc/plane/ribbon/join`.
- Kit assets: `k.kit("krk_rank_chariot", loc, face)` and the other SM_krk_* names in
  /mnt/project-files/kurukshetra/hero/blend (chariots, horse teams, elephants, soldiers, cavalry, tents, banners,
  gada, conch, great_bow, arrow_cluster). `k.instance(root, loc, face)` for cheap copies,
  `k.soldier_line(x0, x1, y, n, kind, m=k.silhouette_mat())` for crowds.
  Full dressed chariot (Shalya driving, Karna with Vijaya, rigged team): `import karna_chariot; karna_chariot.build(...)`,
  then `horse_gaits.pose(rig, "gallop", t)`.
- Heroes: `k.hero("arjuna"|"karna"|"krishna", loc, face_deg, pose, scale, silhouette=mat)`; poses: stand,
  bow_full_draw, arms_raised, braced, kneel, mudra, sword_draw, levitate (add your own with anim_lib/moves calls).
  Heroes face -Y. Each hero ~3 GB RAM: at most 3 per scene, use kit soldiers or silhouettes for crowds.
- Props/VFX: `k.wheel`, `k.sword`, `k.arrow`, `k.bow`, `k.halo(center, r, color, face_to=cam_loc, rays=12)`,
  `k.shock_rings`, `k.motes`, `k.light_rays` (cheap fake shafts), `k.smear` (anime blade arc).
- Materials: `k.mat`, `k.mat_noise`, `k.emission`, `k.glow_falloff`, `k.silhouette_mat`, `k.set_mat`.
- Gotchas: `k.cyl` puts its BASE at loc (not the centre). `k.tag` keeps one tag per object (last call wins).
  Sheets cut into 9:16 cells; for 16:9 or sideways reels pick the cell by eye and treat its score as rough.
- Camera: `k.camera(loc, look_at, lens, roll, dof_target, fstop, shift)`. Tag with `k.tag(obj, "name")`.

## Final message to the lead (short)
Per target: id, auto pass x/y, vs_target_cell (and old_vs_reel), one line on what still differs. Then kit bugs.

## Traps found in wave 6 (11 Dec)
- `k.cyl` puts `loc` at the base, growing up +Z. `k.tree` returns a tuple (tag its first object). `k.grass` and
  `k.city_blocks` take a 2-tuple centre. `k.bow` puts the grip 0.18*h from `loc` along local X.
- `k.displace` adds a level-1 Subdivision that shrinks a plain `k.box`: use it on dense meshes only.
- `kit(..., m=)` re-skins the whole mesh (the war elephant loses its gold howdah).
- `k.hero` scales after its view-layer update: call `bpy.context.view_layer.update()` before `head_point()`.
- `moves.arm` mirrors x for the right arm (positive x = outward on both arms).
- check.py regions: `bottom` and `lower_third` exist, `lower_half` does not. A multi-tag item applies `min` per tag.
- An AREA light in view renders as a black square; a dome sphere around the scene blocks the world light.
- Bloom + posterize bands big glows into rainbow rings in anime style.
- Wait on a build by PID (`kill -0`), not `pgrep -f "build.py X"` (it matches itself).
- The 4-core, 15 GB box OOM-killed builds with 5 agents; keep one rigged hero per scene and 2 render slots.

## Traps found in wave 7 (12 Dec)
- check.py fix: a tag that mixes solids and see-through glows now keeps whichever pass covers more (it used to
  keep only the glows). Still best to give glows their own tag.
- `k.displace` on a scaled object multiplies the push by the scale: bake the scale into the mesh first.
- `k.arch` adds thickness upward from the arc, so a camera below a bridge deck can't see who stands on it.
- `k.hero` takes `face=`, not `face_deg`. `k.wheel(face=0)` is vertical; rotate it to lay it flat.
- `k.hero(..., silhouette=m)` with anime post renders pale grey: use a black emission material instead.
- `build.py --check-only` re-scores the old PNG without marking it stale: render again before calling a target done.
- Keep glow_falloff strength around 1 to 1.6 (5+ blows out), thin emissive bolts at w >= 0.12 under ink + posterize.
- QA (`qa_concept_rebuild.py`) fails a spec with more than 8 checklist items or a VISUAL key that is not a
  visual=True item: keep 5 to 8 items, and put notes about lowered mins in a `#` comment, not in VISUAL.

## Traps found in wave 8 (12 Dec)
- `k.light_rays` returns a list: tag each element. Aimed at the camera it blows out into a blob.
- `k.fern_card` default rot lays it flat: use `rot=(0, 0, z)` to stand it up. `k.cyl` rims are capped discs (use `k.torus`).
- `k.cyl` with `rot` then `obj.scale` skews: bake the rotation first. `world_sky(glow_size=...)` above 0.015 gives a huge pale sun.
- Chariot decks hide heroes: `krk_arjuna_chariot` deck z ~1.07 with panels to 2.2-2.8 m; `krk_rank_chariot` deck z ~2.4
  under a canopy. Put the hero at the near rail and frame from near-side with a longer lens, or stand him on the ground.
- `k.hero("krishna")` renders warm skin and a red/saffron costume; re-skin if the shot needs blue skin.
- `k.hero(..., tag_name=)` tags the rig directly. Ink-hatch materials are emission-only and ignore lights.

## Traps found in wave 9 (12 Dec)
- `k.ground()` sits at z=0 and z-fights any floor whose top is at z=0 (the floor renders black): lower one of them.
- A camera inside a `glow_falloff` fog sphere turns the whole frame one colour; glow spheres seen face-on read as flat discs.
- Posterize turns `k.light_rays` grey-khaki; keep ray widths 0.1-0.45. Gold metal scenes need about a tenth of the usual light energy.
- The `seated` pose shifts the torso along the rig's local +Y: put the hero ~0.5 m in front of a throne back.
- Cliffs: a dense sphere with its scale baked in, then `k.displace`, beats `k.mountains` or a faceted cylinder.
- Text: Blender does no Devanagari shaping; pick words without conjuncts or pre-base matras.
- The sanity check calls a deliberate white canvas a "white void floor"; give the lower third a dark element.
- Render slots are not first-in-first-out, and `--check-only` waits in the same queue.

## Traps found in wave 10 (12 Dec)
- Hero rigs have no separate skin material (`Material_0_detail` bakes skin and costume together). Blue Krishna needs a
  hue shift on the whole texture (HueSaturation node) or `_agent1.tint_hero`; say so in VISUAL.
- `k.shock_rings` adds a wide soft torus under each ring that reads as a milky band from low or close cameras.
- `k.torus(rot, scale)` and `k.cyl(rot, scale)` scale on local axes after rotating: bake rotation first.
- `k.mountains` ignores the z of `center`. `k.mat_noise` paving under a strength-5 sun washes to near white.
- No `#` comment inside a CHECKLIST `dict(...)` before its trailing comma (syntax error).

## Traps found in wave 11 (12 Dec)
- `k.halo` seen face-on renders as a solid filled disc; in dark scenes use thin emission rings instead.
- A camera outside a cave or dome shell renders black; in a 9:16 `k.hall` the side-wall windows fall outside the frame.
- Hero objects have no `head_point()`: use `(h.rig.matrix_world @ h.pb["head"].matrix).translation`.
- Anime style: emission above ~3 clips to grey-white; thin speed-line ribbons go dark under ink.
- Low chariot shots: the front horse pair hides the charioteer.
- A 120 m AREA light glares in a shiny ocean (use a small SPOT). `k.mountains` snow goes black under backlight.

## Traps found in wave 12 (12 Dec)
- `k.box` puts `loc` at the centre (`k.cyl` at the base). `k.stepwell` from above is a solid slab: build open rings.
- 9:16 at 50 mm is ~40 deg vertical: near-camera cards must sit within ~0.36 x distance of camera height.
- A `glow_falloff` sphere around a hero becomes a solid egg; use thin emissive ribbons for auras.
- Dark grids under a spot still show a specular hot-spot: roughness 1, Specular IOR Level 0.
- Glossy displaced ocean planes show big faceted reflections: use bump on a rougher material.
- The "render Xs" time in build output can be tiny for simple scenes or queued jobs: check the PNG's mtime.
- `_agent2.bake_hero` + `place_baked` repeat one posed rig as static meshes (turnarounds, crowds) within the one-rig rule.

## Traps found in wave 14 (12 Dec)
- `k.hero(pose_name="bow_full_draw")` has no bow: attach one with `_agent1.drawn_bow`. The archer shoots along the
  hero's +X (face=0 fires to screen right for a camera at -Y; face~90 fires down +Y).
- `tint_hero(blend="COLOR")` with grey does not desaturate: use `blend="SATURATION"`.
- `k.light_rays` aimed down at a subject in 9:16 merges into a pale arrow: use flat glow ribbons behind the figure.
- `krk_horse_team` reaches ~4 m behind its origin; in 9:16 a team and a deck hero rarely fit together.
- Box-built arena tiers seen from near ground read as one wall. Eyes/ribs placed on a body surface sit inside it in the ID pass.
- `k.mesh_obj` takes a bmesh. Upright text: height is `scale.y`. Orthographic cameras work (`cam.data.type = "ORTHO"`).
- With 5 agents the box still OOM-kills builds: queue one rigged-hero build per agent at a time.

## Traps found in wave 15 (12 Dec)
- `k.post(tint=)` needs 4 values (r, g, b, amount). `_agent1.streaked_stone` goes grey under cool sky light.
- The world sky can't be tagged: a sky checklist item has to be `visual=True`, not a tag.

## Traps found in wave 16 (12 Dec)
- Light-shaft cones or cylinders near the camera or seen side-on render as solid slabs, and their caps reflect in water.
- A SPOT outside a closed hall wall is blocked: put it inside. Point lights show in camera and glossy unless
  `visible_camera` / `visible_glossy` are False.
- A pose change after `k.hero` must be re-keyed with `h.key_all(frame)`. `h.turn("head", "X", +deg, keep=True)` bows the head.
- `k.ribbon` needs one width per point. `_agent5.terrain` takes hill positions in local grid coordinates.

## Traps found in wave 17 (12 Dec)
- `_agent1.woman` / `k.tree` with no leaf material render pale white canopies: always pass `leaf=`. `_agent3.rocks` returns a list: tag each.
- `_agent2.bw_wipe` greys everything left of the split: keep the rigged hero outside it. `_agent2.cliff_wall` hides anyone >0.5 m back from its front edge from a low camera.
- `_agent1.boulder` size is a radius (top at loc.z + size.z). `_agent1.colossal_hand`'s wrist cylinder runs back from the wrist: keep the camera clear.
- `k.join` leaves the origin at world origin, so scaling afterwards drags the object toward it: transform the mesh instead.
- `world_to_camera_view` needs `bpy.context.view_layer.update()` after `k.camera` for correct numbers (cheap framing check).
- Mist cards between a low camera and the subject wash it out: keep them below the feet line. A glow sphere the size of its object smothers its ID coverage.
- Anime + ink + posterize: a key from azimuth ~150 leaves camera-facing surfaces black (use ~30 or a fill); thick orange emissive tubes ink to dark smudges.
- Gold metal facing the camera in front of an emissive sun reflects white: roughness ~0.55. Semi-transparent flame-shaped smoke reads as solid pale horns.
- Radial gradient via a Mapping node centres at -Location/Scale. Displaced ocean grids need smooth shading + Subdivision near camera.

## Traps found in wave 18 (12 Dec)
- `_agent5.bone_world(h, "chest", tail=True)` sits inside the torso: place chest decals from the head (head centre, y -0.22, z -0.42).
- 9:16 at 30 mm: a fire wall wider than ~5 m at 11 m covers the frame width; put rim-lit crowds in front of it.
- A long cape between camera and hero hides his legs in the ID pass; keep capes shoulder-length for shots from behind.
- Anime style: a dark hero against dark-red smoke vanishes in the ID pass; put a bright sky or glow behind him.
- The JSON's build/render seconds can be wrong after a re-render: check the PNG mtime.

## Traps found fixing #70 / #73 / #75 specs (13 Dec)
- Specs written by another tool often never ran: `k.grass` given a 3-tuple centre (needs 2), `k.mat_noise(spec=)` (no such arg),
  unregistered poses ("counsel" needs `_agent5.register_poses2(k)`, "seated" needs `_agent2` imported), old TARGET_CELL tuples (set None).
- Face-on `k.halo` = solid disc; `glow_falloff` on big planes at 5 = white walls (use ~0.6); `world_sky(glow_size>=0.18)` washes the sky white.
- A SPOT inside an opaque emissive sphere is blocked. `light.visible_camera = False` hides in-view AREA/POINT/SPOT lights.
- `_agent4.sage` head centre is loc.z + scale*1.62. `_agent1.open_rays` with apex above a low camera fills the frame.
- `scene.ray_cast` on displaced `_agent2.cliff_wall` hits the viewport level, metres off the render surface.
- `_agent2.embers(streak<0.25)` scores ~0 coverage. Tag only the screen/base with the parent tag, not art drawn on it.
- To lay a long prop in the picture plane use `Vector(dir).to_track_quat("Z","Y")`. Camera-relative cards sized d*18/lens must follow lens changes.
- Wait for >= 7 GB free before a rigged build when 5 agents run; probe scripts outside build.py skip that wait.
- `--check-only` passes are not marked stale: after changing scene code, always re-render.
- More tool-written crashes: `k.silhouette_mat(color)` (first arg is the name), `k.city_blocks((x,y,z))` (2-tuple, or `_agent5.city_blocks_z`),
  `k.mat_noise(emit=)`, `checker_mat(spec=)`. Keep `world_sky(glow_size)` at 0.015 or below.
- Hero `face=+90` faces +X, -90 faces -X; check two-shot partners face each other. `place_baked(face=)` adds to the baked facing.
- War elephant at scale 1.0 is 6.9 m to the canopy top, back at ~3.0 m; riders stand on the neck at about (0, -1.1, 3.02) local.
- Post `mist` tints a void/space background. `drawn_bow` at face 5..60 renders edge-on; face ~-30 shows the arc.
- An OOM-killed build can leave the old JSON: trust a result only when the final summary line printed and the PNG mtime is new.
- `build.py ID --check-only` WITHOUT `--preview` targets the final renders folder: it full-renders when no final PNG exists, or
  re-scores a stale final. To record VISUAL on a preview always use `--preview --check-only`.
- `where=` checks only the tag centre; `min` counts the whole tag. `k.light_rays` reaching the floor pull a "top" centre mid-frame.
- 9:16 at 30-32 mm sees only about ±17-19 deg horizontally: side props and walls beyond that are off-screen.
- A face-on glow disc or halo can pass the gate yet make the frame abstract (CON-0224, 0300, 0304, 0306): those need rebuilds.

## Traps found in the look redo (14 Dec)
- `_agent2.flame_ribbon` default strengths blow out frames: pass `layers=` at 2-5. Random, swept flame tongues, never evenly spaced.
- `_agent1.snow_flakes`: size ~(0.005, 0.012), streak <= 0.02. `k.displace` rounds faceted rocks (use disp=0). Stack mist at alpha ~0.14.
- Under `post(ink=)` use fully transparent + additive emission shafts (`_agent3.soft_shaft(add=True)`); mist darkens far see-through shafts.
- One rig, two characters: pose, `_agent2.bake_hero`, place copy (`_agent3.mirror_baked`), `h.reset()`, re-pose, `h.key_all(frame)`.
- Low camera under a towering figure: props >0.1 m in front of the body ride over the face. `lit_windows_mat(scale~0.15)` for far cities.
- `_agent5.vishvarupa` renders blue streaks from the hands. `k.join` drops modifiers of all but the first object.
- Rig bones: `upper_arm_fk.L/R`, `thigh_fk.L`, `shin_fk.L`, `foot_fk.L`, `head`, `neck`, `chest` (no `spine`).
