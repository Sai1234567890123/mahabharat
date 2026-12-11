"""CON-0037 Kiritamukuta & Pleated Silk Blueprint: medium look-dev inspection in Ajanta-revival classical Indian
painterly style showing graceful tribhanga stance, tapered Kiritamukuta crown, pleated silk dhoti, mekhala, and
keyura armlets under soft diffused ivory lighting. Stylized Painterly / Arcane Hybrid."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kiritamukuta & Pleated Silk Blueprint"
CHECKLIST = [
    dict(item="Hero in graceful tribhanga stance with blessing hand", src="description / animation", tags=["hero"], min=0.06, where="center"),
    dict(item="Tapered golden Kiritamukuta crown on the head", src="description / assets", tags=["crown"], min=0.004, where="upper_half"),
    dict(item="Sheer pleated silk dhoti and flowing uttariya sash", src="description / assets", tags=["dhoti"], min=0.02),
    dict(item="Keyura armlets and pearl mekhala hip-chains", src="description / assets", tags=["jewelry"], min=0.002),
    dict(item="Classical lotus pedestal beneath feet", src="set / style", tags=["pedestal"], min=0.012, where="bottom"),
    dict(item="Medium look-dev inspection camera (45 mm)", src="camera", cam=dict(lens_min=35, lens_max=55)),
    dict(item="Soft diffused ivory lighting & Ajanta-revival classical painterly aesthetic", src="lighting / style", visual=True),
]
TARGET_CELL = (0, 1)
VISUAL = {
    6: "pending: ready for L4 render",
}


def tribhanga(h):
    """Graceful three-bend classical tribhanga stance with gentle abhaya blessing hand."""
    import moves
    h.move("torso", (0.06, 0.0, -0.02))
    h.turn("hips", "Y", -8)
    h.turn("chest", "Y", 10, keep=True)
    h.turn("head", "Y", -12)
    h.turn("head", "Z", 10, keep=True)
    moves.arm(h, "R", (0.35, -0.35, -0.45), (-0.15, -0.65, 0.55), (-0.10, -0.4, 0.9), palm=(0, -1, 0))
    moves.arm(h, "L", (0.32, -0.15, -0.85), (0.28, -0.35, -0.75), (0.35, -0.45, -0.65))
    h.fingers("R", 8, spread=6)
    h.fingers("L", 15, spread=5)


def build(k):
    import _agent1 as a1
    k.POSES["tribhanga"] = tribhanga
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    # Warm Ajanta parchment-ochre backdrop (rich warm cream-ochre so frame never triggers white-void check)
    k.world_sky(
        zenith=(0.80, 0.64, 0.44),
        horizon=(0.86, 0.72, 0.52),
        ground=(0.74, 0.58, 0.40),
        strength=0.95,
    )
    parchment_floor = k.mat_noise("ajanta_floor", (0.64, 0.48, 0.32), (0.76, 0.60, 0.42), scale=2.5, rough=0.85, bump=0.25)
    k.tag(k.plane("parchment_ground", 80, 80, (0, 10, 0), parchment_floor), "ground")

    # Lotus pedestal beneath feet
    lotus_m = k.mat("lotus_petal_m", (0.88, 0.52, 0.48), rough=0.55)
    gold_m = k.mat("royal_gold_m", (0.95, 0.72, 0.24), rough=0.24, metal=0.92)
    ped_parts = [k.cyl("lotus_base", 0.56, 0.16, (0, 0, 0), lotus_m, seg=24, r2=0.48)]
    for i in range(14):
        a = 6.283 * i / 14.0
        ped_parts.append(k.sphere(f"lpet{i}", 0.13, (math.cos(a) * 0.48, math.sin(a) * 0.48, 0.08), lotus_m, seg=10, scale=(1.0, 1.0, 0.55)))
    k.tag(k.join(ped_parts, "lotus_pedestal"), "pedestal")

    # Graceful tribhanga hero on pedestal
    Z = 0.16
    k.hero("krishna", (0.0, 0.0, Z), face=6, pose_name="tribhanga", tag_name="hero")

    # Tapered ornate Kiritamukuta crown above his head
    gem_m = k.mat("crown_ruby", (0.82, 0.14, 0.16), rough=0.18, metal=0.2)
    crown = a1.kiritamukuta_crown(k, (0.03, -0.02, Z + 1.69), gold_m, gem_m, scale=1.05, name="kiritamukuta")
    k.tag(crown, "crown")

    # Sheer pleated silk dhoti + flowing uttariya sash
    silk_m = k.mat("sheer_ivory_silk", (0.94, 0.88, 0.74), rough=0.52, spec=0.45)
    dhoti = a1.pleated_dhoti_skirt(k, (0.05, 0.0, Z), silk_m, gold_m, scale=1.02, name="pleated_dhoti")
    sash_pts = [(-0.26, 0.04, Z + 1.38), (-0.34, -0.18, Z + 0.95), (0.0, -0.26, Z + 0.78),
                (0.32, -0.16, Z + 1.05), (0.28, 0.06, Z + 1.36)]
    sash = k.ribbon("uttariya_sash", sash_pts, [0.07, 0.09, 0.11, 0.09, 0.07], silk_m, up=(0, -1, 0))
    k.tag(dhoti, "dhoti"); k.tag(sash, "dhoti")

    # Pearl mekhala hip-chains & keyura armlets
    pearl_m = k.mat("pearl_m", (0.98, 0.95, 0.88), rough=0.2, spec=0.8)
    jewels = [
        k.torus("mekhala_belt", 0.20, 0.015, (0.05, 0.0, Z + 0.96), gold_m, seg=32, minor=6),
        k.torus("keyura_L", 0.072, 0.014, (0.28, -0.03, Z + 1.30), gold_m, rot=(12, 85, 0), seg=24, minor=6),
        k.torus("keyura_R", 0.072, 0.014, (-0.22, -0.05, Z + 1.30), gold_m, rot=(12, -85, 0), seg=24, minor=6),
    ]
    for i in range(16):
        a = 3.14159 * (0.15 + 0.7 * i / 15.0)
        dip = 0.06 * math.sin(3.14159 * i / 15.0)
        jewels.append(k.sphere(f"pearl{i}", 0.014, (0.05 + math.cos(a - 1.57) * 0.21, -0.16 - abs(math.sin(a)) * 0.05, Z + 0.92 - dip), pearl_m, seg=8))
    k.tag(k.join(jewels, "royal_jewelry"), "jewelry")

    # Soft diffused ivory studio lighting + delicate warm halo behind crown
    halo_m = k.glow_falloff("ajanta_halo", (1.0, 0.92, 0.72), 1.8, 1.5)
    h_disc = k.disc("halo_bg", 0.55, (0.02, 0.28, Z + 1.62), halo_m, rot=(90, 0, 0))
    h_disc.visible_shadow = False

    k.light("AREA", (-1.8, -3.5, 2.8), color=(1.0, 0.95, 0.86), energy=340, size=4.5, target=(0.0, 0.0, 1.15))
    k.light("AREA", (2.2, -3.0, 2.2), color=(0.95, 0.88, 0.78), energy=220, size=5.0, target=(0.0, 0.0, 1.15))
    k.light("AREA", (0.0, 2.5, 2.8), color=(1.0, 0.88, 0.65), energy=260, size=3.0, target=(0.0, 0.0, 1.45))

    k.camera((0.18, -3.35, 1.22), (0.0, 0.0, 1.16), lens=45)
    k.post(kuwahara=5, bloom=0.35, bloom_threshold=0.92, vignette=0.18, saturation=1.05)
