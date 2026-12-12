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
VISUAL = {6: "partial: haze cut hard; the frame is dark umber lit almost only by the lamp line, the blazing tiered stand and a warm smoke glow behind the crowd, which is far less than 'ultra-dense' haze; the spotlight shafts at top left still read as thin hard bars",
          7: "pass: burnt umber steps, amber-gold glow, ember-orange flames and silhouette-black crowd cut against the lit band; the multi-tier aarti stand is the clear subject on the right (crowd figures are simple post-like shapes)"}


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(5)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.02, 0.012, 0.006), horizon=(0.12, 0.06, 0.02), ground=(0.01, 0.006, 0.003), strength=0.6)
    k.light("AREA", (0, 40, 16), color=(1.0, 0.55, 0.22), energy=900, size=20, target=(0, 4, 3))   # faint dawn fill off the river
    # river below the landing
    k.plane("river", 200, 120, (0, 80, -0.6), k.mat("river", (0.02, 0.015, 0.01), 0.1, spec=0.7))
    stone = k.mat_noise("ghat_stone", (0.12, 0.08, 0.05), (0.22, 0.15, 0.09), scale=4.0, rough=0.85, bump=0.3)
    S = []
    for i in range(14):   # steps descend toward +Y (river)
        top = 6.5 - i * 0.5
        S.append(k.box(f"step{i}", (40, 1.1, top + 1), (0, i * 1.1, top / 2 - 0.5), stone))
    S.append(k.box("landing", (40, 6.0, 1.0), (0, 18.4, -0.5), stone))   # flat landing at the water, under the crowd
    for o in S:
        k.tag(o, "ghat")
    brass = k.mat("brass", (0.6, 0.38, 0.12), 0.3, metal=1.0)
    flame = k.emission("flame", (1.0, 0.45, 0.08), 18.0)
    halo_m = k.glow_falloff("flame_halo", (1.0, 0.5, 0.15), 0.9, 3.0)

    def top_at(y):
        if y > 15.4:
            return 0.0
        i = max(0, min(13, int(y / 1.1)))
        return 6.5 - i * 0.5

    # seven lamp posts on a diagonal climbing the steps (left-front to right-back in frame)
    for j in range(7):
        x = 4.5 - j * 1.3
        y = 11.0 - j * 1.2
        z0 = top_at(y)
        post = k.cyl(f"lamp_post{j}", 0.06, 1.7, (x, y, z0), brass, seg=10)
        bowl = k.sphere(f"lamp_bowl{j}", 0.22, (x, y, z0 + 1.75), brass, seg=12, scale=(1, 1, 0.45))
        k.tag(post, "lamps"); k.tag(bowl, "lamps")
        f = k.sphere(f"flame{j}", 0.22, (x, y, z0 + 1.98), flame, seg=10, scale=(0.9, 0.9, 1.9))
        f.visible_shadow = False
        k.tag(f, "flames")
        hl = k.sphere(f"flame_halo{j}", 0.45, (x, y, z0 + 1.98), halo_m, seg=16)
        hl.visible_shadow = False
        k.tag(hl, "halos")
        k.light("POINT", (x, y - 0.2, z0 + 2.0), color=(1.0, 0.45, 0.1), energy=260, size=0.15)
    # circular multi-tiered aarti stand on the right: the subject, big and close
    sx, sy = -3.0, 12.6
    sz = top_at(sy)
    T = [k.cyl("stand_shaft", 0.14, 4.2, (sx, sy, sz), brass, seg=12), k.cyl("stand_foot", 0.6, 0.25, (sx, sy, sz), brass, seg=20),
         k.sphere("stand_kalash", 0.28, (sx, sy, sz + 4.4), brass, seg=14)]
    sflame = k.emission("stand_flame", (1.0, 0.42, 0.06), 4.5)
    for t, (r, z) in enumerate(((1.6, 1.9), (1.25, 2.7), (0.9, 3.4), (0.5, 3.95))):
        T.append(k.torus(f"stand_ring{t}", r, 0.07, (sx, sy, sz + z), brass, seg=48, minor=6))
        T.append(k.cyl(f"stand_tray{t}", r, 0.06, (sx, sy, sz + z - 0.06), brass, seg=40))
        n = int(10 + r * 14)
        for q in range(n):
            a = 2 * math.pi * q / n
            f = k.sphere(f"stand_flame{t}_{q}", 0.11, (sx + r * math.cos(a), sy + r * math.sin(a), sz + z + 0.14), sflame, seg=8,
                         scale=(0.9, 0.9, 2.0))
            f.visible_shadow = False
            k.tag(f, "stand")
    for o in T:
        k.tag(o, "stand")
    sh = k.sphere("stand_halo", 2.0, (sx, sy, sz + 3.0), halo_m, seg=20, scale=(1, 1, 1.1))
    sh.visible_shadow = False
    k.tag(sh, "halos")
    k.light("POINT", (sx, sy + 1.2, sz + 3.0), color=(1.0, 0.5, 0.12), energy=1800, size=0.6)
    # crowd: black silhouettes on the landing and lowest steps, between camera and fire
    sil = k.emission("crowd_black", (0.004, 0.003, 0.002), 1.0)
    C = []
    for i in range(130):
        y = rnd.uniform(13.8, 19.5)
        x = rnd.uniform(-9, 9)
        if (x - sx) ** 2 + (y - sy) ** 2 < 2.5 ** 2:
            continue
        z = top_at(y)
        hh = rnd.uniform(1.55, 1.85)
        C.append(k.cyl(f"cb{i}", 0.22, hh - 0.35, (x, y, z), sil, seg=8, r2=0.24))
        C.append(k.sphere(f"cs{i}", 0.3, (x, y, z + hh - 0.38), sil, seg=8, scale=(1, 0.6, 0.38)))   # shoulders
        C.append(k.sphere(f"ch{i}", 0.14, (x, y, z + hh - 0.1), sil, seg=8))
    k.tag(k.join(C, "crowd"), "crowd")
    # one diffuse spotlight halo with a few thin soft shafts from upper left (away from the camera)
    for o in k.light_rays((9, 4, 16), (-1, 10, 2), n=4, length=18, spread=7, width=(0.1, 0.2), color=(1.0, 0.55, 0.2),
                          strength=0.12, seed=2, name="godray"):
        k.tag(o, "rays")
    k.light("SPOT", (12, 2, 18), color=(1.0, 0.6, 0.25), energy=15000, size=3, target=(0, 10, 2), spot=35, blend=1.0)
    # warm smoke glow just behind the crowd so the heads cut black against it, plus a faint amber haze high up
    back = k.glow_falloff("crowd_backglow", (1.0, 0.42, 0.1), 0.8, 2.0)
    for i, x in enumerate((-6, 0, 6)):
        o = k.sphere(f"backglow{i}", 3.2, (x, 12.4, 2.2), back, seg=20, scale=(1.4, 0.4, 0.55))
        o.visible_shadow = False
        k.tag(o, "smoke")
    k.light("POINT", (0, 12.8, 1.6), color=(1.0, 0.45, 0.12), energy=2500, size=2.0)
    hz = k.glow_falloff("high_haze", (0.55, 0.26, 0.08), 0.35, 1.5)
    for i, x in enumerate((-5, 4)):
        o = k.sphere(f"haze{i}", 6, (x, 0, 11), hz, seg=16, scale=(1.4, 0.6, 0.7))
        o.visible_shadow = False
        k.tag(o, "smoke")
    k.camera((1.5, 25.0, 7.2), (-0.8, 9.0, 3.6), lens=32)
    k.post(mist=(14, 40, (0.4, 0.2, 0.07), 0.35), bloom=0.5, bloom_threshold=1.2, vignette=0.4, contrast=14, saturation=1.1)
