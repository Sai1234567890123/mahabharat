"""CON-0236 Divine manifestation medium close-up: Krishna/Vishnu upper torso & crown backlit by icy-cyan god-rays."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Divine Manifestation & Celestial Icy-Cyan Backlight"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lord Krishna/Vishnu upper torso and ornate crown in heroic medium close-up", src="description / lighting_plan", tags=["deity"], min=0.14, where="center"),
    dict(item="Blinding icy-cyan/white celestial halo, chakra ring, and god-rays behind", src="lighting_plan / vfx_requirements", tags=["radiance"], min=0.06),
    dict(item="Cosmic obsidian temple sanctum framing behind radiance", src="lighting_plan", tags=["sanctum"], min=0.12),
    dict(item="Heroic low-angle upward tilt medium close-up framing", src="camera_plan", cam=dict(lens_min=36, pitch_min=5)),
    dict(item="Blinding icy-blue/white backlight grazing golden ornaments against obsidian", src="lighting_plan", visual=True),
    dict(item="Transcendent Indian 3D theatrical climax bloom and celestial awe", src="style / palette", visual=True),
]
VISUAL = {4: "partial: icy white-cyan rings and spokes blaze behind the figure against obsidian black and catch his gold armour, but it is a cool rim and halo, not a blinding volumetric blow-out, and his skin stays warm instead of pale celestial blue",
          5: "partial: a heroic low-angle crowned bust inside concentric light rings with gold dust motes gives the climax beat; there are no real volumetric god-rays and the bloom is moderate"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.01, 0.015, 0.035), horizon=(0.04, 0.08, 0.16), ground=(0.006, 0.008, 0.015), strength=0.45)

    # Cosmic obsidian sanctum pillars framing deep edges
    obs = k.mat_noise("sanctum_obs", (0.015, 0.018, 0.03), (0.04, 0.05, 0.08), scale=2.0, rough=0.55, bump=0.25)
    for o in (
        k.plane("sanctum_floor", 30, 30, (0, 6, 0), obs),
        k.pillar((-2.4, 3.5, 0.0), h=6.5, r=0.45, m=obs, bands=4, name="s_pil_L"),
        k.pillar((2.4, 3.5, 0.0), h=6.5, r=0.45, m=obs, bands=4, name="s_pil_R"),
        k.box("sanctum_back", (18, 0.8, 10), (0, 9.5, 5), obs),
    ):
        k.tag(o, "sanctum")

    # Lord Krishna/Vishnu upper torso & ornate crown in divine levitate manifestation
    deity = k.hero("krishna", (0.0, 1.2, 0.0), face=0, pose_name="levitate", tag_name="deity")
    deity.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Blinding icy-blue/white halo, golden divine chakra ring, and radiating god-rays
    cam_pos = (0.0, -1.4, 1.0)
    import _agent4 as B
    # thin rings + spokes: the face-on k.halo (strength 18) and camera-aimed light_rays blew the frame out to white
    icy_halo = B.ring_halo(k, (0.0, 2.2, 1.68), cam_pos, radii=((0.46, 0.01), (0.56, 0.018), (0.68, 0.008), (0.8, 0.024)),
                           color=(0.72, 0.94, 1.0), strength=3.0, rays=20, ray_r=0.88, ray_len=(0.5, 0.3), ray_w=0.014,
                           name="icy_halo")
    gold_chakra = k.torus("divine_chakra", 0.6, 0.025, (0.0, 1.65, 1.68), k.emission("chakra_gold", (1.0, 0.82, 0.35), 2.5),
                          rot=(90, 0, 0), seg=64, minor=8)
    gold_chakra.visible_shadow = False
    for o in icy_halo + [gold_chakra]:
        o.visible_shadow = False
        k.tag(o, "radiance")
    k.tag(k.motes((0.0, 1.4, 1.5), (1.4, 0.8, 0.8), n=110, r=(0.006, 0.016), color=(1.0, 0.86, 0.45), strength=4.0, seed=12), "radiance")

    # Blinding icy-cyan backlight + warm golden specular rim on ornaments
    k.light("AREA", (0.0, 3.2, 1.75), color=(0.72, 0.94, 1.0), energy=700, size=2.2, target=(0.0, 1.2, 1.55)).visible_camera = False
    k.light("SPOT", (-1.8, -0.5, 2.4), color=(1.0, 0.82, 0.42), energy=650, size=0.5, target=(0.0, 1.2, 1.58), spot=38)
    k.light("AREA", (1.5, -1.5, 1.6), color=(0.45, 0.72, 1.0), energy=180, size=2.0, target=(0.0, 1.2, 1.5))

    k.camera(cam_pos, (0.0, 1.2, 1.5), lens=52)
    k.post(mist=(3, 18, (0.06, 0.14, 0.24), 0.45), bloom=0.85, bloom_threshold=0.76, contrast=12, vignette=0.38)
