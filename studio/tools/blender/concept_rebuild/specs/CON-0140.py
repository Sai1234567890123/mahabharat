"""CON-0140 Hanuman on Arjuna's Kapidhwaja banner / Bhima-Hanuman Vanaparva meeting close-up & crown lookdev.
Live-action mythological cinema portrait: primitive-sculpted Hanuman bust (since no Hanuman rig exists) wearing
an ornate burnished gold mukuta crown with ruby/emerald jewels, glowing white-orange Brahmastra energy rope across
the lower frame, and sunlit Ashok Vatika / palace pillars behind."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hanuman Golden Mukuta and Brahmastra Energy Rope Portrait"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Close-up Hanuman bust with serene expression and golden armor shoulders", src="original_shot_description / story_purpose", tags=["hanuman"], min=0.10, where="center"),
    dict(item="Ornate burnished gold mukuta crown with ruby and emerald accents", src="original_shot_description / lighting_plan", tags=["crown"], min=0.03),
    dict(item="Glowing white-orange Brahmastra energy rope band across lower frame", src="original_shot_description / lighting_plan", tags=["energy_rope"], min=0.015),
    dict(item="Sunlit palace pillars and Ashok Vatika garden foliage behind", src="style art_style", tags=["palace"], min=0.08),
    dict(item="Eye-level shallow-DOF portrait framing", src="camera_plan", cam=dict(lens_min=42, z_min=1.2, z_max=1.8, dof=True)),
    dict(item="Warm golden palace key light with glowing white-orange foreground energy bloom", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "partial: warm golden palace key, gold mukuta with ruby/emerald gems and a white-orange energy rope across the lower frame read; Hanuman is a smooth clay-like primitive bust (no rig), the rope glow sheath reads as a pale flat band",
}


def build(k):
    k.render_setup(samples=20, style="photoreal", exposure=-0.35)
    k.world_sky(zenith=(0.28, 0.44, 0.66), horizon=(0.7, 0.62, 0.48), ground=(0.2, 0.16, 0.1), strength=0.7)
    k.sun(azimuth=35, elevation=40, color=(1.0, 0.84, 0.58), strength=2.4, angle=5.0)

    k.ground(size=120, c1=(0.24, 0.18, 0.11), c2=(0.36, 0.28, 0.17), scale=0.6, rough=0.8, bump=0.25)

    # Palace colonnade, purple court drapes and Ashok Vatika foliage behind (soft in DOF)
    stone = k.mat_noise("palace_stone", (0.42, 0.3, 0.16), (0.58, 0.42, 0.24), scale=0.7, rough=0.72, bump=0.35)
    leaf = k.mat_noise("vatika_leaf", (0.06, 0.24, 0.06), (0.16, 0.42, 0.1), scale=1.0, rough=0.75, bump=0.2)
    bark = k.mat("vatika_bark", (0.2, 0.13, 0.08), rough=0.88)
    drape = k.mat("court_drape", (0.32, 0.08, 0.36), rough=0.7)
    PL = [k.box("bg_wall", (12.0, 0.4, 6.0), (0.0, 6.0, 3.0), stone)]
    for i, x in enumerate((-2.6, -1.1, 1.1, 2.6)):
        PL.append(k.pillar((x, 3.6, 0.0), h=5.0, r=0.3, m=stone, bands=4, name=f"p{i}"))
    for i, x in enumerate((-1.85, 1.85)):
        PL.append(k.box(f"drape{i}", (0.7, 0.05, 2.6), (x, 3.7, 3.2), drape))
    t, c = k.tree((-3.6, 5.0, 0.0), h=6.0, trunk_r=0.4, canopy_r=2.6, bark=bark, leaf=leaf, seed=140, name="garden_tree")
    t2, c2 = k.tree((3.8, 5.2, 0.0), h=5.5, trunk_r=0.35, canopy_r=2.4, bark=bark, leaf=leaf, seed=141, name="garden_tree2")
    PL += [t, c, t2, c2]
    for i, (x, z) in enumerate(((-0.4, 3.4), (0.5, 3.0), (0.0, 4.1))):
        PL.append(k.sphere(f"vine{i}", 0.55, (x, 5.6, z), leaf, seg=14, scale=(1.4, 0.6, 0.9)))
    for o in PL:
        k.tag(o, "palace")

    # Primitive-sculpted Hanuman bust (no Hanuman rig exists): vermilion-orange fur, tan muzzle, serene half-closed eyes
    fur = k.mat("hanuman_fur", (0.5, 0.15, 0.03), rough=0.62, spec=0.3)
    face = k.mat("hanuman_face", (0.7, 0.42, 0.24), rough=0.5, spec=0.35)
    mane = k.mat("hanuman_mane", (0.66, 0.36, 0.13), rough=0.8)
    gold = k.mat("mukuta_gold", (0.95, 0.68, 0.2), rough=0.3, metal=0.95)
    saffron = k.mat("hanuman_saffron", (0.85, 0.32, 0.04), rough=0.65)
    ruby = k.mat("ruby_gem", (0.75, 0.02, 0.06), rough=0.12, spec=0.9)
    emerald = k.mat("emerald_gem", (0.02, 0.55, 0.18), rough=0.12, spec=0.9)
    dark = k.mat("eye_dark", (0.03, 0.02, 0.015), rough=0.15, spec=0.9)
    white = k.mat("eye_white", (0.85, 0.8, 0.72), rough=0.3)
    vermil = k.mat("tilak_red", (0.8, 0.05, 0.02), rough=0.5)

    HC = (0.0, -0.02, 1.56)
    def hp(dx, dy, dz):
        return (HC[0] + dx, HC[1] + dy, HC[2] + dz)
    HM = [
        k.cyl("torso", 0.26, 0.55, (0, 0.02, 0.78), fur, seg=24, r2=0.25),
        k.sphere("chest", 0.29, (0, 0.03, 1.2), fur, seg=28, scale=(1.15, 0.72, 0.85)),
        k.sphere("pec_l", 0.12, (-0.11, -0.13, 1.2), fur, seg=16, scale=(1.1, 0.6, 0.8)),
        k.sphere("pec_r", 0.12, (0.11, -0.13, 1.2), fur, seg=16, scale=(1.1, 0.6, 0.8)),
        k.sphere("neck", 0.1, (0, 0.0, 1.4), fur, seg=16, scale=(1.0, 1.0, 1.2)),
        k.sphere("head", 0.15, hp(0, 0.02, 0.02), fur, seg=28, scale=(0.95, 0.95, 1.05)),
        k.sphere("brow", 0.07, hp(0, -0.115, 0.055), fur, seg=16, scale=(1.9, 0.6, 0.5)),
        k.sphere("face_mask", 0.11, hp(0, -0.07, -0.02), face, seg=24, scale=(1.05, 0.8, 0.95)),
        k.sphere("muzzle", 0.075, hp(0, -0.13, -0.065), face, seg=20, scale=(1.2, 0.9, 0.8)),
        k.sphere("nose", 0.016, hp(0, -0.198, -0.04), dark, seg=10, scale=(1.5, 0.7, 0.7)),
        k.box("mouth", (0.06, 0.006, 0.006), hp(0, -0.2, -0.09), dark),
        k.sphere("cheek_l", 0.07, hp(-0.13, -0.04, -0.04), mane, seg=14, scale=(0.7, 0.8, 1.15)),
        k.sphere("cheek_r", 0.07, hp(0.13, -0.04, -0.04), mane, seg=14, scale=(0.7, 0.8, 1.15)),
        k.sphere("ear_l", 0.04, hp(-0.155, 0.0, 0.0), face, seg=12, scale=(0.5, 0.8, 1.1)),
        k.sphere("ear_r", 0.04, hp(0.155, 0.0, 0.0), face, seg=12, scale=(0.5, 0.8, 1.1)),
        k.sphere("eyew_l", 0.022, hp(-0.052, -0.148, 0.025), white, seg=12, scale=(1.2, 0.6, 0.55)),
        k.sphere("eyew_r", 0.022, hp(0.052, -0.148, 0.025), white, seg=12, scale=(1.2, 0.6, 0.55)),
        k.sphere("iris_l", 0.011, hp(-0.052, -0.16, 0.022), dark, seg=10, scale=(1.0, 0.6, 0.8)),
        k.sphere("iris_r", 0.011, hp(0.052, -0.16, 0.022), dark, seg=10, scale=(1.0, 0.6, 0.8)),
        k.sphere("lid_l", 0.024, hp(-0.052, -0.146, 0.034), face, seg=12, scale=(1.25, 0.65, 0.45)),
        k.sphere("lid_r", 0.024, hp(0.052, -0.146, 0.034), face, seg=12, scale=(1.25, 0.65, 0.45)),
        k.box("tilak", (0.012, 0.01, 0.06), hp(0, -0.152, 0.085), vermil),
    ]
    hj = k.join(HM, "hanuman")
    k.tag(hj, "hanuman")
    # golden armour: pauldrons, layered necklace, armlet band (part of the bust tag)
    AR = [
        k.sphere("pauldron_l", 0.12, (-0.36, 0.03, 1.27), gold, seg=20, scale=(1.1, 0.95, 0.75)),
        k.sphere("pauldron_r", 0.12, (0.36, 0.03, 1.27), gold, seg=20, scale=(1.1, 0.95, 0.75)),
        k.torus("neck1", 0.17, 0.022, (0, -0.04, 1.36), gold, rot=(28, 0, 0), seg=40, minor=8),
        k.torus("neck2", 0.21, 0.018, (0, -0.06, 1.31), gold, rot=(30, 0, 0), seg=40, minor=8),
        k.sphere("pendant", 0.03, (0, -0.2, 1.24), ruby, seg=12),
        k.torus("kundala_l", 0.03, 0.008, hp(-0.16, -0.01, -0.07), gold, rot=(0, 90, 0), seg=20, minor=6),
        k.torus("kundala_r", 0.03, 0.008, hp(0.16, -0.01, -0.07), gold, rot=(0, 90, 0), seg=20, minor=6),
    ]
    arj = k.join(AR, "hanuman_armour")
    k.tag(arj, "hanuman")

    # Ornate burnished gold kirita-mukuta: tiered cone, jewelled band, flaring crest plates
    CR = [
        k.cyl("crown_band", 0.152, 0.07, hp(0, 0.02, 0.1), gold, seg=32, r2=0.155),
        k.cyl("crown_tier1", 0.14, 0.12, hp(0, 0.02, 0.17), gold, seg=32, r2=0.11),
        k.torus("crown_ring1", 0.125, 0.012, hp(0, 0.02, 0.29), gold, seg=32, minor=6),
        k.cyl("crown_tier2", 0.11, 0.12, hp(0, 0.02, 0.29), gold, seg=32, r2=0.07),
        k.torus("crown_ring2", 0.088, 0.011, hp(0, 0.02, 0.41), gold, seg=32, minor=6),
        k.cyl("crown_tier3", 0.07, 0.1, hp(0, 0.02, 0.41), gold, seg=24, r2=0.025),
        k.sphere("crown_kalasha", 0.03, hp(0, 0.02, 0.53), gold, seg=14, scale=(0.8, 0.8, 1.4)),
    ]
    for i in range(7):
        a = math.radians(-60 + i * 20)
        CR.append(k.box(f"crest{i}", (0.045, 0.01, 0.16), hp(math.sin(a) * 0.2, 0.1, 0.22 + math.cos(a) * 0.12), gold,
                        rot=(0, math.degrees(a), 0)))
    crj = k.join(CR, "mukuta_crown")
    k.tag(crj, "crown")
    GEM = [k.sphere("ruby_center", 0.024, hp(0, -0.138, 0.135), ruby, seg=12),
           k.sphere("ruby_top", 0.018, hp(0, -0.1, 0.25), ruby, seg=10)]
    for i, x in enumerate((-0.09, -0.045, 0.045, 0.09)):
        GEM.append(k.sphere(f"em{i}", 0.014, hp(x, -0.135 + abs(x) * 0.35, 0.135), emerald if i in (0, 3) else ruby, seg=10))
    gj = k.join(GEM, "mukuta_gems")
    k.tag(gj, "crown")

    # Glowing white-orange Brahmastra energy rope across the lower frame (thin core + soft orange sheath)
    rope_core = k.emission("brahmastra_core", (1.0, 0.85, 0.55), 9.0)
    rope_glow = k.emission("brahmastra_glow", (1.0, 0.42, 0.06), 2.2, alpha=0.35)
    pts = [(-1.2, -0.6, 1.2), (-0.5, -0.55, 1.27), (0.0, -0.52, 1.24), (0.5, -0.55, 1.28), (1.2, -0.6, 1.18)]
    pts2 = [(-1.2, -0.57, 1.25), (-0.4, -0.5, 1.2), (0.1, -0.49, 1.29), (0.5, -0.51, 1.21), (1.2, -0.57, 1.26)]
    RP = [
        k.ribbon("rope_a", pts, [0.02] * 5, rope_core, up=(0, 1, 0)),
        k.ribbon("rope_b", pts2, [0.014] * 5, rope_core, up=(0, 1, 0)),
        k.ribbon("rope_glow", pts, [0.08, 0.09, 0.09, 0.09, 0.08], rope_glow, up=(0, 1, 0)),
    ]
    for o in RP:
        o.visible_shadow = False
        k.tag(o, "energy_rope")

    k.light("POINT", (0.0, -0.75, 1.2), color=(1.0, 0.55, 0.15), energy=18, size=0.3)
    k.light("AREA", (-1.0, -1.6, 2.0), color=(1.0, 0.86, 0.6), energy=70, size=1.2, target=(0, 0, 1.58))
    k.light("AREA", (1.4, 0.8, 2.2), color=(1.0, 0.75, 0.4), energy=60, size=1.0, target=(0, 0, 1.6))

    k.camera((0.0, -2.75, 1.6), (0.0, 0.0, 1.56), lens=52, dof_target=(0.0, -0.16, 1.58), fstop=2.0)
    k.post(mist=(10, 60, (0.6, 0.5, 0.36), 0.2), bloom=0.5, bloom_threshold=1.0, contrast=10, saturation=1.1, vignette=0.25)
