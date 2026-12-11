# Kurukshetra game props (game-ready)

Three game-ready props for the Mahabharata project, made on 11 Dec 2026 with Blender 5.3 (Python `bpy`),
for the Unreal Engine 5.8 project. They are textured, lower-poly versions of three models already in the repo
(`world/kurukshetra/hero/`: `krk_arjuna_chariot`, `krk_great_bow`, `krk_gada`), which have flat colours and no UVs.

| Folder | Prop | Triangles | Size (m) | Texture set | Pivot |
|---|---|---|---|---|---|
| `KRK_ArjunaRatha` | Arjuna's war chariot | about 52k | 3.3 wide, 7.8 long, 6.2 tall (with the flag) | 4096 | midway between the axles, on the ground, front toward -Y in Blender |
| `KRK_Gandiva` | Gandiva, Arjuna's bow | about 5.6k | 2.13 tall | 2048 | grip centre; limbs along Z, string on +Y (archer's side) |
| `KRK_BhimaGada` | Bhima's mace | about 5.2k | 1.45 long | 2048 | grip centre; head along +Z |

The chariot keeps the layout of `chariot.py` (sai's concept paintings 6, 42 and 46): four wheels, lion-flanked
driver's box, raised archer's seat, white royal umbrella, green flag with the gold ape, pole and yoke. Its origin
matches the repo's `krk_horse_team`, so a team placed with the chariot's transform stands under the yoke.
Gandiva follows `preproduction/04-locations-props.md`: a tall recurve with dark horn limbs and gold bindings.

## What each folder holds

- `SM_<name>.fbx`: one mesh, one material slot `M_<name>`, triangulated, with tangents and `UCX_SM_<name>_NN`
  convex collision hulls. Metres, Z up, exported with forward -Y (the repo's FBX settings).
- `SM_<name>.blend`: the same mesh with its material and textures packed (Blender 5.3).
- `T_<name>_BC.png`: base colour, sRGB.
- `T_<name>_N.png`: tangent-space normal map, **DirectX** (green flipped), ready for Unreal as is.
- `T_<name>_ORM.png`: packed masks, linear: R ambient occlusion, G roughness, B metallic.
- `<name>_preview.png`: Cycles check render.
- `manifest.json`: size, triangle count, pivot, collision and texture names.

## Unreal import

Script (editor Python, untested in Unreal because it can't run in the cloud):

```
py "<repo>/studio/tools/unreal/ue_import_krk_game_props.py" "<repo>/world/kurukshetra/game_props"
```

It imports everything to `/Game/Kurukshetra/GameProps/<name>/`, makes one master material
`M_KRK_GameProp` and an instance `MI_<name>` per prop, and turns Nanite on for the chariot.

By hand, per prop:

1. Make the folder `/Game/Kurukshetra/GameProps/<name>/` and drag the three PNGs in.
   - `T_<name>_N`: Compression Settings = Normalmap, sRGB off, Flip Green Channel off.
   - `T_<name>_ORM`: Compression Settings = Masks, sRGB off.
2. Import `SM_<name>.fbx`: Static Mesh, Combine Meshes on, Auto Generate Collision off (the UCX hulls come in),
   Normal Import Method = Import Normals and Tangents, Import Materials and Textures off. Turn on Build Nanite for
   the chariot.
3. Material: Texture Sample Parameter 2D nodes for BaseColor (Color), Normal (Normal) and ORM (Masks); ORM R to
   Ambient Occlusion, G to Roughness, B to Metallic. Make `MI_<name>` from it and set it on the mesh.

Naming follows Epic's style guide: `SM_` static mesh, `T_..._BC/_N/_ORM` textures, `M_` master, `MI_` instance.

## Rebuilding

```
pip install bpy==5.3.1 pillow
python studio/tools/blender/game_props/build_game_props.py <repo>/world/kurukshetra/hero <out_dir> [ratha gandiva gada] [--fast]
```

`build_game_props.py` builds the models (the chariot reuses the repo's `hero_lib.py`, `parts.py` and `chariot.py`
with low-poly wheels, decimated lions and ape, and a textured flag). `gamelib.py` joins and triangulates each model,
unwraps one UV atlas, bakes the procedural surfaces (carved gold with black enamel medallions, black lacquer with
gold lines, horn, wrapped leather, silk, iron, wood) into the texture set, and exports. `--fast` bakes at 512 px.

## Known limits

- The lions and the ape are decimated sculpt blobs, so they read well at game distance but have no carved detail.
- Wheels are part of the chariot mesh; split them out if they need to spin.
- No LODs are included: the chariot is meant for Nanite, and the two hand props are light enough without.
