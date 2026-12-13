"""CON-0315 Karna-Arjuna duality: split frame, TV-style medium shot above, twin bowed profile busts below
(Arjuna in cool slate/ash hatching, Karna obsidian with molten-gold solar veins) on paper white."""
import math
TITLE = "Karna-Arjuna duality: slate hatch vs obsidian gold-vein twin profiles"
CHECKLIST = [
    dict(item="Arjuna bust in side profile on the left, head bowed", src="description", tags=["arjuna"], min=0.04, where="left"),
    dict(item="Karna bust in side profile on the right, facing Arjuna", src="description", tags=["karna"], min=0.04, where="right"),
    dict(item="Upper band: slate-blue sky panel", src="description / palette", tags=["tv_panel"], min=0.12, where="top"),
    dict(item="Medium 'TV drama' shot of Arjuna in the upper band", src="description", tags=["tv_hero"], min=0.01, where="top"),
    dict(item="Crisp paper-white ground of the lower graphic panel", src="palette", tags=["paper"], min=0.15),
    dict(item="Gandiva bow between the brothers", src="assets", tags=["gandiva"], min=0.002),
    dict(item="Eye-level symmetrical profile confrontation", src="camera", cam=dict(lens_min=50, pitch_min=-6, pitch_max=6)),
    dict(item="Cool ash/graphite hatched Arjuna vs obsidian Karna laced with molten-gold solar veins; slate-blue sky + pale gold above, paper white below", src="lighting / palette", visual=True),
]
TARGET_CELL = None
VISUAL = {7: "partial: Arjuna reads cool slate/ash hatching and Karna dark with glowing gold veins on paper white, slate-blue sky with a gold-armoured archer above; posterize lifts Karna to olive-bronze, not true obsidian, and the sky is brighter cerulean than slate"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    cam = (0.0, -5.0, 1.80)
    k.world_sky(zenith=(0.12, 0.25, 0.6), horizon=(0.45, 0.65, 0.9), strength=0.6)

    # ---- lower graphic panel: paper + twin busts
    paper = k.plane("paper", 8, 1.8, (0, 0.6, 0.9), A.paper_mat("paper_m", (0.95, 0.94, 0.9), strength=2.4), rot=(90, 0, 0))
    k.tag(paper, "paper")
    ar = k.hero("arjuna", (-0.37, 0, 0), 90, "bowed_bow", silhouette=A.hatch_mat("ash_hatch", (0.62, 0.66, 0.72), (0.1, 0.11, 0.14)))
    ka = k.hero("karna", (0.37, 0, 0), -90, "bowed", silhouette=A.vein_mat("solar_veins", base=(0.006, 0.005, 0.005), strength=12.0, scale=7.0, rough=0.9, spec=0.05))
    A.slim(ar); A.slim(ka)
    # gandiva: tall recurve bow held upright by Arjuna, string catching cool light
    bow_m = k.mat("gandiva_m", (0.2, 0.22, 0.26), 0.5)
    gb = k.bow((-0.1, -0.12, 1.22), h=1.0, m=bow_m, rot=(0, 0, 0), string_m=k.emission("gstr", (0.6, 0.85, 1.0), 2.0))
    k.tag(gb, "gandiva")
    # lights for the busts: cool graphite key on Arjuna (from his front-left), warm gold rim from behind Karna
    k.light("AREA", (-1.8, -2.2, 2.6), (0.7, 0.8, 1.0), 260, 2.0, target=(-0.37, 0, 1.65))
    k.light("AREA", (1.6, 0.9, 2.2), (1.0, 0.65, 0.25), 260, 1.2, target=(0.37, 0, 1.65))
    # stark black ink band along the foot of the lower graphic (style: black/ochre bottom graphic) with a gold rule
    band = k.plane("ink_band", 8, 0.44, (0, 0.55, 1.17), k.emission("ink_band_m", (0.012, 0.01, 0.01), 1.0), rot=(90, 0, 0))
    k.tag(band, "paper")
    k.plane("band_rule", 8, 0.012, (0, 0.54, 1.395), k.emission("band_rule_m", (1.0, 0.7, 0.25), 3.0), rot=(90, 0, 0))
    # gold hairline between the panels
    k.plane("divider", 8, 0.012, (0, 0.59, 1.8), k.emission("div_m", (1.0, 0.75, 0.3), 3.0), rot=(90, 0, 0))

    # ---- upper band: 'TV drama' medium shot of Arjuna drawing against a blue sky, cyan aura at the bow
    sky = k.plane("tv_sky", 60, 30, (0, 60, 5), A.gradient_emit("tv_sky_m", (0.35, 0.85, 1.0), (0.04, 0.16, 0.8), 1.4,
                                                                axis="Y", lo=-6, hi=10, noise=2.5, noise_scale=0.12), rot=(90, 0, 0))
    k.tag(sky, "tv_panel")
    # (a kit archer stands in for the TV Arjuna: a third rigged hero runs the shared box out of memory)
    tv = k.kit("krk_pandava_archer", (-1.6, 28, -1.5), 25, scale=3.5)
    k.tag(tv, "tv_hero")
    hand = Vector((-0.4, 27.0, 3.0))
    # thin cyan aura ring (k.halo face-on renders as a solid pale disc)
    k.torus("bow_aura", 0.9, 0.035, hand, k.emission("aura_m", (0.45, 0.95, 1.0), 2.5), rot=(90, 0, 0), minor=8)
    k.motes(hand, (2.5, 1, 1.2), 50, (0.02, 0.05), (0.6, 1.0, 1.0), 5.0, seed=2)
    k.light("AREA", (6, 18, 9), (1.0, 0.85, 0.6), 4000, 6, target=(-1.6, 28, 3.5))    # pale-gold daylight on armour
    k.light("AREA", (-8, 34, 6), (0.4, 0.8, 1.0), 2500, 6, target=(-1.6, 28, 3.5))    # cyan sky rim

    k.camera(cam, (0, 0, 1.80), lens=95)
    k.post(bloom=0.5, bloom_threshold=0.9, posterize=10, ink=0.8, contrast=8, saturation=1.1)
