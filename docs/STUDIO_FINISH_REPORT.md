# Studio finishing pass: readiness report

Pass run 13 Dec 2026 on `origin/main` (62efc25) with Blender 5.3.1 (headless, CPU). Tools:
[`studio/tools/blender/studio_finish/`](../studio/tools/blender/studio_finish/README.md). Full per-asset table:
[`studio_finish_assets.csv`](studio_finish_assets.csv) (368 rows).

## Result

| Verdict | Count | Meaning |
|---|---|---|
| READY | 337 | Passes every check below and looked right on the contact sheet. Import and use. |
| READY_WITH_NOTES | 30 | Usable now; the note says what to watch (mostly a tri count over budget, use LOD1 or Nanite). |
| FAILED | 1 | `HST_river`: the source GLB in the repo is empty (132 bytes). |

| Category | Models | READY | With notes | Failed |
|---|---|---|---|---|
| architecture (India pack) | 80 | 79 | 1 | 0 |
| vehicles and banners (India pack) | 35 | 35 | 0 | 0 |
| vessels and ritual (India pack) | 94 | 81 | 13 | 0 |
| weapons (India pack) | 73 | 69 | 4 | 0 |
| Hastinapur kit | 86 | 73 | 12 | 1 |
| **Total** | **368** | **337** | **30** | **1** |

16 models are rigged (chariots with wheel bones, banners with cloth bones and their actions) and export as skeletal
meshes. 15 flame and lamp models carry a baked emissive map. 186 props carry a UCX convex collision hull; architecture
and kit pieces use complex-as-simple collision.

