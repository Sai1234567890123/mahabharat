"""CON-0039 Divine Apparition Scale Hierarchy: eye-level mural composition of towering luminous Surya standing above
smaller kneeling mortal Kunti linked by radiant golden mantra light. Stylized Painterly / Arcane Hybrid."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Divine Apparition Scale Hierarchy"
CHECKLIST = [
    dict(item="Towering luminous Surya standing gracefully on the left", src="description / assets", tags=["surya"], min=0.07, where="left"),
    dict(item="Smaller kneeling mortal Kunti in pranam on the right", src="description / assets", tags=["kunti"], min=0.015, where="right"),
    dict(item="Radiant golden mantra light linking Surya and Kunti", src="description / lighting", tags=["mantra"], min=0.008),
    dict(item="Ajanta-revival mural ground and lotus pedestal", src="set / style", tags=["mural"], min=0.15),
    dict(item="Eye-level mural composition camera", src="camera", cam=dict(lens_min=35, lens_max=55, z_max=1.8)),
    dict(item="Warm gold aura key over classical painterly palette", src="lighting / palette", visual=True),
    dict(item="Spiritual grace, divine-vs-mortal scale hierarchy", src="story / vfx", visual=True),
]
TARGET_CELL = (0, 1)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def blessing_down(h):
    """Graceful standing apparition bending gently to extend blessing palm down to kneeling mortal."""
    import moves
    h.move("torso", (-0.04, 0.0, 0.0))
    h.turn("chest", "Y", -8)
    h.turn("head", "Z", -16)
    h.turn("head", "X", 12, keep=True)
    moves.arm(h, "L", (0.55, -0.45, -0.35), (0.65, -0.55, -0.35), (0.75, -0.60, -0.35), palm=(0, -1, 0))
    moves.arm(h, "R", (0.35, -0.25, -0.65), (0.15, -0.55, 0.45), (0.1, -0.4, 0.8))
    h.fingers("L", 10, spread=8)
    h.fingers("R", 12, spread=6)


def build(k):
    import _agent1 as a1
    k.POSES["blessing_down"] = blessing_down
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.82, 0.65, 0.42), horizon=(0.88, 0.74, 0.50), ground=(0.72, 0.56, 0.38), strength=0.95)

    mural_floor = k.mat_noise("ajanta_mural", (0.66, 0.50, 0.34), (0.78, 0.62, 0.44), scale=2.5, rough=0.88, bump=0.25)
    lotus_m = k.mat("surya_lotus", (0.90, 0.52, 0.48), rough=0.55)
    k.tag(k.plane("mural_ground", 60, 60, (0, 10, 0), mural_floor), "mural")
    k.tag(k.plane("mural_backdrop", 36, 18, (0, 6.5, 4.5), mural_floor, rot=(90, 0, 0)), "mural")
    k.tag(k.cyl("surya_pedestal", 0.68, 0.22, (-0.75, 0.0, 0.0), lotus_m, seg=24, r2=0.58), "mural")

    # Towering Surya (scale 1.32) on left extending blessing hand toward smaller kneeling Kunti on right
    k.hero("karna", (-0.75, 0.0, 0.22), face=-18, pose_name="blessing_down", scale=1.32, tag_name="surya")
    gold_m = k.mat("surya_gold", (0.98, 0.74, 0.22), rough=0.22, metal=0.92)
    gem_m = k.mat("surya_gem", (0.85, 0.16, 0.14), rough=0.2)
    k.tag(a1.kiritamukuta_crown(k, (-0.75, -0.02, 2.48), gold_m, gem_m, scale=1.22, name="surya_crown"), "surya")
    halo = k.halo((-0.75, 0.35, 2.32), 0.95, color=(1.0, 0.80, 0.32), strength=5.0, face_to=(0.1, -4.6, 1.45), rings=2, rays=12, name="surya_prabha")
    k.tag(halo, "surya")

    # Smaller kneeling mortal Kunti built from classical draped primitives (no female rig in kit)
    kunti = a1.kneeling_mortal(
        k, (0.92, -0.20, 0.0),
        robe_m=k.mat("kunti_sari", (0.88, 0.82, 0.72), rough=0.62),
        skin_m=k.mat("kunti_skin", (0.68, 0.44, 0.30), rough=0.52),
        hair_m=k.mat("kunti_hair", (0.04, 0.03, 0.03), rough=0.75),
        face=42, scale=1.02, name="kunti_kneeling",
    )
    k.tag(kunti, "kunti")

    # Radiant golden mantra light ribbon & motes linking Surya's blessing palm to Kunti
    mantra_em = k.glow_falloff("mantra_beam_m", (1.0, 0.82, 0.30), 4.5, 1.2)
    m_pts = [(-0.08, -0.30, 1.38), (0.25, -0.28, 1.18), (0.55, -0.28, 0.96), (0.76, -0.34, 0.76)]
    m_rib = k.ribbon("mantra_light", m_pts, [0.18, 0.24, 0.20, 0.14], mantra_em, up=(0, -1, 0))
    m_rib.visible_shadow = False
    k.tag(m_rib, "mantra")
    k.tag(k.motes((0.35, -0.3, 1.08), (0.55, 0.25, 0.45), n=55, r=(0.015, 0.035), color=(1.0, 0.85, 0.35), strength=8.0, seed=39, name="mantra_motes"), "mantra")

    k.light("AREA", (-0.6, -2.5, 2.8), color=(1.0, 0.85, 0.50), energy=420, size=3.5, target=(0.0, 0.0, 1.35))
    k.light("AREA", (2.0, -3.5, 2.2), color=(0.95, 0.88, 0.75), energy=220, size=4.5, target=(0.1, 0.0, 1.2))

    k.camera((0.1, -4.6, 1.45), (0.1, 0.0, 1.38), lens=45)
    k.post(kuwahara=5, bloom=0.55, bloom_threshold=0.88, vignette=0.22, saturation=1.08)
