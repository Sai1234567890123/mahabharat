"""REF-0273 Gurukul sparring in a kash-grass field at golden hour (Karna vs Arjuna practice): two dhoti-clad
warriors circle and clinch in chest-high sunlit grass plumes, the low sun centred behind them rims their bodies and
blooms through the translucent plumes; painterly brushwork. Horizontal cinemascope strip inside the reel's black
letterbox (camera-glued black bands). Arjuna is the rig; Karna is a primitive figure (one rig per scene)."""
TITLE = "Golden-hour kash grass: two dhoti-clad warriors clinch before the low sun"
TARGET_CELL = (6, 6)
CHECKLIST = [
    dict(item="Two dhoti-clad warriors circling / clinching", src="middle_beats", tags=["fighters"], min=0.015),
    dict(item="Chest-high translucent kash-grass plumes", src="start_beats / vfx_elements", tags=["grass"], min=0.08),
    dict(item="Low golden-hour sun centred behind the fighters with radial flare", src="lighting / vfx_elements", tags=["sun"], min=0.004),
    dict(item="Kicked-up golden dust", src="vfx_elements", tags=["dust"], min=0.003),
    dict(item="Cinemascope letterbox framing (black bands)", src="camera_angle", tags=["letterbox"], min=0.55),
    dict(item="Eye-level / slightly low, horizon low", src="camera_angle", cam=dict(z_max=1.6, pitch_min=-2)),
    dict(item="Warm low sun backlight rimming muscles, dhotis and grass plumes", src="lighting", visual=True),
    dict(item="Ochre, burnt amber, cream-gold, umber silhouettes, terracotta dhoti accents", src="palette", visual=True),
]
VISUAL = {
    6: "fail: the frame is a letterboxed band with black above and below, the sun backlight is a flat cream wash and the two warriors are tiny shapes with no rim on muscles or dhotis",
    7: "partial: ochre, cream-gold and umber silhouettes are present, but no terracotta dhoti accents read and half the frame is black bars",
}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.4, 0.45), horizon=(1.0, 0.72, 0.35), ground=(0.3, 0.2, 0.08), strength=1.1,
                sun_dir=(0, 1, 0.08), sun_color=(1.0, 0.8, 0.45), sun_glow=6.0, glow_size=0.15)
    k.ground(c1=(0.25, 0.16, 0.06), c2=(0.45, 0.32, 0.14), scale=0.5)
    cam = (0, -9.0, 1.25)
    k.sun(180, 6, color=(1.0, 0.72, 0.38), strength=4.0)
    plume = k.mat("plume", (0.95, 0.82, 0.55), rough=0.6, emit=(1.0, 0.75, 0.35), emit_strength=0.4)
    g = k.grass((0, 8), (30, 16), n=14000, h=(0.7, 1.4), m=plume, seed=3, lean=0.35)
    k.tag(g, "grass")
    # far tree line
    tm = k.mat("trees", (0.12, 0.09, 0.05), rough=0.9)
    S.tag_all(k, [k.sphere(f"tl{i}", random.Random(i).uniform(1.5, 3), (-40 + i * 7, 70, 0.8), tm, seg=10, scale=(1.4, 1, 0.8))
                  for i in range(12)], "trees")
    # fighters: Arjuna rig (left) vs primitive Karna (right), close to each other
    a = k.hero("arjuna", (-0.55, 0.6, 0), -70, "sword_draw")
    k.tag(a.rig, "fighters")
    umber = k.mat("umber", (0.18, 0.08, 0.04), rough=0.6)
    terra = k.mat("terra", (0.65, 0.18, 0.07), rough=0.7)
    kb = S.figure(k, (0.55, 0.7, 0), umber, h=1.8, robe=False, arms="out", name="karna_fig", hair=True, face=0)
    dh = k.cyl("karna_dhoti", 0.24, 0.5, (0.55, 0.7, 0.62), terra, seg=12, r2=0.2)
    S.tag_all(k, [kb, dh], "fighters")
    # sun disc + flare behind them, dust burst at their feet
    sc = Vector((0.0, 80, 6.0))
    S.tag_all(k, [k.sphere("sun_disc", 2.2, tuple(sc), k.emission("sun_m", (1.0, 0.92, 0.7), 20), seg=24),
                  S.haze(k, "sun_flare", tuple(sc - Vector((0, 2, 0))), 24, 16, cam, (1.0, 0.75, 0.4), 2.0, 1.6)], "sun")
    S.tag_all(k, [S.haze(k, "dust_burst", (0, 0.4, 0.6), 3.0, 1.4, cam, (1.0, 0.75, 0.4), 1.0, 1.3),
                  S.embers(k, (0, 0.4, 0.6), (1.5, 0.5, 0.5), n=80, color=(1.0, 0.8, 0.45), strength=8, seed=2, name="dustmotes")],
              "dust")
    co = k.camera(cam, (0, 6, 1.7), lens=50)
    black = k.emission("lb", (0, 0, 0), 0.0)
    S.tag_all(k, [S.band(k, co, 0.0, 0.34, black, name="lb_top"), S.band(k, co, 0.66, 1.0, black, name="lb_bot")], "letterbox")
    k.post(bloom=0.8, kuwahara=5, contrast=10, saturation=1.1, vignette=0.2)
