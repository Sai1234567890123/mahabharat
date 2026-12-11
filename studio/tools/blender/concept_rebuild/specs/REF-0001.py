"""REF-0001 Monumental chariot statue scale (reel 9:16): a colossal tarnished-bronze four-horse chariot monument at the
Hastinapura gate, a tiny warrior standing on its platform, shot from below against a bright hazy backlit sky; ivory-gold
gate pavilion and park trees at the edges. Original Mahabharata set piece (Arjuna's ape-banner ratha), not the reel's
statue or film designs."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossal Bronze Ratha Monument at the Hastinapura Gate"
CHECKLIST = [
    dict(item="Monumental bronze multi-horse chariot statue", src="middle_beats / blender_tasks", tags=["monument"], min=0.2),
    dict(item="Tiny warrior standing atop the monument (human scale)", src="middle/end beats", tags=["warrior"], min=0.0003),
    dict(item="Stone plinth / ivory-gold gate architecture", src="start beats / mahabharata_application", tags=["plinth"], min=0.04),
    dict(item="Park foliage framing the base", src="blender_tasks", tags=["trees"], min=0.03),
    dict(item="Attendants at the base for human-to-statue scale", src="mahabharata_application", tags=["people"], min=0.001),
    dict(item="Low-angle wide looking up (wide lens)", src="camera_angle / shot_scale", cam=dict(lens_max=26, z_max=2.0, pitch_min=10)),
    dict(item="Hazy high-key backlit sky, crisp dark-bronze silhouette", src="lighting / palette", visual=True),
    dict(item="Dust haze, mythic monumental scale", src="atmosphere / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: hazy pale high-key sky behind dark bronze horses reads (preview 4); the sun glow disc was shrunk; plinth reads flat white rather than ivory-gold", 7: "partial: preview 4 made the bronze team truly colossal over tiny attendants (gate pass) but the horses sat too far forward and overhung the plinth edge, cropped at the top; moved back onto the plinth and camera pulled back after (check-only: gate pass, monument 0.21), not re-rendered; no visible dust haze"}


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.45, 0.55, 0.7), horizon=(0.98, 0.9, 0.75), ground=(0.4, 0.35, 0.28), strength=1.6,
                sun_dir=Vector((0.25, 1.0, 0.45)).normalized(), sun_color=(1.0, 0.92, 0.75), sun_glow=3.0, glow_size=0.015)
    k.sun(azimuth=170, elevation=28, color=(1.0, 0.9, 0.72), strength=4.0)                 # hazy backlight
    k.light("AREA", (0, -30, 10), color=(0.7, 0.75, 0.85), energy=1.2e4, size=30, target=(0, 20, 15))   # weak sky fill on the front
    k.ground(c1=(0.16, 0.14, 0.11), c2=(0.27, 0.24, 0.19), scale=0.35, bump=0.6)
    bronze = k.mat_noise("bronze", (0.07, 0.045, 0.025), (0.2, 0.12, 0.05), scale=5, rough=0.5, metal=0.7, bump=0.2)
    # plinth: stepped ivory stone with gold bands
    ivory = k.mat_noise("ivory", (0.55, 0.5, 0.43), (0.72, 0.68, 0.6), scale=3, rough=0.6)
    gold = k.mat("gold_trim", (0.85, 0.62, 0.22), 0.3, metal=1.0)
    P = []
    for i, (w, d, hh) in enumerate(((22, 44, 2.0), (18, 40, 2.5), (14, 36, 3.0))):
        z0 = sum(x[2] for x in ((22, 44, 2.0), (18, 40, 2.5), (14, 36, 3.0))[:i])
        P.append(k.box(f"plinth{i}", (w, d, hh), (0, 24, z0 + hh / 2), ivory))
        P.append(k.box(f"plinth_band{i}", (w + 0.1, d + 0.1, 0.25), (0, 24, z0 + hh - 0.15), gold))
    for o in P:
        k.tag(o, "plinth")
    top = 7.5
    s = 6.5
    team = k.kit("krk_horse_team", (0, 33, top), face=0, scale=s, m=bronze)
    ch = k.kit("krk_arjuna_chariot", (0, 33, top), face=0, scale=s, m=bronze)
    for o in (team, ch):
        k.tag(o, "monument")
    # tiny warrior standing on the plinth top before the hooves (human-to-statue scale)
    w = k.kit("krk_pandava_archer", (1.6, 8.0, top), face=-10, scale=1.0,
              m=k.silhouette_mat("warrior_sil", (0.04, 0.025, 0.015)))
    k.tag(w, "warrior")
    # gate pavilions either side (ivory-gold), cropped by the tall frame
    for x in (-15, 15):
        for j, y in enumerate((14, 22, 30)):
            p = k.pillar((x, y, 0), h=10, r=0.55, m=ivory, name=f"gate_p{x}_{j}")
            k.tag(p, "plinth")
    # attendants at the base for scale
    sil = k.silhouette_mat("people_sil", (0.05, 0.04, 0.035))
    k.soldier_line(-6, 6, 1.5, 7, kind="krk_pandava_archer", m=sil, seed=2, face=200, jitter=0.8, tag_name="people")
    # park trees / foliage framing the base
    bark = k.mat_noise("bark", (0.15, 0.1, 0.07), (0.25, 0.17, 0.1), scale=3)
    leaf = k.mat_noise("leaf", (0.07, 0.16, 0.05), (0.15, 0.28, 0.08), scale=6, rough=0.8)
    T = [*k.tree((-10, -1, 0), h=10, trunk_r=0.5, canopy_r=5.5, bark=bark, leaf=leaf, seed=3, name="tree_l"),
         *k.tree((10, 0, 0), h=9, trunk_r=0.45, canopy_r=5, bark=bark, leaf=leaf, seed=5, name="tree_r")]
    for o in T:
        k.tag(o, "trees")
    # dust haze: soft glowing banks low across the plaza (cheap, no volume)
    for i, (x, y, z, sx) in enumerate(((5, 52, 6.0, 30),)):
        hz = k.sphere(f"haze{i}", 1.0, (x, y, z), k.glow_falloff(f"haze_m{i}", (0.95, 0.88, 0.72), 0.35, 2.5), seg=24,
                      scale=(sx, 3, 2.5))
        hz.visible_shadow = False
    k.camera((1.5, -16.0, 1.2), (0.0, 30.0, 17.0), lens=20)
    k.post(mist=(45, 90, (0.92, 0.86, 0.74), 0.3), bloom=0.4, bloom_threshold=1.0, vignette=0.25, contrast=8)
