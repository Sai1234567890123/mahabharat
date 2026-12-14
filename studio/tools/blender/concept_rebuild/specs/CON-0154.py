"""CON-0154 Classical Vishvaroopa color-palette, Vaijayanti-garland, and Brahma-lotus iconography. Traditional
hand-painted Indian devotional oil/acrylic canvas: towering Vishnu sky-blue cosmic form with golden crown, Kaumodaki
gada, white/pink Vaijayanti floral garland, Brahma-lotus at navel, golden aura halo, and tiny chariot below."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Classical Devotional Vishvaroopa and Vaijayanti Garland"
TARGET_CELL = None
# vishwaroopa min 0.09: the slimmer ankle-length pitambara (replacing a bell-shaped skirt) covers ~9.7 %
CHECKLIST = [
    dict(item="Towering Vishnu sky-blue Vishwaroopa form with saffron pitambara and Kaumodaki gada", src="original_shot_description / lighting_plan", tags=["vishwaroopa"], min=0.09),
    dict(item="Glowing pink Brahma-lotus blooming at the cosmic navel", src="original_shot_description", tags=["lotus"], min=0.015),
    dict(item="Sweeping white and magenta-rose Vaijayanti floral garland", src="original_shot_description / style", tags=["garland"], min=0.015),
    dict(item="Tiny Arjuna chariot in lower foreground showing divine scale", src="style shot_scale / camera_angle", tags=["chariot"], min=0.025, where="left"),
    dict(item="Radiant golden divine aura halo behind Vishwaroopa chest and crown", src="style lighting", tags=["halo"], min=0.03),
    dict(item="Low-angle monumental reveal bridging earthly war mist and cosmic sky", src="camera_plan / style", cam=dict(lens_max=34, z_max=1.8, pitch_min=10)),
    dict(item="Devotional brushwork palette: Vishnu sky-blue, magenta-rose, royal purple, saffron gold, crimson mist", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "partial: sky-blue many-armed deity in an ankle-length saffron pitambara with purple drapes, a long white/rose Vaijayanti garland, gold Kaumodaki gada and thin gold halo rings over a violet-to-crimson sky with crimson mist match the palette, and kuwahara gives a soft painted finish; but from the low camera the open magenta Brahma-lotus rides up over the deity's chin and face, the extra arms read as pale spikes, and the tiny chariot is a dark muddy blob",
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

    cam = (0.0, -8.0, 1.3)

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
    import _agent1 as a1
    bpy.context.view_layer.update()
    hd = a1.bone_pt(h, ["head"]) or Vector((0.2, 4.2, 5.4))
    shL = a1.bone_pt(h, ["upper_arm_fk.L", "upper_arm.L"]) or Vector((0.65, 4.2, 4.85))
    shR = a1.bone_pt(h, ["upper_arm_fk.R", "upper_arm.R"]) or Vector((-0.25, 4.2, 4.85))
    hipL = a1.bone_pt(h, ["thigh_fk.L", "thigh.L"]) or Vector((0.45, 4.2, 3.5))
    knL = a1.bone_pt(h, ["shin_fk.L", "shin.L"]) or Vector((0.45, 4.2, 2.3))
    ank = a1.bone_pt(h, ["foot_fk.L", "foot.L"]) or Vector((0.55, 4.3, 1.22))
    cx, cy = hd.x, hd.y
    front = cy - 0.42                       # just in front of the chest / belly
    hip_z, knee_z = hipL.z, knL.z
    sh_z = (shL.z + shR.z) / 2
    sw = abs(shL.x - shR.x) / 2
    VW = [
        # ankle-length saffron pitambara (as in the devotional paintings), flared hem, gold sash knot
        k.cyl("pitambara", 0.6, hip_z - ank.z + 0.05, (cx, cy, ank.z + 0.05), saffron, seg=28, r2=0.44),
        k.torus("pitambara_sash", 0.46, 0.06, (cx, cy, hip_z + 0.05), gold, seg=32, minor=8),
        k.ribbon("purple_drape", [(cx - sw - 0.15, cy - 0.05, sh_z), (cx - sw - 0.45, cy, sh_z - 1.4), (cx - sw - 0.3, cy + 0.05, ank.z + 0.3)],
                 [0.4, 0.55, 0.3], purple, up=(0, 1, 0)),
        k.ribbon("purple_drapeR", [(cx + sw + 0.15, cy - 0.05, sh_z), (cx + sw + 0.45, cy, sh_z - 1.4), (cx + sw + 0.3, cy + 0.05, ank.z + 0.3)],
                 [0.4, 0.55, 0.3], purple, up=(0, 1, 0)),
        k.cyl("v_crown", 0.27, 0.85, (cx, cy, hd.z + 0.18), gold, seg=18, r2=0.09),
        A.mace((cx + sw + 1.2, cy - 0.3, sh_z - 0.6), (cx + sw + 1.6, cy - 0.3, knee_z - 0.6), gold, name="kaumodaki_gada"),
    ]
    for side in (-1, 1):                     # four extra arms per side fanned from the shoulders, gold-cuffed hands
        bx = cx + side * (sw - 0.05)
        for ang, L in [(-25, 1.4), (5, 1.5), (35, 1.55), (65, 1.45)]:
            rad = math.radians(ang)
            VW.append(k.cyl(f"va_{side}_{ang}", 0.16, L, (bx, cy + 0.12, sh_z - 0.1), v_blue, seg=12, r2=0.11, rot=(0, side * (90 - ang), 0)))
            px, pz = bx + side * math.cos(rad) * L, sh_z - 0.1 + math.sin(rad) * L
            VW.append(k.torus(f"vc_{side}_{ang}", 0.1, 0.035, (px - side * 0.12 * math.cos(rad), cy + 0.12, pz - 0.12 * math.sin(rad)),
                              gold, seg=16, minor=6, rot=(0, side * (90 - ang), 0)))
            VW.append(k.sphere(f"vp_{side}_{ang}", 0.12, (px, cy + 0.12, pz), v_blue, seg=10))
    for o in VW:
        k.tag(o, "vishwaroopa")

    # Brahma-lotus blooming at the navel with a tiny four-headed gold Brahma seated in it
    rose = k.mat("magenta_rose", (0.94, 0.28, 0.56), rough=0.42, emit=(0.8, 0.2, 0.45), emit_strength=1.0)
    nz = hip_z + 0.2
    # open lotus facing down toward the low camera, set close to the belly so it does not ride up over the face
    tilt = Vector((0, -1.0, -0.55)).normalized()
    q = tilt.to_track_quat("Z", "Y")
    lc0 = Vector((cx, cy - 0.5, nz))
    LT = [k.sphere("lotus_seat", 0.13, tuple(lc0), gold, seg=16)]
    for ring, (rad, n_p, sz) in enumerate([(0.3, 12, (0.16, 0.08, 0.05)), (0.18, 8, (0.12, 0.07, 0.05))]):
        for i in range(n_p):
            a_ = 2 * math.pi * (i + 0.5 * ring) / n_p
            off = q @ Vector((math.cos(a_) * rad, math.sin(a_) * rad, 0.03 * ring))
            pe = k.sphere(f"bpetal{ring}_{i}", 1.0, tuple(lc0 + off), rose, seg=10, scale=sz)
            pe.rotation_mode = "QUATERNION"
            from mathutils import Quaternion
            pe.rotation_quaternion = q @ Quaternion((0, 0, 1), a_)
            LT.append(pe)
    for j in range(4):
        a_ = math.pi / 2 * j
        LT.append(k.sphere(f"brahma_head{j}", 0.04, tuple(lc0 + q @ Vector((0.03 * math.cos(a_), 0.03 * math.sin(a_), 0.1))), gold, seg=8))
    lj = k.join(LT, "brahma_lotus")
    k.tag(lj, "lotus")

    # Vaijayanti garland: knee-length U of small alternating white and rose blossoms from the shoulders
    white_fl = k.mat("vaijayanti_white", (0.98, 0.96, 0.92), rough=0.35)
    GR = []
    n = 55
    for i in range(n):
        t = i / (n - 1) * 2.0 - 1.0
        gx = cx + t * (sw * 0.85)
        gz = sh_z - 0.05 - (1.0 - t * t) * (sh_z - knee_z + 0.25)
        if gz < hip_z:                       # follow the flared pitambara surface
            rz = 0.44 + (0.6 - 0.44) * (hip_z - gz) / max(0.1, hip_z - ank.z)
        else:
            rz = 0.4
        GR.append(k.sphere(f"gar_{i}", 0.15, (gx, cy - rz - 0.12, gz), white_fl if i % 3 else rose, seg=10))
    gj = k.join(GR, "vaijayanti_garland")
    k.tag(gj, "garland")

    # scale the whole deity group 2.2x about its feet so it towers ~14 m over the tiny chariot
    bpy.context.view_layer.update()
    piv = Vector((0.2, 4.2, 0.0))
    SC = Matrix.Translation(piv) @ Matrix.Scale(2.2, 4) @ Matrix.Translation(-piv)
    for o in [h.rig] + VW + [lj, gj]:
        o.matrix_world = SC @ o.matrix_world
    lc = SC @ lc0  # navel lotus a bit larger so it reads at thumbnail size
    lj.matrix_world = Matrix.Translation(lc) @ Matrix.Scale(1.7, 4) @ Matrix.Translation(-lc) @ lj.matrix_world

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
    k.post(mist=(16, 95, (0.45, 0.18, 0.28), 0.32), bloom=0.6, kuwahara=8, contrast=10, saturation=1.18, vignette=0.22)
