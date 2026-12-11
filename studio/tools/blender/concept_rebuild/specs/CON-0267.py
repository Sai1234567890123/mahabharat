"""CON-0267 Govardhana / Vanaparva floating mountain scale reference: extreme wide low-level shot peering past blurred
yellow foreground wildflowers toward an entire lush pine-and-waterfall mountain peak hovering above rocky ground on a
colossal russet-furred hero's raised shoulders. No Hanuman rig exists: the Karna rig in russet fur tones stands in."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Monumental Mountain Peak Hovering Above Giant Bearer and Wildflowers"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Entire lush rocky mountain peak with pine trees floating in upper frame", src="original_shot_description", tags=["mountain"], min=0.16, where="upper_half"),
    dict(item="Cascading silver-white waterfalls falling from the mountain cliffs", src="original_shot_description / lighting_plan", tags=["waterfalls"], min=0.01),
    dict(item="Giant bearer beneath holding the levitating mountain on raised shoulders", src="original_shot_description", tags=["bearer"], min=0.008),
    dict(item="Blurred yellow foreground wildflowers framing the bottom edge", src="camera_plan / style", tags=["flowers"], min=0.025, where="bottom"),
    dict(item="Rocky Himalayan ground receiving the massive mountain shadow", src="lighting_plan", tags=["ground"], min=0.08),
    dict(item="Low ground-level vantage with shallow-DOF foreground bokeh", src="camera_plan", cam=dict(z_max=1.2, dof=True)),
    dict(item="Natural overcast Himalayan daylight with mossy olive, wet slate granite, silver waterfall white, and warm russet tones", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(267)
    k.render_setup(samples=20, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.36, 0.43, 0.52), horizon=(0.74, 0.78, 0.82), ground=(0.14, 0.16, 0.14), strength=1.4)
    k.sun(azimuth=40, elevation=56, color=(0.95, 0.97, 1.0), strength=2.6, angle=35)
    k.ground(size=350, c1=(0.08, 0.09, 0.08), c2=(0.18, 0.2, 0.16), scale=0.35, bump=0.7)
    # rocky terrain crags on the ground
    slate_m = k.mat_noise("wet_slate", (0.08, 0.09, 0.1), (0.2, 0.21, 0.22), scale=0.45, rough=0.35, bump=0.8)
    moss_m = k.mat_noise("moss_rock", (0.09, 0.14, 0.06), (0.22, 0.28, 0.12), scale=0.35, rough=0.7, bump=0.7)
    for i, (rx, ry, rr) in enumerate([(-8, 20, 3.0), (9, 22, 2.8), (-4, 34, 4.0), (7, 36, 3.5)]):
        rk = k.sphere(f"g_rock{i}", rr, (rx, ry, 0.2), slate_m, seg=14, scale=(1.5, 1.2, 0.5))
        k.displace(rk, strength=0.6, size=1.0, seed=i)
        k.tag(rk, "ground")
    # colossal russet-furred mountain bearer underneath (Karna rig stands in; Hanuman rig unavailable)
    fur_m = k.mat_noise("russet_fur", (0.24, 0.1, 0.04), (0.45, 0.22, 0.09), scale=8.0, rough=0.85, bump=0.5)
    k.hero("karna", (0.0, 26.0, 0.0), -8, "arms_raised", scale=3.1, tag_name="bearer", silhouette=fur_m)
    # floating lush mountain peak (hovered above his raised palms at z=6.2..28)
    mtn = []
    base_crag = k.sphere("peak_base", 12.0, (0.0, 27.5, 12.0), slate_m, seg=28, scale=(1.55, 1.1, 0.65))
    k.displace(base_crag, strength=2.6, size=3.2, seed=11)
    upper_peak = k.cyl("peak_summit", 14.5, 17.5, (0.0, 28.0, 11.5), moss_m, seg=16, r2=2.2)
    k.displace(upper_peak, strength=2.4, size=3.5, seed=12)
    snow_cap = k.cyl("peak_snow", 4.6, 5.0, (0.0, 28.0, 24.5), k.mat("snow", (0.85, 0.88, 0.92), rough=0.6), seg=12, r2=0.5)
    k.displace(snow_cap, strength=0.6, size=1.5, seed=13)
    mtn += [base_crag, upper_peak, snow_cap]
    # lush emerald pine trees clinging to the floating peak
    pine_m = k.mat_noise("pine_needle", (0.04, 0.14, 0.05), (0.1, 0.24, 0.09), scale=2.0, rough=0.8)
    for i in range(22):
        px = rnd.uniform(-13.5, 13.5)
        pz = 14.0 + (1.0 - abs(px) / 16.0) * 8.5 + rnd.uniform(-1.5, 1.5)
        py = 22.0 + abs(px) * 0.45 + rnd.uniform(-1.5, 1.5)
        mtn.append(k.cyl(f"pine{i}", rnd.uniform(0.7, 1.3), rnd.uniform(2.8, 4.8), (px, py, pz), pine_m, seg=8, r2=0.05))
    for o in mtn:
        k.tag(o, "mountain")
    # cascading silver-white waterfalls + spray mist clouds
    wf_m = k.mat("waterfall_white", (0.82, 0.88, 0.92), rough=0.25, emit=(0.8, 0.88, 0.95), emit_strength=0.65)
    spray_m = k.glow_falloff("spray_mist", (0.85, 0.9, 0.95), 0.9, 1.5)
    wfs = []
    for i, (wx, wy, wz0, wz1) in enumerate([(-6.2, 20.5, 17.5, 1.0), (4.8, 21.2, 16.0, 0.8), (9.5, 23.0, 14.5, 1.2)]):
        wfs.append(k.ribbon(f"wf{i}", [(wx, wy, wz0), (wx + 0.3, wy - 1.4, (wz0 + wz1) * 0.55), (wx - 0.2, wy - 2.0, wz1)],
                            [1.1, 1.4, 1.8], wf_m, up=(0, 1, 0)))
        sp = k.disc(f"wf_spray{i}", 3.2, (wx, wy - 2.2, wz1 + 1.2), spray_m, rot=(90, 0, 0), seg=24)
        sp.visible_shadow = False
        wfs.append(sp)
    for o in wfs:
        k.tag(o, "waterfalls")
    # blurred yellow & pink foreground wildflowers + grass tufts right in front of the lens
    grass_m = k.mat("fg_grass", (0.08, 0.2, 0.05), rough=0.65)
    yel_m = k.mat("wildflower_y", (0.95, 0.8, 0.08), rough=0.45, emit=(0.95, 0.78, 0.1), emit_strength=0.3)
    pnk_m = k.mat("wildflower_p", (0.92, 0.45, 0.58), rough=0.45)
    flw = [k.grass((0, -1.8, 0), (3.5, 1.6), n=900, h=(0.35, 0.85), m=grass_m, seed=267)]
    for i in range(45):
        fx, fy = rnd.uniform(-2.8, 2.8), rnd.uniform(-3.4, -0.5)
        fz = rnd.uniform(0.28, 0.78)
        flw.append(k.sphere(f"flw{i}", rnd.uniform(0.05, 0.11), (fx, fy, fz),
                            yel_m if i % 4 != 0 else pnk_m, seg=8, scale=(1.2, 1.0, 0.5)))
    for o in flw:
        k.tag(o, "flowers")
    k.light("AREA", (0.0, 12.0, 8.0), color=(0.78, 0.84, 0.92), energy=6000, size=14.0, target=(0, 26, 4))
    k.camera((0.0, -4.6, 0.58), (0.0, 27.0, 11.5), lens=28, dof_target=(0.0, 26.0, 10.0), fstop=2.8)
    k.post(mist=(18, 95, (0.68, 0.74, 0.78), 0.45), bloom=0.3, bloom_threshold=1.2, vignette=0.25, contrast=8, saturation=1.08)
