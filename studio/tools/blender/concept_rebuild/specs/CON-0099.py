"""CON-0099 EP01 Arjuna vs Karna, celestial reading: two opposing war-chariots riding storm-cloud banks above
Kurukshetra, Arjuna a bow-draw silhouette loosing an orange-gold astra that meets Karna's crimson counter-fire in a
white-gold burst. Sweeping low angle looking up; painterly storm chiaroscuro, indigo/charcoal, electric gold, crimson."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Celestial Chariots and Astra Fire in the Storm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two opposing war-chariots in the storm sky (wide epic scale)", src="original_shot_description", tags=["chariot"], min=0.04),
    dict(item="Arjuna's bow-draw silhouette", src="story_purpose", tags=["arjuna"], min=0.004),
    dict(item="Swirling dark storm clouds", src="vfx_requirements", tags=["clouds"], min=0.2),
    dict(item="Glowing fiery astra trails (gold and crimson counter-fire)", src="vfx_requirements / lighting_plan", tags=["astra"], min=0.008),
    dict(item="White-gold impact burst where the astras meet, fire embers in the air", src="style vfx_elements / required_assets",
         tags=["burst", "embers"], min=0.003),
    dict(item="Low angle tilting up at the chariots", src="camera_plan", cam=dict(z_max=3.0, pitch_min=10)),
    dict(item="High-contrast storm chiaroscuro: indigo/charcoal sky, electric orange-gold and crimson streaks", src="lighting_plan / palette",
         visual=True),
    dict(item="Apocalyptic sky-battle grandeur (painterly 2.5D)", src="vfx_requirements / atmosphere", visual=True),
]
VISUAL = {6: "pass: charcoal/indigo storm masses, white-gold burst at centre, electric gold and crimson astra arcs and an ember swarm; the clash light warms the cloud banks to sepia", 7: "partial: two war-chariots facing off on lit cloud banks with the astras meeting between them reads as a sky battle, but Arjuna's bow-draw silhouette on his near cloud is a small dark shape that barely separates from the storm, and the chariots stay small in a very wide frame"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(9)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.035, 0.07), horizon=(0.18, 0.13, 0.12), ground=(0.03, 0.025, 0.02), strength=1.0)
    k.ground(size=600, c1=(0.05, 0.04, 0.035), c2=(0.1, 0.07, 0.05), scale=0.2, bump=0.2)
    cam = Vector((0, -3, 1.6))
    # storm: charcoal/indigo masses behind and above, warm-cream lit banks under the chariots
    k.tag(A.solid_clouds((0, 70, 30), (60, 8, 16), n=26, r=(8, 15), c1=(0.05, 0.05, 0.09), c2=(0.16, 0.15, 0.2), seed=1, emit=0.25,
                         name="storm"), "clouds")
    k.tag(A.solid_clouds((0, 45, 42), (40, 6, 4), n=12, r=(6, 10), c1=(0.06, 0.06, 0.1), c2=(0.2, 0.17, 0.2), seed=4, emit=0.2,
                         name="storm_hi"), "clouds")
    for sx, seed in ((-1, 2), (1, 3)):
        k.tag(A.solid_clouds((sx * 12, 26, 8.4), (6, 1.0, 0.4), n=12, r=(1.6, 2.6), c1=(0.55, 0.42, 0.3), c2=(0.8, 0.66, 0.48),
                             seed=seed, emit=0.6, name=f"bank{sx}"), "clouds")
    # the two chariots riding the banks, facing each other
    lc = k.kit("krk_arjuna_chariot", (-12, 26, 9.6), 0, 1.8)
    rc = k.kit("krk_rank_chariot_red", (12, 26, 9.6), 180, 1.8)
    k.tag(lc, "chariot"); k.tag(rc, "chariot")
    # Arjuna at full draw on the front of his cloud bank, a dark silhouette rimmed by the astra light
    sil = k.silhouette_mat(color=(0.02, 0.018, 0.02))
    k.tag(A.solid_clouds((-5.2, 18.6, 8.7), (2.4, 0.8, 0.3), n=8, r=(1.0, 1.5), c1=(0.55, 0.42, 0.3), c2=(0.8, 0.66, 0.48),
                         seed=6, emit=0.6, name="bank_arjuna"), "clouds")
    h = k.hero("arjuna", (-5.2, 18.0, 10.0), face=0, pose_name="bow_full_draw", scale=2.6, silhouette=sil)
    import _agent1 as a1
    grip, _ = a1.drawn_bow(k, h, tag_name="arjuna")   # broadside, firing screen-right at Karna
    # astras: orange-gold from Arjuna's bow, crimson counter-fire from Karna's chariot, meeting just right of centre
    meet = Vector((2.0, 25.5, 13.5))
    ga = A.flame_ribbon(A.bezier(grip, (grip + meet) / 2 + Vector((0, 0, 1.6)), meet, n=24), 1.35, name="astra_gold")
    red = ((1.0, 0.85, 0.8, 40, 0.3), (1.0, 0.12, 0.05, 20, 0.7), (0.7, 0.0, 0.03, 8, 1.0))
    ra = A.flame_ribbon(A.bezier((9.5, 26, 11.5), (6, 25.8, 13.8), meet, n=20), 1.2, layers=red, name="astra_red")
    for o in ga + ra:
        k.tag(o, "astra")
    k.tag(k.halo(tuple(meet), 2.4, color=(1.0, 0.9, 0.65), strength=30, face_to=tuple(cam), rings=2, rays=14, name="burst"), "burst")
    k.tag(k.motes((0, 22, 11), (16, 6, 6), n=400, r=(0.04, 0.09), color=(1.0, 0.45, 0.08), strength=20, seed=5, name="embers"),
          "embers")
    # warm light from the clash and the bow, cold faint skylight
    k.light("POINT", tuple(meet + Vector((0, -2, 0))), color=(1.0, 0.7, 0.35), energy=60000, size=2)
    k.light("POINT", tuple(grip + Vector((0, -1.5, 0.5))), color=(1.0, 0.65, 0.2), energy=3000, size=0.5)
    k.light("AREA", (0, 10, 40), color=(0.45, 0.5, 0.8), energy=4000, size=30, target=(0, 26, 8))
    # tiny armies on the plain far below for scale
    k.soldier_line(-40, 40, 60, 40, kind="krk_kaurava_soldier", m=k.silhouette_mat(), seed=2)
    k.camera(tuple(cam), (0, 26, 12.5), lens=24)
    k.post(mist=(30, 120, (0.12, 0.1, 0.14), 0.4), bloom=0.8, bloom_threshold=1.0, kuwahara=6, contrast=12, saturation=1.15,
           vignette=0.35)
