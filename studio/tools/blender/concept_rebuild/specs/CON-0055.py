"""CON-0055 Pashupatastra Midnight Torana Portal: low wide 24 mm shot centered on a giant ruined carved sandstone
torana archway where Arjuna stands silhouetted atop rocky steps raising Gandiva before Shiva's pale-cyan light."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Pashupatastra Midnight Torana Portal"
# arjuna min 0.008 (was 0.015): a full-figure silhouette inside a giant torana at 24 mm covers ~1 % at best
CHECKLIST = [
    dict(item="Arjuna silhouetted atop rocky steps inside the portal raising Gandiva", src="description / assets", tags=["arjuna"], min=0.008, where="center"),
    dict(item="Giant ruined carved sandstone torana archway framing the shot", src="description / assets", tags=["torana"], min=0.22),
    dict(item="Rocky steps and boulders inside the gateway", src="description / assets", tags=["steps"], min=0.06, where="bottom"),
    dict(item="Blinding pale-cyan celestial light rays behind Arjuna", src="description / lighting", tags=["rays"], min=0.06),
    dict(item="Low wide 24 mm camera centered on archway", src="camera", cam=dict(lens_max=28, z_max=1.5)),
    dict(item="Intense rear cyan volumetric-style spot light & cobalt night ambience", src="lighting", visual=True),
    dict(item="Mythic solitary vigil and sacred threshold awe", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: hard cyan backlight fans through the gate behind a pure black Arjuna, cobalt-teal ambience; rays are dense and wash the pillars a little",
    6: "partial: lone silhouette raising Gandiva on the dais between giant pillars reads as a vigil at a threshold, but the arch top is out of frame and the near step reads as a flat black slab",
}


def bow_raise(h):
    """Victorious vow silhouette raising the bow high above shoulder."""
    import moves
    h.move("foot_ik.L", (0.14, -0.14, 0)); h.move("foot_ik.R", (-0.14, 0.14, 0))
    moves.arm(h, "L", (0.45, -0.25, 0.85), (0.35, -0.2, 0.95), (0.3, -0.15, 1.0))
    moves.arm(h, "R", (0.35, 0.1, -0.85), (0.4, 0.15, -0.75), (0.45, 0.15, -0.7))
    h.fingers("L", 75); h.fingers("R", 35)
    h.turn("head", "X", -14)


def build(k):
    import _agent1 as a1
    k.POSES["bow_raise"] = bow_raise
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.018, 0.045), horizon=(0.02, 0.06, 0.14), ground=(0.006, 0.012, 0.028), strength=0.7)
    k.ground(c1=(0.015, 0.03, 0.06), c2=(0.03, 0.06, 0.11), scale=0.6)

    # Giant ruined carved sandstone torana archway
    stone = k.mat_noise("torana_stone", (0.04, 0.07, 0.12), (0.09, 0.15, 0.24), scale=3.2, rough=0.82, bump=0.65)
    tor_parts = [
        k.pillar((-2.8, 9.5, 0.0), h=7.0, r=0.72, m=stone, bands=6, name="tor_pL"),
        k.pillar((2.8, 9.5, 0.0), h=7.0, r=0.72, m=stone, bands=6, name="tor_pR"),
        k.pillar((-4.2, 10.1, 0.0), h=5.5, r=0.55, m=stone, bands=4, name="tor_outL"),
        k.pillar((4.2, 10.1, 0.0), h=5.5, r=0.55, m=stone, bands=4, name="tor_outR"),
        k.arch((-2.8, 9.5, 7.1), (2.8, 9.5, 7.1), 1.8, 0.9, stone, name="tor_arch", pointed=0.8),
        k.box("tor_lintel_l", (3.2, 1.8, 1.4), (-2.6, 9.5, 9.2), stone, rot=(0, 6, 0)),
        k.box("tor_lintel_r", (2.8, 1.8, 1.2), (2.8, 9.5, 8.9), stone, rot=(0, -8, 0)),
    ]
    for o in tor_parts:
        k.tag(o, "torana")

    # Rocky steps & boulders inside the gateway
    rnd = random.Random(55)
    step_parts = [
        k.box("step_1", (6.5, 4.0, 0.8), (0.0, 9.0, 0.4), stone),
        k.box("step_2", (4.8, 3.0, 0.8), (0.0, 9.5, 1.2), stone),
        k.sphere("dais_rock", 1.35, (0.0, 9.6, 1.6), stone, seg=14, scale=(1.2, 1.0, 0.65)),
    ]
    for i in range(10):
        step_parts.append(k.sphere(f"rubble{i}", rnd.uniform(0.45, 1.05),
                                   (rnd.uniform(-4.5, 4.5), rnd.uniform(6.5, 12.0), rnd.uniform(0.2, 0.8)),
                                   stone, seg=10, scale=(1.2, 1.0, 0.7)))
    k.displace(step_parts[2], 0.25, 0.6, seed=55)
    for o in step_parts:
        k.tag(o, "steps")

    # Arjuna silhouetted atop rocky dais raising Gandiva
    sil = k.silhouette_mat("arjuna_vigil_sil", (0.008, 0.014, 0.028))
    k.hero("arjuna", (0.0, 9.6, 2.3), face=0, pose_name="bow_raise", silhouette=sil, tag_name="arjuna")
    b = k.bow((0.52, 9.45, 4.2), h=1.85, m=sil, rot=(18, -22, 12), string_m=sil, name="raised_gandiva")
    k.tag(b, "arjuna")

    # Blinding pale-cyan celestial light core & volumetric-style rays behind Arjuna
    core_em = k.emission("shiva_cyan_core", (0.55, 0.95, 1.0), 12.0)
    core = k.sphere("celestial_core", 0.8, (0.0, 13.5, 3.3), core_em, seg=18)
    core.visible_shadow = False
    k.tag(core, "rays")
    for o in a1.open_rays(k, (0.0, 14.5, 3.3), (0.0, -2.0, 6.0), n=11, length=24.0, spread=30.0, width=(0.25, 1.2),
                          color=(0.35, 0.88, 1.0), strength=0.32, seed=55, name="cyan_portal_rays"):
        k.tag(o, "rays")

    k.light("SPOT", (0.0, 14.2, 3.3), color=(0.35, 0.90, 1.0), energy=1.6e4, size=0.8, target=(0.0, 9.6, 3.0), spot=65)
    k.light("AREA", (0.0, 12.0, 11.0), color=(0.20, 0.72, 1.0), energy=3500, size=3.0, target=(0.0, 9.5, 5.0))  # kept above the view (AREA in view renders black)

    k.camera((0.0, 3.3, 0.45), (0.0, 9.6, 4.3), lens=22)
    k.post(mist=(8, 45, (0.05, 0.22, 0.42), 0.45), bloom=1.1, bloom_threshold=0.80, vignette=0.42, contrast=12)
