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
    5: 'partial: warm golden palace key and blown white-orange foreground bloom read, but the bloom washes out the torso; primitive Hanuman reads toy-like (no Hanuman rig)',
}


def build(k):
    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.28, 0.48, 0.72), horizon=(0.82, 0.76, 0.6), ground=(0.24, 0.2, 0.12), strength=1.05)
    k.sun(azimuth=35, elevation=45, color=(1.0, 0.88, 0.65), strength=3.6, angle=5.0)

    k.ground(size=120, c1=(0.28, 0.22, 0.14), c2=(0.42, 0.34, 0.22), scale=0.6, rough=0.8, bump=0.25)

    # Palace colonnade & garden foliage behind
    stone = k.mat_noise("palace_stone", (0.48, 0.36, 0.22), (0.66, 0.5, 0.32), scale=0.7, rough=0.72, bump=0.35)
    leaf = k.mat_noise("vatika_leaf", (0.12, 0.34, 0.1), (0.24, 0.5, 0.16), scale=1.0, rough=0.75, bump=0.2)
    bark = k.mat("vatika_bark", (0.22, 0.15, 0.09), rough=0.88)
    PL = [
        k.pillar((-1.8, 3.2, 0.0), h=4.8, r=0.35, m=stone, bands=4, name="pL"),
        k.pillar((1.8, 3.2, 0.0), h=4.8, r=0.35, m=stone, bands=4, name="pR"),
        k.box("bg_wall", (10.0, 0.4, 5.0), (0.0, 4.8, 2.5), stone),
    ]
    t, c = k.tree((-3.2, 4.2, 0.0), h=6.5, trunk_r=0.45, canopy_r=3.2, bark=bark, leaf=leaf, seed=140, name="garden_tree")
    PL += [t, c]
    for o in PL:
        k.tag(o, "palace")

    # Primitive-sculpted Hanuman bust (no Hanuman rig exists)
    fur = k.mat("hanuman_skin", (0.62, 0.4, 0.26), rough=0.52, spec=0.35)
    mane = k.mat("hanuman_fur", (0.86, 0.72, 0.52), rough=0.78)
    gold = k.mat("mukuta_gold", (0.96, 0.72, 0.18), rough=0.2, metal=0.92)
    saffron = k.mat("hanuman_saffron", (0.9, 0.38, 0.06), rough=0.65)
    ruby = k.mat("ruby_gem", (0.85, 0.06, 0.12), rough=0.15, spec=0.9)
    emerald = k.mat("emerald_gem", (0.06, 0.72, 0.25), rough=0.15, spec=0.9)
    eye_m = k.mat("eye_dark", (0.04, 0.03, 0.025), rough=0.12, spec=0.95)

    HM = [
        k.cyl("torso", 0.28, 0.52, (0, 0, 0.8), saffron, seg=24, r2=0.24),
        k.sphere("chest", 0.30, (0, 0.02, 1.22), fur, seg=24, scale=(1.18, 0.8, 0.9)),
        k.sphere("pauldron_l", 0.15, (-0.34, 0.02, 1.28), gold, seg=16, scale=(1.1, 0.9, 0.8)),
        k.sphere("pauldron_r", 0.15, (0.34, 0.02, 1.28), gold, seg=16, scale=(1.1, 0.9, 0.8)),
        k.torus("necklace", 0.2, 0.035, (0, -0.06, 1.38), gold, rot=(25, 0, 0), seg=28, minor=8),
        # Head, vanara muzzle/jaw, serene eyes, vermilion tilak & fur collar
        k.sphere("head", 0.165, (0, -0.02, 1.56), fur, seg=24, scale=(0.95, 1.0, 1.08)),
        k.sphere("muzzle", 0.11, (0, -0.13, 1.49), fur, seg=18, scale=(1.05, 0.85, 0.78)),
        k.sphere("cheek_l", 0.085, (-0.12, -0.06, 1.52), mane, seg=14, scale=(0.75, 0.9, 1.2)),
        k.sphere("cheek_r", 0.085, (0.12, -0.06, 1.52), mane, seg=14, scale=(0.75, 0.9, 1.2)),
        k.sphere("ear_l", 0.045, (-0.17, 0.0, 1.57), fur, seg=12, scale=(0.5, 0.8, 1.1)),
        k.sphere("ear_r", 0.045, (0.17, 0.0, 1.57), fur, seg=12, scale=(0.5, 0.8, 1.1)),
        k.sphere("eye_l", 0.018, (-0.06, -0.165, 1.59), eye_m, seg=10),
        k.sphere("eye_r", 0.018, (0.06, -0.165, 1.59), eye_m, seg=10),
        k.box("tilak", (0.02, 0.02, 0.055), (0, -0.175, 1.64), ruby),
    ]
    hj = k.join(HM, "hanuman")
    k.tag(hj, "hanuman")

    # Ornate burnished gold mukuta crown with ruby & emerald gems
    CR = [
        k.torus("crown_rim", 0.162, 0.025, (0, -0.02, 1.69), gold, seg=32, minor=8),
        k.cyl("crown_tier1", 0.14, 0.12, (0, -0.02, 1.70), gold, seg=24, r2=0.105),
        k.cyl("crown_tier2", 0.095, 0.11, (0, -0.02, 1.82), gold, seg=24, r2=0.05),
        k.sphere("crown_kalasha", 0.04, (0, -0.02, 1.96), gold, seg=14, scale=(0.8, 0.8, 1.4)),
        k.sphere("ruby_center", 0.026, (0, -0.175, 1.73), ruby, seg=12),
        k.sphere("em_l", 0.02, (-0.08, -0.155, 1.73), emerald, seg=10),
        k.sphere("em_r", 0.02, (0.08, -0.155, 1.73), emerald, seg=10),
    ]
    crj = k.join(CR, "mukuta_crown")
    k.tag(crj, "crown")

    # Glowing white-orange Brahmastra energy rope binding across lower frame
    rope_core = k.emission("brahmastra_core", (1.0, 0.86, 0.42), 18.0)
    rope_glow = k.glow_falloff("brahmastra_glow", (1.0, 0.45, 0.08), 8.0, 1.2)
    RP = [
        k.torus("rope1", 0.34, 0.022, (0, -0.02, 1.15), rope_core, rot=(14, 8, 0), seg=48, minor=8),
        k.torus("rope2", 0.35, 0.042, (0, -0.02, 1.15), rope_glow, rot=(14, 8, 0), seg=48, minor=8),
        k.ribbon("rope_arc", [(-0.85, -0.4, 1.05), (-0.25, -0.35, 1.14), (0.3, -0.34, 1.12), (0.85, -0.4, 1.02)],
                 [0.03, 0.045, 0.045, 0.025], rope_core, up=(0, 1, 0)),
    ]
    for o in RP:
        o.visible_shadow = False
        k.tag(o, "energy_rope")

    k.light("POINT", (0.0, -0.45, 1.16), color=(1.0, 0.62, 0.16), energy=140, size=0.2)
    k.light("AREA", (1.2, -1.8, 1.85), color=(1.0, 0.88, 0.62), energy=120, size=1.4, target=(0, 0, 1.52))

    k.camera((0.0, -2.15, 1.48), (0.0, 0.0, 1.48), lens=52, dof_target=(0.0, -0.05, 1.5), fstop=2.2)
    k.post(mist=(10, 60, (0.65, 0.56, 0.4), 0.25), bloom=0.72, contrast=8, saturation=1.1, vignette=0.2)
