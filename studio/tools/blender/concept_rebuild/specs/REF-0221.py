"""REF-0221 Reel rebuild: the guard-lined hall reveal: Hastinapura Sabha's white marble nave with a sapphire carpet, blue
and gold banners, armoured guards lining both sides, tall doors at the far end open to cool daylight that pours down
the hall; Arjuna returns, walking up the carpet. Symmetric wide, slow push-in beat."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Homecoming Down the Sabha Nave"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Grand pillared marble hall (Hastinapura Sabha)", src="blender_tasks / shot_scale", tags=["hall"], min=0.2),
    dict(item="Royal sapphire-blue carpet down the nave", src="palette / middle_beats", tags=["carpet"], min=0.04),
    dict(item="Banner array of sapphire and gold", src="blender_tasks", tags=["banners"], min=0.03),
    dict(item="Guards lining both sides of the hall", src="start/middle beats", tags=["guards"], min=0.02),
    dict(item="Returning hero on the carpet", src="mahabharata_application", tags=["arjuna"], min=0.002),
    dict(item="Tall doors open to cool daylight with volumetric beams", src="lighting / vfx", tags=["doors"], min=0.01),
    dict(item="Wide symmetric eye-level establishing framing", src="camera_angle", cam=dict(lens_max=28)),
    dict(item="Cool slate/marble white, sapphire blue, obsidian, warm antique gold trim; solemn cool light", src="palette / lighting", visual=True),
]
VISUAL = {7: "pass: cool marble nave, sapphire carpet and banners, obsidian-steel guards, gold carpet trim, cool daylight pouring from the doors; Arjuna small at mid-hall; no close-up emotional beat (wide establishing beat chosen)"}


def build(k):
    import bpy
    rnd = random.Random(1)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.6, 0.8), horizon=(0.85, 0.9, 1.0), ground=(0.5, 0.55, 0.6), strength=0.5)
    marble = k.mat_noise("marble", (0.62, 0.64, 0.68), (0.9, 0.9, 0.92), scale=3, rough=0.3, bump=0.1)
    slate = k.mat_noise("slate", (0.15, 0.17, 0.2), (0.35, 0.37, 0.42), scale=2, rough=0.6, bump=0.2)
    gold = k.mat("gold", (0.79, 0.6, 0.25), 0.3, metal=1.0)
    L, W, H = 60, 16, 13
    for o in k.hall(length=L, width=W, h=H, spacing=6, m=marble, wall_m=slate, back_wall=True, roof=True):
        k.tag(o, "hall")
    # remove the closed end wall: replace it with a wall that has a tall open doorway
    end = bpy.data.objects.get("hall_end")
    if end:
        bpy.data.objects.remove(end)
    ny = (L // 6) * 6 + 1
    for sx in (-1, 1):
        k.tag(k.box(f"endwall{sx}", (W / 2 + 1, 0.8, H + 8), (sx * (W / 4 + 2.75), ny, (H + 8) / 2), slate), "hall")
    k.tag(k.box("endtop", (6, 0.8, H + 8 - 14), (0, ny, 14 + (H + 8 - 14) / 2), slate), "hall")
    # floor
    k.plane("floor", W + 8, L + 10, (0, L / 2, 0), k.mat_noise("floor", (0.5, 0.52, 0.56), (0.8, 0.8, 0.82), scale=1, rough=0.25))
    k.tag(k.plane("carpet", 4.5, L + 2, (0, L / 2, 0.02), k.mat_noise("carpet", (0.06, 0.1, 0.3), (0.14, 0.24, 0.48), scale=8, rough=0.9)), "carpet")
    for sx in (-1, 1):
        k.tag(k.plane(f"ctrim{sx}", 0.25, L + 2, (sx * 2.35, L / 2, 0.025), gold), "carpet")
    # doors open outward + blazing daylight beyond
    dm = k.mat_noise("doorwood", (0.02, 0.02, 0.03), (0.08, 0.08, 0.1), scale=2, rough=0.5)
    for sx in (-1, 1):
        d = k.box(f"door{sx}", (3.0, 0.4, 13.5), (sx * 4.3, ny + 1.5, 6.75), dm)
        d.rotation_euler = (0, 0, math.radians(sx * 60))
        k.tag(d, "doors")
    k.tag(k.plane("daylight", 8, 16, (0, ny + 4, 7), k.emission("day", (0.85, 0.92, 1.0), 6), rot=(90, 0, 0)), "doors")
    k.light("SPOT", (0, ny + 3, 12), color=(0.8, 0.9, 1.0), energy=60000, spot=40, target=(0, 20, 0))
    k.volume_box((W, L, H + 4), (0, L / 2, (H + 4) / 2), density=0.004, color=(0.85, 0.9, 1.0))
    # banner array between the pillars: sapphire cloth with gold edge and emblem
    blue = k.mat("banner", (0.08, 0.16, 0.5), 0.8)
    for i in range(1, L // 6):
        for sx in (-1, 1):
            y = i * 6 - 3
            k.tag(k.box(f"ban{i}{sx}", (0.05, 1.6, 7), (sx * (W / 2 - 0.2), y, H - 3.5), blue), "banners")
            k.tag(k.box(f"bant{i}{sx}", (0.06, 1.7, 0.25), (sx * (W / 2 - 0.2), y, H - 0.1), gold), "banners")
            k.tag(k.sphere(f"bane{i}{sx}", 0.4, (sx * (W / 2 - 0.25), y, H - 3), gold, seg=12, scale=(0.2, 1, 1)), "banners")
    # guards lining both sides of the carpet, facing inward
    src = k.kit("krk_kaurava_soldier", (-3.6, 6, 0), 90, scale=1.15, m=k.mat("guard_steel", (0.05, 0.06, 0.09), 0.35, metal=0.7))
    G = [src]
    for i in range(16):
        for sx in (-1, 1):
            if i == 0 and sx == -1:
                continue
            G.append(k.instance(src, (sx * 3.6, 6 + i * 3.0, 0), -90 * sx, scale=1.15))
    for g in G:
        k.tag(g, "guards")
    # Arjuna walking up the carpet toward camera, backlit by the doorway
    k.hero("arjuna", (0, 11, 0), 0, "stand")
    import _agent3; _agent3.no_hero_subsurf()
    k.light("AREA", (2, 5, 4), color=(1.0, 0.8, 0.5), energy=300, size=2, target=(0, 11, 1.5))
    k.camera((0, -4, 3.2), (0, 40, 5.5), lens=24)
    k.post(mist=(25, 70, (0.7, 0.76, 0.88), 0.15), bloom=0.7, bloom_threshold=0.9, kuwahara=4, vignette=0.3, contrast=8,
           tint=(0.9, 0.95, 1.05, 0.08))
