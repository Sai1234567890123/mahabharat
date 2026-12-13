"""REF-0366 Kurukshetra dust-storm charge (vertical reel): low angle into a blinding amber sun through thick battlefield
dust, silhouetted soldiers clashing in the foreground, a broken chariot wheel spinning high over them in slow motion,
a war elephant looming through the haze, a chariot line behind, small orange ground fires, airborne debris."""
import math
TITLE = "Broken chariot wheel soaring over the dust-choked Kurukshetra clash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Broken chariot wheel soaring high over the soldiers", src="middle_beats / mahabharata_application", tags=["wheel"], min=0.02, where="upper_half"),
    dict(item="Silhouetted soldiers clashing in the foreground", src="middle_beats / lighting", tags=["soldiers"], min=0.04),
    dict(item="War elephant looming through the smoke", src="end_beats", tags=["elephant"], min=0.02),
    dict(item="Chariot line / charging chariots behind", src="start_beats", tags=["chariots"], min=0.005),
    dict(item="Small bright orange ground fires", src="palette / vfx_elements", tags=["fires"], min=0.002),
    dict(item="Low-angle hero silhouettes against bright dust", src="camera_angle", cam=dict(z_max=1.4, pitch_min=2)),
    dict(item="Blinding warm amber sun backlight through dense dust, stark dark silhouettes", src="lighting", visual=True),
    dict(item="Palette: scorched sepia, hazy ochre-amber, charcoal silhouette, muted bronze, orange fires", src="palette", visual=True),
]
VISUAL = {6: "partial: warm amber dust haze with stark black soldier silhouettes and long shadows toward camera; the sun itself is a flat haze, not a blinding hotspot",
          7: "partial: scorched sepia ground, hazy ochre-amber sky, charcoal silhouettes, bronze elephant/chariot shapes; the ground fires read as bright yellow-white cones (one large near centre) rather than small orange flames"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = (0.0, -9.0, 0.9)
    k.world_sky(zenith=(0.35, 0.2, 0.09), horizon=(1.0, 0.68, 0.32), ground=(0.3, 0.2, 0.1), strength=1.2,
                sun_dir=(0.15, 1, 0.3), sun_color=(1.0, 0.75, 0.4), sun_glow=5.0, glow_size=0.3)
    k.sun(azimuth=175, elevation=20, color=(1.0, 0.7, 0.35), strength=4.0, angle=3.0)
    k.ground(400, c1=(0.22, 0.15, 0.08), c2=(0.36, 0.25, 0.14), scale=0.5)
    sil = k.silhouette_mat("sil", (0.03, 0.022, 0.015))
    # foreground clash: kit soldiers in silhouette, facing each other
    k.soldier_line(-2.6, -0.4, -3.0, 3, "krk_pandava_archer", m=sil, seed=1, face=-80, jitter=0.4, tag_name="soldiers")
    k.soldier_line(0.6, 2.8, -2.6, 3, "krk_kaurava_soldier", m=sil, seed=2, face=95, jitter=0.4, tag_name="soldiers")
    k.soldier_line(-6, 6, 3.0, 8, "krk_kaurava_soldier_b", m=sil, seed=3, face=180, jitter=0.8, tag_name="soldiers")
    # elephant looming through the haze, chariot line behind
    el = k.kit("krk_war_elephant", (-3.2, 11, 0), 25, scale=1.3, m=k.silhouette_mat("el_sil", (0.12, 0.08, 0.05)))
    k.tag(el, "elephant")
    for i, x in enumerate((-14, -6, 6, 14)):
        c = k.kit("krk_rank_chariot", (x, 34, 0), 90 if i % 2 else -90, m=k.silhouette_mat(f"ch_sil{i}", (0.2, 0.13, 0.07)))
        k.tag(c, "chariots")
    # the broken wheel flying high, tilted, with splinters
    wood = k.mat("wheel_dark", (0.05, 0.035, 0.02), 0.7)
    w = k.wheel((1.0, 1.5, 6.2), r=1.9, spokes=12, m=wood, rim_m=wood, face=95)
    w.rotation_euler[0] = math.radians(22)
    w.rotation_euler[1] = math.radians(18)
    k.tag(w, "wheel")
    for i in range(8):
        sp = k.box(f"splinter{i}", (0.05, 0.05, 0.45), (1.2 + math.cos(i) * 2.2, 4.0 + math.sin(i * 1.7), 7.2 + math.sin(i) * 1.6), wood,
                   rot=(i * 40, i * 25, i * 15))
        k.tag(sp, "wheel")
    # small orange ground fires with glow
    for i, (x, y) in enumerate(((-3.6, -1.0), (2.2, 1.5), (-1.0, 7.0), (5.0, 9.0), (-6.5, 5.0))):
        fl = k.cyl(f"fire{i}", 0.5, 1.3, (x, y, 0), k.emission(f"fire_m{i}", (1.0, 0.4, 0.05), 25), seg=8, r2=0.02)
        k.tag(fl, "fires")
        k.light("POINT", (x, y, 0.6), (1.0, 0.45, 0.1), 250, 0.5)
    k.motes((0, 4, 3), (8, 8, 4), 160, (0.01, 0.04), (1.0, 0.7, 0.35), 4.0, seed=6, name="debris")
    k.camera(cam, (0.3, 6.0, 3.6), lens=24)
    k.post(mist=(6, 40, (0.8, 0.5, 0.22), 0.7), bloom=0.6, bloom_threshold=0.9, grain=0.04, contrast=12, saturation=1.0,
           vignette=0.35)
