"""CON-0129 Arcane-style painterly lookdev for a Kurukshetra army clash: extreme low-angle hero reveal of Arjuna at full
draw on the plain, armies and chariots charging behind; golden sunset rim from the left against slate-blue storm
clouds on the right; a magenta/cyan astra shockwave bursts in the midground, star-flare arrows streak across, golden
dust rings and embers at his feet. Painted brush look (kuwahara)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _agent2 as a2

TITLE = "Astra Clash on the Kurukshetra Plain (Arcane lookdev)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna low-angle hero reveal at full draw", src="camera_angle / description", tags=["arjuna"], min=0.04),
    dict(item="Kurukshetra army crowd and chariots clashing behind", src="required_assets / description", tags=["army"], min=0.03),
    dict(item="Magenta / cyan energy shockwave", src="vfx_elements", tags=["shockwave"], min=0.02),
    dict(item="Star-flare celestial arrows", src="vfx_elements", tags=["arrows"], min=0.004),
    dict(item="Golden dust ring and embers at his feet", src="vfx_elements", tags=["dust"], min=0.01),
    dict(item="Extreme low-angle hero camera", src="camera_angle", cam=dict(z_max=1.0, pitch_min=2)),
    dict(item="Golden sunset rim light against cool steel-blue storm shadows, emissive spell flashes", src="lighting_plan / lighting", visual=True),
    dict(item="Saturated jewel tones: amber, slate blue, bronze, magenta/cyan accents; painterly brushwork", src="palette / style", visual=True),
]
VISUAL = {
    6: 'pass: low amber sunset rim on Arjuna and the plain against slate-blue storm clouds, magenta/cyan shockwave and gold arrow flares glow',
    7: 'partial: amber, slate blue, bronze, magenta and cyan all present with kuwahara brushwork; armies are small dark silhouettes and his bow barely reads edge-on',
}


def build(k):
    import bpy
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.12, 0.22), horizon=(0.95, 0.5, 0.2), ground=(0.2, 0.14, 0.1), strength=1.1,
                sun_dir=(-0.9, 0.4, 0.12), sun_color=(1.0, 0.6, 0.25), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=200, elevation=9, color=(1.0, 0.62, 0.3), strength=4.5)
    k.ground(size=600, c1=(0.3, 0.2, 0.12), c2=(0.45, 0.32, 0.2), scale=0.5)
    # storm clouds massing on the right, warmer broken clouds on the left
    storm = k.mat("storm_m", (0.22, 0.3, 0.45), 0.9, emit=(0.16, 0.24, 0.42), emit_strength=0.6)
    warm = k.mat("warmcloud_m", (0.7, 0.38, 0.2), 0.9, emit=(1.0, 0.45, 0.15), emit_strength=0.4)
    a2.cloud_bank((60, 160, 55), (60, 15, 12), n=12, r=(14, 26), m=storm, seed=2, name="storm")
    a2.cloud_bank((-80, 170, 40), (40, 10, 8), n=8, r=(10, 18), m=warm, seed=5, name="warmclouds")
    # armies: Kaurava line charging from the right, Pandava line on the left, chariots in between
    sil = k.mat("army_m", (0.09, 0.07, 0.06), 0.8)
    k.soldier_line(4, 40, 40, 18, kind="krk_kaurava_soldier", m=sil, seed=1, face=150, tag_name="army")
    k.soldier_line(-40, -4, 46, 16, kind="krk_pandava_archer", m=sil, seed=2, face=-150, tag_name="army")
    k.soldier_line(-30, 30, 70, 22, kind="krk_kaurava_cavalry", m=sil, seed=3, face=180, tag_name="army")
    for i, (x, y, f) in enumerate(((14, 26, 120), (-16, 30, -110), (26, 52, 160))):
        k.tag(k.kit("krk_rank_chariot" if i != 1 else "krk_arjuna_chariot", (x, y, 0), f), "army")
    # Arjuna at full draw, low and close, aiming across frame right
    k.hero("arjuna", (-0.8, 0, 0), face=70, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    # astra shockwave: concentric magenta / cyan emissive rings where two astras meet, midground right
    mag = k.emission("mag", (1.0, 0.12, 0.7), 3.0)
    cya = k.emission("cya", (0.2, 0.9, 1.0), 3.0)
    core = k.emission("core", (1.0, 0.95, 0.85), 4.0)
    cen = (9, 30, 5)
    S = [a2.fractured_ring(cen, R=6.8, r=0.45, m=mag, face_to=(0, -6, 0.6), seg=96, name="shock_mag"),
         a2.fractured_ring(cen, R=4.8, r=0.36, gaps=((20, 40), (150, 170), (260, 275)), m=cya, face_to=(0, -6, 0.6), seg=96, name="shock_cya"),
         k.sphere("astra_core", 1.0, cen, core, seg=16)]
    S.append(k.sphere("astra_glow", 3.2, cen, k.glow_falloff("astra_glow_m", (1.0, 0.4, 0.9), 1.2), seg=24))
    for i, s in enumerate(S):
        k.tag(s, "shockwave" if i < 3 else "shock_glow")
    a2.bolt((cen[0] - 2, cen[1], cen[2] + 1), (cen[0] - 9, cen[1] + 4, 14), amp=0.8, width=0.14, color=(0.3, 0.9, 1.0), strength=6, seed=2, name="bolt1")
    a2.bolt((cen[0] + 2, cen[1], cen[2]), (cen[0] + 10, cen[1] - 2, 0.2), amp=0.8, width=0.14, color=(1.0, 0.2, 0.8), strength=6, seed=3, name="bolt2")
    # star-flare arrows streaking across from Arjuna's side toward the clash
    gold = k.emission("arrow_gold", (1.0, 0.8, 0.35), 4.0)
    A = []
    for i in range(7):
        y0 = 4 + i * 2.5
        p0 = (-6 + i * 1.2, y0, 2.0 + i * 0.6)
        p1 = (p0[0] + 7, y0 + 9, p0[2] + 1.2)
        A.append(k.ribbon(f"arrow{i}", [p0, p1], [0.04, 0.4], gold, up=(0, 0, 1)))
        A.append(k.sphere(f"flare{i}", 0.3, p1, core, seg=10))
    k.tag(k.join(A, "arrows"), "arrows")
    # golden dust rings and embers at his feet
    dm = k.emission("dust_gold", (1.0, 0.65, 0.2), 1.6)
    D = [k.torus("dust1", 1.6, 0.07, (-0.8, 0, 0.12), dm, seg=64, minor=6, scale=(1, 1, 0.3)),
         k.torus("dust2", 2.6, 0.05, (-0.8, 0, 0.2), dm, seg=64, minor=6, scale=(1, 1, 0.3))]
    k.tag(k.join(D, "dust"), "dust")
    a2.embers((0, 8, 3), (12, 10, 4), n=220, color=(1.0, 0.55, 0.15), strength=8, seed=4)
    # cool steel-blue fill from the storm side
    k.light("AREA", (8, -4, 4), color=(0.35, 0.5, 0.9), energy=350, size=4, target=(-0.8, 0, 1.2))
    k.light("AREA", (-6, 3, 2.5), color=(1.0, 0.6, 0.3), energy=600, size=3, target=(-0.8, 0, 1.4))
    k.light("AREA", (-2.5, -4, 2.2), color=(1.0, 0.72, 0.45), energy=450, size=2.5, target=(-0.8, 0, 1.3))
    k.camera((0.4, -3.7, 0.45), (0.2, 6, 2.0), lens=27)
    k.post(kuwahara=5, bloom=0.4, vignette=0.3, saturation=1.25, contrast=10)
