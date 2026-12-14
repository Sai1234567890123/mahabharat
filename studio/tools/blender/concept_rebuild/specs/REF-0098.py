"""REF-0098 Day 14 night-battle Astra beam clash: Karna's emerald astra beam meets the crimson beam of the giant
Ghatotkacha (dark silhouette, glowing crimson eyes) over a wet, wreck-strewn Kurukshetra at night. Matches the reel's
symmetrical face-off beam clash: void black lit almost only by neon green and crimson emissive VFX, razor rim light,
radial shockwave and flying crystal shards at the clash point, low Dutch-tilted angle. Original Mahabharata staging."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Night Astra Beam Clash: Karna vs Ghatotkacha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero silhouette firing an emerald beam (Karna)", src="middle_beats / mahabharata_application", tags=["karna"], min=0.02),
    dict(item="Giant rival silhouette with glowing crimson eyes (Ghatotkacha)", src="start_beats / mahabharata_application",
         tags=["ghatotkacha"], min=0.06),
    dict(item="Emerald and crimson energy beams clashing mid-frame", src="middle_beats / vfx_elements", tags=["beam_green", "beam_red"],
         min=0.01),
    dict(item="Radial shockwave + flying crystal shards at the clash", src="vfx_elements", tags=["clash"], min=0.01),
    dict(item="Dark wet battlefield with wreck silhouettes", src="blender_tasks / mahabharata_application", tags=["wrecks"], min=0.03),
    dict(item="Low Dutch combat angle", src="camera_angle", cam=dict(z_max=1.6, pitch_min=0)),
    dict(item="Pitch-black night lit almost solely by neon green and crimson emissive VFX with razor rim lights", src="lighting / palette",
         visual=True),
    dict(item="Heavy bloom/glare, high-voltage escalation", src="blender_tasks / atmosphere", visual=True),
]
VISUAL = {6: "partial: near-black night lit by the green beam, green sparks and the crimson ring/beam, green rim on Karna; the wet ground shows a red-orange smear and the top third is empty black", 7: "partial: heavy bloom and the spark storm read as escalation and the red beam now drops from the giant onto the clash, but the giant stays black on black (only his red eyes read) and the near wreck panel is lit pale"}

# a3 fix (13 Dec): giant scaled 3.6 -> 4.5 and moved right, red beam starts from his raised side (not foreshortened),
# two near wrecks, rougher ground.
# agent1 fix 2: giant recentred to (4, 10.5), red beam from his raised hand at z 6.6 and wider.
# agent1 fix (13 Dec): the near wreck at (1, 4.5) sat on the camera->giant/beam line and hid both; moved to (3, 3.4).

def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.004, 0.008), horizon=(0.07, 0.004, 0.012), ground=(0.0, 0.0, 0.0), strength=1.0, stars=0.4)
    wet = k.mat_noise("wet_ground", (0.012, 0.012, 0.014), (0.03, 0.03, 0.035), scale=0.4, rough=0.3, bump=0.3)
    gr = k.plane("battle_ground", 300, 300, (0, 0, 0), wet)
    k.tag(gr, "ground")
    dark = k.mat("night_sil", (0.012, 0.012, 0.014), rough=0.35, spec=0.6)
    rnd = random.Random(5)
    W = []
    for i, (x, y, f) in enumerate(((3.0, 3.4, 70), (-6.0, 6.5, 20), (-7, 10, 30), (6.5, 14, -50), (-2, 22, 110), (10, 6, 160), (-11, 18, -20))):
        W.append(k.kit("krk_chariot_wreck", (x, y, 0), f, 1.0, dark))
    for i in range(8):
        W.append(k.kit("krk_kaurava_soldier" if i % 2 else "krk_pandava_archer", (rnd.uniform(-14, 14), rnd.uniform(16, 34), 0),
                       rnd.uniform(0, 360), 1.0, dark))
    for w in W:
        k.tag(w, "wrecks")
    # Karna (left, nearer) and the giant Ghatotkacha (right, further), symmetrical face-off across the frame
    karna = k.hero("karna", (-2.6, 3.0, 0), face=118, pose_name="braced", scale=1.0, silhouette=dark)
    GX, GY = 4.0, 10.5
    giant = k.kit("krk_kaurava_soldier", (GX, GY, 0), -43, 4.5, dark)
    k.tag(giant, "ghatotkacha")
    eye = k.emission("eyes_red", (1.0, 0.04, 0.02), 60)
    for s in (-1, 1):
        k.tag(k.sphere(f"eye{s}", 0.09, (GX - 0.68 * 0.4 + 0.73 * 0.15 * s, GY - 0.73 * 0.4 - 0.68 * 0.15 * s, 7.5), eye, seg=8),
              "ghatotkacha")
    # beams: layered glow ribbons, green from Karna's hands, red from the giant's chest, meeting at the clash point
    clash = Vector((0.6, 6.6, 2.6))
    hl, _ = A.hand_pos(karna, "L"); hr, _ = A.hand_pos(karna, "R")
    hc = (hl + hr) / 2
    gpts = A.bezier(hc, (hc + clash) / 2 + Vector((0, 0, 0.4)), clash, n=16)
    rpts = A.bezier((3.3, 9.7, 6.6), (2.4, 8.4, 4.6), clash, n=16)
    for name, pts, cols in (("beam_green", gpts, ((0.8, 1.0, 0.85, 40, 0.3), (0.1, 1.0, 0.35, 18, 0.7), (0.0, 0.6, 0.15, 6, 1.0))),
                            ("beam_red", rpts, ((1.0, 0.85, 0.8, 40, 0.3), (1.0, 0.08, 0.05, 18, 0.7), (0.6, 0.0, 0.02, 6, 1.0)))):
        bw = 1.05 if name == "beam_red" else 0.75
        for o in A.flame_ribbon(pts, bw, layers=cols, name=name, up=(0, 0, 1)):
            k.tag(o, name)
        for o in A.flame_ribbon(pts, bw, layers=cols, name=name + "v", up=(1, 0, 0)):
            k.tag(o, name)
    # clash: white-hot core, radial shock rings, crystal shards, sparks
    k.tag(k.sphere("clash_core", 0.35, tuple(clash), k.emission("core", (1, 1, 0.95), 50), seg=16), "clash")
    camp = Vector((-3.6, 0.2, 1.1))
    tc = (camp - clash).normalized(); rt = tc.cross(Vector((0, 0, 1))).normalized(); upv = rt.cross(tc)
    star = k.glow_falloff("star_m", (0.85, 1.0, 0.85), 12, 1.0)
    rays = []
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.13
        dd = rt * math.cos(a) + upv * math.sin(a)
        rays.append(k.ribbon(f"ray{i}", [clash, clash + dd * (1.6 if i % 2 else 0.8)], [0.05, 0.0], star, up=tuple(tc)))
    ro = k.join(rays, "flare"); ro.visible_shadow = False; k.tag(ro, "clash")
    for o in k.shock_rings(tuple(clash), (0.7, 1.3), color=(1.0, 0.2, 0.15), strength=12, thick=0.025):
        o.rotation_euler = (math.radians(70), 0, math.radians(30)); k.tag(o, "clash")
    cm = k.mat("crystal", (0.3, 1.0, 0.6), rough=0.05, emit=(0.2, 1.0, 0.5), emit_strength=6)
    sh = []
    for i in range(26):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
        p = clash + d * rnd.uniform(0.6, 3.2)
        sh.append(k.cyl(f"crys{i}", rnd.uniform(0.04, 0.12), rnd.uniform(0.2, 0.5), tuple(p), cm, seg=4, r2=0.0, smooth=False,
                        rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0)))
    k.tag(k.join(sh, "crystals"), "clash")
    k.tag(A.embers(tuple(clash), (2.5, 2.0, 2.0), n=120, color=(0.4, 1.0, 0.5), strength=30, seed=3, streak=0.4,
                   dirn=(1, -0.3, 0.4), name="sparks"), "clash")
    # emissive spill so the beams rim the silhouettes and gleam on the wet ground
    k.light("POINT", tuple(clash), color=(0.6, 1.0, 0.6), energy=2500, size=0.4)
    k.light("POINT", (-1.4, 4.0, 1.8), color=(0.1, 1.0, 0.3), energy=900, size=0.3)
    k.light("POINT", (2.8, 8.9, 5.2), color=(1.0, 0.05, 0.03), energy=1600, size=0.3)
    k.light("SPOT", (6, 16, 6), color=(1.0, 0.08, 0.05), energy=3000, size=0.2, target=(-2.6, 3.0, 1.2), spot=25)
    k.light("SPOT", (7, 15, 9), color=(1.0, 0.06, 0.04), energy=6000, size=0.3, target=(GX, GY, 5.0), spot=30)
    k.light("SPOT", (-6, 1, 3), color=(0.1, 1.0, 0.35), energy=1500, size=0.2, target=(-2.6, 3.0, 1.2), spot=30)
    k.camera(tuple(camp), (1.4, 8.5, 3.4), lens=24, roll=-8)
    k.post(bloom=0.9, bloom_threshold=0.8, contrast=12, saturation=1.25, vignette=0.4, mist=(10, 40, (0.0, 0.03, 0.02), 0.4))
