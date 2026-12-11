"""CON-0164 Night drifter: Krishna and Arjuna adrift in a small lamp-lit boat across an endless starry ocean
(painterly 2.5D, cobalt night vs crimson lamp key, gold lantern circles, star flecks)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Night Drifter: Krishna and Arjuna Adrift on the Starry Ocean"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two figures (Krishna, Arjuna) in an intimate boat two-shot", src="description / shot_scale", tags=["krishna", "arjuna"], min=0.03),
    dict(item="Small hand-crafted wooden boat", src="shot_scale / camera_angle", tags=["boat"], min=0.03),
    dict(item="Glowing circular boat lights", src="vfx_elements", tags=["lanterns"], min=0.002),
    dict(item="Endless night ocean around the boat", src="atmosphere", tags=["water"], min=0.2),
    dict(item="Drifting starry white flecks over water and sky", src="vfx_elements / palette", tags=["stars_flecks"], min=0.0005),
    dict(item="Eye-level intimate boat perspective", src="camera_angle", cam=dict(z_min=0.8, z_max=2.6)),
    dict(item="Crimson key/rim on faces against cool cobalt night ambient", src="lighting", visual=True),
    dict(item="Painterly impasto 2.5D look in rich saturated cobalt/crimson/gold", src="art_style / palette", visual=True),
]
VISUAL = {6: "pass: crimson lamp key on both figures and boat interior, cobalt starry night ambient and blue rim on the hull",
          7: "partial: saturated cobalt/crimson/gold palette and kuwahara softening read painterly, but no true impasto brush texture; lanterns float beside the posts rather than hanging from them"}


def build(k):
    import _agent3
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.01, 0.02, 0.09), horizon=(0.05, 0.09, 0.3), ground=(0.02, 0.04, 0.14), strength=0.9,
                stars=6.0, star_color=(0.9, 0.92, 1.0))
    k.sun(azimuth=150, elevation=25, color=(0.35, 0.5, 1.0), strength=0.5)      # cool moonlight rim
    sea = k.plane("sea", 400, 400, (0, 0, 0), k.mat_noise("sea_m", (0.01, 0.025, 0.09), (0.03, 0.07, 0.2), scale=0.8,
                                                         rough=0.08, bump=0.25, detail=3))
    k.tag(sea, "water")
    wood = k.mat_noise("boat_wood", (0.07, 0.03, 0.02), (0.16, 0.07, 0.035), scale=5, rough=0.6, bump=0.2)
    rim = k.mat("gold_rim", (0.8, 0.55, 0.18), 0.3, metal=0.9)
    deck = k.mat_noise("deck_wood", (0.08, 0.03, 0.015), (0.16, 0.07, 0.03), scale=8, rough=0.7, bump=0.2)
    k.tag(_agent3.boat(k, (0, 1.5, 0), length=4.4, beam=1.6, face=-6, wood=wood, rim=rim, deck=deck), "boat")
    # two heroes face each other across the boat, slightly open to camera
    ar = k.hero("arjuna", (-0.85, 1.4, 0.15), face=70, pose_name="kneel")
    kr = k.hero("krishna", (0.9, 1.65, 0.15), face=-60, pose_name="mudra")
    kr.rig.scale = (0.97, 0.97, 0.97)
    _agent3.no_hero_subsurf()
    # circular boat lights: gold lanterns on the posts + one crimson lamp between them
    lan = []
    for i, (x, y, z, c) in enumerate(((-2.2, 1.75, 1.45, (1.0, 0.7, 0.25)), (2.2, 1.25, 1.45, (1.0, 0.7, 0.25)),
                                      (0.05, 1.2, 0.75, (1.0, 0.12, 0.08)))):
        lan.append(k.sphere(f"lamp{i}", 0.08, (x, y, z), k.emission(f"lamp_m{i}", c, 25), seg=16))
        lan.append(k.halo((x, y, z), 0.2, color=c, strength=4, face_to=(0.3, -2.7, 1.55), rings=1, name=f"lamp_halo{i}"))
        k.light("POINT", (x, y - 0.2, z), color=c, energy=90 if i < 2 else 18, size=0.15)
    for o in lan:
        k.tag(o, "lanterns")
    k.light("AREA", (0.2, -0.6, 1.6), color=(1.0, 0.1, 0.12), energy=30, size=0.8, target=(0, 1.5, 1.3))   # crimson face key
    k.light("AREA", (1.5, 6, 4), color=(0.25, 0.4, 1.0), energy=1100, size=4, target=(0, 1.5, 1.2))        # cobalt rim
    # star flecks drifting low over the sea, and their glints on the water
    fl = [k.motes((0, 8, 2.5), (14, 8, 2.5), n=260, r=(0.008, 0.02), color=(0.9, 0.95, 1.0), strength=10, seed=3, name="fleck_air"),
          k.motes((0, 10, 0.02), (18, 10, 0.01), n=300, r=(0.01, 0.03), color=(0.8, 0.88, 1.0), strength=6, seed=5, name="fleck_sea")]
    for o in fl:
        k.tag(o, "stars_flecks")
    wake = k.ribbon("wake", [(-2.4, 1.9, 0.02), (-5, 2.4, 0.02), (-9, 3.4, 0.02)], [0.25, 0.6, 1.1],
                    k.glow_falloff("wake_m", (0.6, 0.75, 1.0), 0.8, 1.5), up=(0, 0, 1))
    k.tag(wake, "water")
    k.camera((0.3, -2.7, 1.55), (0.0, 1.5, 1.1), lens=30)
    k.post(mist=(20, 120, (0.04, 0.07, 0.25), 0.6), bloom=0.8, bloom_threshold=0.7, kuwahara=5, vignette=0.3,
           saturation=1.25, contrast=8)
