"""CON-0109 Bridges S1E01 / EP01: dawn counsel amid battle smoke. Medium-wide, slightly low: an exhausted Arjuna
kneels in thick ash-grey battlefield smoke while a sage stands over him in silhouette, the sunrise breaking directly
behind the sage's head as a piercing golden sunbeam; warm gold rim on both. Exhaustion turning to renewal. The sage is
a primitive robed silhouette (one rigged hero per scene)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Dawn Counsel in the Battle Smoke"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sage standing in silhouette against the rising sun", src="original_shot_description / camera_plan", tags=["sage"], min=0.03),
    dict(item="Exhausted warrior (Arjuna) kneeling before him", src="original_shot_description / story_purpose", tags=["arjuna"], min=0.025),
    dict(item="Sunrise disc and piercing golden sunbeams behind the sage", src="lighting_plan / vfx_elements", tags=["sunrise"], min=0.02),
    dict(item="Dense layered grey battle smoke", src="vfx_requirements / required_assets", tags=["smoke"], min=0.1),
    dict(item="Battlefield debris in the haze (broken chariot, banners)", src="story_purpose", tags=["battlefield"], min=0.01),
    dict(item="Slightly low heroic angle", src="camera_angle", cam=dict(z_max=1.6, pitch_min=0)),
    dict(item="Ash grey, solar gold, burnt amber, deep silhouette black; gold rim cutting through grey smoke", src="lighting_plan palette", visual=True),
    dict(item="Exhaustion turning to spiritual renewal", src="story_purpose / atmosphere", visual=True),
]
VISUAL = {6: "pass: ash-grey smoke sky, gold sun disc haloing the black sage silhouette, burnt-amber ground; the gold rim on Arjuna is weak", 7: "partial: kneeling Arjuna before a sun-haloed sage reads as counsel and renewal; sunbeams are faint and the smoke is a soft wash rather than dense layered billows"}


def build(k):
    import random
    rnd = random.Random(4)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = (-0.5, -4.6, 0.9)
    k.world_sky(zenith=(0.18, 0.18, 0.2), horizon=(0.75, 0.55, 0.32), ground=(0.08, 0.07, 0.06), strength=1.0,
                sun_dir=(0, 1, 0.08), sun_color=(1.0, 0.75, 0.35), sun_glow=3.0, glow_size=0.12)
    k.ground(size=300, c1=(0.035, 0.03, 0.025), c2=(0.09, 0.07, 0.055), scale=0.5, bump=0.5)
    # sunrise disc low behind the sage, plus shafts fanning toward camera
    sun = k.disc("sun_disc", 1.6, (0.3, 45, 4.5), k.emission("sun_m", (1.0, 0.85, 0.55), 25), rot=(90, 0, 0))
    k.tag(sun, "sunrise")
    for o in k.light_rays((0.3, 44, 4.5), (0.3, -4, 1.2), n=9, length=34, spread=7, width=(0.4, 1.6), color=(1.0, 0.72, 0.3),
                          strength=1.2, seed=3):
        k.tag(o, "sunrise")
    k.sun(azimuth=180, elevation=5, color=(1.0, 0.7, 0.35), strength=6, angle=1.0)
    # the sage: tall robed silhouette with a staff, on a slight rise
    sil = k.silhouette_mat(color=(0.03, 0.02, 0.015))
    S = [k.cyl("sage_robe", 0.36, 1.58, (0.3, 3.0, 0.0), sil, seg=16, r2=0.17),
         k.sphere("sage_head", 0.13, (0.3, 3.0, 1.72), sil, seg=16),
         k.cyl("sage_jata", 0.07, 0.2, (0.3, 3.0, 1.8), sil, seg=10, r2=0.03),
         k.sphere("sage_beard", 0.09, (0.3, 2.9, 1.58), sil, seg=12, scale=(1, 0.8, 1.6)),
         k.cyl("sage_arm", 0.05, 0.55, (0.42, 2.9, 1.45), sil, seg=8, rot=(0, 130, 0)),
         k.cyl("sage_staff", 0.025, 2.1, (0.85, 2.9, 0.0), sil, seg=8)]
    k.tag(k.join(S, "sage"), "sage")
    k.tag(k.halo((0.3, 3.1, 1.72), 0.5, color=(1.0, 0.75, 0.35), strength=5, face_to=cam, rays=0, name="sage_rim"), "sunrise")
    # Arjuna kneeling, exhausted, facing the sage (three-quarter to camera)
    k.hero("arjuna", (-0.9, 1.4, 0), face=210, pose_name="kneel")
    k.light("AREA", (-0.6, 4.0, 2.2), color=(1.0, 0.65, 0.25), energy=500, size=1.0, target=(-0.9, 1.4, 1.0))
    k.light("AREA", (-3, -3, 2), color=(0.55, 0.58, 0.65), energy=150, size=4, target=(-0.9, 1.4, 1.0))
    # battlefield in the haze: wreck, fallen banners, spears
    dark = k.silhouette_mat("debris_sil", color=(0.06, 0.05, 0.045))
    B = [k.kit("krk_chariot_wreck", (-6, 14, 0), 30, 1.0, dark), k.kit("krk_chariot_wreck", (7, 22, 0), -60, 1.0, dark),
         k.kit("krk_ape_banner", (5, 9, 0), 0, 1.0, dark)]
    for i in range(14):
        x, y = rnd.uniform(-12, 12), rnd.uniform(5, 40)
        B.append(k.cyl(f"spear{i}", 0.03, 3.0, (x, y, 1.2), dark, seg=6, rot=(rnd.uniform(-30, 30), rnd.uniform(-30, 30), 0)))
    for b in B:
        k.tag(b, "battlefield")
    # layered battle smoke: big soft grey cards drifting across the field at several depths
    for i in range(24):
        y = rnd.uniform(6, 45)
        sm = k.glow_falloff(f"smoke{i}_m", (0.42, 0.38, 0.34) if i % 3 else (0.6, 0.48, 0.32), rnd.uniform(0.25, 0.45), 2.0)
        s = k.sphere(f"smoke{i}", rnd.uniform(3, 8), (rnd.choice((-1, 1)) * rnd.uniform(2.5, 14), y, rnd.uniform(0.0, 2.5)), sm, seg=20,
                     scale=(1.6, 0.6, 0.55))
        s.visible_shadow = False
        k.tag(s, "smoke")
    k.camera(cam, (-0.1, 3.0, 1.3), lens=35)
    k.post(mist=(6, 70, (0.5, 0.43, 0.35), 0.45), bloom=0.7, kuwahara=5, saturation=1.0, contrast=12, vignette=0.35)
