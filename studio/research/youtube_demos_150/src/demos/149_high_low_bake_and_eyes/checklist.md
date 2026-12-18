# Character build checklist (study 149, adapted)

Before generating
- [ ] A-pose reference from our passport, hands empty, props separate (see study 147 prompt pack).
- [ ] Split the design into parts by material and by how it moves: head, body/skin, cloth, metal armour,
      jewellery, hair, weapon. Separate metal from cloth even on the same limb.
- [ ] Simple parts (jewellery, crown pieces) can go straight to low poly; detailed parts (armour, dhoti folds) high poly.

In Blender
- [ ] Image reference empty behind the parts; feet on Z = 0; front -Y.
- [ ] Mask + Mask Slice with Fill Holes (never leave open shells) to cut overlaps; Elastic Deform grab to fit.
- [ ] Symmetric parts: origin at world centre, apply transforms, Mirror X, retopo and texture only one side.
- [ ] Remesh before smoothing a sculpt that is too sparse (closed meshes only).
- [ ] Retopo: auto first (Quadriflow here), fix with RetopoFlow (free) only where the camera goes close.
- [ ] One material per class: skin, cloth, metal, accessories, eyes. Unwrap all parts of one material together,
      no overlaps, so they share one texture.
- [ ] Bake normal (+ AO) high to low, Cycles, tune cage extrusion; untick "Clear image" to bake several parts into
      one map; isolate objects for AO.
- [ ] Tiled detail (brushed metal, cloth weave) via Mapping node scale, then bake roughness/metallic down to one map
      before export to Unreal; same UV map name on every part before joining.
- [ ] Eyes: double sphere; lashes as extruded vertex strips with an alpha mask.
- [ ] Hair and jewellery: 100 % weight to the head bone.

Not for us (budget/rules)
- Paid cloud texturing/retopo tools (Tripo, Hunyuan 3D Studio, the texture-patching tool, image-to-material models)
  unless sai approves a quote; AccuRig is free but we already generate Rigify rigs.
- Feeding anyone else's artwork to a model (docs/RULES.md).
