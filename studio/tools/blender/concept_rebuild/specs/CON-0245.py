"""CON-0245 Patala / Naga-loka cavern: tiny silhouette on a central rock ledge under a soaring glowworm vault,
one warm amber torch alcove behind him, silky teal stream, low river-level camera looking up."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Glowworm Vault of Patala: Tiny Silhouette on the Ledge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiny silhouetted human figure centred on a rocky ledge for colossal scale", src="description", tags=["figure"], min=0.0004, where="center"),
    dict(item="Soaring cavern vault of wet dark rock", src="description / camera", tags=["cave"], min=0.3),
    dict(item="Dense electric-cyan glowworm bioluminescence overhead", src="lighting", tags=["glowworms"], min=0.003, where="upper_half"),
    dict(item="Subterranean stream with silky long-exposure teal water", src="camera / style", tags=["river"], min=0.05),
    dict(item="Single warm amber torch alcove behind the silhouette", src="lighting", tags=["torch"], min=0.0005),
    dict(item="Rocky ledge the figure stands on", src="description", tags=["ledge"], min=0.01),
    dict(item="Low river-level extreme-wide perspective looking up into the vault", src="camera", cam=dict(z_max=1.5, pitch_min=4, lens_max=28)),
    dict(item="Near-total darkness lit by cool cyan pinpoints, violet bounce and one warm amber core", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: near-black cavern with a dense cyan glowworm vault and one amber torch alcove; violet bounce barely reads, the silhouette is small and partly lost against the alcove glow"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(11)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.003, 0.006), horizon=(0.0, 0.004, 0.006), strength=0.2)
    rock = k.mat_noise("wet_rock", (0.006, 0.008, 0.01), (0.035, 0.04, 0.045), scale=1.2, rough=0.25, bump=0.8)
    C, R = (0, 34, -4), (34, 46, 30)
    vault = k.sphere("vault", 1.0, C, rock, seg=64, scale=R)
    from mathutils import Matrix
    vault.data.transform(Matrix.Diagonal((*R, 1.0)))     # bake the scale so displacement stays in metres
    vault.scale = (1, 1, 1)
    k.displace(vault, strength=3.5, size=5.0, seed=3)
    k.tag(vault, "cave")
    # flanking buttresses / stalactite masses that funnel the eye to the ledge
    walls = []
    for i in range(14):
        sx = -1 if i % 2 else 1
        y = 8 + i * 4.0
        walls.append(k.sphere(f"bank{i}", rnd.uniform(3, 5), (sx * rnd.uniform(13, 18), y, rnd.uniform(-1, 2)), rock, seg=24,
                              scale=(1.0, 1.4, rnd.uniform(1.2, 2.0))))
    for i in range(16):
        x, y = rnd.choice((-1, 1)) * rnd.uniform(7, 20), rnd.uniform(14, 60)
        walls.append(k.cyl(f"stal{i}", rnd.uniform(0.5, 1.6), rnd.uniform(4, 10), (x, y, 26), rock, seg=8, r2=0.05,
                           rot=(180, 0, 0)))
    for o in walls:
        k.displace(o, strength=1.2, size=2.0, seed=len(o.name))
        k.tag(o, "cave")
    # stream: glassy teal water with silky streaks
    water = k.mat("stream", (0.01, 0.06, 0.07), rough=0.04, spec=0.8)
    k.tag(k.plane("river", 40, 80, (0, 30, 0), water), "river")
    for i in range(30):
        x = rnd.uniform(-5, 5)
        y0 = rnd.uniform(0, 40)
        st = k.ribbon(f"silk{i}", [(x, y0, 0.03), (x + rnd.uniform(-0.6, 0.6), y0 + 6, 0.03), (x + rnd.uniform(-1, 1), y0 + 12, 0.03)],
                      [rnd.uniform(0.05, 0.3)] * 3, k.emission(f"silk_m{i}", (0.3, 0.85, 0.9), 0.25))
        k.tag(st, "river")
    # central rock ledge rising out of the stream
    ledge = k.join([k.sphere("ledge_a", 3.2, (0, 36, 1.0), rock, seg=32, scale=(1.3, 1.0, 1.1)),
                    k.box("ledge_top", (3.6, 3.0, 1.2), (0, 36, 4.3), rock),
                    k.sphere("ledge_b", 2.2, (2.5, 37, 0.3), rock, seg=24)], "ledge")
    k.displace(ledge, strength=0.4, size=0.9, seed=5)
    k.tag(ledge, "ledge")
    # tiny silhouette on the ledge (kit soldier as a black cut-out, 1.8 m)
    fig = k.kit("krk_pandava_archer", (0, 34.9, 5.15), face=0, scale=1.15, m=k.silhouette_mat("fig_sil", (0.003, 0.003, 0.004)))
    k.tag(fig, "figure")
    # torch alcove in the rock wall right behind him
    alc = k.sphere("alcove", 2.0, (0, 41.5, 5.5), k.mat("alcove_m", (0.25, 0.1, 0.03), rough=0.7), seg=24, scale=(1.0, 0.4, 1.3))
    flame = k.sphere("torch_flame", 0.18, (0, 40.9, 5.6), k.emission("flame", (1.0, 0.55, 0.15), 60), scale=(0.8, 0.8, 1.6))
    halo = k.sphere("torch_glow", 1.6, (0, 41.0, 5.6), k.glow_falloff("torch_glow_m", (1.0, 0.5, 0.12), 4.0, 2.2), seg=24)
    halo.visible_shadow = False
    for o in (alc, flame, halo):
        k.tag(o, "torch")
    k.light("POINT", (0, 40.6, 5.6), color=(1.0, 0.5, 0.15), energy=900, size=0.3)
    # glowworm vault: thousands of cyan pinpoints on the ceiling, some violet/emerald
    pts = a4.dome_points(C, R, 4500, zmin=0.2, ymin=-0.6, inset=0.93, seed=2)
    k.tag(a4.point_glows(k, pts, r=(0.04, 0.1), color=(0.05, 0.85, 1.0), strength=5, seed=1, name="glowworms"), "glowworms")
    pts2 = a4.dome_points(C, R, 900, zmin=0.15, ymin=-0.4, inset=0.92, seed=7)
    k.tag(a4.point_glows(k, pts2, r=(0.04, 0.1), color=(0.2, 1.0, 0.6), strength=4, seed=3, name="glowworms_em"), "glowworms")
    # dangling glowworm threads near the camera
    thr = []
    for i in range(60):
        x, y = rnd.uniform(-12, 12), rnd.uniform(6, 30)
        z1 = 24 - abs(x) * 0.6
        thr.append((x, y, z1 - rnd.uniform(0.5, 3)))
    k.tag(a4.point_glows(k, thr, r=(0.06, 0.12), color=(0.1, 0.9, 1.0), strength=12, seed=4, name="glowworm_drops"), "glowworms")
    # cool cyan bounce from the vault and soft violet fill
    k.light("AREA", (0, 30, 22), color=(0.2, 0.8, 1.0), energy=90, size=30, target=(0, 30, 0))
    k.light("AREA", (-10, 10, 6), color=(0.5, 0.35, 1.0), energy=150, size=10, target=(0, 36, 3))
    k.camera((0.3, 11.0, 0.7), (0, 36, 7.5), lens=24, dof_target=(0, 36, 5), fstop=11)
    k.post(mist=(20, 60, (0.02, 0.08, 0.11), 0.25), bloom=0.45, bloom_threshold=1.2, vignette=0.35, contrast=8, saturation=1.1)
