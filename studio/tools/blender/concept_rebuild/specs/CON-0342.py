"""CON-0342 Celestial descent through monsoon cumulonimbus cloud canyon (Pushpaka / Astra / Deva plunge): high-angle
vertical chase perspective looking past a small diving hero toward towering golden-lit cloud peaks, cool shadowed
slate-blue cloud canyon walls, and emerald-ochre patchwork Bharatavarsha plains far below."""
import math
import random

TITLE = "High-altitude celestial plunge through sunlit cumulonimbus cloud canyon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Small celestial diver plunging steeply down the cloud rift", src="description / shot scale", tags=["diver"], min=0.015),
    dict(item="Towering cumulonimbus cloud canyon walls flanking the descent", src="description / assets", tags=["cloud_canyon"], min=0.35),
    dict(item="Emerald-and-ochre patchwork Bharatavarsha terrain visible below", src="description / palette", tags=["plains"], min=0.12),
    dict(item="Aerial wind speed streaks and dark bottom frame edge", src="art style / vfx", tags=["speed_vfx"], min=0.01),
    dict(item="Steep high-angle vertical top-down chase perspective", src="camera", cam=dict(lens_max=28, z_min=8.0, pitch_max=-40)),
    dict(item="Warm golden-hour cloud peaks shifting to cool slate-blue chasm and sunlit plains below", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def _patchwork_mat(name):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "F1"; vo.inputs["Scale"].default_value = 0.08
    vo.inputs["Randomness"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15; ramp.color_ramp.elements[0].color = (0.08, 0.32, 0.14, 1)
    ramp.color_ramp.elements[1].position = 0.85; ramp.color_ramp.elements[1].color = (0.58, 0.44, 0.20, 1)
    mid = ramp.color_ramp.elements.new(0.5); mid.color = (0.18, 0.46, 0.22, 1)
    nt.links.new(vo.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.22, 0.65), horizon=(0.45, 0.68, 0.92), ground=(0.24, 0.34, 0.20), strength=1.1)
    k.sun(azimuth=105, elevation=26, color=(1.0, 0.78, 0.42), strength=5.0)

    # Patchwork Bharatavarsha plains far below (z = -85)
    plains = k.plane("bharat_plains", 360.0, 360.0, (0.0, 20.0, -85.0), _patchwork_mat("bharat_patch"))
    k.tag(plains, "plains")

    # Towering cumulonimbus cloud canyon walls (amber-lit peaks above, slate-blue chasm shadows below)
    cld_top = k.mat_noise("cld_amber", (0.85, 0.66, 0.42), (0.98, 0.86, 0.68), scale=0.25, rough=0.95, bump=0.2)
    cld_mid = k.mat_noise("cld_slate", (0.20, 0.28, 0.42), (0.44, 0.54, 0.70), scale=0.25, rough=0.95, bump=0.2)
    rnd = random.Random(31)
    for side in (-1, 1):
        for zi, z in enumerate((-55.0, -40.0, -24.0, -10.0, 2.0)):
            x = side * (16.0 + zi * 1.4)
            y = 14.0 + zi * 1.2
            m = cld_top if zi >= 3 else cld_mid
            cb = A.blobs(k, f"cwall{side}_{zi}", (x, y, z), (7.5, 9.0, 6.5), 9, (4.2, 8.2), m, seed=zi * 7 + side, squash=(1.2, 1.2, 0.9))
            k.tag(cb, "cloud_canyon")
    # Distant cloud deck rim
    k.tag(A.blobs(k, "cloud_rim_far", (0.0, 42.0, -35.0), (22.0, 6.0, 12.0), 10, (5.5, 9.5), cld_mid, seed=99), "cloud_canyon")

    # Small diving celestial hero in foreground-midground
    diver = k.hero("arjuna", (0.0, 1.2, 2.8), 180, "levitate", tag_name="diver")
    A.slim(diver, 1)
    diver.rig.rotation_euler = (math.radians(-68), math.radians(12), math.radians(180))
    # Trailing cloak / celestial ribbon behind diver
    trail_m = k.mat("diver_cloak", (0.72, 0.14, 0.08), 0.75)
    tr = k.ribbon("dive_trail", [(0.0, 1.2, 3.0), (-0.15, 0.5, 4.4), (-0.25, -0.3, 5.8)], [0.45, 0.35, 0.08], trail_m, up=(0, 1, 0))
    k.tag(tr, "diver")

    # Warm amber peak key + cool slate canyon fill
    k.light("AREA", (25.0, -5.0, 18.0), (1.0, 0.76, 0.38), 18000, 14.0, target=(0.0, 14.0, -10.0))
    k.light("AREA", (-18.0, 15.0, -20.0), (0.35, 0.55, 0.88), 12000, 18.0, target=(0.0, 18.0, -40.0))

    cam_loc = (0.0, -4.0, 12.0)
    k.camera(cam_loc, (0.0, 16.0, -30.0), lens=22)

    # Aerial dive wind streaks + dark bottom visor frame edge
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.55
    hw = d * 18.0 / 22.0
    hh = hw * 9.0 / 16.0
    visor_m = k.emission("visor_black", (0.01, 0.012, 0.018), 0.2)
    visor = k.plane("visor_edge", 2.2 * hw, hh * 0.16, (0, 0, 0), visor_m)
    visor.matrix_world = M @ Matrix.Translation(Vector((0, -hh * 0.92, -d)))
    visor.visible_shadow = False
    k.tag(visor, "speed_vfx")

    streak_m = k.emission("wind_streak", (0.85, 0.92, 1.0), 2.5, alpha=0.55)
    for si in range(12):
        sx = rnd.uniform(-4.5, 4.5)
        if abs(sx) < 1.0:
            sx = math.copysign(1.5, sx)
        sy = rnd.uniform(0.0, 6.0)
        sz = rnd.uniform(-6.0, 6.0)
        st = k.ribbon(f"streak{si}", [(sx, sy, sz), (sx * 0.95, sy + 1.5, sz - 3.2)], [0.03, 0.005], streak_m, up=(0, 1, 0))
        st.visible_shadow = False
        k.tag(st, "speed_vfx")

    k.post(mist=(28, 130, (0.36, 0.54, 0.78), 0.42), bloom=0.35, contrast=8, saturation=1.1, vignette=0.25)