The other 55 model files in the repo (hero rigs, TRELLIS outputs, sets, game props) belong to other pipelines and
were audited read-only; see [Heroes, rigs and sets](#heroes-rigs-and-sets-audit-only) below.

## What every finished model got

Checklist per model, recorded in its `<ID>_report.json`:

1. **Topology**: meshes joined into one, near-duplicate verts welded (0.5 mm or less), degenerate faces and loose
   edges removed, normals recalculated, smooth-by-angle 35 degrees.
2. **Scale and pivot**: metres, Z up, front -Y, base at z = 0 and pivot at the base centre. Every size was checked
   against what the object is (a lota is 0.13 m, a chariot 6.5 m long). Kit pieces keep their layout pivot,
   because `layout.json` places them by it.
3. **Naming**: `SM_<ID>`, `M_<ID>` / `MI_<ID>`, `T_<ID>_BC|ORM|E`, `UCX_SM_<ID>_00`, `SK_<ID>_rig`.
4. **UVs**: new UVs with no overlaps, packed in 0 to 1 (the sources had none). Kit pieces get 1 m world-scale
   tiling UVs plus a packed `Lightmap` channel.
5. **PBR textures**: every flat source material baked into one Base Colour map and one ORM map (R ambient
   occlusion, G roughness, B metallic) at 512 px (small props), 1024 px (larger) or 2048 px (hero chariots).
   Flames and lamp wicks get an emissive map. Kit pieces keep named `MAT_*` slots with the Hastinapur palette
   from `world/cities/worldlib.py`, for tiling master materials in Unreal.
6. **LODs**: LOD1 (50%) and LOD2 (25%) for anything over 400 tris.
7. **Collision**: UCX convex hull for props; complex-as-simple for buildings and kit.
8. **Unreal-compatible materials**: one material per prop, ORM channel layout as Unreal expects, shared masters
   created by the import script.
9. **Rig readiness** (rigged models): helper bone shapes removed, armature and actions kept, FBX with no leaf
   bones; LOD1 re-import checked (armature, vertex groups, action all present).
10. **File size budget**: tri budgets per category (weapons 20k, vessels and ritual 15k, vehicles 60k,
    architecture 120k, kit 60k). 2.64 M tris in total at LOD0, none over 60k.

Outputs per model: `SM_<ID>.fbx` (LOD0 + UCX), `SM_<ID>_LOD1.fbx`, `SM_<ID>_LOD2.fbx`, `SM_<ID>.glb`,
`SM_<ID>.blend` (textures packed), textures, `preview.png`, `<ID>_report.json`.

## How it was checked

The 368 models were split into 14 balanced batches. 14 review agents each ran one batch and looked at every preview
on a contact sheet, wrote a verdict and notes, and set per-asset overrides where needed. Their findings led to a
second pass over 117 models, which was then reviewed again on new contact sheets:

- **Hastinapur kit came out white** (86 models): the kit GLBs carry white stand-in materials with a white emission
  of strength 1. Fixed by applying the worldlib palette, removing the stand-in emission, keeping the named slots and
  the layout pivot, and adding tiling UVs.
- **Rigged chariots and banners crashed** (16 models): the glTF bone-shape helper broke the join. Fixed by removing
  the helpers and exporting armature and actions as skeletal meshes.
- **Flames baked opaque** (15 models): now baked to an emissive map and wired to an emissive master in Unreal.
- **Hero chariots looked soft**: the seven Ratha models were rebaked at 2048 px.
- **Kit previews framed wrong**: framing now uses the world-space bounding box.

The repo QA gate (`tools/studio_hub/qa_gate.py --changed-only`) passes, and `lane_guard.py --lane L0` is clean.

## Models with notes

| Model | Note |
|---|---|
| `HST_river` | **FAILED.** Source GLB is empty. Rebuild it in `build_hastinapur.py`, or use an Unreal water plane. |
| `HST_sabha_tier` | Three stacked tiers built as overlapping boxes with coplanar front faces: they render black in Cycles and will flicker in Unreal. Fix in `build_hastinapur.py` by building one stepped mesh. |
| `HST_ground_north`, `HST_ground_south` | 8 km ground planes. Better as an Unreal Landscape with tiling materials. |
| `HST_far_range_a`, `HST_far_range_b` | 28 km hill backdrops. Keep far from camera, or use a matte painting. |
| `HST_terrace_L1`, `_L2`, `_L3`, `HST_street` | Kilometre-scale flat slabs. They have tiling UVs; assign a tiling ground or paving material for close shots. |
| `HST_fg_burj` | 24-tri block-out tower. Fine at distance; needs a modelled version for close shots. |
| `HST_mannequin`, `HST_mannequin_seated` | Crowd stand-ins. Placeholders until rigged extras replace them. |
| `IPK_Rit_HavanKund_Brick_Lit`, `IPK_Rit_HavanKund_Large_Lit` | Solid emissive flame meshes read well in stills; use Niagara fire for moving shots. The large one is 26.8k tris (use LOD1 or Nanite). |
| `IPK_Rit_PeacockFeather_Vase` | Feathers are single-sided cards. Set the material two-sided in Unreal. |
| `IPK_Arch_Mandapa16_Panchala_Sand` | 16 m mandapa with one 1024 px map: soft in close-ups, plan a tiling stone material. |
| Over the tri budget | `IPK_Hh_GrainBasket_Rice` (20.6k), `_Wheat` (20.6k), `_Lentil` (20.6k), `_Empty` (17.8k), `IPK_Rit_Garland_Hanging` (18.1k), `IPK_Rit_Samai_Bronze_Five` (21.1k), `IPK_Rit_Samai_Tall_Brass` (16.3k), `IPK_Ves_StorageJar_Large` (20.7k), `IPK_Ves_StorageJar_Lidded` (16.1k), `IPK_Ves_PotTripod_WithMatka` (15.4k), `IPK_Wpn_Arrow_Bundle` (23k), `IPK_Wpn_Debris_Kurukshetra` (30.3k), `IPK_Wpn_Rack_Gada` (26.5k), `IPK_Wpn_Stand_Swords` (21.7k). Use LOD1 for non-hero shots, or enable Nanite. |

## Heroes, rigs and sets (audit only)

These 55 files are owned by other pipelines (`studio/tools/blender/production/`, TRELLIS, city builders), so this
pass changed none of them. Verdicts: 15 usable with notes, 14 need work, 26 superseded by newer versions.

- **Hero rigs** (Karna `hero_v4`, Arjuna `hero_v4`, Arjuna bare, Krishna `hero_v3`, Shalya): the Rigify body rig
  passes the contract (DEF and ORG bones, IK/FK, left +X, faces -Y, feet at z = 0, 4K textures packed). All fail on
  three points: meshes are triangulated TRELLIS bakes (0% quads; heads 28k to 236k tris), the face is only 13 old
  shape keys (no ARKit 52 set, face bones, eyes, teeth or tongue), and there are no actions. Next steps are
  `retopo.py`, `face_rig.py` and `anim_library.py`, which need the GPU workstation.
- `shalya_hero_v1` is the Krishna rig re-dressed (widgets still named `WGT-KRISHNA_rig_*`); `arjuna_bare_hero_v1`
  reuses the `ARJUNA_*` object names, so it clashes with `arjuna_hero_v4` if both are linked into one scene.
- `karna_face_v1` references 4 textures that are missing from the repo.
- **Horse** (`hst_white_horse_rig.blend`): rigged and weighted, but 20 FK-only bones, no IK, no gait cycles and only a
  2K base colour map.
- **10 raw TRELLIS GLBs**: 0.5 to 1 M tris each and sized to a 1 m cube; they need `retopo.py` and real scale.
- **Hermitage set**: usable for wide shots; textures top out at 768 px and 18 meshes have no UVs.

Full table: `/mnt/project-files/studio-finish/audit/heroes_rigs_sets.md` and `.json`.

## What is left

| Job | Who or where |
|---|---|
| Rebuild `HST_river` and make `HST_sabha_tier` one mesh | `world/unbuilt_worlds/hastinapur/build_hastinapur.py` (P-lane owner of the kit) |
| Hero retopology, ARKit face rig, animation library | GPU workstation (Naveen's RTX 5090), `studio/tools/blender/production/` pipeline |
| Horse IK and gait cycles, TRELLIS retopology | Same pipeline |
| Landscapes, tiling materials, Niagara fire, two-sided feathers | Unreal, after import |
| Copy the finished files to `gs://mahabharat-ue-render-07zg` | sai, or a machine signed in to the bucket (this pass had no bucket access) |

## Importing into Unreal 5.8

1. Copy the finished files (`/mnt/project-files/studio-finish/assets/`, or the per-category zips in
   `/mnt/project-files/studio-finish/unreal_zips/`) to the PC.
2. In the Unreal editor (Python plugin on), Output Log set to Python:
   `py "<repo>/studio/tools/blender/studio_finish/ue_import_studio_finish.py" "<folder>/assets" [category ...]`
   (name categories such as `weapons` to import only those).
3. Assets land in `/Game/StudioFinish/<category>/<ID>/`, with shared masters `M_StudioProp`,
   `M_StudioProp_Emissive` (EmissiveStrength parameter) and `M_StudioKit` (BaseColor, Roughness, Metallic).

The import script was dry-run against a mock of the `unreal` module only; the first real run in the editor is the
one step not yet tested.
