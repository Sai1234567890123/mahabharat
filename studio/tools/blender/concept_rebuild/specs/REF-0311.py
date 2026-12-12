"""REF-0311 Hoysala dark chloritic schist temple sanctum relief (9:16 vertical adaptation of REF-0311): deeply
undercut dark soapstone deity sculpture framed inside a beaded prabhavali arch, flanked by lathe-turned pilasters,
scroll-band and hamsa friezes, bathed in soft overcast daylight with rich AO crevice patina."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Hoysala Chloritic Schist Relief: Deity in Prabhavali Arch"
TARGET_CELL = (5, 1)
CHECKLIST = [
    dict(item="Deeply undercut carved deity sculpture inside arched prabhavali frame", src="start_beats / middle_beats", tags=["deity"], min=0.22, where="center"),
    dict(item="Carved dark soapstone temple wall, pilasters, and makara arch niche", src="blender_tasks", tags=["shrine_wall"], min=0.35),
    dict(item="Horizontal vine-scroll and hamsa-swan frieze plinth moldings", src="start_beats / blender_tasks", tags=["friezes"], min=0.10, where="bottom"),
    dict(item="Low-angle tight vertical framing on the carved stone panel", src="camera_angle", cam=dict(lens_min=32)),
    dict(item="Diffused overcast daylight with dark chloritic schist sheen, warm ochre AO patina, and deep shadow undercuts", src="lighting / palette", visual=True),
]
VISUAL = {4: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(311)
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.45, 0.48, 0.5), horizon=(0.74, 0.75, 0.72), ground=(0.15, 0.14, 0.12), strength=1.35)
    k.sun(azimuth=38, elevation=56, color=(0.95, 0.96, 0.94), strength=2.4, angle=35)
    schist_m = a4.schist_mat("hoysala_soapstone", dark=(0.035, 0.036, 0.04), light=(0.12, 0.118, 0.112),
                             patina=(0.34, 0.22, 0.1), rough=0.26, scale=6.0, patina_amt=0.78, ao_dist=0.3)
    taupe_m = a4.schist_mat("weathered_taupe", dark=(0.06, 0.058, 0.055), light=(0.18, 0.17, 0.15),
                            patina=(0.38, 0.26, 0.12), rough=0.34, scale=5.0, patina_amt=0.82)
    # deeply undercut stone shrine wall, niche pilasters & stepped cornice eaves
    sw = [
        k.box("wall_backing", (8.0, 1.2, 8.0), (0, 0.75, 2.5), schist_m),
        k.box("plinth_slab", (8.0, 1.8, 0.5), (0, 0.45, 0.25), taupe_m),
        k.box("eave_overhang", (6.5, 1.6, 0.35), (0, 0.25, 3.65), schist_m),
        k.pillar((-1.15, 0.1, 0.5), h=2.85, r=0.16, m=taupe_m, bands=6, name="niche_pil_l"),
        k.pillar((1.15, 0.1, 0.5), h=2.85, r=0.16, m=taupe_m, bands=6, name="niche_pil_r"),
        k.arch((-1.15, 0.05, 2.75), (1.15, 0.05, 2.75), 0.75, 0.25, taupe_m, name="makara_arch", pointed=1.0),
    ]
    for sx in (-1, 1):
        sw.append(a4.yali(k, (sx * 1.45, -0.05, 0.52), 0.52, schist_m, name=f"bracket_yali{sx}"))
    for o in sw:
        k.tag(o, "shrine_wall")
    # central carved deity relief in arched prabhavali + flanking miniature figurines
    dei = [a4.ganesha(k, (0.0, 0.08, 0.72), 1.85, schist_m, name="sanctum_deity")]
    for sx in (-1, 1):
        dei += a4.figurine(k, (sx * 0.78, 0.06, 0.74), 0.95, taupe_m, rnd, name=f"attendant{sx}")
    for o in dei:
        k.tag(o, "deity")
    # horizontal vine-scroll & hamsa-swan frieze plinth moldings
    fr = [
        a4.scroll_band(k, -2.5, 2.5, 0.02, 0.42, 0.68, taupe_m, name="plinth_scroll"),
        a4.hamsa_frieze(k, -2.5, 2.5, 0.0, 3.25, 0.72, schist_m, name="upper_hamsa"),
    ]
    for o in fr:
        k.tag(o, "friezes")
    k.camera((0.0, -3.65, 1.88), (0.0, 0.05, 2.02), lens=36, dof_target=(0.0, 0.05, 1.95), fstop=5.6)
    k.post(vignette=0.28, contrast=10, saturation=0.92)
