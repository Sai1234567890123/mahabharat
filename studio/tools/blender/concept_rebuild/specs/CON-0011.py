"""CON-0011 Spinning Uttariya Silk Slash Trail (Kurukshetra, Karna vs Arjuna). Anime cel look of REF-0004's teal
night dodge: a dark warrior twisting inside sweeping pale silk, a red spear/ribbon cutting across, teal fog behind.
REF-0004 is 16:9 but similarity.sheet_cells assumes 9:16 cells: TARGET_CELL (0, 1) is the tall grid column holding the
crimson -> teal dodge frames (real 16:9 cell row 1, col 1)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Spinning Uttariya Silk Slash Trail"
TARGET_CELL = (0, 1)
CHECKLIST = [
    dict(item="Warrior silhouette mid-dodge, close-quarters", src="description / assets", tags=["warrior"], min=0.06,
         where="center"),
    dict(item="Curved silk uttariya trails spinning around him", src="description / assets (cloth ribbon cape)",
         tags=["silk"], min=0.08),
    dict(item="Spear thrust + crisp metallic motion arc", src="description / animation", tags=["spear"], min=0.01),
    dict(item="Night setting behind (fog, rocks)", src="vfx / atmosphere", tags=["bg"], min=0.2),
    dict(item="Oblique 35 mm tight follow", src="camera", cam=dict(lens_min=30, lens_max=40)),
    dict(item="High-contrast rim light on the spinning silk", src="lighting", visual=True),
    dict(item="Deep teal & cyan with crimson accent, anime cel + bloom", src="style / palette", visual=True),
]
VISUAL = {5: "pass: hard cyan rim edges on the silk and the warrior's shoulders against a dark rock mass",
          6: "partial: deep teal/cyan + crimson spear read, cel posterize + ink; the silk is opaque pale ribbon rather "
             "than translucent cloth and hides the warrior (auto fail at 3.5 %); cell score is low partly because "
             "TARGET_CELL indexes the mis-cut tall grid of a 16:9 sheet"}


def build(k):
    import math
    import _agent2 as B
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.07, 0.08), horizon=(0.08, 0.2, 0.21), ground=(0.02, 0.05, 0.05), strength=1.0)
    rock = k.mat_noise("teal_rock", (0.04, 0.12, 0.12), (0.1, 0.22, 0.21), scale=0.6, rough=0.9, bump=0.6)
    bg = []
    bg.append(B.cliff_wall((0, 14, -4), size=(40, 6, 30), m=rock, seed=2, name="rockwall"))
    bg.append(k.ground(c1=(0.03, 0.09, 0.09), c2=(0.06, 0.14, 0.14), scale=0.6))
    for o in bg:
        k.tag(o, "bg")
    # the warrior: dark navy silhouette in a twisting upward slash/dodge
    navy = k.mat("navy_cloth", (0.015, 0.03, 0.06), rough=0.5, spec=0.6)
    h = k.hero("karna", (0, 0, 0), face=-20, pose_name="stand", scale=1.0, tag_name="warrior", silhouette=navy)
    h.reset()
    B._p_slash_up(h)
    h.key_all(1)
    steel = k.mat("steel", (0.85, 0.95, 1.0), rough=0.1, metal=1.0, emit=(0.6, 0.9, 1.0), emit_strength=2)
    sw, _, _ = B.hold_sword(h, "R", 1.0, steel)
    k.tag(sw, "warrior")
    # spinning pale silk uttariya: two helical ribbons + one big sweeping crescent
    silk = k.mat("silk", (0.45, 0.62, 0.68), rough=0.5, emit=(0.3, 0.6, 0.7), emit_strength=0.15)
    for j, (r0, z0, z1, a0, ph) in enumerate(((0.9, 0.3, 2.2, 0, 1.0), (1.3, 0.8, 2.8, 140, 1.3), (1.7, 0.0, 1.6, 250, 0.8))):
        pts, ws = [], []
        n = 40
        for i in range(n + 1):
            t = i / n
            a = math.radians(a0 + 330 * t * ph)
            r = r0 * (0.7 + 0.5 * t)
            pts.append((math.cos(a) * r, math.sin(a) * r * 0.8, z0 + (z1 - z0) * t + 0.2 * math.sin(6 * t)))
            ws.append(0.04 + 0.42 * math.sin(math.pi * t) ** 0.8)
        k.tag(k.ribbon(f"silk{j}", pts, ws, silk, up=(0.3, -1, 0.2)), "silk")
    # red spear thrust crossing the frame + crimson ribbon pennant, crisp cyan motion arc
    red = k.mat("red_lacquer", (0.6, 0.02, 0.03), rough=0.35, emit=(0.8, 0.02, 0.04), emit_strength=0.6)
    sp = k.cyl("spear", 0.04, 5.0, (0, 0, 0), red, seg=8)
    sp.location = (3.6, -0.2, 2.6)
    sp.rotation_euler = (0, math.radians(-115), math.radians(-10))
    pen = k.ribbon("pennant", [(1.4, -0.3, 1.8), (2.4, 0.2, 1.4), (3.4, -0.2, 0.9), (4.2, 0.4, 0.7)], [0.12, 0.16, 0.1, 0.02],
                   red, up=(0, 1, 0))
    arc = k.smear((0, 0, 1.6), 2.0, 200, 330, width=0.18, color=(0.5, 0.95, 1.0), strength=10, plane_rot=(70, 0, 10),
                  name="arc")
    for o in (sp, pen, arc):
        k.tag(o, "spear")
    # high-contrast cyan rim from behind + dim teal key
    k.light("AREA", (-2.5, 3.5, 3.5), color=(0.5, 0.95, 1.0), energy=900, size=2.0, target=(0, 0, 1.5))
    k.light("AREA", (2.5, 3.0, 2.0), color=(0.6, 0.9, 1.0), energy=800, size=1.5, target=(0, 0, 1.4))
    k.light("AREA", (2, -5, 2), color=(0.3, 0.55, 0.6), energy=250, size=4, target=(0, 0, 1.4))
    k.light("AREA", (0, 4, 8), color=(0.3, 0.75, 0.75), energy=1200, size=12, target=(0, 12, 2))   # teal wash on the rocks
    k.camera((2.4, -4.7, 1.25), (0, 0, 1.5), lens=35, roll=-8)
    k.post(mist=(6, 25, (0.1, 0.26, 0.27), 0.5), bloom=0.8, bloom_threshold=0.8, posterize=10, ink=0.9, vignette=0.4,
           saturation=1.1, contrast=10)
