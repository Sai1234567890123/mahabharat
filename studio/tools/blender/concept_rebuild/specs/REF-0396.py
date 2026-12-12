"""REF-0396 end beat as a Mahabharata frame (9:16): after the clash on rain-drowned Kurukshetra, a rain-streaked
chest-up close-up of Karna amid heavy falling rain, the silent ranks of both armies a dark blur behind him. Cold
desaturated teal-green storm key, razor-sharp white back-rim on wet armour and streaks of backlit droplets.
(No other film's characters, costumes or text: Karna rig, kit soldiers, no lyric overlays.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna in the storm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Rain-streaked close-up of the duelist (Karna) amid falling rain", src="end_beats / shot_scale", tags=["karna"], min=0.12, where="center"),
    dict(item="Heavy multi-tiered rain streaks across the frame", src="vfx_elements", tags=["rain"], min=0.01),
    dict(item="Silent army ranks flanking the duel, blurred behind", src="mahabharata_application", tags=["army"], min=0.01),
    dict(item="Wet obsidian ground with puddles", src="palette / vfx_elements", tags=["ground"], min=0.03),
    dict(item="Tight close-up framing, shallow focus", src="shot_scale / camera_angle", cam=dict(lens_min=60, dof=True)),
    dict(item="Cold desaturated teal-green storm key with razor-sharp white rims and backlit droplets", src="lighting", visual=True),
    dict(item="Desaturated teal-green, storm slate grey, wet obsidian black, silver-white spray", src="palette", visual=True),
]
# auto passes for "army" and "ground" are thin: the ranks are a dark blur at frame left and the wet ground only shows
# as the grey lower edge, not readable puddles.
VISUAL = {
    5: "partial: cold desaturated teal-grey key and backlit rain streaks read, but the back-rims are soft (no razor-sharp white edge on the armour) and the near droplets bokeh into large white hexagons",
    6: "pass: desaturated teal-green and storm slate, near-black wet armour, silver-white rain; the gold crown and sun-emblem are the only warm notes",
}


def build(k):
    import bpy
    import _agent2 as a2
    k.render_setup(samples=20, style="photoreal", exposure=-0.2)
    k.world_sky(zenith=(0.12, 0.17, 0.16), horizon=(0.32, 0.4, 0.38), ground=(0.03, 0.04, 0.04), strength=0.8)
    wet = k.mat_noise("wet", (0.01, 0.014, 0.014), (0.05, 0.065, 0.06), scale=1.5, rough=0.12, bump=0.15)
    g = k.plane("wet_ground", 300, 300, (0, 0, 0), wet)
    k.tag(g, "ground")
    h = k.hero("karna", (0, 0, 0), face=8, pose_name="calm_stance", tag_name="karna")
    hp = a2.head_pos(h)
    a2.tint_hero(h, (0.35, 0.45, 0.42), fac=0.35, blend="SATURATION")
    # rims: two strong cold lights behind, soft teal key in front
    k.light("AREA", (-1.8, 2.5, hp.z + 0.8), (0.85, 1.0, 0.98), 500, 1.0, target=hp)
    k.light("AREA", (1.8, 2.2, hp.z + 0.5), (0.85, 1.0, 0.98), 400, 1.0, target=hp)
    k.light("AREA", (0.8, -3.0, hp.z + 1.0), (0.55, 0.8, 0.75), 80, 2.5, target=hp)
    sil = k.silhouette_mat("army_m", (0.02, 0.03, 0.03))
    for i, y in enumerate((14, 20)):
        k.soldier_line(-12, -2.5, y, 8, kind="krk_kaurava_soldier", m=sil, seed=i, face=0, tag_name="army")
        k.soldier_line(2.5, 12, y, 8, kind="krk_pandava_archer", m=sil, seed=10 + i, face=180, tag_name="army")
    # rain in three depth tiers, backlit droplets near the rims
    a2.rain((0, 0.1, hp.z), (0.8, 0.25, 0.8), n=70, length=(0.08, 0.2), width=0.002, strength=3.0, seed=1, name="rain_a")
    a2.rain((0, 3, hp.z), (3.0, 2.0, 2.5), n=400, length=(0.3, 0.8), width=0.008, strength=2.0, seed=2, name="rain_b")
    a2.rain((0, 12, 3), (12, 6, 5), n=900, length=(0.8, 2.0), width=0.02, strength=1.2, seed=3, name="rain_c")
    for n in ("rain_a", "rain_b", "rain_c"):
        k.tag(bpy.data.objects[n], "rain")
    a2.embers((0, 0.4, hp.z - 0.3), (0.6, 0.3, 0.6), n=35, color=(0.9, 1.0, 1.0), strength=2, seed=5, name="droplets")
    k.camera((0.15, -2.2, hp.z + 0.05), (0, 0, hp.z - 0.08), lens=70, dof_target=hp, fstop=2.0)
    k.post(mist=(6, 30, (0.25, 0.33, 0.32), 0.45), bloom=0.25, vignette=0.35, tint=(0.6, 0.85, 0.8, 0.25),
           saturation=0.55, contrast=12, grain=0.03)
