"""REF-0004 Spinning uttariya silk slash (reel 9:16, anime sakuga): on a ridge at Kurukshetra under a blood-red dusk,
Arjuna spins mid-slash between two Kaurava swordsmen, his silk uttariya trailing white-cyan spirals around him and a
crimson blade arc cutting the frame. Original Mahabharata beat matching the reel's red-sky silhouette clash, cyan arcs
and ribbon vortex (no anime characters, outfits or designs)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arjuna's Uttariya Slash Vortex under a Red Sky"
CHECKLIST = [
    dict(item="Warrior spinning mid-slash at frame centre", src="observable F1 / start beats", tags=["arjuna"], min=0.04),
    dict(item="Silk uttariya ribbons spiralling around him (ribbon vortex)", src="observable / animation", tags=["ribbons"], min=0.02),
    dict(item="Crimson blade smear arc", src="palette / vfx", tags=["crimson_arc"], min=0.006),
    dict(item="Cyan clash arcs", src="start beats / lighting", tags=["cyan_arcs"], min=0.004),
    dict(item="Opponent silhouettes in the clash", src="start beats", tags=["foes"], min=0.02),
    dict(item="Oblique close follow (35 mm, near eye level)", src="mahabharata_application 2", cam=dict(lens_min=28, lens_max=42, z_max=2.2)),
    dict(item="Crimson & black red-sky silhouette palette with cyan/white accents", src="palette / lighting", visual=True),
    dict(item="Kinetic sakuga energy: smears, speed, high-contrast rim light", src="animation_style / atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: crimson sky and black foe silhouettes with white-cyan silk and arcs read; sky posterizes into broad red/orange bands and the ground shows odd pale patches, Arjuna is lit (not a silhouette)", 7: "pass: ribbon vortex, big crimson smear and cyan clash arcs around a spinning swordsman read as a kinetic sakuga beat"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.01, 0.02), horizon=(0.95, 0.18, 0.06), ground=(0.05, 0.01, 0.01), strength=1.0,
                sun_dir=Vector((0.1, 1.0, 0.06)).normalized(), sun_color=(1.0, 0.35, 0.1), sun_glow=6.0, glow_size=0.05)
    k.sun(azimuth=185, elevation=6, color=(1.0, 0.3, 0.12), strength=3.0)          # red backlight rim
    k.ground(c1=(0.03, 0.01, 0.01), c2=(0.07, 0.03, 0.02), scale=0.5)
    sil = k.silhouette_mat("foe_sil", (0.02, 0.005, 0.005))
    # Arjuna spinning mid-slash
    h = k.hero("arjuna", (0, 4.0, 0), face=-35, pose_name="sword_draw", tag_name="arjuna")
    blade = k.mat("blade", (0.85, 0.88, 0.95), 0.15, metal=1.0)
    k.tag(k.sword((0.7, 3.6, 1.5), length=1.0, m=blade, rot=(-20, 60, 0), name="arjuna_sword"), "arjuna")
    # silk uttariya vortex: two spiralling ribbons around the body
    silk = k.emission("silk_m", (0.85, 0.97, 1.0), 2.2)
    for j, (ph, z0) in enumerate(((0.0, 0.5), (math.pi, 0.9))):
        pts, ws = [], []
        for i in range(40):
            t = i / 39
            a = ph + t * 3.6 * math.pi
            r = 0.9 + 0.5 * t
            pts.append(Vector((math.cos(a) * r, 4.0 + math.sin(a) * r, z0 + t * 1.6)))
            ws.append(0.22 * math.sin(math.pi * t) + 0.03)
        rb = k.ribbon(f"uttariya{j}", pts, ws, silk, up=(0, 0, 1))
        rb.visible_shadow = False
        k.tag(rb, "ribbons")
    # crimson blade arc across the frame + cyan clash arcs where blades meet
    k.tag(k.smear((0.2, 3.8, 1.3), 1.9, -30, 200, width=0.32, color=(1.0, 0.05, 0.08), strength=10, plane_rot=(70, 15, 20),
                  name="crimson_arc"), "crimson_arc")
    for i, (c, r, a0, a1_, pr) in enumerate((((-1.3, 3.6, 1.6), 0.8, 0, 140, (80, -20, 0)), ((1.4, 4.4, 1.2), 0.7, 180, 330, (60, 30, 10)))):
        k.tag(k.smear(c, r, a0, a1_, width=0.16, color=(0.3, 0.95, 1.0), strength=12, plane_rot=pr, name=f"cyan_arc{i}"), "cyan_arcs")
    k.tag(a1.embers(k, (0, 3.8, 1.4), (1.6, 0.6, 0.8), n=50, color=(0.5, 0.95, 1.0), strength=20, seed=3, name="clash_sparks",
                    length=(0.1, 0.35), width=(0.015, 0.03), dir=(1, 0, 0.3)), "cyan_arcs")
    # two Kaurava swordsmen as black silhouettes against the red sky
    for i, (x, y, f) in enumerate(((-2.2, 5.2, 120), (2.3, 6.0, -110))):
        fo = k.kit("krk_kaurava_soldier", (x, y, 0), face=f, scale=1.0, m=sil)
        k.tag(fo, "foes")
        k.tag(k.sword((x + (0.6 if x < 0 else -0.6), y - 0.2, 1.5), length=1.0, m=sil, rot=(0, 60 if x < 0 else -60, 0),
                      name=f"foe_sword{i}"), "foes")
    k.soldier_line(-14, 14, 18, 14, kind="krk_kaurava_soldier", m=sil, seed=5, face=180, jitter=1.5)
    k.light("AREA", (2.5, 1.0, 2.5), color=(0.4, 0.9, 1.0), energy=600, size=2, target=(0, 4, 1.3))    # cyan rim from arcs
    k.light("AREA", (-1, 9, 3), color=(1.0, 0.2, 0.08), energy=1500, size=4, target=(0, 4, 1.3))       # crimson back rim
    k.camera((1.3, -0.3, 1.2), (0.0, 4.2, 1.5), lens=32, roll=-10)
    k.post(mist=(15, 60, (0.6, 0.1, 0.05), 0.35), bloom=0.9, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.15)
