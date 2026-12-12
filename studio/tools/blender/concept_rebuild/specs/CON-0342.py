"""CON-0342 Divine descent through monsoon cloud towers (Kurukshetra / Bharatavarsha, photoreal aerial): a high-angle
near top-down chase view past a small diving deva figure, plunging down a rift between towering cumulus walls - warm
amber-gold sun grazing the cloud crowns, cool slate-blue shadow inside the chasm - toward a sunlit emerald/ochre
patchwork of fields far below, with a dark visor edge at the bottom of frame."""
TITLE = "Deva descent down a monsoon cloud rift toward the plains"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Small diving figure (deva / astra rider)", src="description / camera", tags=["diver"], min=0.002),
    dict(item="Towering cumulus cloud walls", src="description / required_assets", tags=["clouds"], min=0.3),
    dict(item="Emerald/ochre patchwork terrain below the rift", src="description / palette", tags=["terrain"], min=0.04),
    dict(item="Dark visor frame edge at bottom", src="style", tags=["visor"], min=0.01, where="bottom"),
    dict(item="High-angle near top-down chase perspective", src="camera", cam=dict(pitch_max=-45)),
    dict(item="Warm golden sun on cloud tops vs cool slate-blue rift shadow, bright plains below", src="lighting", visual=True),
    dict(item="Palette cobalt, amber-gold, slate-blue, emerald/ochre; vast vertigo scale with haze", src="palette / atmosphere / vfx", visual=True),
]
VISUAL = {5: "partial: warm amber sun grazes the cloud-tower crowns and their inner faces fall to slate-blue shade, but the plains below read hazy grey-green rather than bright sunlit daylight",
          6: "partial: cobalt-to-slate cloud shadows and a vertigo rift down to the plains read; the cumulus are smooth sphere clusters (no volumes, cost), so they look toy-like, and the emerald/ochre patchwork is washed out by haze"}


