"""CON-0110 EP01 Arjuna vs Karna: Cosmic chariot & bow-draw astra release beat. Crisp 2D Indian graphic-novel /
cel-shaded anime style with bold ink outlines, ornate gilded chariot filigree, molten solar-gold rim light,
fiery under-glow, cosmic wheel-cloud billows, volcanic embers, and radial manga speed-lines."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Cosmic Chariot Bow Draw and Astra Release"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero atop chariot drawing bow in heroic silhouette", src="description / animation_requirements", tags=["hero"], min=0.02),
    dict(item="Ornate gilded divine chariot and spoked solar wheel", src="story_purpose / required_assets", tags=["chariot"], min=0.08),
    dict(item="Glowing molten astra bow and fiery arrow projectile", src="lighting_plan / vfx_elements", tags=["astra_arrow"], min=0.005),
    dict(item="Volcanic embers and fiery chariot under-glow", src="vfx_requirements / style", tags=["embers"], min=0.003),
    dict(item="Radial manga speed-lines framing the action", src="style vfx_elements", tags=["speed_lines"], min=0.003),
    dict(item="Low-angle push-in emphasizing cosmic chariot scale", src="camera_plan", cam=dict(lens_max=35, z_max=1.2, pitch_min=4)),
    dict(item="Bold 2D cel-shaded graphic novel ink lines; molten gold & fiery orange-yellow against dark storm slate", src="art_style / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.035, 0.075), horizon=(0.25, 0.14, 0.1), ground=(0.03, 0.025, 0.03), strength=1.0,
                sun_dir=(0.3, 1.0, 0.15), sun_color=(1.0, 0.55, 0.12), sun_glow=2.2, glow_size=0.14)
    k.sun(azimuth=155, elevation=12, color=(1.0, 0.65, 0.22), strength=5.0, angle=2.0)

    k.ground(size=350, c1=(0.04, 0.03, 0.035), c2=(0.09, 0.06, 0.05), scale=0.4, bump=0.35)

    # Ornate divine chariot + prominent gilded solar wheel
    ch = k.kit("krk_arjuna_chariot", (0.2, 1.8, 0.0), face=28, scale=1.15)
    gold_m = k.mat("filigree_gold", (0.95, 0.68, 0.15), rough=0.25, metal=0.9, emit=(1.0, 0.55, 0.1), emit_strength=0.6)
    molten_m = k.emission("molten_rim", (1.0, 0.62, 0.12), 6.0)
    wh = k.wheel((1.35, 1.1, 1.12), r=1.12, spokes=16, m=gold_m, rim_m=molten_m, face=118, name="solar_wheel")
    for o in (ch, wh):
        k.tag(o, "chariot")

    # Hero (Arjuna) standing atop chariot deck drawing Gandiva
    h = k.hero("arjuna", (-0.05, 1.55, 1.08), face=20, pose_name="bow_full_draw", scale=1.0, tag_name="hero")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    bw = k.bow(tuple(L), h=1.75, m=gold_m, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="gandiva")
    fire_head = k.emission("astra_head", (1.0, 0.85, 0.25), 22.0)
    arr = k.arrow(tuple(R), tuple(L + d * 0.45), r=0.018, m=molten_m, head_m=fire_head, name="astra_arrow")
    tip = L + d * 0.45
    fl = A.flame_ribbon([tip - d * 0.3, tip, tip + d * 0.45, tip + d * 0.95], 0.22, name="astra_trail", up=(0, 1, 0))
    for o in [bw, arr] + fl:
        k.tag(o, "astra_arrow")

    # Fiery chariot under-glow + wheel-cloud billows + volcanic embers
    for o in k.shock_rings((0.2, 1.8, 0.1), [2.1, 3.1], color=(1.0, 0.42, 0.06), strength=14, thick=0.07, name="ch_fire"):
        k.tag(o, "embers")
    wc = A.solid_clouds((0.3, 2.2, 0.65), (2.4, 1.4, 0.45), n=8, r=(0.8, 1.6), c1=(0.24, 0.16, 0.14), c2=(0.45, 0.28, 0.18),
                        seed=110, emit=0.5, name="wheel_clouds")
    emb = A.embers((0.1, 1.4, 1.6), (3.5, 2.2, 1.8), n=180, color=(1.0, 0.5, 0.08), strength=24, seed=5,
                   streak=0.22, dirn=(0.35, 0.1, 1.0), name="volcanic_embers")
    for o in (wc, emb):
        k.tag(o, "embers")

    # Radial manga speed-lines converging toward the astra arrow
    sp1 = A.speed_lines(tuple(tip + Vector((-1.5, -1.2, 0.5))), n=32, spread=(3.2, 1.2), length=(1.5, 3.5),
                        dirn=tuple(-d), color=(1.0, 0.78, 0.35), strength=6, seed=11, name="spd1")
    sp2 = A.speed_lines(tuple(tip + Vector((1.6, 0.8, -0.4))), n=28, spread=(2.8, 1.2), length=(1.4, 3.2),
                        dirn=tuple(d), color=(0.55, 0.88, 1.0), strength=5, seed=12, name="spd2")
    for o in (sp1, sp2):
        k.tag(o, "speed_lines")

    # Molten rim + cyan contrast key
    k.light("POINT", tuple(tip + Vector((0, -0.3, 0.1))), color=(1.0, 0.65, 0.15), energy=350, size=0.3)
    k.light("SPOT", (-2.0, -3.5, 2.5), color=(0.35, 0.75, 1.0), energy=450, size=0.5, target=(0.0, 1.5, 2.1), spot=45)
    k.light("AREA", (0.2, 1.8, 0.35), color=(1.0, 0.38, 0.05), energy=380, size=2.4, target=(0.2, 1.8, 2.2))

    k.camera((-1.6, -4.8, 0.85), (0.1, 1.6, 2.05), lens=28)
    k.post(mist=(14, 90, (0.12, 0.12, 0.18), 0.38), bloom=0.8, posterize=9, ink=0.92, contrast=12, saturation=1.15, vignette=0.3)
