"""CON-0174 Hastinapura virtual-set blockout (LOOK): wide editor-style establishing view of freshly sculpted grid-textured
terrain with a tiered cobalt-slate stone-and-timber Hastinapura watchtower on a rise, a directional sun disc low in a
cool blue sky dome with pale-cyan horizon scatter (real-time virtual-production look-dev)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hastinapura Virtual-Set Blockout"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted terrain with seafoam/slate grid blockout texture", src="description / palette", tags=["terrain"], min=0.3),
    dict(item="Tiered stone-and-timber tower prop on the terrain", src="description", tags=["tower"], min=0.03),
    dict(item="Directional sun disc in the sky", src="lighting_plan", tags=["sun_disc"], min=0.0005),
    dict(item="Cool blue sky dome with pale-cyan horizon mist", src="lighting_plan / palette", tags=["sky"], min=0.15),
    dict(item="Wide elevated free-fly viewport framing", src="camera_plan", cam=dict(z_min=6, lens_max=35)),
    dict(item="Soft Lumen-like sun with cool sky bounce; warm pinpoint solar highlight", src="lighting_plan", visual=True),
    dict(item="Seafoam/slate-grey grid, cobalt-slate tower stone and timber, pale-cyan mist", src="palette", visual=True),
]
VISUAL = {5: "partial: low directional sun disc with soft pale-cyan horizon scatter and cool sky bounce; the sun gives little modelling on the terrain and the sky card edge shows as a faint seam at right",
          6: "pass: slate-teal grid blockout over sculpted rolling terrain, cobalt-slate tiered tower with warm timber galleries, pale-cyan mist (tower is a generic tiered watchtower, not a pagoda copy)"}
CAM = (-38.0, -52.0, 16.0)


def grid_mat(k, name, c1, c2, line, scale=40.0):
    """editor 'world grid' material: two-tone checker with thin darker grid lines"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.015
    br.inputs["Brick Width"].default_value = 0.5
    br.inputs["Row Height"].default_value = 0.5
    br.inputs["Color1"].default_value = (*c1, 1)
    br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*line, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    return m


def build(k):
    import bpy
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.22, 0.38, 0.62), horizon=(0.72, 0.86, 0.9), ground=(0.3, 0.35, 0.38), strength=1.1,
                sun_dir=(0.55, 0.8, 0.22), sun_color=(1.0, 0.85, 0.6), sun_glow=4.0, glow_size=0.02)
    k.sun(azimuth=145, elevation=13, color=(1.0, 0.88, 0.7), strength=5.0, angle=1.0)
    # sculpted terrain: subdivided plane, displaced into rolling hills with one rise for the tower
    g = grid_mat(k, "world_grid", (0.4, 0.46, 0.4), (0.32, 0.37, 0.34), (0.14, 0.16, 0.16), scale=0.12)
    t = k.plane("terrain", 400, 400, (0, 60, 0), g)
    k.displace(t, 18.0, 70.0, 4)
    sd = t.modifiers.new("dense", "SUBSURF"); sd.subdivision_type = "SIMPLE"; sd.levels = sd.render_levels = 7
    t.modifiers.move(len(t.modifiers) - 1, 0)        # subdivide BEFORE the displace so the hills actually form
    k.tag(t, "terrain")
    hill = k.sphere("tower_rise", 30, (0, 20, -16), g, seg=32, scale=(1, 1, 0.75))
    k.tag(hill, "terrain")
    # tiered Hastinapura watchtower: stone base, timber galleries, flared slate roofs, finial
    stone = k.mat_noise("cobalt_slate", (0.1, 0.13, 0.2), (0.2, 0.24, 0.32), scale=3, rough=0.85, bump=0.3)
    timber = k.mat_noise("dark_timber", (0.12, 0.07, 0.04), (0.25, 0.15, 0.08), scale=8, rough=0.7, bump=0.2)
    roof = k.mat("slate_roof", (0.08, 0.12, 0.2), 0.6)
    T = [k.box("tower_base", (10, 10, 5), (0, 20, 8.5), stone)]
    z = 11
    for i in range(5):
        w = 8 - i * 1.2
        T.append(k.box(f"tower_body{i}", (w, w, 3.2), (0, 20, z + 1.6), timber if i % 2 else stone))
        T.append(k.cyl(f"tower_roof{i}", (w + 3.0) * 0.72, 1.3, (0, 20, z + 3.2), roof, seg=4, r2=w * 0.45,
                       rot=(0, 0, 45)))
        z += 4.5
    T.append(k.cyl("tower_finial", 0.4, 5, (0, 20, z), k.mat("gilt", (0.8, 0.6, 0.25), 0.3, metal=0.9), seg=8, r2=0.05))
    for o in T:
        k.tag(o, "tower")
    # sun disc and sky dome
    from mathutils import Vector
    d = Vector((0.55, 0.8, 0.22)).normalized()
    k.tag(k.sphere("sun_disc", 14, tuple(Vector(CAM) + d * 900), k.emission("sun_disc_m", (1.0, 0.9, 0.7), 40), seg=16),
          "sun_disc")
    k.tag(k.plane("sky_card", 3000, 1200, (0, 1400, 500), k.emission("sky_card_m", (0.5, 0.66, 0.85), 0.9),
                  rot=(90, 0, 0)), "sky")
    k.camera(CAM, (4.0, 40.0, 14.0), lens=28)
    k.post(mist=(60, 300, (0.7, 0.86, 0.92), 0.5), bloom=0.6, bloom_threshold=0.9, vignette=0.15, saturation=1.0,
           contrast=6)
