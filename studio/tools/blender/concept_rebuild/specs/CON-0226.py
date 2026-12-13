"""CON-0226 Extreme wide aerial sanctuary: colossal moss-covered Hanuman monument beside hilltop shikhara temple & waterfalls."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Colossal Mossy Hanuman Monument & Mountain Temple"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal moss-covered Hanuman stone monument overlooking gorge", src="description", tags=["monument"], min=0.04, where="left"),
    dict(item="Hilltop shikhara temple complex perched beside the monument", src="description", tags=["temple"], min=0.025, where="right"),
    dict(item="Cascading multi-tier waterfalls plunging down mountain gorge", src="description / style", tags=["waterfalls"], min=0.015),
    dict(item="Lush moss-emerald jungle cliffs and misty Himalayan valleys", src="lighting_plan", tags=["gorges"], min=0.35),
    dict(item="Sweeping elevated aerial establishing framing", src="camera_plan", cam=dict(lens_max=32, z_min=8.0)),
    dict(item="Diffused silver-gold god-rays piercing storm clouds across wet stone", src="lighting_plan", visual=True),
    dict(item="Sacred overgrown Gandhamadana grandeur (Hanuman built from primitives; no Hanuman rig)", src="style / palette", visual=True),
]
VISUAL = {5: "fail: soft overcast light only; the few thin rays read as pale blades near the monument, with no storm clouds or wet-stone sheen",
          6: "partial: moss-capped Hanuman monument, shikhara temple and a twin waterfall in a gorge give the layout, but the cliffs are flat green boxes, the peaks low-poly cones and the primitive Hanuman reads as a blob, so the grandeur is weak"}


def _hanuman_monument(k, loc, stone_m, moss_m):
    parts = [
        k.box("hm_plinth", (12, 12, 3.5), (0, 0, 1.75), stone_m),
        k.cyl("hm_legs", 4.2, 6.5, (0, 0, 3.5), stone_m, seg=14, r2=3.4),
        k.sphere("hm_chest", 4.4, (0, -0.4, 13.0), stone_m, seg=16, scale=(1.25, 0.85, 1.15)),
        k.sphere("hm_moss_cap", 4.2, (0, 0.0, 16.5), moss_m, seg=14, scale=(1.1, 0.85, 0.55)),
        k.sphere("hm_head", 2.4, (0, -0.9, 19.8), stone_m, seg=16, scale=(0.95, 1.15, 1.1)),
        k.cyl("hm_crown", 1.8, 3.6, (0, -0.6, 21.6), stone_m, seg=12, r2=0.65),
        k.cyl("hm_armL", 1.25, 7.5, (-4.8, -1.2, 10.5), stone_m, seg=10, rot=(18, 12, 0)),
        k.cyl("hm_armR", 1.25, 7.5, (4.8, -1.2, 10.5), stone_m, seg=10, rot=(18, -12, 0)),
        k.cyl("hm_gada_shaft", 0.45, 12.0, (5.8, -2.5, 3.5), stone_m, seg=10),
        k.sphere("hm_gada_head", 2.1, (5.8, -2.5, 16.2), stone_m, seg=14),
        k.torus("hm_tail", 6.5, 0.75, (-1.5, 4.5, 14.0), moss_m, rot=(78, 15, 0), seg=36, minor=8),
    ]
    h = k.join(parts, "monument")
    k.displace(h, 0.35, 1.8, 7)
    h.location = loc
    h.rotation_euler = (0, 0, math.radians(-18))
    return h


def build(k):
    import bpy
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.16, 0.22, 0.28), horizon=(0.54, 0.58, 0.56), ground=(0.04, 0.07, 0.04), strength=0.78)

    # Moss-emerald mountain gorges & weathered grey-ochre stone
    gorge_m = k.mat_noise("emerald_gorge", (0.04, 0.11, 0.04), (0.12, 0.22, 0.08), scale=0.12, rough=0.88, bump=0.55)
    stone_m = k.mat_noise("hanuman_stone", (0.20, 0.20, 0.18), (0.34, 0.32, 0.28), scale=0.4, rough=0.85, bump=0.55)
    moss_m = k.mat_noise("moss_coat", (0.06, 0.16, 0.05), (0.14, 0.26, 0.09), scale=0.8, rough=0.9, bump=0.4)

    g_objs = [
        k.plane("gorge_valley", 360, 360, (0, 60, -16), gorge_m),
        # cliffs used to overlap at x=1 and swallowed the waterfalls: open a ~9 m gorge with a back wall
        k.box("cliff_L", (34, 34, 24), (-21, 20, -4), gorge_m),
        k.box("cliff_R", (32, 34, 26), (21, 24, -3), gorge_m),
        k.box("gorge_back", (12, 8, 26), (0.5, 31, -4), gorge_m),
        k.mountains((0, 95, -10), 260, 48, depth=45, m=gorge_m, seed=11, peaks=9),
    ]
    for o in g_objs:
        k.tag(o, "gorges")

    # Colossal mossy Hanuman monument on left cliff
    k.tag(_hanuman_monument(k, (-11.0, 18.0, 8.0), stone_m, moss_m), "monument")

    # Hilltop shikhara temple complex on right ridge
    tp1 = k.spire((14.0, 22.0, 10.0), h=18.0, r=3.8, m=stone_m, tiers=8, name="temple_main")
    tp2 = k.spire((20.0, 25.0, 10.0), h=11.0, r=2.4, m=stone_m, tiers=6, name="temple_sub")
    tp3 = k.city_blocks((15.0, 22.0), (6, 5), n=10, h=(2.5, 5.0), m=stone_m, seed=2)
    tp3.location.z += 10.0  # city_blocks takes a 2-tuple centre and builds at z=0
    for o in (tp1, tp2, tp3):
        k.tag(o, "temple")

    # Multi-tier waterfalls plunging down central gorge between cliffs
    water_m = k.mat("waterfall_foam", (0.78, 0.88, 0.92), rough=0.15, emit=(0.65, 0.82, 0.88), emit_strength=1.2)
    for wx, wy, z0, z1 in ((-1.4, 26.6, 9.0, -14.0), (2.3, 26.8, 9.0, -14.0)):
        wf = k.ribbon(f"fall_{wx}", [(wx, wy, z0), (wx, wy - 1.2, (z0 + z1) / 2), (wx, wy - 2.0, z1)],
                      [2.2, 3.2, 4.4], water_m, up=(0, -1, 0))
        k.tag(wf, "waterfalls")
    spray = k.motes((0.4, 24.0, -10.0), (4.5, 3.0, 4.0), n=120, r=(0.15, 0.45), color=(0.82, 0.90, 0.94), strength=2.5, seed=3, name="spray")
    k.tag(spray, "waterfalls")

    # Silver-gold god-rays piercing mountain mist
    for r in k.light_rays((-18, 45, 42), (4, 18, 2), n=8, length=55, spread=12, width=(0.4, 1.6),
                          color=(1.0, 0.94, 0.80), strength=0.8, seed=7, name="mtn_rays"):
        k.tag(r, "gorges")
    k.sun(azimuth=-48, elevation=34, color=(1.0, 0.92, 0.78), strength=3.8, angle=6.0)
    k.light("AREA", (0.0, -18.0, 22.0), color=(0.65, 0.78, 0.88), energy=1800, size=14.0, target=(0, 20, 10))

    k.camera((0.0, -34.0, 18.0), (0.0, 18.0, 10.0), lens=26)
    k.post(mist=(26, 150, (0.52, 0.58, 0.62), 0.58), bloom=0.35, bloom_threshold=0.9, contrast=8, vignette=0.22)
