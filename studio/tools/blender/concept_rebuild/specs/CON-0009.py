"""CON-0009 Drona Emerging Through Chariot Dust (Kurukshetra): the backlit silhouette of the Kaurava commander towers
on his chariot above swirling golden-ochre dust while foot soldiers watch in shadow. Low, slightly tilted hero wide,
strong rear sun god-rays, layered dust cards. 2D anime / cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Drona Emerging Through Chariot Dust"
CHECKLIST = [
    dict(item="Backlit commander silhouette towering on the chariot", src="description", tags=["drona"], min=0.012, where="upper_half"),
    dict(item="War chariot and team emerging from the dust", src="description / assets", tags=["chariot"], min=0.06),
    dict(item="Swirling golden-ochre chariot dust in layered cards", src="description / vfx", tags=["dust"], min=0.12),
    dict(item="Foot soldiers watching in shadow, hands raised", src="description / animation", tags=["soldiers"], min=0.05),
    dict(item="Strong rear-sun god-rays", src="lighting", tags=["rays"], min=0.03),
    dict(item="Low, slightly tilted hero wide", src="camera", cam=dict(lens_max=28, z_max=1.2, pitch_min=3)),
    dict(item="Chiaroscuro amber backlight, sepia-umber palette, cel look", src="lighting / palette / style", visual=True),
    dict(item="Mortal-vs-divine scale gap: commander dominates the watchers", src="story", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: amber backlit sky over ochre dust with the chariot, team and figures as black silhouettes, sepia-umber cel palette (god rays weak in this framing)", 7: "partial: gate pass (preview 4, chariot brought closer and turned three-quarter): the commander with raised arms and great bow now stands clear on the deck under the banner, but the chariot mass dominates the frame, a near soldier makes a big dark post in front, and the dust cards show hard flat edges"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sun_dir = Vector((-0.04, 1.0, 0.27)).normalized()
    k.world_sky(zenith=(0.12, 0.07, 0.03), horizon=(1.0, 0.68, 0.3), ground=(0.2, 0.12, 0.06), strength=1.0,
                sun_dir=sun_dir, sun_color=(1.0, 0.8, 0.45), sun_glow=18.0, glow_size=0.03)
    k.sun(azimuth=187, elevation=9, color=(1.0, 0.7, 0.38), strength=5.0)
    k.ground(c1=(0.22, 0.14, 0.07), c2=(0.38, 0.25, 0.13), scale=0.5)
    sil = k.silhouette_mat("chariot_sil", (0.03, 0.018, 0.01))
    S, F = 1.3, -58.0
    cpos = Vector((0.6, 5.5, 0.0))
    ch = k.kit("krk_rank_chariot", tuple(cpos), face=F, scale=S, m=sil)
    team = k.kit("krk_horse_team", tuple(cpos), face=F, scale=S, m=sil)
    k.tag(ch, "chariot"); k.tag(team, "chariot")
    # commander standing on the chariot platform, bow held upright, as a pure backlit silhouette
    from mathutils import Matrix
    R = Matrix.Rotation(math.radians(F), 3, "Z")
    hp = cpos + R @ (Vector((0.0, 1.2, 2.4)) * S)   # raised fighting deck behind the rail so he towers over it
    h = k.hero("karna", tuple(hp), face=F, pose_name="arms_raised", scale=S * 1.16, tag_name="drona", silhouette=sil)
    bw = k.bow(tuple(hp + R @ Vector((0.75, -0.2, 1.3 * S))), h=2.8, m=sil, rot=(0, 0, 90 + F), name="drona_bow")
    k.tag(bw, "drona")
    k.light("AREA", tuple(hp + Vector((0, 4, 3))), color=(1.0, 0.75, 0.4), energy=3000, size=2, target=tuple(hp + Vector((0, 0, 1.5))))
    cam = Vector((1.2, -2.1, 0.6))
    # god rays from the sun behind the chariot toward the camera
    for o in a1.open_rays(k, (0.5, 60, 14), (1, -10, 1.0), n=16, length=46, spread=9, width=(0.5, 2.6), color=(1.0, 0.75, 0.4),
                          strength=0.6, seed=4):
        k.tag(o, "rays")
    # layered dust cards: swirling ochre planes from the wheels up into the light
    rnd = random.Random(3)
    for i in range(9):
        y = 2.5 + i * 2.8
        w = rnd.uniform(14, 26)
        z, hh = (rnd.uniform(0.3, 0.8), rnd.uniform(1.2, 2.0)) if y < 9 else (rnd.uniform(4, 7), rnd.uniform(4, 7))
        f = k.plane(f"dustcard{i}", w, hh, (rnd.uniform(-5, 5), y, z),
                    k.glow_falloff(f"dust_m{i}", (0.95, 0.66, 0.32), rnd.uniform(0.5, 1.0), 1.6),
                    rot=(90 + rnd.uniform(-8, 8), rnd.uniform(-12, 12), rnd.uniform(-10, 10)))
        f.visible_shadow = False
        k.tag(f, "dust")
    for i, (x, y, z, sx, sz) in enumerate(((-4, 8.5, 1.0, 6, 1.6), (5, 7.5, 1.0, 5, 1.4), (0.5, 4.5, 0.3, 9, 0.7), (-7, 4, 0.6, 6, 1.6),
                                           (7, 3.5, 0.6, 6, 1.6))):
        b = k.sphere(f"dustbank{i}", 1.0, (x, y, z), k.glow_falloff(f"dustbank_m{i}", (0.95, 0.66, 0.32), 0.8, 2.0), seg=24,
                     scale=(sx, 2.0, sz))
        b.visible_shadow = False
        k.tag(b, "dust")
    # foot soldiers in shadow in the foreground, backs to camera, some with raised hands
    shade = k.silhouette_mat("soldier_sil", (0.015, 0.01, 0.007))
    k.soldier_line(-10, -3.5, 2.0, 5, kind="krk_kaurava_soldier", m=shade, seed=2, face=180, jitter=0.6, tag_name="soldiers")
    k.soldier_line(4.0, 10, 2.4, 5, kind="krk_pandava_archer", m=shade, seed=3, face=180, jitter=0.6, tag_name="soldiers")
    for i, (x, y) in enumerate([(-2.4, -0.9), (3.0, -0.6), (-4.2, 0.6), (5.0, 0.8), (-0.9, 0.2), (1.6, 1.0)]):
        k.tag(a1.raised_hands_figure(k, (x, y, 0), shade, face=180 + rnd.uniform(-10, 10), h=rnd.uniform(1.7, 1.85), seed=i,
                                     name=f"awe{i}"), "soldiers")
    k.camera(tuple(cam), (0.6, 8.0, 4.0), lens=28, roll=-5)
    k.post(mist=(14, 50, (0.95, 0.66, 0.32), 0.4), bloom=0.9, bloom_threshold=0.85, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.1)
