"""REF-0410 as a Mahabharata frame (9:16): one lyric-interlude vignette from a Pandava forest-exile memory montage.
A towering Dravidian temple gopuram stands dark against a huge low red sun at twilight; in the foreground a temple
tank overflows with pink lotuses and green pads, and a brass oil lamp burns on the stone steps at lower left.
Floating diya embers and a soft painterly vignette. Crimson, saffron gold, lotus pink, twilight indigo, sepia."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Exile memory: red-sun gopuram over the lotus tank"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ornate temple gopuram, low-angle tilt", src="start_beats / camera_angle / blender_tasks", tags=["gopuram"],
         min=0.08),
    dict(item="Red sun backlighting the tower", src="middle_beats / lighting", tags=["sun"], min=0.004),
    dict(item="Overflowing pink lotuses in the foreground", src="middle_beats / palette", tags=["lotus"], min=0.02,
         where="bottom"),
    dict(item="Brass oil lamp burning on the steps", src="middle_beats / blender_tasks", tags=["lamp"], min=0.004),
    dict(item="Low-angle tilt up at the tower", src="camera_angle", cam=dict(pitch_min=4, z_max=2.0)),
    dict(item="Warm golden-amber lamp and red-sun rim light, silhouette shadows, twilight indigo sky", src="lighting / palette",
         visual=True),
    dict(item="Painterly mixed-media look: soft brush texture, film grain, floating diya embers, soft vignette",
         src="art_style / vfx_elements", visual=True),
]
VISUAL = {
    5: "pass: gopuram is a black silhouette against a big red sun, saffron-crimson horizon grading to indigo, amber lamp flame lower left",
    6: "partial: floating embers, grain and vignette read; kuwahara brush texture is faint at preview size, more clean 3D than mixed-media",
}


def build(k):
    import _agent1 as A
    import _agent4 as A4
    rnd = random.Random(410)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.04, 0.16), horizon=(0.95, 0.35, 0.1), ground=(0.08, 0.03, 0.02), strength=1.2)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.4, 0.15), strength=2.0)
    k.sun(azimuth=15, elevation=20, color=(1.0, 0.55, 0.3), strength=0.35)       # faint sepia fill on the carved face
    # red sun behind the tower's right shoulder
    k.tag(k.sphere("red_sun", 26, (70, 400, 95), k.emission("sun_m", (1.0, 0.16, 0.04), 1.6), seg=32), "sun")
    stone = k.mat_noise("gopuram_stone", (0.09, 0.04, 0.025), (0.2, 0.1, 0.05), scale=3, rough=0.85, bump=0.6)
    k.tag(A4.gopuram(k, (0, 72, 0), 0.9, stone, storeys=8), "gopuram")
    for x in (-34, 34):           # flanking prakara walls
        k.tag(k.box(f"wall{x}", (36, 2, 7), (x, 70, 3.5), stone), "gopuram")
    dark = k.mat("palm_dark", (0.02, 0.012, 0.01), 0.8)
    for i, (x, y) in enumerate(((-14, 28), (-19, 40), (15, 34), (20, 50))):
        k.tag(A4.palm(k, (x, y, 0), h=rnd.uniform(13, 17), m=dark, lean=rnd.uniform(-8, 8), seed=i, name=f"palm{i}"), "palms")
    # temple tank: dark warm water, steps on the left, lotus pads and blooms
    water = k.mat("tank_water", (0.03, 0.012, 0.008), 0.08)
    k.tag(k.plane("tank", 200, 200, (0, 60, -0.05), water), "tank")
    step = k.mat_noise("steps", (0.12, 0.07, 0.04), (0.22, 0.14, 0.08), scale=4, rough=0.9, bump=0.5)
    for i in range(4):
        k.tag(k.box(f"step{i}", (3.0 - i * 0.4, 6, 0.18), (-2.7 + i * 0.25, 3.5, 0.09 + i * 0.18 - 0.2), step), "tank")
    pad = k.mat("pad", (0.05, 0.22, 0.06), 0.6)
    for i in range(40):
        x, y = rnd.uniform(-4, 5), rnd.uniform(0.8, 14)
        k.tag(k.disc(f"pad{i}", rnd.uniform(0.18, 0.4), (x, y, 0.0), pad), "lotus")
    for i in range(18):
        x, y = rnd.uniform(-1.5, 3.5), rnd.uniform(0.9, 6)
        k.tag(A.lotus(k, (x, y, 0.02), r=rnd.uniform(0.18, 0.32), name=f"lotus{i}"), "lotus")
    # brass oil lamp on the top step
    brass = k.mat("brass", (0.7, 0.45, 0.15), 0.3)
    brass.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    lx, ly, lz = -1.15, 4.4, 0.52
    f = 1.8
    P = [k.cyl("lamp_foot", 0.1 * f, 0.05 * f, (lx, ly, lz), brass, r2=0.06 * f),
         k.cyl("lamp_stem", 0.025 * f, 0.3 * f, (lx, ly, lz + 0.05 * f), brass),
         k.sphere("lamp_knob", 0.05 * f, (lx, ly, lz + 0.22 * f), brass, seg=12),
         k.sphere("lamp_bowl", 0.12 * f, (lx, ly, lz + 0.38 * f), brass, seg=16, scale=(1, 1, 0.4))]
    k.tag(k.join(P, "lamp"), "lamp")
    fl = k.sphere("lamp_flame", 0.035 * f, (lx + 0.07 * f, ly, lz + 0.47 * f), k.emission("diya", (1.0, 0.6, 0.18), 12), seg=10,
                  scale=(1, 1, 2.4))
    k.tag(fl, "lamp")
    k.light("POINT", (lx + 0.12, ly - 0.2, lz + 0.95), color=(1.0, 0.6, 0.25), energy=60, size=0.1)
    k.light("SPOT", (0, -6, 6), color=(1.0, 0.55, 0.35), energy=1800, size=1, target=(0.5, 4, 0), spot=40)
    k.tag(k.motes((0, 6, 2.5), (4, 5, 2.0), n=120, r=(0.008, 0.02), color=(1.0, 0.6, 0.2), strength=8, seed=1,
                  name="embers"), "embers")
    k.camera((0.2, -2.5, 0.75), (0.5, 60, 11.5), lens=35)
    k.post(kuwahara=5, grain=0.04, vignette=0.4, bloom=0.4, bloom_threshold=1.2, saturation=1.15, contrast=8)
