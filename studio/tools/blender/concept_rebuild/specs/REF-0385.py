"""REF-0385 Dawn aarti on the Ganga ghats of Hastinapura before the march (reel rebuild, original scene, 9:16 photoreal):
an elevated diagonal down-angle through thick amber-brown haze across stone ghat steps; a diagonal line of seven brass
lamp posts with glowing orange flames climbs the steps, a circular multi-tiered brass aarti stand blazes on the right,
and the gathered warriors and townsfolk below read only as black silhouettes; a diffuse spotlight halo pours god-rays
through the smoke. Mist is the compositor mist pass plus soft glow shells (no volume, to keep render time down)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dawn aarti on the misty Ganga ghats"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Stone ghat steps running diagonally down to the river", src="blender_tasks / start_beats", tags=["ghat"], min=0.15),
    dict(item="Diagonal line of seven glowing orange aarti flames on lamp posts", src="start_beats", tags=["flames"], min=0.002),
    dict(item="Circular multi-tiered brass aarti stand on the right", src="end_beats / blender_tasks", tags=["stand"], min=0.01,
         where="right"),
    dict(item="Dark crowd silhouettes against the fire", src="middle_beats / shot_scale", tags=["crowd"], min=0.03),
    dict(item="Soft flame halation and spotlight god-rays through the smoke", src="vfx_elements", tags=["halos", "rays"], min=0.005),
    dict(item="Elevated diagonal down-angle across the steps", src="camera_angle", cam=dict(pitch_max=-12, z_min=4)),
    dict(item="Ultra-dense warm amber-brown haze lit almost only by fire points and a diffuse spotlight halo", src="lighting",
         visual=True),
    dict(item="Smoky burnt umber, deep amber gold, ember orange, silhouette black; sacred hypnotic dawn ritual",
         src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: dense warm amber-brown haze lit by orange flame points, the haloed multi-tier aarti stand and diagonal spotlight shafts reads as the fog benchmark, but the haze is too uniform: the smoke shells and mist flatten the lower half so the crowd silhouettes (scored present) barely read, and the god-rays are hard-edged bars",
          7: "partial: burnt umber, amber gold and ember orange are right and the mood is hypnotic, but silhouette black is almost missing (the crowd is fogged out) and the lamp line reads as small dots rather than a strong diagonal"}


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(5)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.05, 0.03, 0.015), horizon=(0.3, 0.16, 0.06), ground=(0.03, 0.02, 0.01), strength=0.9)
    k.light("AREA", (0, 30, 14), color=(1.0, 0.55, 0.22), energy=6000, size=20, target=(0, 4, 3))   # dawn haze fill from the river
    # river below the bottom step
    k.plane("river", 200, 120, (0, 70, -0.6), k.mat("river", (0.02, 0.015, 0.01), 0.1, spec=0.7))
    stone = k.mat_noise("ghat_stone", (0.12, 0.08, 0.05), (0.22, 0.15, 0.09), scale=4.0, rough=0.85, bump=0.3)
    S = []
    for i in range(14):   # steps descend toward +Y (river)
        top = 6.5 - i * 0.5
        S.append(k.box(f"step{i}", (40, 1.1, top + 1), (0, i * 1.1, top / 2 - 0.5), stone))
    for o in S:
        k.tag(o, "ghat")
    brass = k.mat("brass", (0.6, 0.38, 0.12), 0.3, metal=1.0)
    flame = k.emission("flame", (1.0, 0.45, 0.08), 14.0)
    halo_m = k.glow_falloff("flame_halo", (1.0, 0.5, 0.15), 1.0, 2.0)

    def top_at(y):
        i = max(0, min(13, int(y / 1.1)))
        return 6.5 - i * 0.5

    # seven lamp posts on a diagonal across the steps
    for j in range(7):
        x = -5.0 + j * 1.6
        y = 1.0 + j * 1.25
        z0 = top_at(y)
        post = k.cyl(f"lamp_post{j}", 0.05, 1.6, (x, y, z0), brass, seg=10)
        bowl = k.sphere(f"lamp_bowl{j}", 0.18, (x, y, z0 + 1.65), brass, seg=12, scale=(1, 1, 0.45))
        k.tag(post, "lamps"); k.tag(bowl, "lamps")
        f = k.sphere(f"flame{j}", 0.19, (x, y, z0 + 1.85), flame, seg=10, scale=(0.9, 0.9, 1.9))
        f.visible_shadow = False
        k.tag(f, "flames")
        hl = k.sphere(f"flame_halo{j}", 0.42, (x, y, z0 + 1.85), halo_m, seg=16)
        hl.visible_shadow = False
        k.tag(hl, "halos")
        k.light("POINT", (x, y - 0.2, z0 + 1.9), color=(1.0, 0.45, 0.1), energy=220, size=0.15)
    # circular multi-tiered aarti stand on the right
    sx, sy = -5.4, 6.2
    sz = top_at(sy)
    T = [k.cyl("stand_shaft", 0.11, 3.0, (sx, sy, sz), brass, seg=12), k.cyl("stand_foot", 0.45, 0.2, (sx, sy, sz), brass, seg=20)]
    for t, (r, z) in enumerate(((1.25, 1.5), (0.95, 2.15), (0.65, 2.75), (0.35, 3.2))):
        T.append(k.torus(f"stand_ring{t}", r, 0.05, (sx, sy, sz + z), brass, seg=48, minor=6))
        n = int(8 + r * 14)
        for q in range(n):
            a = 2 * math.pi * q / n
            f = k.sphere(f"stand_flame{t}_{q}", 0.09, (sx + r * math.cos(a), sy + r * math.sin(a), sz + z + 0.1), flame, seg=8,
                         scale=(0.9, 0.9, 1.9))
            f.visible_shadow = False
            k.tag(f, "stand")
    for o in T:
        k.tag(o, "stand")
    sh = k.sphere("stand_halo", 1.6, (sx, sy, sz + 2.3), halo_m, seg=20, scale=(1, 1, 1.2))
    sh.visible_shadow = False
    k.tag(sh, "halos")
    k.light("POINT", (sx, sy - 0.6, sz + 2.2), color=(1.0, 0.5, 0.12), energy=2500, size=0.6)
    # crowd silhouettes on the lower steps (closest to the river) and along the near edge
    sil = k.mat("crowd_black", (0.008, 0.006, 0.005), 0.9)
    C = []
    for i in range(110):
        y = rnd.uniform(10.5, 15.2)
        x = rnd.uniform(-9, 9)
        z = top_at(y)
        hh = rnd.uniform(1.55, 1.8)
        C.append(k.cyl(f"cb{i}", 0.25, hh - 0.25, (x, y, z), sil, seg=8, r2=0.21))
        C.append(k.sphere(f"ch{i}", 0.14, (x, y, z + hh - 0.1), sil, seg=8))
    k.tag(k.join(C, "crowd"), "crowd")
    # diffuse spotlight halo + god-rays from upper left through the smoke (aimed away from the camera)
    for o in k.light_rays((-14, 16, 22), (2, 6, 4), n=7, length=26, spread=7, width=(0.08, 0.25), color=(1.0, 0.62, 0.25),
                          strength=0.6, seed=2, name="godray"):
        k.tag(o, "rays")
    k.light("SPOT", (-14, 16, 22), color=(1.0, 0.6, 0.25), energy=60000, size=2, target=(2, 6, 4), spot=30, blend=0.8)
    # thick haze: glowing smoke shells hanging over the steps
    smoke = k.glow_falloff("smoke", (0.6, 0.32, 0.12), 0.35, 2.5)
    for i in range(6):
        o = k.sphere(f"smoke{i}", rnd.uniform(4, 6), (rnd.uniform(-6, 6), rnd.uniform(2, 12), rnd.uniform(3, 6)), smoke, seg=16,
                     scale=(1.6, 1.0, 0.6))
        o.visible_shadow = False
        k.tag(o, "smoke")
    k.camera((2.0, 19.5, 9.0), (-1.2, 5.0, 5.0), lens=30)
    k.post(mist=(5, 24, (0.45, 0.26, 0.1), 0.5), bloom=0.6, bloom_threshold=0.9, vignette=0.35, contrast=8, saturation=1.1)
