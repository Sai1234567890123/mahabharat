"""REF-0332 end beat as a Mahabharata frame (9:16): an astra kill at Kurukshetra (night-day of Alambusha /
Ghatotkacha's war). Low-angle over Arjuna's shoulder (rig at full draw): his glowing golden arrow beam strikes a towering
rakshasa in the chest; a radiant starburst spreads molten fracture veins across the obsidian giant as golden fire pillars
shoot up around him. Dusty bronze golden-hour battlefield, massed armies in the haze."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra kill: golden arrow shatters the rakshasa"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full draw in the foreground", src="end_beats / mahabharata_application", tags=["arjuna"], min=0.03),
    dict(item="Towering rakshasa laced with glowing molten fracture veins", src="end_beats / vfx_elements / blender_tasks", tags=["giant"], min=0.08),
    dict(item="Golden arrow beam trail into his chest", src="end_beats / vfx_elements", tags=["beam"], min=0.003),
    dict(item="Radiant chest-impact starburst", src="end_beats / vfx_elements", tags=["burst"], min=0.005),
    dict(item="Upward-shooting golden fire pillars", src="end_beats / vfx_elements", tags=["fire"], min=0.01),
    dict(item="Massed armies on a dusty plain", src="middle_beats / atmosphere", tags=["army"], min=0.004),
    dict(item="Explosive low-angle finale framing", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Dusty bronze/sepia golden-hour haze with blazing molten gold-orange energy; charcoal giant", src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {7: "partial: dusty bronze golden-hour haze, blazing gold-orange fire pillars and a charcoal giant split by molten veins read strongly; the vein cells are coarse (reads more crazed than cracked), the arrow beam is mostly swallowed by the chest burst glow, and Arjuna's bow is thin from behind; the giant is a primitive rakshasa bust (no rig)"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    import _agent5 as A5
    rnd = random.Random(332)
    GOLD, ORNG = (1.0, 0.7, 0.22), (1.0, 0.42, 0.08)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.17, 0.12), horizon=(0.75, 0.5, 0.26), ground=(0.12, 0.09, 0.06), strength=1.0,
                sun_dir=(-0.4, 1, 0.15), sun_color=(1.0, 0.7, 0.35), sun_glow=1.5, glow_size=0.01)
    k.sun(azimuth=160, elevation=14, color=(1.0, 0.72, 0.4), strength=3.0)
    k.tag(k.ground(c1=(0.2, 0.14, 0.08), c2=(0.36, 0.26, 0.15), scale=0.4, bump=0.6), "ground")

    s = 4.5
    G = Vector((3.0, 22.0, 0.0))
    g = A.rakshasa(k, tuple(G), s=s, face=8, name="giant", reach=(-0.9, -1.4, 0.6))
    vein = A5.vein_mat("giant_veins", base=(0.03, 0.025, 0.022), gold=(1.0, 0.5, 0.1), strength=10.0, scale=2.2, width=0.018)
    for sl in g.material_slots:
        if sl.material and sl.material.name.startswith("giant_skin"):
            sl.material = vein
    k.tag(g, "giant")
    for sx in (-1, 1):          # legs under the hunched body
        k.tag(k.cyl(f"giant_leg{sx}", 0.75 * s * 0.6, 1.0 * s, (G.x + sx * 0.9 * s, G.y + 0.6 * s, 0), vein, r2=0.55 * s * 0.6), "giant")
    chest = G + Vector((0.1 * s, -0.8 * s, 1.35 * s))
    k.light("POINT", tuple(chest + Vector((0, -2.5, 0))), color=GOLD, energy=8000, size=1.0)

    h = k.hero("arjuna", (-0.8, 0, 0), face=80, pose_name="bow_full_draw", tag_name="arjuna")
    lh, _sp = A.drawn_bow(k, h)
    print("REF-0332 arrow dir", tuple(round(c, 2) for c in (lh - _sp).normalized()))
    k.light("SPOT", (-3, 2.5, 3), color=(1.0, 0.8, 0.5), energy=400, size=0.4, target=(-0.8, 0, 1.3), spot=30)
    bm = k.emission("beam_gold", (1.0, 0.85, 0.5), 10.0)
    d = chest - lh
    b = k.cyl("beam", 0.12, d.length, (0, 0, 0), bm, seg=10)
    b.location = lh; b.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(b, "beam")
    bg = k.cyl("beam_glow", 0.6, d.length, (0, 0, 0), k.glow_falloff("beam_glow_m", GOLD, 1.3, 2.0), seg=12, r2=0.15)
    bg.location = lh; bg.rotation_euler = b.rotation_euler; bg.visible_shadow = False
    k.tag(bg, "beam_glow")
    # chest starburst: hot core + radiating spikes
    k.tag(k.sphere("burst_core", 1.4, tuple(chest), k.emission("burst_core_m", (1.0, 0.92, 0.7), 12.0), seg=16), "burst")
    sm = k.emission("burst_spike", GOLD, 8.0)
    for j in range(16):
        a = j * 2 * math.pi / 16 + rnd.uniform(-0.1, 0.1)
        L = rnd.uniform(2.5, 6.0)
        p1 = chest + Vector((math.cos(a) * L, -0.3, math.sin(a) * L))
        k.tag(k.ribbon(f"spike{j}", [tuple(chest), tuple(chest.lerp(p1, 0.4)), tuple(p1)], [0.6, 0.3, 0.0], sm, up=(0, 1, 0)), "burst")
    # fire pillars
    fm = k.emission("fire_m", ORNG, 6.0)
    for j in range(7):
        x = G.x + rnd.uniform(-11, 11)
        y = G.y + rnd.uniform(-2, 8)
        hh = rnd.uniform(18, 40)
        k.tag(k.cyl(f"fire{j}", rnd.uniform(0.5, 1.1), hh, (x, y, 0), fm, seg=12, r2=0.05), "fire")
        fg = k.cyl(f"fire_glow{j}", 2.4, hh * 0.8, (x, y, 0), k.glow_falloff(f"fire_g{j}", ORNG, 1.2, 2.0), seg=14, r2=0.3)
        fg.visible_shadow = False
        k.tag(fg, "fire_glow")
    k.tag(A.cracks(k, tuple(G - Vector((0, 4, 0))), n=12, r=14, m=k.emission("crack_m", ORNG, 5.0), z=0.02, seed=3, width=0.12), "cracks")
    sil = k.silhouette_mat("army_sil", (0.08, 0.055, 0.035))
    k.soldier_line(-30, 30, 34, 50, kind="krk_kaurava_soldier", m=sil, seed=2, face=180, tag_name="army")
    k.soldier_line(-25, 18, 9, 30, kind="krk_pandava_archer", m=sil, seed=5, face=0, tag_name="army")
    k.tag(k.motes((0, 12, 4), (16, 12, 5), n=300, r=(0.02, 0.06), color=(1.0, 0.75, 0.4), strength=2.5, seed=6, name="ash"), "ash")
    k.camera((-2.4, -3.4, 0.7), (1.6, 22, 7.0), lens=24)
    k.post(mist=(12, 70, (0.7, 0.5, 0.3), 0.45), bloom=0.6, bloom_threshold=1.0, vignette=0.35, saturation=1.05, contrast=12, grain=0.03)
