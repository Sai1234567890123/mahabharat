"""REF-0238 Bhagavad Gita Vishwaroopa Darshan: colossal multi-armed dusk-blue Vishnu above tiny Kurukshetra chariot."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vishwaroopa Darshan Over Kurukshetra Chariot"
TARGET_CELL = (8, 4)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Colossal multi-armed cosmic Vishnu/Krishna towering above battlefield", src="end_beats / mahabharata_application", tags=["vishwaroopa"], min=0.08, where="center"),
    dict(item="Blazing golden divine halo behind Vishwaroopa crown", src="end_beats / palette", tags=["halo"], min=0.04, where="upper_half"),
    dict(item="Giant golden Gada mace and lotus garlands held by cosmic form", src="middle_beats", tags=["gada"], min=0.005),
    dict(item="Tiny golden Kurukshetra chariot dwarfed in lower foreground", src="start_beats / end_beats", tags=["chariot"], min=0.015, where="bottom"),
    dict(item="Fiery crimson war clouds below and purple cosmic nebula sky", src="lighting / palette", tags=["clouds"], min=0.10),
    dict(item="Monumental low-to-high 9:16 vertical scale hierarchy", src="camera_angle", cam=dict(lens_max=28, pitch_min=14)),
    dict(item="Sacred saffron-gold aura radiating into crimson war mist and purple nebula", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(238)
    k.render_setup(samples=20, style="painterly", exposure=-0.1)
    k.world_sky(zenith=(0.08, 0.03, 0.16), horizon=(0.48, 0.14, 0.16), ground=(0.14, 0.04, 0.03),
                strength=0.75, stars=2.5, star_color=(1.0, 0.88, 0.65))

    # Fiery crimson battlefield dust floor & purple cosmic nebula clouds
    k.ground(size=200, c1=(0.18, 0.04, 0.03), c2=(0.42, 0.12, 0.06), scale=0.8, rough=0.9)
    crim_cl = k.glow_falloff("war_cloud_crim", (0.95, 0.25, 0.10), 4.0, 1.5)
    purp_cl = k.glow_falloff("neb_purple", (0.48, 0.20, 0.78), 3.8, 1.5)
    for i in range(12):
        cz = rnd.uniform(0.6, 2.8) if i < 6 else rnd.uniform(6.0, 11.5)
        m = crim_cl if i < 6 else purp_cl
        c = k.sphere(f"vcloud_{i}", rnd.uniform(1.4, 2.8), (rnd.uniform(-4.5, 4.5), rnd.uniform(9.5, 13.5), cz),
                     m, seg=12, scale=(1.6, 0.7, 0.85))
        c.visible_shadow = False
        k.tag(c, "clouds")

    # Tiny Kurukshetra chariot dwarfed in lower foreground
    gold_ch = k.mat("kuru_chariot_gold", (0.86, 0.58, 0.14), rough=0.28, metal=0.9)
    ch = k.kit("krk_arjuna_chariot", (-0.8, -1.8, 0.0), face=28, scale=0.72, m=gold_ch)
    k.tag(ch, "chariot")

    # Colossal dusk-blue Vishwaroopa rising above war clouds + extra cosmic arms & lotus garland
    blue_skin = k.mat("vishnu_blue", (0.18, 0.34, 0.72), rough=0.35, emit=(0.15, 0.30, 0.75), emit_strength=0.6)
    vish = k.hero("krishna", (0.0, 7.8, 1.4), face=0, pose_name="levitate", scale=3.1, tag_name="vishwaroopa")
    vish.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    # Extra multi-armed silhouette fan + white/pink floral garland
    for side in (-1, 1):
        for ang, z_o in ((28, 4.6), (55, 5.2), (82, 5.7)):
            arm = k.cyl(f"extra_arm_{side}_{ang}", 0.18, 1.85, (side * 1.15, 7.8, z_o), blue_skin, seg=10,
                        rot=(0, side * -ang, 0))
            k.tag(arm, "vishwaroopa")
    gar_m = k.mat("garland_white_pink", (0.96, 0.84, 0.88), rough=0.6)
    for i in range(9):
        a = math.radians(-80 + i * 20)
        k.tag(k.sphere(f"vgar_{i}", 0.18, (math.sin(a) * 0.72, 7.1, 4.8 - math.cos(a) * 0.85), gar_m, seg=8), "vishwaroopa")

    # Giant golden Gada mace & blazing solar halo behind crown
    gada = k.kit("krk_gada", (2.1, 7.4, 3.2), face=0, scale=2.2, m=gold_ch)
    k.tag(gada, "gada")

    cam_pos = (0.0, -9.5, 1.4)
    vhalo = k.halo((0.0, 9.2, 6.8), 2.8, (1.0, 0.80, 0.28), strength=14.0, face_to=cam_pos, rings=3, rays=16, name="vish_halo")
    k.tag(vhalo, "halo")

    k.light("AREA", (0.0, 10.0, 6.2), color=(1.0, 0.76, 0.30), energy=9500, size=5.0, target=(0.0, 7.8, 4.8))
    k.light("AREA", (0.0, -4.0, 3.5), color=(1.0, 0.65, 0.28), energy=1200, size=5.0, target=(0.0, 7.8, 4.2))

    k.camera(cam_pos, (0.0, 8.0, 5.2), lens=22)
    k.post(mist=(14, 70, (0.38, 0.14, 0.22), 0.42), bloom=0.75, bloom_threshold=0.8, kuwahara=4, ink=0.55, contrast=10, vignette=0.28)
