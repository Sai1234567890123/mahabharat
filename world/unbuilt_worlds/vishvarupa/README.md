# Vishvarupa cosmic chamber - world blockout

An abstract cosmic space for Krishna's universal form, with no figure: a vast vertical mandala of
concentric carved-gold rings (#D9A21B) with black-enamel bands (#14110E) and bead bosses, rings of light
in white-gold and Krishna blue (#8C96C8), interlocking yantra triangles of light, a square bhupura gate
frame, three rings of lotus petals of light, 24 radial god-ray beams, a stack of horizontal halo rings on
the vertical axis, a back colonnade of light pillars, tilted orbit rings with planets and small suns, a
drifting dust of light motes, a procedural star field and indigo-violet nebula in the world shader, and
a blazing white-gold core (#FFE9A8) in nested halo shells. Glow only on light and energy; compositor
bloom (Glare node, CPU). Our own procedural design (Blender 5.3 `bpy`).

## Rebuild

```
cd world/unbuilt_worlds/vishvarupa
python3 build_vishvarupa.py . --samples 40                  # both shots, 1280x720 (~2 min each)
python3 build_vishvarupa.py . --samples 40 --shots up       # one shot; the other shot's record is kept
python3 build_vishvarupa.py /tmp/vish_test --samples 10 --pct 50
```

Shots:
- `wide` - locked symmetrical wide, camera on the mandala axis (the bodies and orbits are placed
  mirror-symmetric about x = 0).
- `up` - upward view from below the core through the halo stack and the mandala.

## Kit pieces (linked duplicates)

11 unique meshes, 38 placements, 98,632 unique tris, 170,996 placed tris.

| Piece | Tris | Placed | Size (m) | Notes |
|---|---:|---:|---|---|
| SM_Vish_Core | 1,920 | 1 | 32 x 32 x 32 | white-gold core sphere + 2 halo shells |
| SM_Vish_Mandala | 50,736 | 2 | 248.5 x 1.95 x 248.5 | gold/enamel rings, light rings, yantra, bhupura, 3 lotus rings (placed twice: hero + 1.9x echo behind) |
| SM_Vish_Rays | 1,056 | 1 | 485.52 x 13 x 485.52 | 24 radial god-ray beams |
| SM_Vish_HaloStack | 25,660 | 1 | 164.6 x 164.6 x 420 | 8 horizontal halo rings + axis beam |
| SM_Vish_Pillar | 828 | 10 | 9 x 9 x 360 | light pillar with gold rings |
| SM_Vish_Planet_A | 320 | 4 | 14 x 14 x 14 | rust planet |
| SM_Vish_Planet_B | 1,344 | 4 | 24.16 x 22.7 x 10 | blue ringed planet |
| SM_Vish_Planet_C | 320 | 3 | 20 x 20 x 20 | pale planet |
| SM_Vish_Sun | 400 | 7 | 14.84 x 15.6 x 15.6 | small sun + halo |
| SM_Vish_Orbit | 2,048 | 4 | 300.24 x 300.24 x 0.24 | orbit ring of light |
| SM_Vish_StarDust | 14,000 | 1 | 353.66 x 210.05 x 354.56 | 700 light motes |

## Renders

| Shot | File | Samples | Res | Render s |
|---|---|---:|---|---:|
| wide | renders/Vishvarupa_wide_symmetric.jpg | 40 | 1280x720 | 118.1 |
| up | renders/Vishvarupa_upward.jpg | 40 | 1280x720 | 128.2 |

## Known limits

- The chamber is unbounded (no floor/walls); it is meant as a backdrop/space, scale ~500 m across.
- The light "volumes" (rays, pillars, halos) are additive view-dependent shells (layer-weight alpha),
  not true volumetrics: cheap on CPU, but they read best from the front and from below.
- The star field and nebula live in the world shader (camera-visible only; the world barely lights the scene).
- Bloom is a compositor effect; it needs `render.compositor_device = "CPU"` on machines without a GPU
  (set by `uwkit.add_bloom`).
