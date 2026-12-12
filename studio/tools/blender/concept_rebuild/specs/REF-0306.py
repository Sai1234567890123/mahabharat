"""REF-0306 Cosmic Vishwaroopa Krishna vs. magma-fissured demon (9:16 vertical adaptation of REF-0306): over-the-shoulder
glowing-fissure magma demon silhouette on the lower foreground facing blue-skinned cosmic Krishna backed by a blazing
golden Sudarshana mandala halo and spiral galaxies in deep indigo-violet space."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Cosmic Vishwaroopa Showdown: Magma Demon vs. Haloed Krishna"
TARGET_CELL = (7, 7)
CHECKLIST = [
    dict(item="Blue-skinned cosmic Krishna with golden mukut and glowing eyes", src="start_beats / blender_tasks", tags=["krishna"], min=0.06),
    dict(item="Blazing golden Sudarshana Chakra and concentric mandala halo behind Krishna", src="middle_beats / vfx_elements", tags=["chakra"], min=0.05),
    dict(item="Over-the-shoulder glowing-fissure magma demon silhouette in foreground", src="end_beats / blender_tasks", tags=["demon"], min=0.10, where="bottom"),
    dict(item="Deep indigo-violet space nebulae, spiral galaxies, and planetary spheres", src="atmosphere / palette", tags=["cosmos"], min=0.14),
    dict(item="Heroic over-the-shoulder cosmic confrontation framing", src="camera_angle", cam=dict(lens_max=34)),
    dict(item="Cool cyan-violet nebula rim light on Krishna vs. orange magma fissures on demon and radiant solar gold halo", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.01, 0.008, 0.04), horizon=(0.04, 0.025, 0.1), ground=(0.006, 0.004, 0.02),
                strength=1.0, stars=3.5, star_color=(0.88, 0.92, 1.0))
    cam = Vector((0.35, -3.2, 1.25))
    # cosmic indigo-violet nebulae, spiral galaxies, and planetary spheres
    cos = [
        a4.spiral_galaxy(k, (-1.8, 12.0, 5.2), 3.6, cam, color=(0.45, 0.35, 1.0), core=(1.0, 0.82, 0.45), strength=3.0, name="c_gal1"),
        a4.spiral_galaxy(k, (2.2, 13.0, 2.2), 3.0, cam, color=(0.25, 0.72, 1.0), core=(1.0, 0.8, 0.42), strength=2.6, name="c_gal2"),
        k.sphere("planet_bg", 1.15, (-2.0, 10.5, 1.4), k.mat_noise("pl_m", (0.04, 0.04, 0.08), (0.12, 0.1, 0.2)), seg=24),
        k.disc("neb_v", 8.0, (0.0, 11.5, 3.6), a4.soft_glow("neb_vm", (0.32, 0.14, 0.78), 1.8, 1.7, noise=0.7), rot=(90, 0, 0)),
        k.motes((0, 4.0, 2.5), (3.5, 5.0, 3.0), n=160, r=(0.015, 0.04), color=(1.0, 0.65, 0.25), strength=10.0, seed=306),
    ]
    for o in cos:
        o.visible_shadow = False
        k.tag(o, "cosmos")
    # blue-skinned cosmic Krishna upper-left/center with glowing golden eyes
    k_pos = (-0.25, 3.2, 1.2)
    kr = k.hero("krishna", k_pos, -15, "levitate", scale=1.08, tag_name="krishna")
    face = a4.head_point(kr, 0.48)
    g_eye = k.emission("kr_gold_eye", (1.0, 0.78, 0.22), 14.0)
    for sx in (-1, 1):
        e = k.sphere(f"kr_eye{sx}", 0.015, (face.x + sx * 0.032, face.y - 0.1, face.z), g_eye, seg=8)
        e.visible_shadow = False
        k.tag(e, "krishna")
    # blazing golden Sudarshana Chakra & giant mandala halo behind Krishna
    ch = [
        a4.chakra(k, (-0.95, 3.3, 2.45), 0.78, cam, color=(1.0, 0.75, 0.2), strength=15.0, teeth=16, name="sudarshana_c"),
        k.halo((face.x, face.y + 0.45, face.z + 0.05), 1.45, color=(1.0, 0.76, 0.24), strength=9.0, face_to=cam, rings=3, rays=16, name="mandala_halo"),
    ]
    for o in ch:
        o.visible_shadow = False
        k.tag(o, "chakra")
    # over-the-shoulder glowing-fissure magma demon silhouette in lower foreground
    mag_m = a4.magma_mat(k, "demon_magma", rock=(0.01, 0.008, 0.01), lava=(1.0, 0.28, 0.04), strength=14.0, scale=2.6, width=0.06)
    eye_m = k.emission("dem_eye", (1.0, 0.32, 0.04), 16.0)
    dm = a4.titan(k, mag_m, eye_m, name="magma_demon")
    dm.scale = (0.36, 0.36, 0.36)
    dm.location = (0.72, -1.35, 0.32)
    dm.rotation_euler = (0, 0, math.radians(135))
    k.tag(dm, "demon")
    k.light("POINT", (face.x, face.y + 0.6, face.z + 0.2), color=(1.0, 0.76, 0.25), energy=950, size=0.8)
    k.light("AREA", (-2.5, 1.5, 3.2), color=(0.25, 0.72, 1.0), energy=420, size=2.5, target=k_pos)
    k.camera(tuple(cam), (-0.1, 3.2, 2.2), lens=28)
    k.post(bloom=0.75, bloom_threshold=0.9, vignette=0.35, contrast=12, saturation=1.18)
