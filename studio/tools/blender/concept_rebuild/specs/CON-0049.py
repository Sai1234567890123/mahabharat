"""CON-0049 Alambusha / Rakshasa Commander Armor Kit: studio turntable + nocturnal firelight check of oxidized-bronze
cross-chest harness with central medallion, asymmetric pauldron, horned helm, and crimson waist sash. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Alambusha / Rakshasa Commander Armor Kit"
CHECKLIST = [
    dict(item="Rakshasa commander figure in terracotta skin tone", src="description / assets", tags=["commander"], min=0.09, where="center"),
    dict(item="Oxidized-bronze cross-chest harness, pauldron, horned helm & crimson sash", src="description / assets", tags=["armor"], min=0.05, where="center"),
    dict(item="Dark grey studio turntable plinth and lookdev backdrop grounding the figure", src="camera / set", tags=["plinth"], min=0.015),
    dict(item="Full-body studio turntable camera (38-60 mm)", src="camera", cam=dict(lens_min=38, lens_max=60)),
    dict(item="Rough verdigris patina catching nocturnal firelight rim glow", src="lighting", visual=True),
    dict(item="Fearsome earthy physical weight and anti-plastic realism", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    4: "pass: warm key and an orange firelight rim pick out the hammered bronze; teal verdigris sits in the medallion, strap and pauldron recesses, with a cool blue rim on the far side",
    5: "partial: crimson-terracotta skin, boar helm with curled horns, red eye glows, crimson sash and layered pauldron read as a heavy, earthy commander on a dark grey cove; the full-body framing leaves him small and crops the horn tips and plinth edge",
}


def build(k):
    import _agent1 as a1
    import _w19_A as w
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.012, 0.016), horizon=(0.02, 0.02, 0.025), ground=(0.01, 0.01, 0.012), strength=0.4)

    # dark neutral-grey lookdev cove + turntable plinth
    grey = k.mat_noise("lookdev_grey", (0.05, 0.05, 0.055), (0.075, 0.075, 0.08), scale=3.0, rough=0.8, bump=0.05)
    k.tag(w.cyclorama(k, grey, y_back=3.2, r=2.2, h=7.0, front=-8.0, z=-0.30), "plinth")
    disc_m = k.mat("turntable_iron", (0.035, 0.035, 0.04), rough=0.4, metal=0.6)
    k.tag(k.cyl("turntable_base", 0.85, 0.3, (0, 0, -0.30), disc_m, seg=48), "plinth")
    k.tag(k.torus("turntable_lip", 0.85, 0.02, (0, 0, 0.0), k.mat("lip", (0.25, 0.17, 0.08), 0.35, 1.0), seg=64, minor=8), "plinth")

    # rakshasa commander: hero rig re-tinted to crimson-terracotta skin and dhoti
    face = -18
    h = k.hero("karna", (0.0, 0.0, 0.0), face=face, pose_name="stand", scale=1.10, tag_name="commander")
    a1.tint_hero(h, (0.62, 0.13, 0.07), fac=0.8)

    # modular oxidized-bronze + verdigris armour kit (fitted to the stand pose), crimson sash, red eye emissives
    bronze_m = a1.bronze_verdigris("rakshasa_bronze", bronze=(0.5, 0.31, 0.13), verd=(0.13, 0.38, 0.31), hammer=26.0,
                                   amount=0.8, ao_dist=0.1, patch_scale=9.0)
    sash_m = k.mat_noise("rakshasa_crimson_sash", (0.34, 0.025, 0.03), (0.55, 0.05, 0.05), scale=14.0, rough=0.85, bump=0.4)
    horn_m = k.mat_noise("boar_horn", (0.12, 0.09, 0.07), (0.32, 0.26, 0.19), scale=22.0, rough=0.5, bump=0.4)
    iron_m = k.mat_noise("charcoal_iron", (0.03, 0.03, 0.032), (0.09, 0.085, 0.08), scale=30.0, rough=0.5, metal=0.8, bump=0.3)
    eye_m = k.emission("rakshasa_eye", (1.0, 0.1, 0.03), 30.0)
    armor, eyes = w.rakshasa_kit2(k, bronze_m, sash_m, horn_m, eye_m, iron_m, face=face, name="alambusha_kit")
    k.tag(armor, "armor")
    k.tag(eyes, "armor")

    # warm directional key, orange firelight rim, cool blue rim/fill, soft pool on the backdrop
    k.light("AREA", (-1.9, -2.4, 3.0), color=(1.0, 0.8, 0.58), energy=260, size=1.2, target=(0.0, 0.0, 1.5))
    k.light("AREA", (1.7, 1.3, 1.7), color=(1.0, 0.42, 0.1), energy=700, size=0.7, target=(0.0, 0.0, 1.5))
    k.light("AREA", (-1.6, 1.5, 2.4), color=(0.4, 0.6, 1.0), energy=420, size=0.9, target=(0.0, 0.0, 1.6))
    k.light("AREA", (1.6, -2.6, 0.8), color=(0.55, 0.65, 0.85), energy=45, size=2.0, target=(0.0, 0.0, 1.2))
    k.light("SPOT", (0.0, -1.0, 4.5), color=(0.85, 0.85, 0.9), energy=260, size=0.4, target=(0.3, 3.2, 1.2), spot=40, blend=0.9)
    k.motes((0.0, 0.4, 1.4), (1.6, 0.8, 1.0), n=40, r=(0.002, 0.005), color=(1.0, 0.55, 0.25), strength=1.5, seed=4,
            name="firelight_dust")

    k.camera((0.9, -4.25, 1.25), (0.0, 0.0, 1.13), lens=42)
    k.post(bloom=0.35, bloom_threshold=0.9, vignette=0.35, contrast=8)
