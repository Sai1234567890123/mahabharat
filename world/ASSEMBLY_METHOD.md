# How models are built and assembled into a world

This is the repeatable method for Hastinapur. Use the same steps for every later world.

## 1. Concept

Make one image per object with Nano Banana 2 (`gemini-3.1-flash-image`): one object, whole in frame, three-quarter view, plain white background, no people or shadow. Attach the reference painting. Score it with gemini-4-argon and keep it at 80 or above.

## 2. Individual model

There are two routes:

| Route | Use it for | Notes |
|---|---|---|
| TRELLIS.2 on an L4 GPU | Organic or heavily carved objects: statues, animals, the palace | 8–12 min per model. The colour is one baked texture. Very detailed buildings can run out of memory; set `remesh=False` and pre-simplify. |
| Procedural Blender script | Architecture, repeated kit pieces, props | Runs on this PC with no GPU queue. Gives clean geometry and separate materials. |

## 3. Model rules

- Real-world metres, Z up, base at Z=0, centred on the origin.
- Front faces -Y in Blender, which becomes +Y in Unreal.
- One asset per file, named `SM_<name>.fbx`.
- Procedural models use only these material slots: `MAT_Marble`, `MAT_Sandstone`, `MAT_Gold`, `MAT_Malachite`, `MAT_Saffron`, `MAT_Red`, `MAT_Wood`, `MAT_Bronze`, `MAT_Water`.
- Each kit folder has a `manifest.json` listing name, file, size and category.

## 4. FBX export

Use selection only, mesh objects only, `apply_unit_scale=True`, `apply_scale_options=FBX_SCALE_UNITS`, forward -Y, up Z, face smoothing.

## 5. Unreal import

The script `assemble_proc.py` does this:
1. Creates one master material per slot name, with gold and bronze truly metallic.
2. Imports each FBX from every manifest into `/Game/Hastinapur/Proc/<kit>/`, combined into one mesh.
3. Turns on Nanite and maps slots to master materials by name.

## 6. Placement

- Labels start with `HSTP_` (procedural) or `HST3D_` (TRELLIS.2), and actors go in named World Outliner folders. Re-running the script replaces only the `HSTP_` actors.
- Hero pieces go at fixed positions from the city plan. The city mixes kits at random with a fixed seed, so a rebuild is repeatable.

## 7. Check

Take a screenshot with Unreal in front (`HighResShot`). Score it against the concept with gemini-4-argon, twice, because scores swing about 5 points between runs and move a lot with camera position. Fix the biggest gap, then repeat.
