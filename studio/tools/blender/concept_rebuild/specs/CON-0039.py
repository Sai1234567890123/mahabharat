"""CON-0039 Divine Apparition Scale Hierarchy: Ajanta-revival mural tableau. A towering luminous Surya (the Krishna rig
scaled 1.6x, gold crown, huge rayed sun halo) stands in a gentle tribhanga on a pink lotus, his blessing hand lowered
toward a small kneeling Kunti (primitives: no female rig) at lower right, linked by a pouring stream of golden mantra
light. Flat frontal eye-level frieze on a sandalwood parchment wall, warm gold aura key, kuwahara gouache finish."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Divine Apparition Scale Hierarchy"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering luminous Surya standing full-figure on the left", src="description / assets (surya rig)", tags=["surya"], min=0.05, where="left"),
    dict(item="Small kneeling mortal Kunti on the lower right", src="description / assets (kunti kneeling rig)", tags=["kunti"], min=0.006, where="right"),
    dict(item="Radiant golden mantra light linking god and mortal", src="description / style vfx_elements", tags=["mantra_light"], min=0.004),
    dict(item="Painted warm halo glow behind Surya's head", src="lighting_plan / style lighting", tags=["aura"], min=0.03),
    dict(item="Lotus base under the deity", src="style lighting (halo behind lotus base)", tags=["lotus"], min=0.004),
    dict(item="Eye-level flat frontal mural framing", src="camera_plan / style camera_angle", cam=dict(lens_min=35, pitch_min=-6, pitch_max=6)),
    dict(item="Warm gold aura key on sandalwood parchment, cream silk, antique gold, lotus pink", src="lighting_plan / palette", visual=True),
    dict(item="Serene Ajanta-revival painterly tableau with clear god-mortal scale hierarchy", src="vfx_requirements / story_purpose", visual=True),
]
VISUAL = {6: "pass: warm gold halo and rays behind a gold-tinted Surya, soft diffused light on a sandalwood parchment wall, cream-white Kunti, lotus-pink pedestal and a pale gold mantra stream", 7: "partial: clear scale hierarchy (towering deity left, small kneeling devotee right, linked by the light arc) and a soft kuwahara gouache finish, but the forms read as 3D rather than Ajanta linework and Kunti is a simple primitive figure (no female rig)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    from moves import arm
    k.render_setup(samples=20, style="painterly", exposure=-0.6)
    k.world_sky(zenith=(0.7, 0.55, 0.38), horizon=(0.75, 0.6, 0.42), ground=(0.4, 0.3, 0.2), strength=0.6)
    parch = k.mat_noise("parchment", (0.45, 0.29, 0.15), (0.72, 0.54, 0.32), scale=1.2, rough=0.95, bump=0.2)
    k.plane("backdrop", 40, 30, (0, 3.0, 8), parch, rot=(90, 0, 0))
    k.plane("floor", 60, 40, (0, -10, -0.02), k.mat_noise("floor_m", (0.42, 0.27, 0.15), (0.58, 0.41, 0.24), scale=2, rough=0.95, bump=0.2))
    # painted mural border band along the floor line (Ajanta frieze)
    k.box("frieze_band", (40, 0.05, 0.35), (0, 2.95, 0.18), k.mat("frieze_m", (0.45, 0.12, 0.07), 0.8))
    k.light("AREA", (0, -10, 4), color=(1.0, 0.94, 0.84), energy=2200, size=10, target=(0, 0, 1.6))
    for sx in (-1, 1):
        k.light("AREA", (sx * 6, -4, 2.5), color=(1.0, 0.88, 0.74), energy=400, size=4, target=(0, 0, 1.5))

    S = 1.9
    sx0 = -1.25
    h = k.hero("krishna", (sx0, 0, 0.12), face=12, pose_name="stand", scale=S, tag_name="surya")
    h.reset()
    h.move("torso", (0.07, 0, -0.02))
    h.move("foot_ik.L", (0.1, -0.08, 0))
    h.turn("chest", "Y", -9, keep=True)
    h.turn("head", "Y", 10)
    arm(h, "R", (0.35, -0.1, -0.93), (0.05, -0.45, 0.89), (0.0, -0.3, 0.95))      # abhaya raised
    arm(h, "L", (0.55, -0.25, -0.8), (0.75, -0.45, -0.3), (0.7, -0.4, 0.1))       # blessing hand lowered toward Kunti
    h.fingers("R", 5, spread=8); h.fingers("L", 10, spread=10)
    h.key_all(bpy.context.scene.frame_current)
    print("CON-0039 tinted", A.tint_hero(h, (1.0, 0.62, 0.2), fac=0.75))
    bpy.context.view_layer.update()
    head = A.bone_pt(h, ["head"]) or Vector((sx0, 0, 2.6))
    crown_base = A.bone_pt(h, ["head"], "tail") or head + Vector((0, 0, 0.4))
    handL = A.bone_pt(h, ["hand_ik.L", "hand_fk.L", "hand.L"], "tail") or Vector((sx0 + 0.9, -0.4, 1.4))
    print("CON-0039 head", tuple(round(c, 2) for c in head), "handL", tuple(round(c, 2) for c in handL))

    gold = k.mat("antique_gold", (0.85, 0.6, 0.25), 0.3, metal=1.0)
    C = []
    cz = crown_base.z - 0.12
    r, z = 0.18, cz
    for i in range(5):
        C.append(k.cyl(f"crown_tier{i}", r, 0.11, (crown_base.x, crown_base.y, z), gold, seg=16, r2=r * 0.8))
        z += 0.09
        r *= 0.8
    C.append(k.cyl("crown_finial", r, 0.14, (crown_base.x, crown_base.y, z), gold, seg=12, r2=0.0))
    k.tag(k.join(C, "crown"), "surya")
    # lotus pedestal
    k.tag(A.lotus(k, (sx0, 0, -0.05), r=1.1, name="lotus"), "lotus")

    cam = Vector((0.2, -11.0, 1.9))
    k.tag(k.halo((head.x, head.y + 0.6, head.z + 0.15), 1.25, color=(1.0, 0.72, 0.28), strength=2.6, face_to=tuple(cam), rings=2,
                 rays=24, name="aura_head"), "aura")
    k.tag(k.torus("mandorla", 2.2, 0.035, (sx0, 1.0, 2.2), k.emission("mandorla_m", (1.0, 0.75, 0.35), 2.5),
                  rot=(90, 0, 0), seg=64, minor=6, scale=(0.62, 1, 1.25)), "aura")

    # Kunti kneeling at lower right, three-quarter turned toward Surya, hands joined in anjali
    kx, ky = 1.6, -0.9
    face = -55
    kunti, kh = A.woman(k, (kx, ky, 0), face=face, h=1.6, pose="kneel", name="kunti",
                        saree=k.mat("kunti_saree", (0.92, 0.88, 0.78), 0.6))
    k.tag(kunti, "kunti")

    # pouring stream of golden mantra light from the blessing hand down to Kunti's joined hands
    p0, p3 = Vector(handL), Vector(kh) + Vector((0, 0, 0.1))
    pts = [p0.lerp(p3, t) + Vector((0, 0, 0.55 * math.sin(math.pi * t))) for t in [i / 10 for i in range(11)]]
    core = k.ribbon("mantra_core", pts, [0.05 + 0.05 * math.sin(math.pi * i / 10) for i in range(11)],
                    k.emission("mantra_core_m", (1.0, 0.82, 0.45), 6.0), up=(0, 1, 0))
    soft = k.ribbon("mantra_soft", pts, [0.25 + 0.3 * math.sin(math.pi * i / 10) for i in range(11)],
                    k.glow_falloff("mantra_soft_m", (1.0, 0.7, 0.3), 1.4, 1.2), up=(0, 1, 0))
    for o in (core, soft):
        o.visible_shadow = False
        k.tag(o, "mantra_light")
    mid = p0.lerp(p3, 0.5) + Vector((0, 0, 0.3))
    k.tag(k.motes(tuple(mid), (1.4, 0.3, 0.6), n=70, r=(0.012, 0.03), color=(1.0, 0.8, 0.4), strength=5, name="mantra_motes"),
          "mantra_light")
    k.light("POINT", tuple(Vector(kh) + Vector((-0.3, -0.3, 0.5))), color=(1.0, 0.75, 0.4), energy=60, size=0.3)

    k.camera(tuple(cam), (0.2, 0, 2.05), lens=48)
    k.post(kuwahara=5, bloom=0.3, bloom_threshold=1.2, vignette=0.22, tint=(1.0, 0.86, 0.66, 0.12), saturation=0.95, contrast=4)
