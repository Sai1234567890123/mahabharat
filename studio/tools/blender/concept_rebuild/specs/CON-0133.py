"""CON-0133 Classic shot/reverse-shot dialogue & emotional beat pacing for the final Karna vs Arjuna duel.
Practical mythological TV-epic aesthetic: waist-up chariot framing of Arjuna with ornate crown & Gandiva bow framed
by a large carved wooden/bronze chariot wheel behind him on pale Kurukshetra sand under pale-blue sky, with neon-green
serpent arrow trail & dusty wheel kickup."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "TV-Epic Chariot Duel Portrait Framed by Carved Wheel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna waist-up in chariot drawing Gandiva with gold armor and crown", src="original_shot_description / style", tags=["arjuna"], min=0.05),
    dict(item="Ornate chariot frame and canopy behind hero", src="style shot_scale", tags=["chariot"], min=0.05),
    dict(item="Large carved wooden/bronze chariot wheel framing the composition", src="style camera_angle", tags=["wheel"], min=0.03),
    dict(item="Neon-green glowing serpent arrow trail and electric blue counter flash", src="style vfx_elements", tags=["astra_fx"], min=0.008),
    dict(item="Dusty wheel kickup across wide pale Kurukshetra sands", src="style palette / vfx_elements", tags=["dust"], min=0.02),
    dict(item="Eye-level waist-up chariot dialogue/duel framing", src="camera_plan / camera_angle", cam=dict(lens_min=35, z_min=1.3, z_max=2.2)),
    dict(item="Diffused dusty afternoon daylight with pale sky blue, beige sand, gold armor, and neon VFX flash", src="style lighting / palette", visual=True),
]
VISUAL = {
    6: "partial: bright diffused daylight, beige dust banks and a neon-green trail with a blue flash read; sky is pale near-white rather than pale blue and the gold chariot lions dominate the palette over sand",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.48, 0.68, 0.88), horizon=(0.82, 0.84, 0.82), ground=(0.58, 0.5, 0.36), strength=1.1,
                sun_dir=(-0.3, 0.8, 0.45), sun_color=(1.0, 0.94, 0.8), sun_glow=1.0, glow_size=0.012)
    k.sun(azimuth=-120, elevation=42, color=(1.0, 0.92, 0.78), strength=4.2, angle=4.0)

    k.ground(size=350, c1=(0.58, 0.48, 0.34), c2=(0.74, 0.64, 0.48), scale=0.45, rough=0.88, bump=0.35)

    # Arjuna chariot + large carved wooden/bronze wheel behind
    ch = k.kit("krk_arjuna_chariot", (-0.15, 0.45, 0.0), face=18, scale=1.0)
    k.tag(ch, "chariot")
    wood_m = k.mat_noise("carved_wood", (0.28, 0.16, 0.08), (0.45, 0.28, 0.14), scale=1.2, rough=0.55, bump=0.4)
    bronze_m = k.mat("wheel_trim", (0.78, 0.58, 0.22), rough=0.3, metal=0.85)
    wh = k.wheel((-1.15, 0.55, 1.35), r=1.05, spokes=14, m=wood_m, rim_m=bronze_m, face=108, name="carved_wheel")
    k.tag(wh, "wheel")

    # Arjuna waist-up in chariot drawing Gandiva
    h = k.hero("arjuna", (0.15, 0.05, 0.82), face=-28, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    bw = k.bow(tuple(L), h=1.65, m=bronze_m, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="gandiva")
    k.tag(bw, "arjuna")

    # Neon-green serpent arrow trail & electric blue counter-impact flash
    green_em = k.emission("serpent_green", (0.15, 1.0, 0.28), 16.0)
    blue_em = k.emission("counter_blue", (0.18, 0.65, 1.0), 14.0)
    arr = k.arrow(tuple(R), tuple(L + d * 0.45), r=0.015, m=green_em, head_m=green_em, name="serpent_arr")
    trail = k.ribbon("serpent_trail", [tuple(R - d * 0.3), tuple(L + d * 0.15), tuple(L + d * 1.15)],
                     [0.02, 0.08, 0.0], green_em, up=(0, 1, 0))
    flash = k.halo(tuple(L + d * 0.55), 0.45, color=(0.2, 0.72, 1.0), strength=10, face_to=(0.65, -2.95, 1.85),
                   rings=1, rays=8, name="blue_flash")
    for o in (arr, trail, flash):
        o.visible_shadow = False
        k.tag(o, "astra_fx")

    # Pale dusty wheel kickup
    # kickup rolls up behind the wheel (upper left, seen through the spokes and over the canopy)
    dc = A.solid_clouds((-3.6, 4.5, 2.4), (2.0, 1.0, 0.9), n=10, r=(0.8, 1.4), c1=(0.74, 0.64, 0.48),
                        c2=(0.86, 0.78, 0.64), seed=133, emit=0.45, name="wheel_dust")
    k.tag(dc, "dust")

    k.light("AREA", (1.4, -2.6, 2.2), color=(1.0, 0.94, 0.82), energy=150, size=2.2, target=(0.1, 0.0, 1.9))
    k.light("AREA", (0.0, -2.2, 0.4), color=(0.85, 0.72, 0.52), energy=95, size=2.5, target=(0.1, 0.0, 1.8))

    k.camera((0.65, -2.95, 1.82), (-0.15, 0.25, 1.98), lens=44)
    k.post(mist=(16, 110, (0.78, 0.76, 0.7), 0.28), bloom=0.6, contrast=6, saturation=1.05, vignette=0.15)
