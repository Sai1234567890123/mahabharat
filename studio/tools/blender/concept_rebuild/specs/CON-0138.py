"""CON-0138 Commander inspection / Duryodhana or Bhishma walking before Akshauhini ranks at dawn. Photorealistic
UE5 historical cinema: low-angle rear OTS tracking silhouette of weathered bronze-armored commander with crimson cloak
facing ranked Akshauhini soldiers, war tents, banners, and flickering torches in cool twilight blue-hour haze."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Dawn Inspection of Akshauhini Ranks in Twilight Haze"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armored commander in rear OTS foreground facing the ranks", src="original_shot_description / animation_requirements", tags=["commander"], min=0.05, where="left"),
    dict(item="Ranked Akshauhini soldiers, war tents, and crimson banners ahead", src="original_shot_description / style", tags=["ranks"], min=0.04),
    dict(item="Warm flickering torch flames and drifting ember sparks", src="lighting_plan / vfx_elements", tags=["torches"], min=0.004),
    dict(item="Cool slate-blue twilight depth haze across the camp", src="style lighting / vfx_elements", tags=["haze"], min=0.03),
    dict(item="Low-angle rear tracking shot behind commander", src="camera_plan / style", cam=dict(lens_min=30, z_max=1.6, pitch_min=0)),
    dict(item="Steel-blue twilight hour contrasting with metallic bronze speculars and warm torchlight", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "pass: steel-blue twilight sky and haze against warm torch flames and embers; bronze reads as dark silhouette with only faint speculars on the commander",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.06, 0.1, 0.18), horizon=(0.24, 0.34, 0.48), ground=(0.04, 0.05, 0.07), strength=1.0,
                sun_dir=(0.15, 1.0, 0.08), sun_color=(0.55, 0.72, 0.95), sun_glow=1.2, glow_size=0.012)
    k.sun(azimuth=170, elevation=10, color=(0.58, 0.76, 1.0), strength=3.6, angle=3.0)

    k.ground(size=350, c1=(0.06, 0.07, 0.09), c2=(0.12, 0.12, 0.14), scale=0.45, rough=0.85, bump=0.4)

    # Commander walking toward the ranks (rear OTS on left)
    bronze = k.mat("cmd_bronze", (0.28, 0.2, 0.12), rough=0.32, metal=0.85)
    crim = k.mat("cmd_cloak", (0.48, 0.05, 0.06), rough=0.72)
    k.hero("karna", (-1.35, -1.0, 0.0), face=168, pose_name="stand", scale=1.05, silhouette=bronze, tag_name="commander")
    cloak = k.ribbon("cmd_cloak_r", [(-1.4, -0.85, 1.52), (-1.4, -1.08, 1.05), (-1.43, -1.22, 0.42)],
                     [0.42, 0.56, 0.65], crim, up=(0, 1, 0))
    k.tag(cloak, "commander")

    # Akshauhini ranks, war tents, chariots, and banners ahead
    iron = k.mat("iron_rank", (0.14, 0.15, 0.18), rough=0.42, metal=0.8)
    RK = k.soldier_line(-9.5, -1.2, 5.5, 8, kind="krk_kaurava_soldier", m=iron, seed=1)
    RK += k.soldier_line(1.8, 9.5, 5.5, 8, kind="krk_kaurava_soldier_b", m=iron, seed=2)
    RK += k.soldier_line(-11.0, 11.0, 9.5, 18, kind="krk_pandava_archer", m=iron, seed=3)
    RK.append(k.kit("krk_war_tent", (-6.2, 12.5, 0), face=25, scale=1.0))
    RK.append(k.kit("krk_war_tent", (6.8, 13.0, 0), face=-25, scale=1.0))
    RK.append(k.kit("krk_rank_chariot", (3.2, 11.5, 0), face=185, scale=1.0, m=iron))
    for bx, by in [(-2.4, 4.8), (2.4, 4.8), (-4.5, 8.5), (4.5, 8.5)]:
        RK.append(k.cyl(f"pole_{bx}", 0.04, 4.0, (bx, by, 0), iron, seg=8))
        RK.append(k.ribbon(f"ban_{bx}", [(bx, by, 3.9), (bx + 0.25, by, 2.8), (bx + 0.05, by, 1.8)], [0.4, 0.35, 0.1], crim, up=(0, 1, 0)))
    for o in RK:
        k.tag(o, "ranks")

    # Warm torches lining the inspection corridor + sparks
    TR = []
    for tx, ty in [(-1.8, 2.5), (1.8, 2.5), (-2.2, 6.8), (2.2, 6.8)]:
        TR.append(k.cyl(f"tpole_{tx}_{ty}", 0.035, 1.85, (tx, ty, 0), iron, seg=8))
        TR += A.flame_ribbon([(tx, ty, 1.82), (tx + 0.04, ty, 2.08), (tx - 0.03, ty, 2.34)], 0.24, name=f"tf_{tx}_{ty}", up=(0, 1, 0))
    TR.append(A.embers((0.0, 4.0, 1.8), (4.0, 4.0, 1.2), n=120, color=(1.0, 0.5, 0.12), strength=18, seed=138, streak=0.1))
    for o in TR:
        k.tag(o, "torches")

    # Twilight blue depth haze
    hz = A.haze_card("twilight_haze", (0.0, 12.0, 3.2), (28.0, 8.0), color=(0.34, 0.48, 0.68), alpha=0.22, rot=(90, 0, 0), strength=0.85)
    k.tag(hz, "haze")

    k.light("POINT", (-1.8, 2.3, 2.1), color=(1.0, 0.48, 0.1), energy=260, size=0.25)
    k.light("POINT", (1.8, 2.3, 2.1), color=(1.0, 0.48, 0.1), energy=260, size=0.25)
    k.light("SPOT", (1.2, 3.0, 2.8), color=(0.55, 0.78, 1.0), energy=950, size=0.4, target=(-1.35, -1.0, 1.45), spot=45)

    k.camera((-1.25, -3.1, 1.32), (0.35, 8.0, 1.6), lens=38)
    k.post(mist=(12, 85, (0.22, 0.3, 0.44), 0.42), bloom=0.55, contrast=10, saturation=0.92, vignette=0.28)
