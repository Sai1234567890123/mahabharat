"""REF-0382 Split-screen Karna-vs-Arjuna thematic teaser (9:16 vertical layout): crisp white title header above,
glowing cyan-aura Arjuna drawing Gandiva in the middle twilight band, and a persistent flat 2D black-and-gold
back-to-back rival archer silhouette graphic below."""
import math

TITLE = "Karna vs Arjuna split-screen teaser: cyan Gandiva & back-to-back 2D emblem"
TARGET_CELL = (6, 5)
CHECKLIST = [
    dict(item="Crisp white title-card header band at the top", src="art_style", tags=["top_header"], min=0.14, where="top"),
    dict(item="Arjuna drawing Gandiva in the middle twilight blue band", src="middle_beats / vfx_elements", tags=["center_hero"], min=0.04, where="center"),
    dict(item="Glowing cyan divine aura around Arjuna's drawn bow", src="vfx_elements / palette", tags=["cyan_bow"], min=0.015),
    dict(item="Flat 2D black-and-ochre back-to-back twin archer silhouette emblem below", src="art_style / blender_tasks", tags=["bottom_emblem"], min=0.20, where="bottom"),
    dict(item="Eye-level symmetrical split-screen layout framing", src="camera_angle", cam=dict(lens_min=35, z_min=1.2, z_max=2.2, pitch_min=-5, pitch_max=5)),
    dict(item="Cool cerulean-cyan twilight aura in center contrasted with flat black-and-ochre 2D emblem below", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.18, 0.48), horizon=(0.18, 0.42, 0.78), ground=(0.04, 0.08, 0.16), strength=0.9)

    # Middle-band 3D backdrop: deep twilight cerulean sky & ground
    sky_mid = k.plane("mid_sky", 14.0, 12.0, (0.0, 10.0, 2.2),
                      A.gradient_emit("mid_twi", (0.14, 0.38, 0.74), (0.05, 0.14, 0.42), 1.4, axis="Y", lo=-5, hi=5),
                      rot=(90, 0, 0))
    gnd_mid = k.plane("mid_gnd", 30.0, 30.0, (0.0, 6.0, 0.0), k.mat("twi_g", (0.06, 0.10, 0.18), 0.9))
    k.tag(sky_mid, "center_hero")
    k.tag(gnd_mid, "center_hero")

    # Arjuna drawing Gandiva in the middle band (scaled slightly up to fill the center window cleanly)
    ar = k.hero("arjuna", (-0.1, 1.5, 0.75), -58, "bow_full_draw", tag_name="center_hero")
    A.slim(ar, 1)

    # Glowing cyan divine aura & drawn Gandiva bow
    cyan_em = k.emission("gandiva_cyan", (0.28, 0.92, 1.0), 14.0)
    bow = k.bow((0.55, 1.25, 2.15), h=1.65, m=cyan_em, rot=(0, 0, -58), string_m=cyan_em, draw=0.45, name="cyan_bow")
    aura = k.halo((0.55, 1.25, 2.15), 0.85, (0.28, 0.92, 1.0), 14.0, face_to=(0.0, -6.0, 1.65), rings=2, rays=12, name="bow_aura")
    k.tag(bow, "cyan_bow")
    k.tag(aura, "cyan_bow")

    k.light("POINT", (0.5, 1.0, 2.1), (0.25, 0.88, 1.0), 650, 0.4)
    k.light("AREA", (-2.0, -2.0, 3.5), (0.75, 0.88, 1.0), 420, 3.0, target=(0.0, 1.5, 1.8))

    cam = (0.0, -6.0, 1.65)
    k.camera(cam, (0.0, 2.0, 1.65), lens=45)

    # Split-screen UI overlays (9:16 portrait: hh = d*18/45, hw = hh*9/16)
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hh = d * 18.0 / 45.0
    hw = hh * 9.0 / 16.0

    def card(name, w, h, x, y, m, z_off=0.0):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d + z_off)))
        o.visible_shadow = False
        return o

    # Top crisp white header card with dark title lines
    hdr_w = k.emission("hdr_white", (0.94, 0.94, 0.94), 1.0)
    hdr_blk = k.emission("hdr_ink", (0.04, 0.04, 0.05), 0.1)
    top_objs = [
        card("top_card", 2.1 * hw, hh * 0.44, 0.0, hh * 0.78, hdr_w),
        card("top_txt1", hw * 1.35, hh * 0.04, 0.0, hh * 0.82, hdr_blk, 0.001),
        card("top_txt2", hw * 0.95, hh * 0.035, 0.0, hh * 0.73, hdr_blk, 0.001),
    ]
    for o in top_objs:
        k.tag(o, "top_header")

    # Bottom persistent 2D black-and-ochre back-to-back Karna & Arjuna silhouette graphic
    ochre_bg = k.emission("bot_ochre", (0.78, 0.58, 0.18), 1.0)
    sil_blk = k.emission("bot_sil", (0.015, 0.015, 0.018), 0.1)
    bot_objs = [
        card("bot_card", 2.1 * hw, hh * 0.62, 0.0, -hh * 0.69, ochre_bg),
        # Left & right back-to-back stylized warrior silhouettes + bows on the emblem
        card("sil_l_body", hw * 0.36, hh * 0.42, -hw * 0.24, -hh * 0.74, sil_blk, 0.001),
        card("sil_l_head", hw * 0.18, hh * 0.14, -hw * 0.22, -hh * 0.49, sil_blk, 0.001),
        card("sil_l_bow", hw * 0.05, hh * 0.48, -hw * 0.56, -hh * 0.68, sil_blk, 0.001),
        card("sil_r_body", hw * 0.36, hh * 0.42, hw * 0.24, -hh * 0.74, sil_blk, 0.001),
        card("sil_r_head", hw * 0.18, hh * 0.14, hw * 0.22, -hh * 0.49, sil_blk, 0.001),
        card("sil_r_bow", hw * 0.05, hh * 0.48, hw * 0.56, -hh * 0.68, sil_blk, 0.001),
    ]
    for o in bot_objs:
        k.tag(o, "bottom_emblem")

    k.post(bloom=0.60, bloom_threshold=0.9, posterize=10, ink=0.7, contrast=8, saturation=1.15)
