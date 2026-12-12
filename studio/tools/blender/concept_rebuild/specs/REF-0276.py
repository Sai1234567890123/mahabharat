"""REF-0276 as Karna's Kavacha-Kundala radiance beat (9:16): medium-wide, slightly low, Karna in his golden armour with
spread golden armour-wings rises with outstretched arms above swirling cold teal mist, a half-sunken chariot wheel and
torn crimson war flags around him, a radial golden solar halo blazing behind his head and torso against a slate storm
sky. Painterly dark-fantasy grade. (Karna rig; primitive wings, kit-style flags; no other artist's designs.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Kavacha radiance: Karna rises over the teal mist"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in golden winged armour, arms outstretched, rising", src="start_beats / mahabharata_application", tags=["karna"], min=0.05),
    dict(item="Radial golden solar halo blazing behind his head and torso", src="start_beats / lighting / vfx_elements", tags=["halo"], min=0.04),
    dict(item="Swirling cold teal low-lying mist below him", src="start_beats / vfx_elements", tags=["mist"], min=0.08),
    dict(item="Chariot wheel half-sunk in the mist", src="start_beats", tags=["wheel"], min=0.015),
    dict(item="Fluttering red war flags", src="start_beats / palette", tags=["flags"], min=0.02),
    dict(item="Eye-level to slightly low medium-wide framing", src="camera_angle / shot_scale", cam=dict(z_max=1.8, pitch_min=0)),
    dict(item="Gold halo backlight with cool cyan mist rim; burnished gold, deep crimson and slate-teal palette", src="lighting / palette", visual=True),
    dict(item="Painterly dark-fantasy mythic illustration look", src="art_style / atmosphere", visual=True),
]
VISUAL = {
    6: "pass: blazing gold radial halo backlights Karna, a warm front key on his gold armour and crimson dhoti, cool cyan mist rim and slate-teal sky; red flags and dark wheel frame him",
    7: "partial: soft painterly kuwahara grade with dark-fantasy contrast; the gold armour-wings are lost against the halo, the flags read as flat red panels and his lifted chin hides the face",
}

CAM = (0.0, -4.6, 1.5)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent3 as a3
    import _agent5 as a5
    a5.register_poses4(k)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.07, 0.09), horizon=(0.16, 0.24, 0.26), ground=(0.04, 0.05, 0.05), strength=0.8)
    k.sun(azimuth=200, elevation=25, color=(1.0, 0.75, 0.4), strength=1.5)
    k.ground(size=300, c1=(0.05, 0.07, 0.07), c2=(0.1, 0.13, 0.12), scale=0.5, bump=0.4)
    # Karna rising with arms spread
    h = k.hero("karna", (0.0, 0.0, 0.7), face=0, pose_name="arms_spread", tag_name="karna")
    a3.no_hero_subsurf()
    hp = a2.head_pos(h)
    gold = k.mat("wing_gold", (1.0, 0.68, 0.22), rough=0.35, metal=0.4, emit=(1.0, 0.55, 0.15), emit_strength=0.5)
    wings = [a3.feather_wing(k, (hp.x + 0.12 * s, hp.y + 0.2, hp.z - 0.35), s, span=1.8, m=gold, n=11, seed=s + 2, tatter=0.15,
                             name="wing", a0=-10, a1=80) for s in (-1, 1)]
    k.tag(wings + [h.rig], "karna")
    # radial solar halo behind head and torso: concentric thin rings + spikes + soft core
    hc = Vector((hp.x, hp.y + 0.7, hp.z - 0.15))
    halo = [a5.starburst(k, "sunrays", tuple(hc), CAM, 36, 0.5, 2.6, 0.12, k.glow_falloff("ray_m", (1.0, 0.55, 0.12), 1.2, 1.4), seed=3)]
    for j, rr in enumerate((0.55, 0.85, 1.25)):
        halo.append(k.torus(f"halo{j}", rr, 0.018, tuple(hc), k.emission(f"halo_m{j}", (1.0, 0.78, 0.35), 2.2 - 0.4 * j),
                            rot=(90, 0, 0), seg=96, minor=6))
    halo.append(k.disc("halo_core", 0.9, tuple(hc + Vector((0, 0.1, 0))), k.glow_falloff("core_m", (1.0, 0.65, 0.2), 1.2, 2.2), rot=(90, 0, 0)))
    for o in halo:
        o.visible_shadow = False
    k.tag(halo, "halo")
    k.light("POINT", tuple(hc + Vector((0, 0.3, 0))), (1.0, 0.7, 0.3), 600, 0.5).visible_camera = False
    k.light("SPOT", (2.5, -3.5, 3.5), (0.5, 0.85, 0.9), 1200, 0.4, target=(0, 0, 1.6), spot=35).visible_camera = False
    k.light("SPOT", (-1.8, -3.2, 2.2), (1.0, 0.72, 0.4), 1800, 0.4, target=(0, 0, 1.9), spot=30).visible_camera = False
    # half-sunken chariot wheel and red war flags
    wood = k.mat_noise("wheel_m", (0.18, 0.1, 0.05), (0.32, 0.2, 0.1), scale=5, rough=0.8)
    wh = k.wheel((-1.4, 0.8, 0.55), r=1.1, spokes=12, m=wood, face=65, name="wheel")
    wh.rotation_euler[0] = math.radians(14)
    k.tag(wh, "wheel")
    red = k.mat("flag_m", (0.55, 0.03, 0.03), rough=0.75)
    pole_m = k.mat("pole_m", (0.12, 0.08, 0.05), rough=0.8)
    fl = []
    for i, (x, y, hh, f) in enumerate([(-2.0, 1.8, 4.2, 15), (2.1, 1.2, 3.8, -20), (2.9, 3.5, 4.6, -10)]):
        fl.append(k.cyl(f"flagpole{i}", 0.04, hh, (x, y, 0), pole_m, seg=8))
        fl.append(a1.hanging_banner(k, (x + 0.4 * (1 if x < 0 else -1), y, hh - 0.05), 0.75, 1.6, red, face=f, sway=0.9, seed=i,
                                    name=f"flag{i}"))
    k.tag(fl, "flags")
    # swirling teal mist: layered cards
    mist = []
    for i, (x, y, z, w, hh, al) in enumerate([(0, -1.6, 0.25, 9, 1.6, 0.6), (0.6, 0.4, 0.6, 12, 1.8, 0.6), (-0.8, 2.5, 0.9, 16, 2.4, 0.6),
                                               (1.2, -2.6, 0.2, 7, 0.8, 0.4), (0, 6, 1.2, 30, 3.5, 0.65)]):
        mm = a5.mist_card_mat(f"mist_m{i}", color=(0.35, 0.68, 0.7), alpha=al, strength=0.7, scale=0.12)
        mist.append(k.plane(f"mist{i}", w, hh, (x, y, z), mm, rot=(90, 0, 0)))
    k.tag(mist, "mist")
    sm = k.mat_noise("storm_m", (0.05, 0.08, 0.1), (0.14, 0.2, 0.22), scale=0.12, rough=1.0, bump=0.3)
    k.tag(a2.cloud_bank((0, 45, 18), (40, 6, 10), n=20, r=(7, 13), m=sm, seed=9, name="storm", disp=2.5), "sky")
    k.motes((0, 0.5, 2.2), (2.5, 1.0, 1.5), n=120, r=(0.008, 0.02), color=(1.0, 0.75, 0.35), strength=4.0, seed=4)
    k.camera(CAM, (0.0, 0.0, 1.95), lens=32)
    k.post(bloom=0.5, bloom_threshold=0.9, kuwahara=5, vignette=0.4, contrast=10, saturation=1.1)
