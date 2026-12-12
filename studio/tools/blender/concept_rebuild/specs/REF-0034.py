"""REF-0034 Celestial Gada reveal in the temple vault (Bhima's divine gada lookdev): a robed warrior seen from behind
in a carved cavern gazes up at a colossal golden gada hanging head-down in the skylight shaft; volumetric sky rays,
drifting temple dust, floor embers. Extreme low angle up at the weapon. Burnished gold / temple umber / ivory sky."""
import math
TITLE = "Colossal golden Gada revealed in the skylit temple vault"
TARGET_CELL = (0, 1)
CHECKLIST = [
    dict(item="Colossal golden gada suspended in the skylight shaft", src="start_beats / mahabharata_application", tags=["gada"], min=0.06),
    dict(item="Robed figure seen from behind gazing up", src="start_beats", tags=["figure"], min=0.03),
    dict(item="Carved cavern walls and skylight ceiling", src="blender_tasks", tags=["cavern"], min=0.2),
    dict(item="Volumetric skylight shafts", src="lighting / vfx_elements", tags=["rays"], min=0.03),
    dict(item="Floor embers and drifting temple dust", src="start_beats / vfx_elements", tags=["embers"], min=0.002),
    dict(item="Extreme low angle looking up at the colossal weapon", src="camera_angle", cam=dict(pitch_min=25, z_max=2.0)),
    dict(item="God-rays in dark stone shaft: warm sunlit beams, deep umber shadow", src="lighting", visual=True),
    dict(item="Burnished antique gold, temple umber, bright sunlit ivory", src="palette", visual=True),
]
VISUAL = {6: "partial: warm sky shafts from the skylight onto the gada, deep umber cavern; the vault is much darker than the reel slide and the skylight opening smaller, so the target cell scores low", 7: "partial: burnished gold gada, umber rock, ember orange; ivory sky only in the small opening"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.9, 0.88, 0.8), horizon=(1.0, 0.92, 0.75), ground=(0.1, 0.07, 0.04), strength=3.0)
    rock = k.mat_noise("rock", (0.06, 0.035, 0.018), (0.22, 0.13, 0.06), scale=0.8, rough=0.9, bump=1.0)
    rnd = random.Random(2)
    C = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        R = rnd.uniform(14.5, 16)
        b = k.box(f"wall{i}", (8, 4, 40), (math.cos(a) * R, math.sin(a) * R + 2, 15), rock, rot=(0, 0, math.degrees(a) + 90))
        k.displace(b, 1.2, 2.0, seed=i)
        C.append(b)
    ceil = k.torus("ceiling", 13.0, 9.2, (0, 2, 33), rock, seg=48, minor=16)
    k.displace(ceil, 1.5, 2.5, seed=9)
    C.append(ceil)
    # carved tiers ringing the opening
    gold_dk = k.mat("carv", (0.4, 0.25, 0.1), rough=0.6, metal=0.4)
    for j in range(4):
        C.append(k.torus(f"tier{j}", 4.2 + j * 0.9, 0.25, (0, 2, 25.5 - j * 1.2), gold_dk, seg=64, minor=8))
    floor = k.plane("floor", 40, 40, (0, 2, 0), rock)
    C.append(floor)
    for c in C:
        k.tag(c, "cavern")
    # colossal gada hanging head-down from the skylight
    gold = k.mat("gold", (1.0, 0.68, 0.3), rough=0.25, metal=1.0)
    g = S.mace(k, (0, 2, 34), (0, 2, 13), gold, gold, r=3.4, name="gada")
    k.tag(g, "gada")
    for j in range(5):
        k.tag(k.torus(f"filigree{j}", 0.75 - j * 0.04, 0.12, (0, 2, 30 - j * 2.2), gold, seg=48, minor=8), "gada")
    # sky shafts + sunlight from above
    rays = k.light_rays((0, 2, 45), (0, 1, 0), n=10, length=50, spread=7, width=(0.12, 0.45), color=(1.0, 0.88, 0.65),
                        strength=0.22, seed=3)
    for r in rays:
        k.tag(r, "rays")
    k.sun(azimuth=170, elevation=82, color=(1.0, 0.9, 0.72), strength=6.0, angle=1.0)
    k.light("SPOT", (0, 2, 40), color=(1.0, 0.85, 0.6), energy=60000, size=2, target=(0, 2, 10), spot=25)
    # robed figure from behind, one arm raised toward the weapon
    kr = k.hero("arjuna", (0.2, -5.6, 0), 180, "arms_raised")
    k.tag(kr.rig, "figure")
    cape = k.mat("cape", (0.45, 0.08, 0.04), rough=0.8)
    pts = [(0.2, -5.45, 1.5), (0.25, -5.7, 1.0), (0.3, -6.05, 0.5), (0.4, -6.5, 0.05)]
    k.tag(k.ribbon("cape", pts, [0.55, 0.75, 0.95, 1.2], cape, up=(0, 0, 1)), "figure")
    k.light("AREA", (4, -10, 3), color=(1.0, 0.6, 0.3), energy=400, size=3, target=(0.2, -5.6, 1.4))
    # floor embers and temple dust
    k.tag(S.embers(k, (0, -3, 1.5), (6, 4, 1.5), n=260, color=(1.0, 0.45, 0.1), strength=25, seed=4, streak=0.25), "embers")
    k.tag(S.embers(k, (0, 2, 12), (4, 4, 12), n=200, color=(1.0, 0.9, 0.7), strength=4, seed=5, name="dust"), "dust")
    for i in range(5):
        p = (rnd.uniform(-8, 8), rnd.uniform(-4, 8), 0.0)
        k.light("POINT", (p[0], p[1], 0.4), color=(1.0, 0.4, 0.1), energy=120, size=0.3)
    k.camera((-0.6, -8.0, 1.0), (0.3, 2, 10.5), lens=20)
    k.post(mist=(5, 60, (0.9, 0.75, 0.5), 0.25), bloom=0.7, bloom_threshold=1.0, kuwahara=5, contrast=10, vignette=0.4)
