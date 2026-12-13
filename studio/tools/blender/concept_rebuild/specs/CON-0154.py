"""CON-0154 Classical Vishvaroopa color-palette, Vaijayanti-garland, and Brahma-lotus iconography. Traditional
hand-painted Indian devotional oil/acrylic canvas: towering Vishnu sky-blue cosmic form with golden crown, Kaumodaki
gada, white/pink Vaijayanti floral garland, Brahma-lotus at navel, golden aura halo, and tiny chariot below."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Classical Devotional Vishvaroopa and Vaijayanti Garland"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering Vishnu sky-blue Vishwaroopa form with saffron pitambara and Kaumodaki gada", src="original_shot_description / lighting_plan", tags=["vishwaroopa"], min=0.10),
    dict(item="Glowing pink Brahma-lotus blooming at the cosmic navel", src="original_shot_description", tags=["lotus"], min=0.015),
    dict(item="Sweeping white and magenta-rose Vaijayanti floral garland", src="original_shot_description / style", tags=["garland"], min=0.015),
    dict(item="Tiny Arjuna chariot in lower foreground showing divine scale", src="style shot_scale / camera_angle", tags=["chariot"], min=0.025, where="left"),
    dict(item="Radiant golden divine aura halo behind Vishwaroopa chest and crown", src="style lighting", tags=["halo"], min=0.03),
    dict(item="Low-angle monumental reveal bridging earthly war mist and cosmic sky", src="camera_plan / style", cam=dict(lens_max=34, z_max=1.8, pitch_min=10)),
    dict(item="Devotional brushwork palette: Vishnu sky-blue, magenta-rose, royal purple, saffron gold, crimson mist", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "partial: sky-blue many-armed deity, saffron pitambara, royal-purple drapes, magenta lotus and gold halo over violet sky and crimson-orange mist match the palette; it reads as smooth 3D primitives under light kuwahara rather than oil brushwork, and the oversized garland beads crowd the chest and chin",
}


def build(k):
    import bpy
    from mathutils import Matrix, Vector
    import _agent2 as A
    import _agent4 as B

    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.06, 0.28), horizon=(0.76, 0.24, 0.14), ground=(0.12, 0.04, 0.06), strength=1.1,
                sun_dir=(0.0, 1.0, 0.28), sun_color=(1.0, 0.78, 0.3), sun_glow=1.0, glow_size=0.012)
    k.sun(azimuth=170, elevation=28, color=(1.0, 0.85, 0.52), strength=4.2, angle=4.0)

    k.ground(size=300, c1=(0.24, 0.08, 0.05), c2=(0.45, 0.16, 0.08), scale=0.45, rough=0.88, bump=0.4)

    cam = (0.0, -9.2, 1.3)

    # Radiant golden halo behind Vishwaroopa
    # thin rings + spokes (a face-on k.halo is a solid disc); centred on the scaled chest/crown
    for o in B.ring_halo(k, (0.2, 6.6, 9.6), cam, radii=((5.4, 0.1), (6.3, 0.06), (7.3, 0.13), (4.6, 0.05)),
                         color=(1.0, 0.78, 0.3), strength=2.2, ray_r=7.5, name="divine_aura"):
        o.visible_shadow = False
        k.tag(o, "halo")

    # Towering Vishwaroopa (sky-blue skin, saffron pitambara, royal purple drapery, Kaumodaki gada, extra arms)
    v_blue = k.mat("vishnu_sky", (0.2, 0.56, 0.88), rough=0.42, spec=0.4)
    saffron = k.mat("saffron_pitambara", (0.96, 0.68, 0.12), rough=0.45)
    purple = k.mat("royal_purple", (0.36, 0.08, 0.52), rough=0.5)
    gold = k.mat("kaumodaki_gold", (0.98, 0.76, 0.22), rough=0.22, metal=0.9)
    h = k.hero("krishna", (0.2, 4.2, 1.0), face=0, pose_name="arms_raised", scale=2.55, silhouette=v_blue, tag_name="vishwaroopa")
    VW = [
        k.cyl("pitambara", 0.92, 1.85, (0.2, 4.2, 1.15), saffron, seg=24, r2=0.7),
        k.ribbon("purple_drape", [(-0.85, 3.8, 4.2), (-1.2, 3.9, 2.8), (-0.9, 4.0, 1.4)], [0.35, 0.45, 0.28], purple, up=(0, 1, 0)),
        k.ribbon("purple_drapeR", [(1.25, 3.8, 4.2), (1.6, 3.9, 2.8), (1.3, 4.0, 1.4)], [0.35, 0.45, 0.28], purple, up=(0, 1, 0)),
        k.cyl("v_crown", 0.36, 1.15, (0.2, 4.2, 5.35), gold, seg=18, r2=0.12),
        A.mace((1.65, 3.8, 3.8), (2.15, 3.8, 1.6), gold, name="kaumodaki_gada"),
    ]
    for side in (-1, 1):
        for ang, L in [(-8, 1.5), (30, 1.6), (68, 1.7), (104, 1.5)]:
            rad = math.radians(ang)
            bx = 0.2 + side * 0.95
            VW.append(k.cyl(f"va_{side}_{ang}", 0.16, L, (bx, 4.1, 3.9), v_blue, seg=12, r2=0.11, rot=(0, side * (90 - ang), 0)))
            VW.append(k.sphere(f"vp_{side}_{ang}", 0.18, (bx + side * math.cos(rad) * L, 4.1, 3.9 + math.sin(rad) * L), gold, seg=10))
    for o in VW:
        k.tag(o, "vishwaroopa")

    # Brahma-lotus blooming at the navel
    rose = k.mat("magenta_rose", (0.94, 0.28, 0.56), rough=0.42, emit=(0.8, 0.2, 0.45), emit_strength=0.6)
    LT = [k.sphere("lotus_seat", 0.36, (0.2, 3.35, 3.25), gold, seg=16, scale=(1.0, 1.0, 0.5))]
    for i in range(8):
        a = 2 * math.pi * i / 8
        LT.append(k.sphere(f"bpetal{i}", 0.28, (0.2 + math.cos(a) * 0.45, 3.3 + math.sin(a) * 0.22, 3.2 + math.sin(a) * 0.28),
                           rose, seg=10, scale=(1.0, 0.5, 0.7)))
    lj = k.join(LT, "brahma_lotus")
    k.tag(lj, "lotus")

    # Sweeping white & magenta-rose Vaijayanti floral garland
    white_fl = k.mat("vaijayanti_white", (0.98, 0.96, 0.92), rough=0.35)
    GR = []
    for i in range(21):
        t = i / 20.0 * 2.0 - 1.0
        gx = 0.2 + t * 0.95
        gz = 4.4 - (1.0 - t * t) * 2.4
        gy = 3.5 - (1.0 - t * t) * 0.25
        GR.append(k.sphere(f"gar_{i}", 0.19, (gx, gy - 0.12, gz), white_fl if i % 2 == 0 else rose, seg=10))
    gj = k.join(GR, "vaijayanti_garland")
    k.tag(gj, "garland")

    # scale the whole deity group 2.2x about its feet so it towers ~14 m over the tiny chariot
    bpy.context.view_layer.update()
    piv = Vector((0.2, 4.2, 0.0))
    SC = Matrix.Translation(piv) @ Matrix.Scale(2.2, 4) @ Matrix.Translation(-piv)
    for o in [h.rig] + VW + [lj, gj]:
        o.matrix_world = SC @ o.matrix_world
    lc = SC @ Vector((0.2, 3.33, 3.2))  # navel lotus a bit larger so it reads at thumbnail size
    lj.matrix_world = Matrix.Translation(lc) @ Matrix.Scale(1.35, 4) @ Matrix.Translation(-lc) @ lj.matrix_world

    # Tiny Arjuna chariot in lower-left foreground
    ch = k.kit("krk_arjuna_chariot", (-3.6, 1.6, 0.0), face=35, scale=0.72)
    ar = k.kit("krk_pandava_archer", (-3.42, 1.5, 0.77), face=145, scale=0.72)
    for o in (ch, ar):
        k.tag(o, "chariot")

    # Crimson lower mist clouds
    A.solid_clouds((0.0, 6.5, 0.4), (7.5, 1.2, 0.3), n=9, r=(1.0, 1.8), c1=(0.58, 0.14, 0.08),
                   c2=(0.88, 0.32, 0.12), seed=154, emit=0.5, name="crimson_mist")

    k.light("AREA", (-1.5, -4.0, 4.0), color=(1.0, 0.88, 0.58), energy=900, size=3.5, target=(0.2, 4.0, 6.0)).visible_camera = False
    k.camera(cam, (0.0, 4.2, 6.0), lens=20)
    k.post(mist=(16, 95, (0.45, 0.18, 0.28), 0.32), bloom=0.7, kuwahara=5, contrast=10, saturation=1.18, vignette=0.22)
