"""REF-0211 Ghatotkacha's colossal night form over the storm (reel 9:16, painterly chiaroscuro): from a low
over-the-shoulder angle, a tiny Karna raises a blazing golden bow toward a giant grimacing rakshasa head and shoulders
rising out of swirling charcoal-sepia war smoke, the colossus's eyes burning white; cold dark cloud shadows pierced by the
electric-gold bow light and a white-gold burst. Giant built from primitives (no rig); original design."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossus in the storm vs the tiny golden archer"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal grimacing giant rising from the clouds", src="start_beats / mahabharata_application", tags=["giant"], min=0.15),
    dict(item="Glowing white eyes", src="vfx_elements", tags=["eyes"], min=0.002),
    dict(item="Tiny hero raising a luminous golden bow", src="middle_beats", tags=["karna"], min=0.03),
    dict(item="Golden bow energy", src="vfx_elements / palette", tags=["bow"], min=0.003),
    dict(item="Swirling charcoal / sepia / cream storm clouds", src="vfx_elements / palette", tags=["clouds"], min=0.2),
    dict(item="Dramatic upward low angle", src="camera_angle", cam=dict(pitch_min=12)),
    dict(item="Chiaroscuro: cold dark cloud shadow pierced by blazing gold bowlight", src="lighting", visual=True),
    dict(item="Painterly brushwork; charcoal, sepia, cream, electric gold", src="art_style / palette", visual=True),
]
VISUAL = {}


def build(k):
    import math
    import _s1 as S
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.04, 0.045), horizon=(0.3, 0.24, 0.16), ground=(0.05, 0.04, 0.03), strength=1.0)
    k.sun(170, 20, (1.0, 0.85, 0.6), 2.5)
    skin = k.mat_noise("giant_skin", (0.03, 0.03, 0.035), (0.12, 0.1, 0.09), scale=1.5, rough=0.8, bump=0.8)
    G = [k.sphere("giant_head", 11, (0, 48, 40), skin, seg=40, scale=(1.1, 0.95, 1.3)),
         k.sphere("giant_shoulders", 30, (0, 53, 8), skin, seg=40, scale=(1.3, 0.6, 0.7)),
         k.sphere("giant_brow", 7, (0, 38.5, 45), skin, seg=24, scale=(1.5, 0.5, 0.45)),
         k.sphere("giant_jaw", 8, (0, 40, 31), skin, seg=24, scale=(1.2, 0.7, 0.6)),
         k.box("giant_mouth", (9, 2, 1.6), (0, 34.5, 33), k.mat("mouth", (0.01, 0.005, 0.005), rough=1)),
         k.cyl("tusk_l", 0.8, 4, (-3.5, 35, 31.5), k.mat("tusk", (0.8, 0.75, 0.6), rough=0.6), seg=8, r2=0.1, rot=(20, 0, 0)),
         k.cyl("tusk_r", 0.8, 4, (3.5, 35, 31.5), k.mat("tusk", (0.8, 0.75, 0.6), rough=0.6), seg=8, r2=0.1, rot=(20, 0, 0)),
         k.cyl("crown_spike", 4, 9, (0, 48, 53), skin, seg=8, r2=0.3)]
    S.tag_all(G, "giant")
    eye = k.emission("eye_white", (1.0, 0.98, 0.9), 40)
    E = [k.sphere(f"eye{s}", 1.5, (s * 4.5, 37.6, 41.5), eye, seg=16, scale=(1.3, 0.5, 0.7)) for s in (-1, 1)]
    S.tag_all(E, "eyes")
    for s in (-1, 1):
        k.sphere(f"eye_glow{s}", 3.0, (s * 4.5, 37.0, 41.5), k.glow_falloff(f"eg{s}", (1.0, 0.95, 0.8), 1.6, 1.5), seg=16)
    C = [S.flat_clouds((0, 45, 4), (45, 12, 6), n=40, r=(6, 12), c1=(0.12, 0.1, 0.08), c2=(0.6, 0.5, 0.36), seed=2, emit=0.2,
                       name="storm_clouds"),
         S.flat_clouds((0, 20, -2), (25, 8, 2), n=20, r=(3, 6), c1=(0.15, 0.12, 0.09), c2=(0.75, 0.66, 0.5), seed=5, emit=0.25,
                       name="cloud_floor")]
    S.tag_all(C, "clouds")
    ka = k.hero("karna", (0.55, 0, 0), 180, "bow_aim_up")  # off the left edge so the bow stays in frame
    hp = S.hand_pos(ka, "L")
    gm = k.emission("gold_bow", (1.0, 0.78, 0.25), 25)
    bw = k.bow(tuple(hp), h=2.1, m=gm, rot=(-35, 0, 0), name="bow")
    S.tag_all([bw] + list(bw.children_recursive), "bow")
    burst = k.sphere("bow_burst", 0.12, tuple(hp), k.glow_falloff("burst_g", (1.0, 0.85, 0.4), 12, 1.2), seg=24)
    k.light("POINT", tuple(hp), (1.0, 0.75, 0.3), 900, 0.3)
    k.light("SPOT", (0, 15, 5), (1.0, 0.8, 0.4), 90000, 1, target=(0, 42, 38), spot=40)
    S.streaks((0, 30, 20), (1.5, 25, 15), n=12, dirn=(0, 1, 0.6), length=(6, 14), width=(0.1, 0.3), color=(1.0, 0.8, 0.3),
              strength=8, seed=1, name="gold_trails")
    k.camera((1.1, -3.4, 0.7), (0, 50, 24), lens=24)
    k.post(kuwahara=6, bloom=0.6, bloom_threshold=0.85, contrast=12, saturation=1.05, vignette=0.4, tint=(1.0, 0.9, 0.75, 0.15))
