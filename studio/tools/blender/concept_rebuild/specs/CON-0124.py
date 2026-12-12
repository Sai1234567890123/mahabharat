"""CON-0124 Karna title card: Karna, medium-full and frontal, stands framed by a giant string-art sun halo on a pale
birch board: brass nails in a ring, burnished gold thread chords spun into a Surya disc, crimson and saffron thread rays,
charcoal ink lines. Flat warm studio gallery light, metallic thread sheen."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna in the Thread-Sun Halo"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium-full frontal portrait at frame centre", src="original_shot_description", tags=["karna"], min=0.04, where="center"),
    dict(item="Giant golden-thread sun halo around him (string-art chords)", src="original_shot_description / vfx_requirements", tags=["halo"], min=0.03),
    dict(item="Brass nails holding the thread", src="style", tags=["nails"], min=0.001),
    dict(item="Crimson / saffron thread sun rays and charcoal ink lines", src="palette / style", tags=["rays"], min=0.01),
    dict(item="Pale birch wood board ground", src="lighting_plan / palette", tags=["board"], min=0.25),
    dict(item="Eye-level straight-on easel framing", src="camera_plan / camera_angle", cam=dict(z_max=1.8, z_min=1.0, lens_min=30)),
    dict(item="Flat warm studio gallery light on pale wood grain, metallic sheen on gold thread", src="lighting_plan", visual=True),
    dict(item="Warm ivory wood, burnished gold, charcoal ink, crimson sash palette; artisanal craft feel", src="palette / atmosphere", visual=True),
]
VISUAL = {
    6: "partial: flat warm even light on a pale board, but wood grain is barely visible and the gold thread has little metallic sheen",
    7: "partial: ivory, gold, crimson and charcoal all present; the halo reads as a pale disc with gold rings more than dense string-art chords",
}


def build(k):
    import bpy
    rnd = random.Random(124)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.42, 0.32), horizon=(0.6, 0.5, 0.38), ground=(0.3, 0.24, 0.18), strength=0.35)
    # birch board on the easel wall
    wood = k.mat_noise("birch_m", (0.78, 0.6, 0.4), (0.58, 0.4, 0.22), scale=1.4, rough=0.6, bump=0.15, detail=10)
    by = 0.6
    k.tag(k.box("board", (7.0, 0.06, 4.2), (0, by, 1.6), wood), "board")
    fm = k.mat("frame_m", (0.18, 0.1, 0.05), 0.5)
    k.box("floor", (12, 8, 0.1), (0, -2, -0.15), k.mat("floor_m", (0.22, 0.14, 0.08), 0.7))
    face = by - 0.035
    c = (0.0, 1.66)
    R = 0.88
    gold = k.mat("thread_gold_m", (0.9, 0.55, 0.12), 0.35, metal=0.9, emit=(0.9, 0.45, 0.05), emit_strength=0.25)
    crimson = k.mat("thread_red_m", (0.55, 0.03, 0.03), 0.5, emit=(0.6, 0.04, 0.02), emit_strength=0.15)
    saffron = k.mat("thread_saff_m", (0.95, 0.42, 0.06), 0.5)
    ink = k.mat("ink_m", (0.02, 0.018, 0.016), 0.8)
    brass = k.mat("brass_m", (0.85, 0.62, 0.3), 0.25, metal=1.0)

    def P(r, a, dy=0.0):
        return (c[0] + math.cos(a) * r, face - dy, c[1] + math.sin(a) * r)

    def thread(name, p, q, w, m):
        return k.ribbon(name, [p, q], [w, w], m, up=(0, 1, 0))

    # string-art sun disc: N nails on a circle, each joined to the nail 26 steps on -> envelope ring 0.45R..R
    N = 90
    T = []
    for i in range(N):
        a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 26) / N
        T.append(thread(f"g{i}", P(R, a0, 0.004), P(R, a1, 0.004), 0.011, gold))
        a2 = 2 * math.pi * (i + 13) / N
        T.append(thread(f"h{i}", P(R * 0.62, a0, 0.006), P(R * 0.62, a2, 0.006), 0.009, gold))
    halo = k.join(T, "halo"); halo.visible_shadow = True
    k.tag(halo, "halo")
    # sun rays: alternating crimson / saffron thread spikes from the rim, charcoal ink outlines
    Rr = []
    nr = 24
    for i in range(nr):
        a = 2 * math.pi * i / nr
        L = R * (1.55 if i % 2 == 0 else 1.32)
        tip = P(L, a, 0.003)
        m = crimson if i % 2 == 0 else saffron
        for j in range(-3, 4):
            Rr.append(thread(f"ray{i}_{j}", P(R * 1.02, a + j * 0.022, 0.003), tip, 0.006, m))
        Rr.append(thread(f"inkA{i}", P(R * 1.0, a - 0.075, 0.002), tip, 0.008, ink))
        Rr.append(thread(f"inkB{i}", P(R * 1.0, a + 0.075, 0.002), tip, 0.008, ink))
    Rr.append(k.torus("ink_ring", R * 1.02, 0.008, (c[0], face - 0.002, c[1]), ink, rot=(90, 0, 0), seg=128, minor=4))
    Rr.append(k.torus("ink_ring2", R * 0.42, 0.007, (c[0], face - 0.002, c[1]), ink, rot=(90, 0, 0), seg=96, minor=4))
    k.tag(k.join(Rr, "rays"), "rays")
    # brass nails at every anchor point
    Ns = []
    for i in range(N):
        a = 2 * math.pi * i / N
        for r in (R, R * 0.62):
            x, y, z = P(r, a)
            Ns.append(k.cyl(f"nail{len(Ns)}", 0.009, 0.03, (x, y, z), brass, seg=6, rot=(90, 0, 0)))
    for i in range(nr):
        a = 2 * math.pi * i / nr
        x, y, z = P(R * (1.55 if i % 2 == 0 else 1.32), a)
        Ns.append(k.cyl(f"nailt{i}", 0.011, 0.03, (x, y, z), brass, seg=6, rot=(90, 0, 0)))
    k.tag(k.join(Ns, "nails"), "nails")
    # thin charcoal ink border with a crimson band near the board edge
    for sx in (-1, 1):
        k.box(f"band{sx}", (0.05, 0.01, 3.6), (sx * 2.55, face, 1.6), crimson)
    # Karna, medium-full, frontal, in front of the halo
    k.hero("karna", (0, 0, 0), face=0, pose_name="stand", scale=1.0, tag_name="karna")
    # flat warm gallery light: two big soft fronts and a gentle top, slight raking from the left for hand-shadow texture
    k.light("AREA", (0, -5.5, 2.4), color=(1.0, 0.88, 0.72), energy=420, size=5, target=(0, by, 1.6))
    k.light("AREA", (-4, -3, 3.5), color=(1.0, 0.82, 0.62), energy=260, size=3, target=(0, by, 1.6))
    k.light("AREA", (0, -1, 5), color=(1.0, 0.9, 0.8), energy=120, size=3, target=(0, 0, 1.4))
    k.camera((0, -4.6, 1.45), (0, by, 1.5), lens=38)
    k.post(kuwahara=3, ink=0.5, vignette=0.25, saturation=1.1, contrast=6)
