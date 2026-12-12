"""REF-0260 Indra summons Airavata (Arjuna's Indraloka thread): low monumental 9:16 view from below a cliff edge.
Indra (Krishna rig, gold-tinted, raising the vajra) stands windswept on the rim at lower right while the white
four-tusked winged Airavata (kit war elephant re-skinned, primitive tusks and feather wings) descends out of a dark
swirling storm-indigo cloud funnel above, a blue-white lightning shockwave ring on the rock where it will land.
Jagged cyan-white bolts, warm sunset peach low on the horizon. Anime cel look (posterize + ink)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indra Summons Airavata from the Vortex"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Four-tusked winged white Airavata descending out of the vortex", src="middle_beats", tags=["airavata"],
         min=0.06, where="upper_half"),
    dict(item="Indra standing on the cliff edge with his vajra", src="middle_beats / end_beats", tags=["indra"], min=0.01),
    dict(item="Dark swirling cloud funnel overhead", src="start_beats / vfx_elements", tags=["vortex"], min=0.15),
    dict(item="Jagged cyan-white lightning bolts", src="vfx_elements / lighting", tags=["lightning"], min=0.004),
    dict(item="Blue lightning shockwave ring at the landing spot", src="middle_beats / vfx_elements", tags=["shockwave"], min=0.004),
    dict(item="Low monumental angle on the cliff and vortex", src="camera_angle", cam=dict(pitch_min=10)),
    dict(item="Blue-white lightning rims against warm amber sunset glow", src="lighting", visual=True),
    dict(item="Storm indigo, slate purple, ivory white, royal gold, cyan lightning, sunset peach", src="palette", visual=True),
]
VISUAL = {
    6: "pass: cyan-white bolts and shock rings rim Airavata and Indra while a warm peach-amber sunset band glows low behind the cliff",
    7: "partial: storm indigo vortex, slate-purple cliff, ivory Airavata, cyan lightning and peach sunset match; royal gold is limited to the vajra and saddle trim",
}
# Airavata = kit war elephant re-skinned ivory (loses its gold howdah) + primitive tusks that read more like forward horns
# from this low angle; Indra = Krishna rig (no Indra rig), gold vajra and purple cape added


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(260)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.03, 0.1), horizon=(0.9, 0.5, 0.35), ground=(0.1, 0.07, 0.1), strength=0.9)
    cam = Vector((-3.0, -9.0, 2.2))
    # cliff: dense displaced rock mass, rim at z ~4
    rock = k.mat_noise("cliff", (0.12, 0.1, 0.16), (0.25, 0.21, 0.28), scale=1.5, rough=0.9, bump=0.5)
    c = k.sphere("cliff", 1.0, (0, 0, 0), rock, seg=48)
    c.data.transform(__import__("mathutils").Matrix.Diagonal((9, 6, 4.2, 1)))
    c.location = (2.0, 2.0, 0)
    k.displace(c, 0.8, 2.0, 3)
    k.tag(c, "cliff")
    top = Vector((0.6, -1.0, 3.55))
    # Indra on the rim: Krishna rig, raising the vajra, gold-tinted
    h = k.hero("krishna", tuple(top), face=-25, pose_name="stand", tag_name="indra", scale=1.4)
    arm(h, "R", (0.3, -0.2, 0.9), (0.2, -0.1, 1.0), (0.1, 0, 1.0))
    arm(h, "L", (0.6, -0.3, -0.5), (0.5, -0.6, 0.0), (0.4, -0.6, 0.1))
    h.turn("head", "X", -15)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    hr = (h.rig.matrix_world @ h.pb["hand_fk.R"].matrix).translation
    vm = k.emission("vajra", (1.0, 0.82, 0.4), 2.8)
    V = [k.cyl("vajra_shaft", 0.035, 0.45, tuple(hr + Vector((0, 0, -0.05))), vm, seg=8)]
    for zz in (-0.08, 0.42):
        V.append(k.sphere(f"vajra_end{zz}", 0.08, tuple(hr + Vector((0, 0, zz))), vm, seg=10, scale=(1, 1, 1.5)))
    k.tag(k.join(V, "vajra"), "indra")
    # cape streaming in the wind
    cape = k.mat("cape", (0.35, 0.12, 0.45), 0.7)
    k.tag(k.ribbon("cape", [tuple(top + Vector((0, 0.2, 2.0))), tuple(top + Vector((-0.5, 0.5, 1.7))),
                            tuple(top + Vector((-1.1, 0.8, 1.55))), tuple(top + Vector((-1.6, 1.0, 1.7)))],
                   [0.25, 0.35, 0.3, 0.12], cape, up=(0.3, -1, 0)), "indra")
    # shockwave ring on the rim where Airavata lands
    sm = k.emission("shock", (0.25, 0.7, 1.0), 2.8)
    S = []
    for i, r in enumerate((1.2, 2.0, 2.9)):
        S.append(k.torus(f"shock{i}", r, 0.08, (-1.6, 0.6, 3.8 + 0.05 * i), sm, seg=96, minor=6))
    k.tag(k.join(S, "shockwave"), "shockwave")
    # Airavata: kit war elephant re-skinned ivory, descending above, four tusks + feather wings + gold/purple cloth
    ivory = k.mat("ivory", (0.85, 0.85, 0.88), 0.6)
    S_ = 1.6
    org = Vector((-2.2, 3.0, 9.5))
    e = k.kit("krk_war_elephant", tuple(org), -30, S_, ivory)
    k.tag(e, "airavata")
    th = math.radians(-30)

    def L(p):
        x, y, z = p
        return org + Vector((x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th), z)) * S_

    tusk = k.mat("tusk", (0.97, 0.95, 0.88), 0.3)
    T = []
    for s in (-1, 1):
        for b0, b1 in (((0.3, -2.4, 1.5), (0.6, -3.4, 1.0)), ((0.18, -2.5, 1.65), (0.4, -3.3, 0.9))):
            base, tip = L((s * b0[0], b0[1], b0[2])), L((s * b1[0], b1[1], b1[2]))
            t = k.cyl(f"tusk{s}{b0[0]}", 0.07, (tip - base).length, (0, 0, 0), tusk, seg=8, r2=0.02)
            t.location = base
            t.rotation_euler = (tip - base).to_track_quat("Z", "Y").to_euler()
            T.append(t)
    wing = k.mat("wing", (0.95, 0.94, 0.9), 0.6)
    for s in (-1, 1):
        w = A3.feather_wing(k, (0, 0, 0), s, span=6.0, m=wing, n=12, seed=4 + s, tatter=0.1, name="awing", a0=-10, a1=80)
        w.location = L((s * 0.9, -0.6, 2.6))
        w.rotation_euler = (0, 0, th)
        T.append(w)
    gold = k.mat("caparison", (0.9, 0.65, 0.2), 0.3, metal=0.8)
    purple = k.mat("purple_cloth", (0.3, 0.08, 0.4), 0.7)
    cl = k.box("saddle_cloth", (1.6, 2.0, 0.08), tuple(L((0, -0.4, 2.55))), purple, rot=(0, 0, -30))
    cl2 = k.box("saddle_gold", (1.7, 0.2, 0.1), tuple(L((0, -0.4, 2.6))), gold, rot=(0, 0, -30))
    T += [cl, cl2]
    for o in T:
        k.tag(o, "airavata")
    # dark swirling vortex funnel: spiral cloud ribbons + storm masses
    vm1 = k.mat("vortex1", (0.08, 0.06, 0.16), 0.9, emit=(0.08, 0.06, 0.16), emit_strength=0.6)
    vm2 = k.mat("vortex2", (0.2, 0.16, 0.3), 0.9, emit=(0.2, 0.16, 0.3), emit_strength=0.6)
    vc = Vector((-2.0, 8.0, 18.0))
    P = []
    for j in range(5):
        pts, ws = [], []
        for i in range(30):
            a = j * 2 * math.pi / 5 + i * 0.28
            r = 2.0 + i * 0.6
            pts.append(tuple(vc + Vector((math.cos(a) * r, math.sin(a) * r * 0.5, -i * 0.12))))
            ws.append(1.2 + i * 0.15)
        P.append(k.ribbon(f"swirl{j}", pts, ws, vm1 if j % 2 else vm2, up=(0, 0, 1)))
    k.tag(k.join(P, "vortex_swirl"), "vortex")
    k.tag(A.solid_clouds((-2, 14, 20), (22, 4, 3), n=14, r=(4, 8), c1=(0.06, 0.05, 0.12), c2=(0.16, 0.13, 0.24), seed=2,
                         name="storm", emit=0.5), "vortex")
    # jagged lightning
    bm = k.emission("bolt", (0.35, 0.8, 1.0), 2.9)
    B = []
    for i, (p0, p1) in enumerate((((-8, 12, 18), (-6, 10, 6)), ((5, 12, 19), (3.5, 10, 8)), ((-1.5, 6, 13), (-1.6, 1.5, 4.3)),
                                  ((0.4, 2, 7.5), (1.6, 0.4, 5.6)))):
        B.append(A4.zigzag_bolt(k, p0, p1, bm, n=12, jitter=0.5 if i < 2 else 0.25, w=0.18, seed=i, name=f"bolt{i}"))
    for o in B:
        k.tag(o, "lightning")
    # light: cool blue-white lightning key from above, warm peach sunset rim low behind
    k.sun(azimuth=200, elevation=8, color=(1.0, 0.6, 0.4), strength=2.0)
    k.light("POINT", (-1.5, 2.0, 8.0), color=(0.6, 0.85, 1.0), energy=4000, size=1.0)
    k.light("POINT", (-4.0, -4.0, 5.0), color=(0.6, 0.65, 1.0), energy=1500, size=2.0)
    k.camera(tuple(cam), (-0.8, 3.0, 8.0), lens=22)
    k.post(posterize=10, ink=0.9, bloom=0.4, bloom_threshold=1.2, saturation=1.1, contrast=6, vignette=0.25)
