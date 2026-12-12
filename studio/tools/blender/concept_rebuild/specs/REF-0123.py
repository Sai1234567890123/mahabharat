"""REF-0123 Night rooftop duel over Hastinapura (the reel's final-render tier, our staging): Arjuna lunges down from the
left in a two-handed strike against a dark rival on a palace terrace, the blades meeting in a white-gold impact flash.
Low-angle Dutch tilt, deep violet-indigo city of domes and lamplit windows below, razor gold rim lights, purple-gold haze,
smear arcs and sparks. Painterly 'Arcane-style' speculars."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Rooftop Clash over Hastinapura"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna mid-strike, dominant in frame", src="middle beats / mahabharata_application", tags=["arjuna"], min=0.04),
    dict(item="Rival warrior meeting the blow", src="start beats (weapon clash)", tags=["rival"], min=0.015),
    dict(item="Palace rooftop over a nocturnal city backdrop", src="atmosphere / lighting", tags=["roof", "city"], min=0.02),
    dict(item="White-gold impact flash and golden sparks", src="vfx_elements / lighting", tags=["impact"], min=0.004),
    dict(item="Weapon motion smears", src="vfx_elements", tags=["smear"], min=0.003),
    dict(item="Low-angle Dutch-tilted framing", src="camera_angle", cam=dict(z_max=1.0, pitch_min=5)),
    dict(item="Deep violet-indigo ambient cut by gold rim light, purple-gold haze, painterly speculars", src="lighting / palette / art_style", visual=True),
]
VISUAL = {6: "partial: deep violet-indigo night with lamplit city and a chhatri silhouette, Dutch-tilted low angle, gold rim on both fighters and a white-gold impact burst with spark streaks and cream smear arcs; the impact halo is a bit large and soft, the polished deck catches a stray gold rim-light hotspot at the bottom left, and the purple haze is faint (no Arcane-style brush speculars beyond kuwahara)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(123)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.01, 0.06), horizon=(0.22, 0.08, 0.32), ground=(0.03, 0.01, 0.05), strength=1.0, stars=0.4)
    # palace terrace: stone deck, carved parapet, a chhatri dome on the corner
    stone = k.mat_noise("roof_m", (0.06, 0.04, 0.09), (0.13, 0.09, 0.17), scale=2.0, rough=0.3, bump=0.3)
    R = [k.box("deck", (14, 10, 0.4), (0, 2, -0.2), stone),
         k.box("parapet", (14, 0.4, 0.9), (0, 7, 0.45), stone)]
    for i in range(8):
        R.append(k.pillar((-6 + i * 1.7, 7, 0.9), h=0.6, r=0.12, m=stone, bands=2, name=f"balus{i}"))
    R.append(k.pillar((5.2, 5.2, 0), h=3.2, r=0.22, m=stone, bands=3, name="chh_p0"))
    R.append(k.pillar((3.0, 5.2, 0), h=3.2, r=0.22, m=stone, bands=3, name="chh_p1"))
    R.append(k.sphere("chh_dome", 1.6, (4.1, 5.8, 4.1), stone, seg=24, scale=(1, 1, 0.8)))
    R.append(k.cyl("chh_finial", 0.12, 1.0, (4.1, 5.8, 5.3), k.mat("gold_m", (1.0, 0.7, 0.25), 0.25, metal=1.0), seg=8, r2=0.0))
    k.tag(k.join(R, "roof"), "roof")
    # city of domes and spires below, lamplit windows
    cm = k.mat("city_m", (0.07, 0.04, 0.12), 0.6)
    k.tag(k.city_blocks((0, 70), (90, 40), n=90, h=(6, 26), m=cm, seed=4, name="city"), "city")
    for i in range(9):
        k.tag(k.spire((rnd.uniform(-70, 70), rnd.uniform(50, 120), -8), h=rnd.uniform(25, 45), r=rnd.uniform(4, 7), m=cm,
                      name=f"spire{i}"), "city")
    k.tag(k.motes((0, 60, 4), (80, 30, 12), n=500, r=(0.12, 0.3), color=(1.0, 0.7, 0.3), strength=12, seed=2, name="lamps"), "city")
    # Arjuna lunging down from the left, two-handed strike
    h = k.hero("arjuna", (-0.65, 0, 0), face=90, pose_name="lunge_strike")
    bpy.context.view_layer.update()
    sw, grip, tip = A.hold_sword(h, "R", 1.05, k.mat("blade_m", (0.95, 0.9, 0.8), 0.15, metal=1.0))
    k.tag(sw, "arjuna")
    # rival: dark kit warrior with a raised blade
    riv = k.mat("rival_m", (0.05, 0.03, 0.08), 0.35, metal=0.4)
    k.tag(k.kit("krk_kaurava_soldier", (1.25, 0.15, 0), -90, 1.0, m=riv), "rival")
    hit = Vector(tip) + (Vector((1.0, 0.0, 1.75)) - Vector(tip)) * 0.5
    rb = k.sword((0, 0, 0), 1.0, riv, name="rival_blade")
    rb.location = (1.05, 0.0, 1.25)
    rb.rotation_euler = (hit - Vector(rb.location)).to_track_quat("Z", "Y").to_euler()
    k.tag(rb, "rival")
    # impact flash, sparks, smears
    cam = Vector((0.9, -3.6, 0.45))
    k.tag(k.sphere("flash_core", 0.07, tuple(hit), k.emission("flash_m", (1.0, 0.95, 0.75), 40), seg=12), "impact")
    k.tag(k.halo(tuple(hit), 0.45, color=(1.0, 0.8, 0.4), strength=1.6, face_to=tuple(cam), rays=12, name="flash"), "impact")
    k.tag(A.embers(tuple(hit), (0.5, 0.3, 0.4), n=120, color=(1.0, 0.75, 0.3), strength=25, seed=5, streak=0.18,
                   dirn=(0.5, -0.4, 0.6)), "impact")
    k.light("POINT", tuple(hit + Vector((0, -0.3, 0))), color=(1.0, 0.8, 0.45), energy=150, size=0.1)
    for i, (r, a0, a1) in enumerate(((1.1, 150, 40), (1.3, 140, 55))):
        s = k.smear(tuple(Vector(grip) + Vector((0.1, -0.05, 0.1))), r, a0, a1, width=0.12 - 0.04 * i, color=(1.0, 0.85, 0.5),
                    strength=1.4, plane_rot=(90, 0, 0), name=f"smear{i}")
        k.tag(s, "smear")
    # purple-gold haze behind
    hz = k.glow_falloff("haze_m", (0.55, 0.25, 0.75), 1.0, 1.6)
    Hs = [k.sphere(f"haze{i}", rnd.uniform(3, 6), (rnd.uniform(-10, 10), rnd.uniform(14, 30), rnd.uniform(0, 8)), hz, seg=16,
                   scale=(2.0, 1.0, 0.8)) for i in range(8)]
    ho = k.join(Hs, "haze"); ho.visible_shadow = False
    k.tag(ho, "haze")
    # gold rim lights from behind both fighters, violet fill from the front
    k.light("SPOT", (-2.5, 4, 3.5), color=(1.0, 0.72, 0.3), energy=900, size=0.2, target=(-0.4, 0, 1.4), spot=30)
    k.light("SPOT", (3.5, 4, 3.0), color=(1.0, 0.72, 0.3), energy=700, size=0.2, target=(1.2, 0, 1.3), spot=30)
    k.light("AREA", (0, -5, 1.0), color=(0.45, 0.25, 0.8), energy=120, size=5, target=(0.3, 0, 1.3))
    k.camera(tuple(cam), (0.25, 2.0, 1.95), lens=22, roll=-14)
    k.post(mist=(20, 140, (0.25, 0.1, 0.35), 0.35), bloom=0.6, kuwahara=4, saturation=1.15, contrast=12, vignette=0.4)
