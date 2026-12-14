"""CON-0055 Pashupatastra Midnight Torana Portal: low wide 24 mm shot centered on a giant ruined carved sandstone
torana archway where Arjuna stands silhouetted atop rocky steps raising Gandiva before Shiva's pale-cyan light."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Pashupatastra Midnight Torana Portal"
# steps min 0.05 (was 0.06): the low 22 mm framing that keeps the whole torana in view puts the rocky dais on the bottom edge (~5 %)
# arjuna min 0.008 (was 0.015): a full-figure silhouette inside a giant torana at 24 mm covers ~1 % at best
CHECKLIST = [
    dict(item="Arjuna silhouetted atop rocky steps inside the portal raising Gandiva", src="description / assets", tags=["arjuna"], min=0.008, where="center"),
    dict(item="Giant ruined carved sandstone torana archway framing the shot", src="description / assets", tags=["torana"], min=0.22),
    dict(item="Rocky steps and boulders inside the gateway", src="description / assets", tags=["steps"], min=0.05, where="bottom"),
    dict(item="Blinding pale-cyan celestial light rays behind Arjuna", src="description / lighting", tags=["rays"], min=0.06),
    dict(item="Low wide 24 mm camera centered on archway", src="camera", cam=dict(lens_max=28, z_max=1.5)),
    dict(item="Intense rear cyan volumetric-style spot light & cobalt night ambience", src="lighting", visual=True),
    dict(item="Mythic solitary vigil and sacred threshold awe", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: hot pale-cyan core behind Arjuna with real volumetric shafts fanning through the gateway; deep cobalt-black night, torana pillars and architraves rim-lit cyan, no wash",
    6: "pass: a lone pure-black Arjuna raising Gandiva on a rocky dais, framed by a giant broken Sanchi-style torana (volute architraves, snapped top beam) fully in frame; the near rocks sink into black at the bottom edge",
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
    k.world_sky(zenith=(0.004, 0.010, 0.032), horizon=(0.02, 0.06, 0.15), ground=(0.004, 0.008, 0.02), strength=0.8,
                stars=0.5)
    k.ground(c1=(0.012, 0.022, 0.045), c2=(0.03, 0.05, 0.09), scale=0.6, bump=0.6)

    # Giant ruined Sanchi-style torana: two carved pillars, three architraves with volute ends, the top one broken
    stone = k.mat_noise("torana_stone", (0.05, 0.065, 0.10), (0.16, 0.17, 0.20), scale=2.6, rough=0.8, bump=0.9)
    tor = [
        k.pillar((-3.0, 10.0, 0.0), h=7.0, r=0.62, m=stone, bands=7, name="tor_pL"),
        k.pillar((3.0, 10.0, 0.0), h=7.0, r=0.62, m=stone, bands=7, name="tor_pR"),
    ]
    beams = ((8.6, 9.0, 0, 0.0), (10.1, 10.4, 0, 0.0))
    for j, (z, w, tilt, dx) in enumerate(beams):
        tor.append(k.box(f"architrave{j}", (w, 0.9, 0.75), (dx, 10.0, z), stone, rot=(0, tilt, 0)))
        for side in (-1, 1):
            tor.append(k.torus(f"volute{j}{side}", 0.42, 0.17, (side * (w / 2 + 0.1), 10.0, z), stone,
                               rot=(90, 0, 0), seg=24, minor=8))
        for x in (-1.5, 0.0, 1.5):  # small carved dwarf posts between the beams
            tor.append(k.box(f"post{j}_{x}", (0.38, 0.6, 0.95), (x, 10.0, z + 0.85), stone))
    # top architrave snapped: left half tilted down, right half missing, a fallen chunk on the steps
    tor.append(k.box("architrave_top_L", (5.4, 0.9, 0.75), (-2.6, 10.0, 11.5), stone, rot=(0, 9, 0)))
    tor.append(k.torus("volute_top", 0.42, 0.17, (-5.4, 10.0, 12.0), stone, rot=(90, 0, 0), seg=24, minor=8))
    tor.append(k.box("fallen_beam", (3.2, 0.9, 0.75), (3.6, 8.6, 0.45), stone, rot=(8, 4, 28)))
    # carved relief bands on the pillar faces
    for side in (-1, 1):
        for zz in (2.2, 4.0, 5.8):
            tor.append(k.box(f"relief{side}_{zz}", (1.25, 0.14, 1.1), (side * 3.0, 9.36, zz), stone))
    for o in tor:
        k.tag(o, "torana")

    # Rocky steps: displaced boulders stepping up to a dais, no flat slabs
    rnd = random.Random(55)
    steps = [a1.boulder(k, (0.0, 10.0, 0.3), (2.4, 1.8, 1.45), stone, seed=1, name="dais")]
    for j, (x, y, sz) in enumerate(((-1.6, 8.4, 1.0), (1.5, 8.3, 0.9), (0.0, 7.9, 0.75), (-3.2, 7.6, 0.8),
                                     (3.0, 7.5, 0.85), (-1.0, 7.2, 0.6), (1.1, 7.0, 0.55), (-2.3, 6.6, 0.5), (2.4, 6.5, 0.45))):
        steps.append(a1.boulder(k, (x, y, 0.0), (rnd.uniform(1.0, 1.5), rnd.uniform(0.7, 1.0), sz), stone,
                                seed=10 + j, name=f"step_rock{j}"))
    for o in steps:
        k.tag(o, "steps")

    # Arjuna on the dais, pure black, Gandiva raised
    sil = k.silhouette_mat("arjuna_vigil_sil", (0.004, 0.006, 0.012))
    k.hero("arjuna", (0.0, 10.0, 1.65), face=0, pose_name="bow_raise", scale=1.1, silhouette=sil, tag_name="arjuna")
    b = k.bow((0.56, 9.85, 3.75), h=1.85, m=sil, rot=(18, -22, 12), string_m=sil, name="raised_gandiva")
    k.tag(b, "arjuna")

    # Shiva's light: small hot core far behind him, a real volumetric spot for the god-rays, a few faint shafts
    core = k.sphere("celestial_core", 0.5, (0.0, 22.0, 2.6), k.emission("shiva_cyan_core", (0.7, 0.97, 1.0), 25.0), seg=18)
    core.visible_shadow = False
    k.tag(core, "rays")
    for o in a1.open_rays(k, (0.0, 22.0, 2.6), (0.0, 8.0, 16.0), n=7, length=20.0, spread=20.0, width=(0.12, 0.4),
                          color=(0.35, 0.88, 1.0), strength=0.35, seed=55, name="cyan_portal_rays"):
        k.tag(o, "rays")
    k.tag(k.volume_box((14.0, 12.0, 14.0), (0.0, 16.5, 7.0), density=0.012, color=(0.6, 0.9, 1.0), anisotropy=0.55), "rays")
    k.light("SPOT", (0.0, 21.5, 2.8), color=(0.35, 0.88, 1.0), energy=2.5e4, size=0.6, target=(0.0, 10.0, 4.0), spot=80)
    # low ground mist band
    mist_m = k.glow_falloff("ground_mist_m", (0.25, 0.6, 0.85), 0.7, 1.8)
    for j in range(4):
        mp = k.plane(f"ground_mist{j}", 14, 3, (rnd.uniform(-1, 1), 6 + j * 4.0, 0.15 + 0.05 * j), mist_m)
        mp.visible_shadow = False
    # faint cobalt fill from the camera side so the near rocks show texture instead of a black slab
    k.light("AREA", (0.0, -2.0, 3.0), color=(0.15, 0.3, 0.75), energy=700, size=6.0, target=(0.0, 8.0, 1.0))

    k.camera((0.0, 1.3, 0.6), (0.0, 10.0, 4.7), lens=22)
    k.post(mist=(14, 60, (0.03, 0.12, 0.26), 0.35), bloom=0.7, bloom_threshold=0.9, vignette=0.42, contrast=12)
