"""CON-0071 Noise-Driven Bounce Light Sync: Karna at full draw with Vijaya, green Astra energy cards crackling at the
grip and arrowhead, paired with a noise-flickered point light so real green light wraps onto his armour. Locked low MCU."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Noise-Driven Bounce Light Sync"
CHECKLIST = [
    dict(item="Karna at full draw, medium close-up, centre frame", src="required_assets / camera_plan", tags=["karna"], min=0.08, where="center"),
    dict(item="Jagged neon-green lightning energy cards at grip and arrowhead", src="description / vfx", tags=["lightning"], min=0.006),
    dict(item="Drifting snow / spark video cards", src="animation / vfx", tags=["snow"], min=0.002),
    dict(item="Snow-dusted night lane behind", src="atmosphere", tags=["set"], min=0.15),
    dict(item="Low-angle locked hero MCU", src="camera_plan / camera_angle", cam=dict(z_max=1.2, pitch_min=3, lens_min=35, lens_max=60)),
    dict(item="Green flicker light from grip and arrowhead wrapping onto armour in a dark night", src="lighting", visual=True),
    dict(item="Charcoal / slate / snow-white / neon-green palette, heavy green bloom", src="palette / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: Karna at full draw in black night, the crackling green arrowhead and grip arcs plus two noise-flickered point lights wrap green onto his bow arm, armour and bow; a far green strike lights the snowy ground",
    6: "partial: charcoal / neon-green with bloom and white snow cards; his face stays mostly in shadow, the lane walls behind fall to black, and slate grey / snow-white ground reads only at the bottom right",
}


def flicker(light, base, amp=0.6, scale=2.0, seed=0):
    """F-curve NOISE modifier on the light energy (synced flicker)"""
    light.data.energy = base
    light.data.keyframe_insert("energy", frame=1)
    fc = light.data.animation_data.action.fcurves[0] if hasattr(light.data.animation_data.action, "fcurves") else None
    if fc is not None:
        md = fc.modifiers.new("NOISE")
        md.strength = base * amp
        md.scale = scale
        md.phase = seed


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.01, 0.02), horizon=(0.02, 0.025, 0.04), ground=(0.01, 0.01, 0.012), strength=0.35)

    g, walls = a1.snow_lane(k, y0=-1.0, y1=26.0, half_w=3.0, seed=71)
    k.tag(g, "set")
    for o in walls:
        k.tag(o, "set")

    h = k.hero("karna", (0.0, 0.0, 0.0), face=-30, pose_name="bow_full_draw", tag_name="karna")
    grip, sp = a1.drawn_bow(k, h, tag_name="karna")
    d = (grip - sp).normalized()
    tip = grip + d * 0.22
    shaft_m = k.mat("arrow_shaft", (0.12, 0.09, 0.06), rough=0.6)
    rq = d.to_track_quat("Z", "Y").to_euler()
    arr = k.cyl("arrow", 0.008, (tip - sp).length, tuple(sp), shaft_m, seg=8)
    arr.rotation_euler = rq
    k.tag(arr, "karna")

    green = k.emission("astra_green", (0.22, 1.0, 0.32), 5.0)
    core = k.emission("astra_core", (0.75, 1.0, 0.8), 5.5)
    head = k.cyl("arrowhead", 0.03, 0.12, tuple(tip), core, seg=10, r2=0.0)
    head.rotation_euler = rq
    k.tag(head, "lightning")
    up = Vector((0, 0, 1))
    side = d.cross(up).normalized()
    arcs = [
        (tip, tip + d * 0.45 + up * 0.12, 0.03, 1), (tip, tip + d * 0.35 - up * 0.15 + side * 0.1, 0.025, 2),
        (grip, grip + up * 0.4 + d * 0.05, 0.022, 4), (grip, grip - up * 0.4 + d * 0.06, 0.022, 5),
    ]
    for i, (p0, p1, w, s) in enumerate(arcs):
        k.tag(a1.lightning_bolt(k, tuple(p0), tuple(p1), core if i in (0, 2) else green, segments=8, jitter=0.07, width=w,
                                seed=71 + s, forks=2, name=f"arc{i}"), "lightning")
    k.tag(a1.embers(k, tuple(tip), (0.25, 0.25, 0.25), n=30, color=(0.4, 1.0, 0.45), strength=4.0, seed=71, name="grip_sparks",
                    length=(0.03, 0.09), width=(0.01, 0.02)), "lightning")
    k.tag(a1.snow_flakes(k, (0.0, 6.0, 2.0), (3.0, 4.5, 1.8), n=420, seed=71, size=(0.01, 0.022), streak=0.04, strength=0.7), "snow")
    k.tag(a1.snow_flakes(k, (0.6, -0.9, 1.4), (0.7, 0.3, 0.6), n=30, seed=72, size=(0.008, 0.016), streak=0.03, strength=0.6,
                         name="snow_fg"), "snow")

    for loc, e, sd in ((tip + d * 0.1 - side * 0.1, 90, 0), (grip - side * 0.12, 45, 7)):
        L = k.light("POINT", tuple(loc), color=(0.25, 1.0, 0.35), energy=e, size=0.12)
        L.visible_camera = False
        flicker(L, e, seed=sd)
    k.light("AREA", (-2.5, 3.0, 3.5), color=(0.45, 0.55, 0.75), energy=60, size=3.0, target=(0, 0, 1.4))   # faint cool rim
    k.light("AREA", (2.2, -2.0, 2.2), color=(0.45, 0.6, 0.8), energy=18, size=1.5, target=(0, 0, 1.6))     # faint moon fill on the face
    bg = k.light("POINT", (0.0, 11.0, 2.2), color=(0.25, 1.0, 0.35), energy=260, size=0.4)                   # far discharge lights the lane
    bg.visible_camera = False
    k.tag(a1.lightning_bolt(k, (-0.6, 11.5, 7.0), (0.3, 11.5, 0.0), green, segments=12, jitter=0.5, width=0.1, seed=79, forks=3,
                            name="far_bolt"), "lightning")

    k.camera((1.7, -2.7, 1.1), (0.3, 0.0, 1.45), lens=40, dof_target=(0.05, 0.0, 1.6), fstop=4.0)
    k.post(bloom=0.75, bloom_threshold=1.0, vignette=0.4, contrast=12, grain=0.02)
