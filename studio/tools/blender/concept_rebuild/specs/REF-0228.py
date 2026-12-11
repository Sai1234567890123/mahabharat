"""REF-0228 Rust-red canyon duel, Arjuna vs Ashwatthama: on a terracotta canyon floor choked with a swirling sandstorm,
Arjuna catches the white lightning Ashwatthama hurls from the ledge above and holds it on his white blade, the enemy's
crimson blade glowing in the low upward villain silhouette. Matches the reel's smoky rust ambient, crimson and blinding
white emissive rim light, 9:16 low-angle standoff. Original Mahabharata staging."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Canyon Duel: Arjuna Holds the Lightning"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero channelling lightning on his white blade (Arjuna)", src="middle_beats / mahabharata_application", tags=["arjuna"],
         min=0.05),
    dict(item="Dark villain silhouette with a crimson blade, low upward (Ashwatthama)", src="start_beats / camera_angle",
         tags=["villain"], min=0.01, where="upper_half"),
    dict(item="White blade and crimson blade glowing", src="vfx_elements", tags=["blades"], min=0.004),
    dict(item="Branching white lightning bolts", src="vfx_elements / middle_beats", tags=["lightning"], min=0.01),
    dict(item="Rust-red canyon walls", src="blender_tasks / palette", tags=["canyon"], min=0.2),
    dict(item="Swirling desert sand vortex", src="vfx_elements / atmosphere", tags=["sand"], min=0.02),
    dict(item="Low upward combat angle", src="camera_angle", cam=dict(z_max=1.6, pitch_min=4)),
    dict(item="Smoky rust-red ambient dominated by crimson and blinding white emissive rim light", src="lighting / palette",
         visual=True),
]
VISUAL = {7: "partial: smoky rust-red canyon, thick crimson blade and blinding white bolt rim-lighting Arjuna; the villain now stands on a right-hand ledge off the bolt line and reads as a dark crimson-rimmed silhouette, but he is small and half-cropped at the frame edge, and the bolt glow still floods the left canyon wall"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent5 as F
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.03, 0.02), horizon=(0.55, 0.16, 0.07), ground=(0.2, 0.06, 0.03), strength=1.0)
    k.sun(azimuth=200, elevation=20, color=(1.0, 0.4, 0.2), strength=1.5, angle=8)
    k.ground(c1=(0.3, 0.1, 0.05), c2=(0.45, 0.17, 0.08), scale=0.4, bump=0.5)
    rock = k.mat_noise("canyon_rock", (0.28, 0.08, 0.04), (0.5, 0.18, 0.08), scale=0.6, rough=0.9, bump=0.6)
    C = []
    def wall(name, size, loc, seed):
        o = k.box(name, size, loc, rock)
        k.displace(o, 1.2, 2.5, seed)
        sd = o.modifiers.new("sub", "SUBSURF"); sd.subdivision_type = "SIMPLE"; sd.levels = sd.render_levels = 5
        o.modifiers.move(len(o.modifiers) - 1, 0)
        return o
    for i, (x, y, w, d, hgt) in enumerate(((-9, 14, 8, 30, 24), (10, 16, 8, 30, 28), (-5, 40, 10, 10, 20), (7, 46, 10, 12, 30),
                                          (-12, -2, 6, 10, 20), (12, 2, 6, 10, 22))):
        C.append(wall(f"canyon{i}", (w, d, hgt), (x, y, hgt / 2), i))
    C.append(wall("ledge", (5, 4, 6.0), (3.4, 10.8, 3.0), 9))
    for o in C:
        k.tag(o, "canyon")
    # Arjuna foreground right, white blade raised catching the bolt
    h = k.hero("arjuna", (0.9, 3.2, 0), face=200, pose_name="sword_draw")
    k.tag(h.rig, "arjuna")
    blade = k.mat("white_blade", (0.9, 0.95, 1.0), 0.1, metal=1.0, emit=(0.85, 0.92, 1.0), emit_strength=12)
    sw, grip, tip = A.hold_sword(h, "R", length=1.1, m=blade, name="white_blade")
    k.tag(sw, "blades")
    # soft white sheath of light along the blade so it reads at thumbnail size
    wg = k.ribbon("white_blade_glow", [tuple(grip), tuple(Vector(grip).lerp(Vector(tip), 0.5)), tuple(tip)], [0.06, 0.09, 0.05],
                  k.glow_falloff("white_blade_glow_m", (0.85, 0.92, 1.0), 3, 1.2), up=(0, -1, 0))
    wg.visible_shadow = False
    k.tag(wg, "blades")
    # villain on the ledge: dark silhouette, crimson blade
    sil = k.silhouette_mat()
    # moved up onto a higher ledge on the right, off the bolt line, so the flash no longer washes him out
    v = k.kit("krk_kaurava_soldier", (2.6, 10.4, 6.0), -15, 1.7, sil)
    cloak = k.cyl("villain_cloak", 0.85, 2.3, (2.6, 10.65, 6.0), sil, seg=12, r2=0.3)
    k.tag(v, "villain"); k.tag(cloak, "villain")
    red = k.emission("crimson_blade", (1.0, 0.06, 0.05), 25)
    rb = k.cyl("crimson_blade", 0.11, 2.2, (1.9, 10.1, 8.0), red, seg=8, rot=(0, -30, 0))
    rh = k.cyl("crimson_blade_glow", 0.3, 2.2, (1.9, 10.15, 8.0), k.glow_falloff("crimson_glow_m", (1.0, 0.05, 0.04), 3, 1.2),
               seg=12, rot=(0, -30, 0))
    rh.visible_shadow = False
    k.tag(rb, "blades"); k.tag(rh, "blades")
    k.light("POINT", (1.6, 9.6, 8.2), color=(1.0, 0.05, 0.05), energy=250, size=0.3)
    # crimson rim from behind so his silhouette edge reads against the rock
    k.light("SPOT", (4.0, 14.0, 10.0), color=(1.0, 0.1, 0.05), energy=1200, size=0.3, target=(2.6, 10.4, 7.5), spot=35)
    # lightning from the crimson blade tip (away from his body) down to Arjuna's blade, with branches
    core = k.emission("bolt_white", (0.95, 0.97, 1.0), 30)
    p0, p1 = Vector((0.8, 10.0, 9.0)), Vector(tip)
    L = [F.bolt(k, tuple(p0), tuple(p1), 18, 0.5, core, 2, "bolt_main", w=0.12, up=(1, 0, 0)),
         F.bolt(k, tuple(p0.lerp(p1, 0.3)), tuple(p1), 12, 0.5, k.glow_falloff("bolt_halo", (0.8, 0.85, 1.0), 1.2, 1.6), 2,
                "bolt_glow", w=0.3, up=(1, 0, 0))]
    rnd = random.Random(4)
    for i in range(6):
        t = rnd.uniform(0.35, 0.85)
        q = p0.lerp(p1, t)
        e = q + Vector((rnd.uniform(-2.5, -0.3), rnd.uniform(-1, 1), rnd.uniform(-1.5, 1.0)))
        L.append(F.bolt(k, tuple(q), tuple(e), 6, 0.25, core, 10 + i, f"bolt_br{i}", w=0.06, up=(1, 0, 0)))
    L.append(k.sphere("bolt_contact", 0.15, tuple(tip), k.glow_falloff("contact_m", (1, 1, 1), 15, 1.0), seg=12))
    for o in L:
        k.tag(o, "lightning")
    k.light("POINT", tuple(tip), color=(0.9, 0.95, 1.0), energy=600, size=0.2)
    # sand vortex: spiralling dust ribbons around the duel + blowing grains
    sand = k.glow_falloff("sand_m", (0.75, 0.3, 0.12), 0.8, 1.6)
    for j in range(4):
        pts = A.arc_points((-0.5, 8, 0.6 + j * 0.9), 5 + j * 0.6, j * 50, j * 50 + 260, n=30, plane="XY", wobble=0.3, seed=j,
                           spiral=0.2)
        r = k.ribbon(f"vortex{j}", pts, [0.3 * math.sin(math.pi * i / 30) + 0.02 for i in range(31)], sand, up=(0, 0, 1))
        r.visible_shadow = False
        k.tag(r, "sand")
    k.tag(A.embers((0, 8, 2), (8, 6, 2.5), n=400, color=(0.9, 0.45, 0.25), strength=2, seed=6, name="grains", streak=0.25,
                   dirn=(1, 0.2, 0.1)), "sand")
    k.camera((1.9, 0.5, 0.7), (-1.2, 12.0, 5.6), lens=24, roll=-5)
    k.post(mist=(8, 40, (0.5, 0.15, 0.07), 0.55), bloom=0.9, bloom_threshold=0.9, posterize=10, ink=0.8, vignette=0.4,
           saturation=1.15, contrast=8)
