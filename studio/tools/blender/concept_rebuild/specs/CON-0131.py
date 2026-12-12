"""CON-0131 Karna POV inner-monologue / Surya-lineage motif using fiery ring-of-light framing (Blade Runner 2049 x
300 aesthetic). Medium-close-up silhouette of Karna raising his bangled hand against a monumental glowing solar ring
in incandescent neon-orange volumetric haze with cold cyan-teal split rim on face."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Surya-Lineage Fiery Solar Ring Silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium-close-up silhouette raising hand toward the light", src="original_shot_description / animation_requirements", tags=["karna"], min=0.05, where="center"),
    dict(item="Glowing golden wrist bangles and armlet raised in silhouette", src="original_shot_description", tags=["bangles"], min=0.002),
    dict(item="Monumental glowing burnt-amber solar ring-of-light centered behind Karna", src="story_purpose / lighting_plan", tags=["solar_ring"], min=0.05),
    dict(item="Incandescent floating ember sparks and fiery haze", src="lighting_plan / vfx_elements", tags=["embers"], min=0.003),
    dict(item="Eye-level shallow-DOF silhouette framing", src="camera_plan", cam=dict(lens_min=36, z_min=1.0, z_max=1.7, dof=True)),
    dict(item="Blade Runner 2049 neon-orange volumetric haze vs deep charcoal and cold cyan-teal split", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.06, 0.015), horizon=(1.0, 0.38, 0.04), ground=(0.05, 0.018, 0.008), strength=1.2,
                sun_dir=(0.0, 1.0, 0.08), sun_color=(1.0, 0.48, 0.08), sun_glow=4.5, glow_size=0.22)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.45, 0.08), strength=6.5, angle=2.5)

    k.ground(size=200, c1=(0.04, 0.015, 0.008), c2=(0.09, 0.03, 0.012), scale=0.45, rough=0.88, bump=0.3)

    # Karna raising bangled arm in deep charcoal silhouette
    dark_b = k.mat("karna_noir", (0.02, 0.015, 0.015), rough=0.35, metal=0.65)
    h = k.hero("karna", (0.0, 0.0, 0.0), face=-15, pose_name="arms_raised", scale=1.0, silhouette=dark_b, tag_name="karna")

    # Sculpted golden bangles/kankana on raised wrists
    gold_b = k.mat("bangle_gold", (1.0, 0.72, 0.16), rough=0.18, metal=0.95, emit=(1.0, 0.65, 0.15), emit_strength=3.0)
    BG = []
    for side in ("L", "R"):
        hp, hd = A.hand_pos(h, side)
        for off in (-0.06, -0.1, -0.14):
            p = hp + hd * off
            BG.append(k.torus(f"bangle_{side}_{off}", 0.048, 0.011, tuple(p), gold_b, rot=(65, 15, 0), seg=24, minor=6))
    bgj = k.join(BG, "bangles")
    k.tag(bgj, "bangles")

    # Monumental glowing solar ring-of-light + sun disc behind Karna
    cam = (0.0, -2.85, 1.32)
    ring_em = k.emission("solar_ring_em", (1.0, 0.62, 0.14), 14.0)
    disc_em = k.glow_falloff("solar_disc_glow", (1.0, 0.42, 0.06), 6.0, 1.4)
    SR = [
        k.torus("ring_main", 2.15, 0.075, (0.0, 3.8, 1.65), ring_em, rot=(90, 0, 0), seg=96, minor=8),
        k.torus("ring_inner", 1.85, 0.025, (0.0, 3.85, 1.65), ring_em, rot=(90, 0, 0), seg=96, minor=6),
        k.disc("ring_core", 2.05, (0.0, 3.9, 1.65), disc_em, rot=(90, 0, 0), seg=64),
        k.halo((0.0, 3.7, 1.65), 2.5, color=(1.0, 0.5, 0.1), strength=8.0, face_to=cam, rings=1, rays=10, name="ring_halo"),
    ]
    for o in SR:
        o.visible_shadow = False
        k.tag(o, "solar_ring")

    # Incandescent embers & BR2049 volumetric-style orange haze card
    emb = A.embers((0.0, 0.6, 1.3), (2.4, 1.8, 1.2), n=180, color=(1.0, 0.58, 0.12), strength=22, seed=131, streak=0.14)
    hz = A.haze_card("orange_haze", (0.0, 2.2, 1.5), (12.0, 6.0), color=(1.0, 0.42, 0.06), alpha=0.22, rot=(90, 0, 0), strength=1.2)
    for o in (emb, hz):
        o.visible_shadow = False
        k.tag(o, "embers")

    # Razor-sharp cyan-teal split rim vs burning orange backlight
    k.light("SPOT", (0.0, 3.2, 2.0), color=(1.0, 0.48, 0.08), energy=2600, size=0.4, target=(0, 0, 1.45), spot=45)
    k.light("AREA", (-1.8, -1.6, 1.6), color=(0.12, 0.78, 0.92), energy=85, size=1.4, target=(0, 0, 1.48))

    k.camera(cam, (0.0, 0.2, 1.48), lens=45, dof_target=(0.0, 0.0, 1.48), fstop=2.0)
    k.post(mist=(6, 48, (0.85, 0.34, 0.05), 0.55), bloom=0.85, contrast=16, saturation=1.18, vignette=0.38)
