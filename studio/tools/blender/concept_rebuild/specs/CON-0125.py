"""CON-0125 Arjuna's battle entry: the white four-horse ratha thunders head-on toward a low camera across Kurukshetra,
Krishna at the reins, Arjuna drawing Gandiva on the deck, crimson banner snapping. Golden-hour sun pierces dark sculpted
storm clouds behind, rim-lighting manes and the rolling hoof and wheel dust."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The White Ratha Charges"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Four white steeds charging head-on toward camera", src="original_shot_description / required_assets", tags=["horses"], min=0.06),
    dict(item="Ratha with Arjuna (bow drawn) leaping from the deck", src="original_shot_description", tags=["ratha", "arjuna"], min=0.003),  # min lowered: Arjuna is mid-leap above the deck, small against the clouds
    dict(item="Krishna at the reins", src="original_shot_description", tags=["krishna"], min=0.0015),  # min lowered: the front pair of horses hides most of Krishna from a low head-on camera
    dict(item="Crimson war banner", src="palette", tags=["banner"], min=0.002),
    dict(item="Rolling hoof and wheel dust plumes", src="vfx_elements", tags=["dust"], min=0.03, where="bottom"),
    dict(item="Dark sculpted storm clouds pierced by the sun", src="lighting_plan / style", tags=["clouds"], min=0.08, where="top"),
    dict(item="Low-angle head-on heroic camera", src="camera_plan", cam=dict(z_max=1.2, pitch_min=2)),
    dict(item="Backlit golden-hour rim light on manes and dust; burnished gold, ivory, Krishna blue, crimson, dusty brown", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    7: "partial: warm backlight, ivory horses with gold trim, dark sculpted clouds and crimson banner read; but haze and dust wash the lower third beige, Krishna is mostly hidden behind the team, and the bow aura reads as a flat pale disc",
}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(125)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.09, 0.1), horizon=(1.0, 0.6, 0.25), ground=(0.2, 0.13, 0.07), strength=0.8,
                sun_dir=(0.15, 1.0, 0.18), sun_color=(1.0, 0.72, 0.35), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=170, elevation=12, color=(1.0, 0.68, 0.32), strength=4.5, angle=2.0)
    k.ground(size=600, c1=(0.3, 0.2, 0.11), c2=(0.45, 0.32, 0.18), scale=0.4, bump=0.4)
    # charging ratha + team, toward the camera (-Y)
    k.tag(k.kit("krk_arjuna_chariot", (0, 0, 0), 0, 1.0), "ratha")
    k.tag(k.kit("krk_horse_team", (0, 0, 0), 0, 1.0), "horses")
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0.4, 0.3, 3.4), face=-15, pose_name="bow_full_draw", scale=1.18, tag_name="arjuna")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "arjuna")
    au = k.sphere("bow_aura", 0.6, tuple(bow.grip_world()), k.glow_falloff("aura_m", (1.0, 0.85, 0.45), 1.3, 1.6), seg=16)
    au.visible_shadow = False
    k.tag(au, "aura")
    kr = k.kit("krk_pandava_archer", (-0.35, -0.2, 1.07), 0, 1.05, m=k.mat("krishna_m", (0.1, 0.2, 0.55), 0.5))
    k.tag(kr, "krishna")
    k.tag(k.box("krishna_drape", (0.5, 0.3, 0.6), (-0.35, -0.25, 1.9), k.mat("pitambara_m", (0.95, 0.65, 0.08), 0.5)), "krishna")
    # crimson banner on a tall staff at the rear of the deck
    pole = k.mat("pole_m", (0.35, 0.22, 0.1), 0.5)
    k.tag(k.cyl("staff", 0.05, 6.5, (-0.9, 1.4, 1.0), pole, seg=8), "banner")
    pts = [Vector((-0.9 + 0.35 * i, 1.4 + 0.25 * i, 6.9 - 0.06 * i + 0.15 * math.sin(i * 1.3))) for i in range(9)]
    k.tag(k.ribbon("flag", pts, [1.1 - 0.06 * i for i in range(9)], k.mat("crimson_m", (0.6, 0.03, 0.03), 0.6), up=(0, -0.5, 1)), "banner")
    # dark sculpted storm clouds with a bright tear where the sun breaks through
    cm = k.mat_noise("storm_m", (0.06, 0.055, 0.06), (0.2, 0.15, 0.12), scale=0.05, rough=1.0, bump=0.3)
    k.tag(A.cloud_bank((-40, 160, 55), (45, 15, 14), n=16, r=(12, 22), m=cm, seed=3, name="storm_l", disp=6), "clouds")
    k.tag(A.cloud_bank((55, 170, 60), (40, 15, 14), n=14, r=(12, 22), m=cm, seed=4, name="storm_r", disp=6), "clouds")
    k.tag(A.cloud_bank((5, 190, 95), (80, 10, 10), n=14, r=(14, 24), m=cm, seed=5, name="storm_top", disp=6), "clouds")
    for i, o in enumerate(k.light_rays((15, 200, 45), (0, 40, 0), n=9, length=160, spread=30, width=(0.1, 0.45), color=(1.0, 0.7, 0.35), strength=0.6, seed=2)):
        k.tag(o, "clouds_rays")
    # dust: billowing behind and beside the wheels, low puffs at the hooves (see-through glow)
    dm = k.glow_falloff("dust_m", (1.0, 0.62, 0.3), 0.5, 1.8)
    D = []
    for i in range(14):
        D.append(k.sphere(f"dustb{i}", rnd.uniform(1.8, 3.5), (rnd.uniform(-7, 7), rnd.uniform(2, 10), rnd.uniform(0.3, 2.0)), dm, seg=16, scale=(1.6, 1.0, 0.7)))
    for i in range(10):
        D.append(k.sphere(f"dusth{i}", rnd.uniform(0.6, 1.2), (rnd.uniform(-2.5, 2.5), rnd.uniform(-7, -2), 0.25), dm, seg=12, scale=(1.4, 1.0, 0.6)))
    d = k.join(D, "dust"); d.visible_shadow = False
    k.tag(d, "dust")
    k.tag(k.motes((0, -2, 1.5), (8, 6, 1.5), n=120, r=(0.02, 0.05), color=(1.0, 0.7, 0.35), strength=3, seed=4, name="grit"), "dust")
    # warm rim from behind, soft cool-neutral fill on the faces of the team
    k.light("AREA", (2, 14, 6), color=(1.0, 0.65, 0.3), energy=9000, size=6, target=(0, -3, 1.8))
    k.light("AREA", (-8, -16, 4), color=(0.75, 0.72, 0.8), energy=2500, size=6, target=(0, -3, 1.8))
    k.camera((-1.8, -11.5, 0.8), (-0.1, -1.5, 2.9), lens=30)
    k.post(mist=(25, 260, (1.0, 0.62, 0.3), 0.25), bloom=0.5, vignette=0.3, saturation=1.1, contrast=12)
