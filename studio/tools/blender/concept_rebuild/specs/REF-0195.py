"""REF-0195 (reel: first-person aerial dive past towering sunlit cumulonimbus walls into a rift over green fields) as a
Mahabharata frame: a Deva's descent through monsoon cloud towers over Bharatavarsha. High chase camera looking down
past a tiny red-and-white figure (arms spread, uttariya streaming) into a canyon of cloud: amber-gold sunlit crowns
at the top, cool slate-blue walls inside, and through the rift far below the emerald and ochre patchwork plains,
lakes and a river. A dark visor edge closes the bottom of the frame. Clouds are joined sphere clusters (no volumes),
the figure is primitives. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Deva descent through the monsoon cloud canyon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering vertical cumulonimbus cloud walls forming a canyon", src="middle_beats / blender_tasks",
         tags=["clouds"], min=0.25),
    dict(item="Cloud rift revealing emerald/ochre patchwork fields and lakes far below", src="end_beats / palette",
         tags=["ground"], min=0.06),
    dict(item="Tiny red-and-white diving figure in the frame", src="start_beats / shot_scale", tags=["diver"],
         min=0.0005),
    dict(item="High-angle downward chase camera", src="camera_angle", cam=dict(pitch_max=-20)),
    dict(item="Dark bottom visor frame edge", src="art_style", tags=["visor"], min=0.015, where="bottom"),
    dict(item="Warm golden light grazing cloud tops, cool slate-blue shadow inside the rift", src="lighting",
         visual=True),
    dict(item="Cobalt sky, amber-gold highlights, slate-blue shadows, emerald/ochre terrain", src="palette",
         visual=True),
    dict(item="Vast high-altitude scale with layered haze and wisps", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {
    5: "partial: low amber sun warms the sunlit flank of the left cloud wall, the inner walls and rift go cool slate-blue; the gold on the crowns is softer than the text's golden hour",
    6: "partial: cobalt-to-pale sky at the top, slate-blue shadows, emerald and ochre fields below; the sphere-cluster clouds read lumpy rather than photoreal (no volumes, for render time)",
    7: "pass: huge cloud canyon dwarfs the tiny red diver, mist pass hazes the far fields and anvils, small puffs drift inside the rift",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent5 as A5
    rnd = random.Random(195)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    sun_dir = Vector((-0.5, 0.75, 0.32)).normalized()
    k.world_sky(zenith=(0.02, 0.07, 0.42), horizon=(0.3, 0.45, 0.75), ground=(0.2, 0.28, 0.35), strength=0.6,
                sun_dir=sun_dir, sun_color=(1.0, 0.75, 0.45), sun_glow=6.0, glow_size=0.01)
    k.sun(azimuth=125, elevation=12, color=(1.0, 0.6, 0.28), strength=8.0)
    cam = Vector((0, -120, 520))

    # ---------------------------------------------------------------- ground far below: patchwork fields, lakes, river
    fields = []
    cols = ((0.08, 0.3, 0.06), (0.12, 0.38, 0.08), (0.55, 0.4, 0.14), (0.42, 0.36, 0.1), (0.05, 0.22, 0.05))
    fm = [k.mat(f"field{i}", c, rough=0.9, spec=0.1) for i, c in enumerate(cols)]
    for i in range(14):
        for j in range(14):
            x = -700 + i * 100 + rnd.uniform(-10, 10)
            y = -300 + j * 100 + rnd.uniform(-10, 10)
            fields.append(k.box(f"field_{i}_{j}", (rnd.uniform(92, 108), rnd.uniform(92, 108), 1), (x, y, 0),
                                fm[rnd.randrange(5)]))
    k.box("plain_base", (3000, 3000, 1), (0, 600, -0.8), k.mat("plain", (0.2, 0.24, 0.08), rough=0.9, spec=0.1))
    water = k.mat("lake", (0.05, 0.15, 0.25), rough=0.08, spec=0.8)
    for i, (x, y, r) in enumerate(((-60, 420, 70), (140, 650, 110), (-260, 760, 60))):
        fields.append(k.cyl(f"lake{i}", r, 1.2, (x, y, 0), water, seg=32))
    fields.append(k.ribbon("river", [(-500, 200, 1.3), (-150, 380, 1.3), (60, 520, 1.3), (400, 900, 1.3)],
                           [14, 16, 18, 22], water))
    for o in fields:
        k.tag(o, "ground")

    # ---------------------------------------------------------------- cloud canyon: sphere clusters
    cloud = k.mat_noise("cloud", (0.95, 0.95, 0.96), (0.78, 0.8, 0.86), scale=0.03, rough=1.0, bump=0.5)
    cloud_sh = k.mat("cloud_far", (0.75, 0.8, 0.9), rough=1.0, spec=0.0)
    C = []

    def tower(name, cx, cy, base, top, r, n, m):
        P = []
        for i in range(n):
            t = i / max(1, n - 1)
            z = base + (top - base) * t
            rr = r * (0.75 + 0.35 * math.sin(t * 3.0)) * rnd.uniform(0.85, 1.15)
            for _ in range(3):
                P.append(k.sphere(f"{name}_{i}_{_}", rr * rnd.uniform(0.5, 0.9),
                                  (cx + rnd.uniform(-r, r) * 0.6, cy + rnd.uniform(-r, r) * 0.6, z), m, seg=14))
        o = k.join(P, name)
        C.append(o)

    # left and right walls of the rift (the rift runs along +Y below the camera)
    for i in range(6):
        tower(f"cl_left{i}", -210 - rnd.uniform(0, 60), 40 + i * 110, 60, rnd.uniform(380, 470), 110, 9, cloud)
        tower(f"cl_right{i}", 200 + rnd.uniform(0, 60), 60 + i * 110, 60, rnd.uniform(360, 460), 105, 9, cloud)
    for i in range(4):                                      # far anvil crowns on the horizon
        tower(f"cl_far{i}", -500 + i * 330, 1500 + rnd.uniform(0, 200), 100, 380, 200, 5, cloud_sh)
    for i in range(5):                                      # low puffs drifting inside the rift
        tower(f"puff{i}", rnd.uniform(-110, 110), 250 + i * 120, 70, 110, 26, 3, cloud)
    for o in C:
        k.tag(o, "clouds")

    # ---------------------------------------------------------------- the diver: tiny Deva, arms spread
    red = k.mat("deva_red", (0.75, 0.05, 0.04), rough=0.6)
    white = k.mat("deva_white", (0.95, 0.94, 0.9), rough=0.6)
    skin = k.mat("deva_skin", (0.6, 0.38, 0.25), rough=0.6)
    dz, dy = 495, -95
    D = [k.cyl("diver_body", 0.35, 1.2, (0, dy, dz), white, seg=10, r2=0.25, rot=(-80, 0, 0)),
         k.sphere("diver_head", 0.22, (0, dy + 1.35, dz + 0.25), skin, seg=10),
         k.box("diver_arms", (2.0, 0.18, 0.15), (0, dy + 0.85, dz + 0.15), skin),
         k.box("diver_legs", (0.55, 1.2, 0.2), (0, dy - 0.6, dz - 0.08), red)]
    D.append(k.ribbon("diver_uttariya", [(0.1, dy + 0.6, dz + 0.3), (0.5, dy - 1.0, dz + 0.9), (0.2, dy - 2.8, dz + 1.2)],
                      [0.5, 0.45, 0.2], red))
    for o in D:
        k.tag(o, "diver")

    # ---------------------------------------------------------------- dark visor edge at the frame bottom
    vis_m = k.emission("visor", (0.01, 0.01, 0.012), 1.0)
    cam_dir = (Vector((0, 820, 0)) - cam).normalized()
    vp = cam + cam_dir * 2.0
    up = cam_dir.cross(Vector((1, 0, 0))).normalized()
    if up.z < 0:
        up = -up
    visor = k.sphere("visor", 1.0, tuple(vp - up * 1.72), vis_m, seg=32, scale=(1.8, 0.3, 0.4))
    visor.rotation_euler = cam_dir.to_track_quat("Y", "Z").to_euler()
    k.tag(visor, "visor")

    c = k.camera(tuple(cam), (0, 820, 0), lens=22)
    c.data.clip_end = 6000
    c.data.clip_start = 0.1
    k.post(mist=(150, 1400, (0.55, 0.65, 0.82), 0.45), bloom=0.3, vignette=0.2, contrast=6, saturation=1.1)
