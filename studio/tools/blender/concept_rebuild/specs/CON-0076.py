"""CON-0076 Over-The-Shoulder Electrified Gada Close-Up: tight 35 mm OTS past Krishna's shoulder onto an engraved golden
gada head held high, crackling with golden sparks and static, storm smoke and rim-lit clouds beyond, vertical light
pillars rising on the cracked plain far off."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Over-The-Shoulder Electrified Gada Close-Up"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Engraved golden gada head in the tight foreground", src="description / assets", tags=["gada"], min=0.06),
    dict(item="Hero shoulder/head framing the OTS (Krishna)", src="camera_plan", tags=["krishna"], min=0.05),
    dict(item="Crackling golden sparks / static around the weapon head", src="animation / vfx", tags=["sparks"], min=0.003),
    dict(item="Storm smoke / rim-lit clouds behind", src="lighting / atmosphere", tags=["storm"], min=0.15),
    dict(item="Steady vertical energy pillars in the distance", src="animation / vfx", tags=["pillars"], min=0.005),
    dict(item="35 mm OTS close-up", src="camera_plan", cam=dict(lens_min=30, lens_max=40)),
    dict(item="Intense spark rim light vs dark storm depth", src="lighting", visual=True),
    dict(item="Storm slate + lightning gold palette", src="palette", visual=True),
]
VISUAL = {
    6: "pass: hot gold static arcs and falling sparks rim the engraved, flanged gada head against a dark storm sky, with gold spill on Krishna's crown and raised forearm in the OTS foreground",
    7: "partial: storm slate and lightning gold dominate, but the far light pillars sit behind the cloud bank and an empty dark plain fills the middle third, so the storm depth reads flat",
}


def build(k):
    import bpy
    import math
    import _s1 as S
    from mathutils import Vector
    from moves import arm
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.06, 0.08), horizon=(0.25, 0.2, 0.15), ground=(0.05, 0.05, 0.05), strength=0.8)
    k.ground(c1=(0.03, 0.03, 0.035), c2=(0.08, 0.075, 0.08), scale=0.3, bump=0.8)
    storm = [S.flat_clouds((0, -60, 16), (70, 12, 10), n=30, r=(8, 16), c1=(0.035, 0.04, 0.055), c2=(0.12, 0.13, 0.17), seed=1,
                           emit=0.05, name="storm"),
             S.flat_clouds((-5, -40, 9), (40, 8, 4), n=12, r=(4, 8), c1=(0.05, 0.05, 0.06), c2=(0.22, 0.2, 0.22), seed=2,
                           emit=0.12, name="smoke")]
    S.tag_all(storm, "storm")
    # sky lightning forks behind the clouds and a gold storm-light rim from the pillars
    sky = []
    for i, (x0, x1) in enumerate(((-24, -14), (18, 26))):
        sky += S.bolt(Vector((x0, -62, 34)), Vector((x1, -58, 6)), seg=12, amp=2.0, width=0.25, color=(0.75, 0.85, 1.0),
                      strength=6, seed=40 + i, branches=2, name=f"sky_bolt{i}")
    S.tag_all(sky, "storm")
    k.light("AREA", (0, -55, 20), color=(0.6, 0.7, 1.0), energy=1.5e4, size=30, target=(0, -30, 15))
    pil = []
    for i, (x, y) in enumerate(((-30, -150), (8, -170), (40, -140))):
        pil += S.pillar_beam((x, y, 0), 150, 2.0, color=(1.0, 0.8, 0.45), strength=4, name=f"pillar{i}")
    S.tag_all(pil, "pillars")
    # hero from behind: right hand lifted at shoulder holding the gada up
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="stand")
    arm(h, "R", (0.4, -0.3, 0.3), (-0.1, -0.5, 0.85), (0.0, -0.3, 0.95))
    h.fingers("R", 85)
    h.key_all(bpy.context.scene.frame_current)
    hp = S.hand_pos(h, "R")
    gold = k.mat_noise("gada_gold", (0.75, 0.5, 0.15), (1.0, 0.78, 0.35), scale=40, rough=0.25, metal=1.0, bump=0.6)
    top = hp + Vector((-0.25, -0.35, 0.6))
    d = (top - hp).normalized()
    P = [k.cyl("gada_shaft", 0.035, (top - hp).length + 0.4, (0, 0, -0.4), gold, seg=12)]
    L = (top - hp).length
    P.append(k.sphere("gada_head", 0.26, (0, 0, L + 0.1), gold, seg=24, scale=(1, 1, 1.25)))
    for i in range(5):
        P.append(k.torus(f"gada_band{i}", 0.245 - abs(i - 2) * 0.03, 0.02, (0, 0, L + 0.1 + (i - 2) * 0.1), gold, seg=32, minor=6))
    P.append(k.cyl("gada_spike", 0.06, 0.22, (0, 0, L + 0.38), gold, seg=10, r2=0.0))
    for i in range(8):                                   # engraved meridian flanges around the head
        P.append(k.torus(f"gada_flange{i}", 0.262, 0.016, (0, 0, L + 0.1), gold, rot=(90, 0, i * 22.5), seg=40, minor=6,
                         scale=(1, 1, 1)))
    for i in range(12):
        a = i * math.pi / 6
        P.append(k.sphere(f"gada_boss{i}", 0.03, (math.cos(a) * 0.255, math.sin(a) * 0.255, L + 0.1), gold, seg=10))
    P.append(k.torus("gada_collar", 0.07, 0.03, (0, 0, L - 0.18), gold, seg=24, minor=6))
    gada = k.join(P, "gada")
    gada.location = hp
    gada.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(gada, "gada")
    head = hp + d * (L + 0.1)
    sp = []
    for i in range(6):
        import math
        a = i * 1.05
        e = head + Vector((math.cos(a) * 0.7, math.sin(a) * 0.5 - 0.2, 0.25 * math.sin(2 * a) + 0.2))
        sp += S.bolt(head + (e - head).normalized() * 0.25, e, seg=7, amp=0.08, width=0.02, color=(1.0, 0.8, 0.35), strength=15,
                     seed=10 + i, branches=1, name=f"static{i}")
    sp.append(S.streaks(tuple(head), (0.6, 0.6, 0.6), n=50, dirn=(0, -0.3, 1), length=(0.02, 0.06), width=(0.004, 0.008),
                        color=(1.0, 0.85, 0.45), strength=40, seed=3, name="sparks_fly"))
    S.tag_all(sp, "sparks")
    k.light("POINT", tuple(head + Vector((0.2, 0.3, 0.1))), color=(1.0, 0.75, 0.35), energy=60, size=0.3)
    k.light("AREA", (-3, -8, 4), color=(0.5, 0.6, 0.8), energy=600, size=6, target=(0, 0, 1.5))  # cool storm back-rim
    # redo a5: true OTS: camera just behind his right shoulder, back of head + shoulder at frame left, gada head upper right
    hd = S.bone_pos(h, "head")
    cam = hd + Vector((-0.32, 1.9, 0.7))
    look = head * 0.5 + (hd + Vector((0, 0, 0.1))) * 0.5
    c = k.camera(tuple(cam), tuple(look), lens=35, dof_target=tuple(head), fstop=4)
    bpy.context.view_layer.update()
    k.post(mist=(20, 120, (0.08, 0.09, 0.11), 0.15), bloom=0.8, bloom_threshold=0.9, vignette=0.3, contrast=10)
