"""CON-0031 Vajra vs Agneyastra colour duel, 2D anime cel look: wide lateral 35 mm clash on the night battlefield.
Karna on the left raises a blazing amber Agneyastra fireball; Arjuna on the right looses a jagged cyan lightning
arrow; the two meet in a white-hot starburst mid-frame, dark dust between them, navy-black sky."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vajra vs. Agneyastra Color Duel"
CHECKLIST = [
    dict(item="Fire-astra wielder raising the amber fireball, left", src="description", tags=["karna"], min=0.02, where="left"),
    dict(item="Glowing amber fireball raised on the left", src="description / assets", tags=["fireball"], min=0.01, where="left"),
    dict(item="Archer loosing the lightning arrow, right", src="description", tags=["arjuna"], min=0.01, where="right"),
    dict(item="Jagged cyan lightning beam", src="description / assets", tags=["lightning"], min=0.008),
    dict(item="Dark dust battlefield between them", src="lighting", tags=["ground"], min=0.15),
    dict(item="Wide lateral 35 mm framing", src="camera", cam=dict(lens_max=36, lens_min=30)),
    dict(item="Frame split warm left / cyan right over navy-black dark", src="description / lighting / palette", visual=True),
    dict(item="Anime cel look: dark lineart, additive glow", src="style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: warm amber fireball and ember rain own the left, a hot cyan bolt the right, white-hot clash centre over a navy-black night", 7: "partial: posterized cel bands and dark ink edges read as anime, but the bolt and fire glows band into rainbow-ish posterize rings and Arjuna is a kit archer (only Karna is rigged); dust is dark mounds, not airborne dust"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.006, 0.025), horizon=(0.02, 0.035, 0.1), ground=(0.01, 0.01, 0.03), strength=0.8, stars=0.4)
    k.sun(azimuth=0, elevation=35, color=(0.35, 0.45, 1.0), strength=0.5)
    k.tag(k.ground(c1=(0.03, 0.03, 0.05), c2=(0.08, 0.065, 0.08), scale=0.3, bump=0.3), "ground")
    h = k.hero("karna", (-2.8, 0.8, 0), face=80, pose_name="arms_raised", tag_name="karna")
    orb_c = Vector((-2.6, 0.8, 3.0))
    orb = [k.sphere("fire_core", 0.55, tuple(orb_c), k.emission("fire_m", (1.0, 0.5, 0.1), 12), seg=24)]
    orb += A.embers(k, tuple(orb_c), (0.5, 0.5, 0.6), n=40, color=(1.0, 0.45, 0.08), strength=10, seed=7, name="flames",
                    length=(0.4, 0.9), width=(0.06, 0.12)),
    for o in orb:
        o.visible_shadow = False
        k.tag(o, "fireball")
    k.light("POINT", tuple(orb_c), color=(1.0, 0.5, 0.15), energy=4000, size=0.8)
    A.embers(k, tuple(orb_c), (1.2, 1, 1.2), n=50, color=(1.0, 0.55, 0.15), strength=12, seed=3)
    sil = k.silhouette_mat("arjuna_sil", (0.01, 0.015, 0.03))
    arj = k.kit("krk_pandava_archer", (3.4, 2.0, 0), face=-90)
    k.tag(arj, "arjuna")
    hand = Vector((2.9, 2.0, 1.45))
    clash = Vector((-0.6, 2.0, 2.4))
    cyan = k.emission("bolt_cyan", (0.35, 0.9, 1.0), 25)
    for o in (A.bolt(k, hand, clash, cyan, width=0.3, jag=0.05, segs=18, seed=1, branches=4, name="vajra"),
              A.bolt(k, hand, clash, cyan, width=0.1, jag=0.09, segs=14, seed=5, branches=2, name="vajra2")):
        k.tag(o, "lightning")
    k.light("POINT", tuple(hand + Vector((-0.4, -0.3, 0.3))), color=(0.35, 0.85, 1.0), energy=800, size=0.3)
    # stream of fire from orb to the clash
    fire = k.emission("fire_stream", (1.0, 0.5, 0.12), 18)
    k.tag(k.ribbon("fire_stream", [orb_c, orb_c.lerp(clash, 0.5) + Vector((0, 0, 0.5)), clash], [0.5, 0.35, 0.1], fire,
                   up=(0, 1, 0)), "fireball")
    cam = Vector((0.0, -6.0, 1.2))
    k.halo(tuple(clash), 0.45, color=(1.0, 0.95, 0.85), strength=8, face_to=tuple(cam), rings=1, rays=18, name="starburst")
    k.light("POINT", tuple(clash), color=(1.0, 0.9, 0.8), energy=1500, size=0.4)
    dm = k.mat("dust_m", (0.02, 0.02, 0.035), 0.95)
    import random
    rnd = random.Random(4)
    for i in range(14):
        b = k.sphere(f"dust{i}", rnd.uniform(0.8, 1.8), (rnd.uniform(-9, 9), rnd.uniform(5, 10), 0), dm, seg=14,
                     scale=(1.6, 1, 0.5))
        k.tag(b, "ground")
    k.camera(tuple(cam), (0.0, 2.0, 1.7), lens=35)
    k.post(bloom=0.25, bloom_threshold=2.0, posterize=11, ink=0.9, vignette=0.35, saturation=1.2)