def build(k):
    import math, random
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.12, 0.5), horizon=(0.25, 0.4, 0.75), ground=(0.15, 0.25, 0.45), strength=0.9)
    k.sun(azimuth=80, elevation=14, color=(1.0, 0.62, 0.3), strength=6.0, angle=1.0)
    # patchwork plains
    rnd = random.Random(7)
    cols = [(0.04, 0.3, 0.04), (0.12, 0.38, 0.05), (0.5, 0.32, 0.08), (0.6, 0.42, 0.12), (0.06, 0.22, 0.03)]
    T = [k.ground(size=4000, c1=(0.12, 0.25, 0.07), c2=(0.3, 0.3, 0.1), scale=0.02, bump=0.1)]
    fm = [k.mat(f"field{i}", c, 0.95) for i, c in enumerate(cols)]
    for i in range(140):
        x, y = rnd.uniform(-450, 450), rnd.uniform(-300, 600)
        T.append(k.box(f"field{i}", (rnd.uniform(20, 70), rnd.uniform(20, 70), 0.3), (x, y, 0.15), fm[i % 5],
                       rot=(0, 0, rnd.uniform(-20, 20))))
    T.append(k.box("river", (8, 900, 0.4), (40, 150, 0.2), k.mat("river_m", (0.15, 0.25, 0.35), 0.2), rot=(0, 0, 18)))
    for o in T:
        k.tag(o, "terrain")
    # cloud towers: clusters of soft spheres forming two walls of a rift, crowns high and lit
    cm = bpy.data.materials.new("cumulus")
    b = cm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.92, 0.95, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Subsurface Weight"].default_value = 0.4
    b.inputs["Subsurface Radius"].default_value = (1, 1, 1.1)
    b.inputs["Subsurface Scale"].default_value = 20.0
    nt = cm.node_tree
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08; nz.inputs["Detail"].default_value = 8
    tcw = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tcw.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 6.0
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    C = []
    for side in (-1, 1):
        for j in range(5):
            cx = side * rnd.uniform(165, 230)
            cy = 80 + j * 110 + rnd.uniform(-30, 30)
            top = rnd.uniform(380, 520)
            for z in range(60, int(top), 32):
                n = 10
                for q in range(n):
                    r = rnd.uniform(22, 48) * (1.15 if z > top - 90 else 1.0)
                    p = (cx + rnd.uniform(-70, 70) - side * (z / top) * 20, cy + rnd.uniform(-75, 75), z + rnd.uniform(-15, 15))
                    C.append(k.sphere(f"cl{side}_{j}_{z}_{q}", r, p, cm, seg=16, scale=(1.0, 1.0, 0.85)))
    # low cloud deck rags around the rift floor
    for i in range(30):
        p = (rnd.uniform(-260, 260), rnd.uniform(0, 600), rnd.uniform(120, 170))
        if abs(p[0]) < 140:
            continue
        C.append(k.sphere(f"rag{i}", rnd.uniform(25, 50), p, cm, seg=12, scale=(1.6, 1.4, 0.4)))
    cl = k.join(C, "clouds")
    k.tag(cl, "clouds")
    # diving figure: small primitive deva body, arms swept back, ochre/saffron cloth, seen from above and behind
    skin = k.mat("deva_skin", (0.45, 0.3, 0.2), 0.6)
    cloth = k.mat("deva_cloth", (0.9, 0.55, 0.1), 0.7)
    D = [k.sphere("d_torso", 0.35, (0, 0, 0), cloth, seg=12, scale=(1.0, 2.0, 0.7)),
         k.sphere("d_head", 0.16, (0, -0.85, 0.05), skin, seg=12),
         k.cyl("d_crown", 0.1, 0.25, (0, -1.0, 0.05), k.mat("gold", (1.0, 0.7, 0.2), 0.3, metal=1.0), seg=10, rot=(90, 0, 0))]
    for s in (-1, 1):
        D.append(k.cyl(f"d_arm{s}", 0.06, 0.75, (s * 0.35, -0.5, 0), skin, seg=8, rot=(-90, 0, s * 40)))
        D.append(k.cyl(f"d_leg{s}", 0.09, 1.0, (s * 0.15, 0.6, 0), cloth, seg=8, rot=(-90, 0, -s * 12)))
    D.append(k.ribbon("d_scarf", [(0, 0.2, 0.2), (0.4, 1.2, 0.5), (0.2, 2.4, 0.9), (0.7, 3.4, 1.4)], [0.25, 0.22, 0.15, 0.02],
                      k.mat("scarf", (0.85, 0.1, 0.05), 0.7)))
    dv = k.join(D, "diver")
    dv.location = (1.6, 119, 864)   # moved 12 m closer along the view ray after preview 3 (unrendered)
    dv.rotation_euler = (math.radians(-55), 0, math.radians(10))
    dv.scale = (3, 3, 3)        # read at thumbnail size: deva figure ~5 m tall (divine scale)
    k.tag(dv, "diver")
    cam = Vector((0, 110, 900))
    k.camera(tuple(cam), (8, 260, 0), lens=20)
    # visor edge: dark curved rim close to the lens at the bottom of the frame
    vm = k.mat("visor", (0.01, 0.01, 0.012), 0.3)
    cobj = bpy.context.scene.camera
    bpy.context.view_layer.update()
    mw = cobj.matrix_world
    v = k.cyl("visor", 2.0, 0.3, (0, 0, 0), vm, seg=48, rot=(0, 0, 0))
    v.location = mw @ Vector((0, -1.55, -1.0))
    v.rotation_euler = cobj.rotation_euler
    v.scale = (1.4, 0.6, 1.0)
    k.tag(v, "visor")
    k.post(mist=(200, 700, (0.45, 0.58, 0.85), 0.22), bloom=0.3, bloom_threshold=1.2, contrast=10, saturation=1.1, vignette=0.2)
