"""CON-0037 Kiritamukuta & Pleated Silk Blueprint: medium look-dev inspection of Krishna's royal costume kit on the
rigged hero: a tall tapered gold Kiritamukuta crown, keyura armlets, a pearl mekhala hip-chain and a sheer cream
pleated silk dhoti, standing in a gentle tribhanga with the right hand raised in blessing, a painted gold halo behind
his head on a warm sandalwood parchment wall; soft diffused ivory light, painterly (kuwahara) gouache look.
Costume pieces are primitives placed on the rig's bones (no cloth sim)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kiritamukuta & Pleated Silk Blueprint"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Royal figure in tribhanga, centred medium shot", src="description / animation", tags=["krishna"], min=0.06, where="center"),
    dict(item="Tall tapered gold Kiritamukuta crown", src="description / assets", tags=["crown"], min=0.003),
    dict(item="Keyura armlets and pearl mekhala hip-chain", src="description / assets (jewelry kit)", tags=["jewelry"], min=0.002),
    dict(item="Sheer cream pleated silk dhoti", src="description / palette", tags=["dhoti"], min=0.01),
    dict(item="Painted warm gold halo behind the head", src="style lighting / atmosphere", tags=["aura"], min=0.01),
    dict(item="Medium frontal look-dev inspection framing", src="camera_plan / style camera_angle", cam=dict(lens_min=40, pitch_min=-8, pitch_max=8)),
    dict(item="Soft diffused ivory light on sandalwood parchment, cream silk and antique gold", src="lighting_plan / palette", visual=True),
    dict(item="Serene Ajanta-revival painterly look with a blessing hand", src="art_style / vfx_requirements / animation", visual=True),
]
VISUAL = {6: "pass: soft even ivory-warm light on a sandalwood parchment wall, cream pleated silk, antique gold crown, armlets and halo rays", 7: "partial: kuwahara gives a gentle gouache feel and the raised blessing hand reads, but the tribhanga hip sway is subtle, the crown tip touches the top edge, the pearl mekhala is barely visible over the dhoti, and the forms read as 3D rather than Ajanta linework"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    from moves import arm, DOWN
    k.render_setup(samples=20, style="painterly", exposure=-0.7)
    k.world_sky(zenith=(0.7, 0.55, 0.38), horizon=(0.75, 0.6, 0.42), ground=(0.4, 0.3, 0.2), strength=0.6)
    parch = k.mat_noise("parchment", (0.42, 0.27, 0.14), (0.7, 0.52, 0.3), scale=1.5, rough=0.95, bump=0.2)
    k.plane("backdrop", 30, 30, (0, 2.2, 8), parch, rot=(90, 0, 0))
    k.plane("floor", 40, 40, (0, -8, 0), k.mat_noise("floor_m", (0.45, 0.3, 0.17), (0.6, 0.43, 0.26), scale=2, rough=0.95, bump=0.2))
    # soft diffused ivory: big frontal area + bounce from both sides
    k.light("AREA", (0, -8, 3.5), color=(1.0, 0.95, 0.86), energy=1300, size=8, target=(0, 0, 1.3))
    for sx in (-1, 1):
        k.light("AREA", (sx * 5, -3, 2.0), color=(1.0, 0.9, 0.78), energy=300, size=4, target=(0, 0, 1.3))

    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="stand")
    h.reset()
    # tribhanga: hips out to his right, chest back the other way, head tilted again
    h.move("torso", (0.07, 0, -0.02))
    h.move("foot_ik.L", (0.1, -0.08, 0))
    h.turn("chest", "Y", -9, keep=True)
    h.turn("head", "Y", 8)
    arm(h, "R", (0.35, -0.1, -0.93), (0.05, -0.45, 0.89), (0.0, -0.3, 0.95))      # abhaya / blessing hand
    arm(h, "L", (0.3, 0.0, -0.95), (0.35, -0.25, -0.9), (0.3, -0.3, -0.9))        # relaxed varada low
    h.fingers("R", 5, spread=8); h.fingers("L", 15, spread=6)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()

    head = A.bone_pt(h, ["head"]) or Vector((0, 0, 1.6))
    crown_base = A.bone_pt(h, ["head"], "tail") or head + Vector((0, 0, 0.25))
    hips = A.bone_pt(h, ["torso", "hips"]) or Vector((0.07, 0, 1.0))
    print("CON-0037 head", tuple(round(c, 2) for c in head), "crown", tuple(round(c, 2) for c in crown_base), "hips", tuple(round(c, 2) for c in hips))
    gold = k.mat("antique_gold", (0.85, 0.6, 0.25), 0.3, metal=1.0)
    gem = k.mat("crown_gem", (0.7, 0.1, 0.12), 0.2)
    pearl = k.mat("pearl", (0.96, 0.94, 0.88), 0.25)
    silk = k.mat("cream_silk", (0.9, 0.82, 0.66), 0.55)
    silk2 = k.mat("cream_silk_shade", (0.72, 0.62, 0.46), 0.6)

    # Kiritamukuta: stacked tapering gold tiers on the crown of the head
    cz = crown_base.z - 0.08
    C = [k.cyl("crown_band", 0.115, 0.07, (crown_base.x, crown_base.y, cz), gold, seg=24)]
    r, z = 0.11, cz + 0.07
    for i in range(4):
        C.append(k.cyl(f"crown_tier{i}", r, 0.07, (crown_base.x, crown_base.y, z), gold, seg=16, r2=r * 0.8))
        C.append(k.torus(f"crown_ring{i}", r * 0.92, 0.008, (crown_base.x, crown_base.y, z), gold, seg=24, minor=4))
        z += 0.055
        r *= 0.78
    C.append(k.cyl("crown_finial", r, 0.08, (crown_base.x, crown_base.y, z), gold, seg=12, r2=0.0))
    C.append(k.sphere("crown_gem", 0.022, (crown_base.x, crown_base.y - 0.115, cz + 0.04), gem, seg=10))
    k.tag(k.join(C, "crown"), "crown")

    # keyura armlets on both upper arms, pearl mekhala hip-chain with hanging loops
    J = []
    for s in "LR":
        a0, a1 = A.bone_pt(h, [f"upper_arm_fk.{s}"]), A.bone_pt(h, [f"upper_arm_fk.{s}"], "tail")
        if a0 is None:
            continue
        d = (a1 - a0).normalized()
        t = k.torus(f"keyura{s}", 0.06, 0.016, (0, 0, 0), gold, seg=24, minor=6)
        t.location = a0.lerp(a1, 0.3)
        t.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        J.append(t)
    hz = hips.z - 0.08
    J.append(k.torus("mekhala_band", 0.24, 0.014, (hips.x, hips.y, hz), gold, seg=32, minor=6, scale=(1, 0.8, 1)))
    for i in range(24):                          # pearl festoon swagging down the front
        a = math.pi * (1.1 + 0.8 * i / 23)
        sag = 0.09 * math.sin(math.pi * i / 23)
        J.append(k.sphere(f"mekhala_pearl{i}", 0.014, (hips.x + math.cos(a) * 0.25, hips.y + math.sin(a) * 0.21 - 0.01, hz - sag), pearl, seg=8))
    J.append(k.sphere("mekhala_clasp", 0.03, (hips.x, hips.y - 0.21, hz), gem, seg=10))
    k.tag(k.join(J, "jewelry"), "jewelry")

    # pleated silk dhoti: a flared skirt of fine vertical pleats from the hips to the ankles + a front pleat fan
    D = [k.cyl("dhoti_body", 0.26, hz - 0.06, (hips.x * 0.5, hips.y, 0.06), silk, seg=32, r2=0.19)]
    for i in range(20):                       # alternating light/shade pleat ribs all round the flared skirt
        a = 2 * math.pi * i / 20
        top, bot = Vector((hips.x + math.cos(a) * 0.195, hips.y + math.sin(a) * 0.195, hz - 0.03)), \
            Vector((hips.x * 0.5 + math.cos(a) * 0.265, hips.y + math.sin(a) * 0.265, 0.07))
        D.append(k.ribbon(f"dhoti_rib{i}", [top, bot], [0.018, 0.03], silk2 if i % 2 else silk, up=(math.cos(a), math.sin(a), 0)))
    for i in range(7):                        # front pleat fan (kachcha) falling from the waist knot
        x = hips.x + (i - 3) * 0.03
        D.append(k.ribbon(f"dhoti_pleat{i}", [(x, hips.y - 0.25, hz - 0.04), (hips.x * 0.6 + (i - 3) * 0.045, hips.y - 0.3, 0.12)],
                          [0.028, 0.04], silk2 if i % 2 else silk, up=(0, 1, 0)))
    D.append(k.torus("dhoti_hem", 0.265, 0.012, (hips.x * 0.5, hips.y, 0.08), gold, seg=48, minor=4))
    k.tag(k.join(D, "dhoti"), "dhoti")

    cam = Vector((0, -3.7, 1.3))
    k.tag(k.halo((head.x, head.y + 0.5, head.z + 0.12), 0.42, color=(1.0, 0.72, 0.3), strength=3.0, face_to=tuple(cam), rings=2,
                 rays=24, name="aura_head"), "aura")
    k.tag(k.torus("mandorla", 0.95, 0.02, (hips.x * 0.5, 1.2, 1.15), k.emission("mandorla_m", (1.0, 0.75, 0.35), 3.0),
                  rot=(90, 0, 0), seg=64, minor=6, scale=(0.62, 1, 1.25)), "aura")
    k.motes((0, 0.5, 1.4), (1.2, 0.3, 1.0), n=60, r=(0.006, 0.014), color=(1.0, 0.8, 0.4), strength=3, name="gold_motes")
    k.camera(tuple(cam), (0, 0, 1.27), lens=50)
    k.post(kuwahara=5, bloom=0.35, bloom_threshold=1.2, vignette=0.2, tint=(1.0, 0.86, 0.66, 0.12), saturation=0.95, contrast=4)
