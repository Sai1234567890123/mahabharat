"""CON-0107 EP01 Arjuna vs Karna: Close-up Agneyastra VFX study on isolated forearm and upturned open palm.
Crisp graphic 3-value cel-shaded flame tongues (lemon-yellow core, vivid tangerine mid, deep crimson tips) casting
warm orange bounce light across a dark forearm and bracer against a deep navy-black void."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agneyastra Cel-Shaded Flame Study on Forearm and Palm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted dusty-brown forearm and upturned open palm with bracer", src="style / description", tags=["forearm"], min=0.06),
    dict(item="3-value stepped cel-shaded flame tongues rising from palm", src="vfx_requirements / style", tags=["flames"], min=0.05),
    dict(item="Detached floating ember specks and flame droplets", src="style vfx_elements", tags=["embers"], min=0.002),
    dict(item="Dark navy-black background framing", src="palette / style", tags=["backdrop"], min=0.15),
    dict(item="Locked static profile framed tightly on forearm and palm", src="camera_plan / style", cam=dict(lens_min=45, z_min=0.9, z_max=1.6)),
    dict(item="Self-illuminated fire casting warm orange bounce light on dark hand", src="lighting", visual=True),
    dict(item="Graphic 2D TVPaint cel-shaded 3-value flame palette: lemon yellow, tangerine, crimson", src="palette / art_style", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.016, 0.045), horizon=(0.02, 0.028, 0.07), ground=(0.01, 0.012, 0.03), strength=0.8)

    navy = k.mat("navy_void", (0.014, 0.018, 0.052), rough=0.95, spec=0.0)
    bg = k.plane("navy_bg", 12, 8, (0, 2.5, 1.2), navy, rot=(90, 0, 0))
    fl = k.plane("navy_floor", 12, 12, (0, 0, 0.0), navy)
    for o in (bg, fl):
        k.tag(o, "backdrop")

    # Sculpted forearm, golden wrist bracer, and upturned palm + 5 fingers
    skin = k.mat("forearm_skin", (0.28, 0.17, 0.12), rough=0.5, spec=0.4)
    gold = k.mat("bracer_gold", (0.72, 0.48, 0.14), rough=0.32, metal=0.85)
    P = [
        k.cyl("arm_lower", 0.085, 0.85, (-0.88, 0.0, 0.98), skin, seg=20, r2=0.058, rot=(0, 86, 0)),
        k.cyl("bracer_body", 0.072, 0.18, (-0.32, 0.0, 1.02), gold, seg=24, r2=0.065, rot=(0, 86, 0)),
        k.torus("bracer_rim1", 0.072, 0.012, (-0.32, 0.0, 1.02), gold, rot=(0, 86, 0), seg=24, minor=6),
        k.torus("bracer_rim2", 0.065, 0.012, (-0.14, 0.0, 1.03), gold, rot=(0, 86, 0), seg=24, minor=6),
        k.sphere("wrist", 0.058, (-0.06, 0.0, 1.04), skin, seg=16, scale=(1.1, 0.85, 0.72)),
        k.box("palm", (0.16, 0.12, 0.045), (0.06, 0.0, 1.045), skin, rot=(0, -6, 0)),
        k.cyl("thumb", 0.018, 0.09, (0.04, -0.06, 1.05), skin, seg=10, r2=0.013, rot=(-35, 65, -20)),
    ]
    for fi, (fy, flen, pitch) in enumerate([(-0.045, 0.10, 62), (-0.015, 0.115, 58), (0.016, 0.11, 60), (0.046, 0.09, 64)]):
        P.append(k.cyl(f"f_base{fi}", 0.014, flen * 0.55, (0.13, fy, 1.05), skin, seg=10, r2=0.012, rot=(0, pitch, 0)))
        P.append(k.cyl(f"f_tip{fi}", 0.012, flen * 0.45, (0.13 + flen * 0.48, fy, 1.075), skin, seg=10, r2=0.008, rot=(0, pitch - 22, 0)))
    arm_obj = k.join(P, "forearm_hand")
    k.tag(arm_obj, "forearm")

    # 3-value stepped cel-shaded flame tongues rising from palm
    crimson = k.emission("cel_crimson", (0.88, 0.07, 0.03), 5.5)
    tangerine = k.emission("cel_tangerine", (1.0, 0.42, 0.03), 10.5)
    lemon = k.emission("cel_lemon", (1.0, 0.94, 0.35), 20.0)

    F = []
    # Outer crimson tongues
    for i, (dx, dz, h, w) in enumerate([(-0.08, 0.02, 0.52, 0.14), (0.0, 0.03, 0.64, 0.18), (0.09, 0.02, 0.48, 0.13), (-0.14, 0.04, 0.38, 0.09)]):
        pts = [(0.06 + dx * 0.4, 0.04, 1.08), (0.06 + dx * 0.9, 0.04, 1.08 + h * 0.45),
               (0.06 + dx * 1.15 - 0.03, 0.04, 1.08 + h * 0.78), (0.06 + dx * 1.3, 0.04, 1.08 + h)]
        F.append(k.ribbon(f"f_outer{i}", pts, [w * 0.8, w, w * 0.55, 0.0], crimson, up=(0, 1, 0)))
    # Mid tangerine tongues
    for i, (dx, h, w) in enumerate([(-0.05, 0.42, 0.12), (0.01, 0.52, 0.14), (0.07, 0.36, 0.10)]):
        pts = [(0.06 + dx * 0.3, 0.01, 1.09), (0.06 + dx * 0.8, 0.01, 1.09 + h * 0.5), (0.06 + dx * 1.1, 0.01, 1.09 + h)]
        F.append(k.ribbon(f"f_mid{i}", pts, [w * 0.75, w, 0.0], tangerine, up=(0, 1, 0)))
    # Inner white-hot lemon-yellow core
    F.append(k.sphere("f_core_orb", 0.068, (0.06, -0.01, 1.16), lemon, seg=16, scale=(1.1, 0.6, 1.3)))
    F.append(k.ribbon("f_core_tongue", [(0.06, -0.015, 1.12), (0.04, -0.015, 1.28), (0.07, -0.015, 1.44)],
                      [0.09, 0.065, 0.0], lemon, up=(0, 1, 0)))
    fj = k.join(F, "flames")
    fj.visible_shadow = False
    k.tag(fj, "flames")

    # Detached floating embers & cel droplets
    emb = A.embers((0.08, 0.0, 1.48), (0.28, 0.08, 0.28), n=45, color=(1.0, 0.55, 0.08), strength=18, seed=107,
                   streak=0.05, dirn=(0.15, 0, 1), name="embers")
    k.tag(emb, "embers")

    # Self-illuminated warm bounce light + cool navy rim on forearm
    k.light("POINT", (0.07, -0.14, 1.24), color=(1.0, 0.45, 0.08), energy=95, size=0.12)
    k.light("AREA", (-0.5, -0.8, 1.5), color=(1.0, 0.6, 0.25), energy=22, size=0.4, target=(-0.2, 0.0, 1.05))
    k.light("SPOT", (-0.4, 1.4, 2.0), color=(0.22, 0.35, 0.85), energy=90, size=0.3, target=(-0.3, 0.0, 1.04), spot=45)

    k.camera((-0.12, -1.45, 1.22), (-0.12, 0.0, 1.22), lens=50)
    k.post(bloom=0.85, bloom_threshold=0.75, posterize=8, ink=0.75, contrast=12, saturation=1.15, vignette=0.25)
