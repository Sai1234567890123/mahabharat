"""CON-0235 Extreme wide architectural establishing shot: royal sandstone temple complex framed through foreground scalloped arch."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Royal Temple Complex Framed Through Scalloped Arch"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Immediate foreground scalloped stone archway framing left, right, and top", src="description / camera_plan", tags=["arch"], min=0.18, where="edges"),
    dict(item="Grand royal temple shikhara spires and colonnade pavilions beyond", src="story_purpose / lighting_plan", tags=["temple"], min=0.16, where="center"),
    dict(item="Cream-pink sandstone courtyard plaza and turquoise reflecting pool", src="story_purpose / lighting_plan", tags=["pool"], min=0.18, where="bottom"),
    dict(item="Eye-level symmetric axial framing looking through the archway", src="camera_plan", cam=dict(lens_max=34)),
    dict(item="Crisp high-key midday sunlight casting clean courtyard shadows vs dark arch frame", src="lighting_plan", visual=True),
    dict(item="Monumental sunlit sandstone ivory-pink against clear cobalt sky", src="lighting_plan / style", visual=True),
]
VISUAL = {
    4: "pass: high crisp sun lights the plaza, pool and temple while the pavilion roof keeps the cusped red-sandstone arch in dark shade; lamp pillars and colonnades throw hard short shadows (they fall away from camera, so they read small)",
    5: "pass: warm pink sandstone and ivory colonnades against a saturated cobalt sky and a turquoise pool, framed by a scalloped arch; the shikharas are the kit's stacked-tier spires, simpler than carved nagara towers",
}


def _cusped_arch(k, name, half_w, jamb_h, rise, outer_w, outer_h, depth, m, lobes=7, lobe_r=0.18, y=0.0):
    """wall slab with a scalloped (multifoil) pointed opening, open at the floor: quad strip between the opening
    outline and the outer rectangle, thickened with Solidify"""
    import bmesh
    from mathutils import Vector
    # opening outline from bottom-left up the jamb, around the cusped arc, down the right jamb
    pts = []
    for i in range(6):
        pts.append((-half_w, jamb_h * i / 5))
    n = 72
    for i in range(1, n):
        t = i / n                       # 0..1 left to right
        a = math.pi * (1 - t)
        x = half_w * math.cos(a)
        z = jamb_h + rise * math.sin(a) ** 0.8 * (1 + 0.25 * (1 - abs(math.cos(a))))
        lobe = lobe_r * abs(math.sin(lobes * math.pi * t))   # cusps bite inward
        d = Vector((x, z - jamb_h * 0.85)).normalized()
        pts.append((x - d.x * lobe, z - d.y * lobe))
    for i in range(6):
        pts.append((half_w, jamb_h * (5 - i) / 5))
    cz = jamb_h * 0.85

    def outer(p):
        x, z = p
        if abs(z - cz) < 1e-6 and abs(x) < 1e-6:
            return (0, outer_h)
        dx, dz = x, z - cz
        if z <= jamb_h * 0.999:
            return (math.copysign(outer_w, x), z)
        ts = []
        if abs(dx) > 1e-6:
            ts.append(outer_w / abs(dx))
        if dz > 1e-6:
            ts.append((outer_h - cz) / dz)
        t = min(ts)
        return (dx * t, cz + dz * t)
    bm = bmesh.new()
    inner_v = [bm.verts.new((x, y, z)) for x, z in pts]
    outer_v = [bm.verts.new((*(lambda q: (q[0], y, q[1]))(outer(p)),)) for p in pts]
    for i in range(len(pts) - 1):
        bm.faces.new((inner_v[i], inner_v[i + 1], outer_v[i + 1], outer_v[i]))
    o = k.mesh_obj(name, bm, m)
    sd = o.modifiers.new("solid", "SOLIDIFY"); sd.thickness = depth; sd.offset = 0
    return o, pts


def build(k):
    import bpy
    import _agent5
    k.render_setup(samples=20, style="photoreal", exposure=-0.35)
    k.world_sky(zenith=(0.03, 0.14, 0.55), horizon=(0.28, 0.5, 0.85), ground=(0.4, 0.28, 0.22), strength=1.0)

    sand_pk = k.mat_noise("sandstone_pink", (0.7, 0.4, 0.3), (0.86, 0.6, 0.47), scale=2.2, rough=0.72, bump=0.25)
    ivory = k.mat_noise("ivory_marble", (0.86, 0.8, 0.7), (0.95, 0.9, 0.82), scale=3.0, rough=0.5, bump=0.1)
    red_arch = k.mat_noise("arch_red_sandstone", (0.3, 0.12, 0.08), (0.42, 0.2, 0.13), scale=3.0, rough=0.8, bump=0.4)
    paving = _agent5.ashlar_mat("plaza_paving", c1=(0.68, 0.42, 0.32), c2=(0.8, 0.56, 0.44), mortar=(0.45, 0.27, 0.2),
                                u="X", v="Y", brick=(1.6, 1.6), scale=1.0, rough=0.8, bump=0.2, grime=0.2)
    pool_m = k.mat("turquoise_pool", (0.02, 0.36, 0.4), rough=0.04, spec=0.95)
    gold_m = k.mat("temple_gold", (0.85, 0.6, 0.15), rough=0.3, metal=0.92)

    # foreground: dark pavilion (roof shades its face) with a cusped scalloped arch opening
    arch, pts = _cusped_arch(k, "scallop_arch", 2.8, 1.9, 1.3, 7.0, 5.5, 0.9, red_arch, lobes=9, lobe_r=0.16, y=0.0)
    k.tag(arch, "arch")
    k.tag(k.box("pavilion_roof", (12.0, 10.0, 0.6), (0, -5.0, 5.0), red_arch), "arch")
    k.tag(k.box("pavilion_floor", (14.0, 10.0, 0.3), (0, -5.0, 0.0), paving), "pool")
    # carved border moulding following the opening + cusp beads
    cu = bpy.data.curves.new("arch_moulding", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.07; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts):
        sp.points[i].co = (x * 1.03, -0.48, z if z < 1.8 else z * 1.02, 1)
    mo = bpy.data.objects.new("arch_moulding", cu); bpy.context.scene.collection.objects.link(mo)
    mo.data.materials.append(red_arch)
    k.tag(mo, "arch")
    for sx in (-1, 1):
        k.tag(k.pillar((sx * 3.1, -0.75, 0.15), h=1.7, r=0.16, m=red_arch, bands=3, name=f"jamb_col{sx}"), "arch")

    # sunlit paved plaza, long turquoise reflecting pool, lamp pillars casting crisp shadows
    k.tag(k.plane("plaza_floor", 160, 160, (0, 60, 0.0), paving), "pool")
    k.tag(k.plane("reflect_pool", 4.4, 18.0, (0.0, 11.0, 0.03), pool_m), "pool")
    for sx in (-1, 1):
        k.tag(k.box(f"pool_rim{sx}", (0.35, 18.4, 0.2), (sx * 2.37, 11.0, 0.1), ivory), "pool")
        for j in range(5):
            yy = 3.5 + j * 4.0
            k.tag(k.cyl(f"deepa{sx}_{j}", 0.16, 2.3, (sx * 4.2, yy, 0.0), sand_pk, seg=10, r2=0.1), "pool")
            k.tag(k.sphere(f"deepa_top{sx}_{j}", 0.2, (sx * 4.2, yy, 2.45), gold_m, seg=10), "pool")
    k.tag(k.box("pool_rim_end", (5.1, 0.35, 0.2), (0, 20.1, 0.1), ivory), "pool")

    # royal temple complex: plinth, main shikhara, two sub-shikharas, colonnaded galleries with chhatris
    tp = [k.box("temple_plinth", (28, 12, 1.5), (0, 27, 0.75), sand_pk),
          k.box("temple_steps", (8, 3, 0.75), (0, 20.6, 0.375), ivory),
          k.spire((0.0, 28.0, 1.5), h=9.0, r=2.8, m=sand_pk, tiers=8, name="main_shikhara"),
          k.spire((-6.2, 27.0, 1.5), h=6.4, r=1.8, m=sand_pk, tiers=6, name="sub_shikhara_L"),
          k.spire((6.2, 27.0, 1.5), h=6.4, r=1.8, m=sand_pk, tiers=6, name="sub_shikhara_R"),
          k.box("mandapa_roof", (7.5, 4.5, 0.5), (0, 23.5, 5.0), ivory),
          k.cyl("gold_finial", 0.16, 0.9, (0.0, 28.0, 10.5), gold_m, seg=12, r2=0.02)]
    for px in (-3, -1, 1, 3):
        tp.append(k.pillar((px, 22.0, 1.5), h=3.0, r=0.24, m=ivory, bands=3, name=f"mand_pil_{px}"))
    for sx in (-1, 1):
        tp.append(k.box(f"gallery_roof{sx}", (9, 3.5, 0.45), (sx * 13.5, 23.5, 4.6), ivory))
        tp.append(k.box(f"gallery_back{sx}", (9, 0.6, 4.4), (sx * 13.5, 25.1, 2.2), sand_pk))
        for j in range(6):
            tp.append(k.pillar((sx * (9.5 + j * 1.6), 22.1, 0.0), h=3.7, r=0.2, m=ivory, bands=3, name=f"gal_pil{sx}_{j}"))
        tp.append(k.sphere(f"chhatri_dome{sx}", 1.1, (sx * 13.5, 23.5, 4.85), ivory, seg=16, scale=(1, 1, 0.9)))
        tp.append(k.cyl(f"chhatri_fin{sx}", 0.08, 0.7, (sx * 13.5, 23.5, 5.8), gold_m, seg=8, r2=0.01))
    for o in tp:
        k.tag(o, "temple")

    # crisp high midday sun from front-left: lit temple and plaza, crisp shadows; the pavilion roof shades the arch
    k.sun(azimuth=-32, elevation=56, color=(1.0, 0.96, 0.88), strength=4.5, angle=0.6)

    k.light("AREA", (0.0, -7.5, 3.0), color=(1.0, 0.72, 0.52), energy=150, size=5.0, target=(0, 0, 2.2)).visible_camera = False  # bounce fill on the arch face
    k.camera((0.0, -5.0, 1.6), (0.0, 24.0, 2.4), lens=26)
    k.post(mist=(40, 200, (0.55, 0.7, 0.92), 0.12), bloom=0.2, bloom_threshold=0.95, contrast=10, vignette=0.2, saturation=1.1)
