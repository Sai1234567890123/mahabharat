"""CON-0034 Luminous Yantra Temple Tapasya: low 35 mm orbital track around a meditating warrior seated on a glowing
circular floor yantra inside a dark stone colonnade flanked by guardian statues. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Luminous Yantra Temple Tapasya"
CHECKLIST = [
    dict(item="Meditating warrior seated on the central yantra", src="description / animation", tags=["warrior"], min=0.02, where="center"),
    dict(item="Glowing circular emerald-gold yantra on the temple floor", src="description / assets", tags=["yantra"], min=0.035, where="lower_third"),
    dict(item="Dark carved stone colonnade hall receding behind", src="description / assets", tags=["hall"], min=0.20),
    dict(item="Carved guardian statues flanking the temple hall", src="description / assets", tags=["statues"], min=0.02),
    dict(item="Teal atmospheric mist shafts descending from above", src="lighting / vfx", tags=["shafts"], min=0.03),
    dict(item="Low 35 mm orbital track camera", src="camera", cam=dict(lens_min=28, lens_max=42, z_max=1.5)),
    dict(item="Emerald-gold floor emissive key + teal mist shafts in dark stone hall", src="lighting / palette", visual=True),
]
TARGET_CELL = (1, 4)
VISUAL = {
    6: "pending: ready for L4 render",
}


def meditate(h):
    """Seated cross-legged meditation pose with hands in dhyana mudra."""
    import moves
    h.move("torso", (0, 0.0, -0.58))
    h.move("foot_ik.L", (-0.12, -0.35, 0.06))
    h.move("foot_ik.R", (0.12, -0.32, 0.06))
    h.turn("foot_ik.L", "Y", -45); h.turn("foot_ik.R", "Y", 45)
    moves.arm(h, "L", (0.25, -0.25, -0.85), (-0.35, -0.85, -0.25), (-0.45, -0.65, 0.1))
    moves.arm(h, "R", (0.25, -0.25, -0.85), (-0.35, -0.85, -0.25), (-0.45, -0.65, 0.1))
    h.fingers("L", 15); h.fingers("R", 15)
    h.turn("head", "X", 8)
    h.keys(dict(blink_L=0.85, blink_R=0.85))


def build(k):
    import _agent1 as a1
    k.POSES["meditate"] = meditate
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.012, 0.015), horizon=(0.01, 0.03, 0.035), ground=(0.005, 0.01, 0.012), strength=0.6)
    k.ground(c1=(0.025, 0.03, 0.032), c2=(0.045, 0.055, 0.058), scale=0.6, rough=0.45)

    stone = k.mat_noise("temple_granite", (0.04, 0.05, 0.055), (0.09, 0.11, 0.12), scale=3.0, rough=0.72, bump=0.55)
    H = k.hall(length=36, width=11, h=8.0, spacing=4.5, m=stone, wall_m=stone, arches=True, back_wall=True, roof=True, name="tapasya_hall")
    for o in (H if isinstance(H, (list, tuple)) else [H]):
        k.tag(o, "hall")

    # Carved guardian statues flanking the colonnade
    statue_m = k.mat_noise("guardian_stone", (0.05, 0.06, 0.065), (0.11, 0.13, 0.14), scale=3.5, rough=0.68, bump=0.5)
    for sx, sy, fc in ((-3.8, 6.5, -75), (3.8, 6.5, 75), (-3.8, 15.5, -75), (3.8, 15.5, 75)):
        k.tag(k.guardian_statue((sx, sy, 0.0), h=4.8, m=statue_m, face=fc, name=f"guard_{sx}_{sy}"), "statues")

    # Luminous circular emerald-gold floor yantra
    yantra_em = k.emission("yantra_emerald", (0.12, 0.96, 0.58), 16.0)
    yantra_gold = k.emission("yantra_gold", (0.92, 0.85, 0.30), 14.0)
    yantra = a1.yantra_floor(k, (0.0, 8.0, 0.01), r=3.4, glow_m=yantra_em, gold_m=yantra_gold, name="floor_yantra")
    k.tag(yantra, "yantra")

    # Meditating warrior seated on the yantra
    k.hero("arjuna", (0.0, 8.0, 0.03), face=0, pose_name="meditate", tag_name="warrior")

    # Emerald-gold upward key from floor yantra + teal mist shafts from clerestory above
    k.light("AREA", (0.0, 8.0, 0.25), color=(0.14, 0.95, 0.58), energy=900, size=3.5, target=(0.0, 8.0, 2.5))
    k.light("SPOT", (0.0, 8.0, 7.6), color=(0.18, 0.85, 0.78), energy=4500, size=0.6, target=(0.0, 8.0, 0.5), spot=42)
    k.light("AREA", (0.0, 20.0, 5.0), color=(0.12, 0.75, 0.68), energy=1200, size=4.0, target=(0.0, 8.0, 2.0))

    for o in a1.open_rays(k, (0.0, 8.5, 9.2), (0.0, 7.8, 0.0), n=10, length=11.0, spread=16.0, width=(0.35, 1.8),
                          color=(0.16, 0.88, 0.76), strength=0.65, seed=34, name="teal_shafts"):
        k.tag(o, "shafts")

    k.camera((1.65, -1.5, 0.88), (0.0, 8.0, 1.52), lens=35)
    k.post(mist=(6, 36, (0.05, 0.24, 0.22), 0.50), bloom=0.85, bloom_threshold=0.85, vignette=0.45, contrast=12, saturation=1.08)
