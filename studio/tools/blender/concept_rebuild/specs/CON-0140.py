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
    5: "partial: warm golden key on the burnished gold mukuta and kavacha, white-orange energy rope glowing across the lower frame, sunlit pillars and green Vatika behind; no Hanuman rig, so this is the Karna rig tinted orange with a small prosthetic muzzle and cheek-fur pads, which reads as a made-up actor rather than a vanara, and the bust is a bit small for a tight close-up",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent4 as a4

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.30, 0.48, 0.70), horizon=(0.80, 0.66, 0.44), ground=(0.24, 0.2, 0.12), strength=0.9)
    k.sun(azimuth=-35, elevation=40, color=(1.0, 0.84, 0.58), strength=3.0, angle=5.0)
    k.ground(size=120, c1=(0.16, 0.20, 0.08), c2=(0.26, 0.30, 0.12), scale=0.6, rough=0.8, bump=0.25)

    # palace colonnade opening onto the Ashok Vatika garden (soft behind the shallow focus; no flat back wall)
    stone = k.mat_noise("palace_stone", (0.50, 0.34, 0.18), (0.70, 0.50, 0.28), scale=0.7, rough=0.65, bump=0.35)
    gold_trim = k.mat("palace_gold", (0.9, 0.62, 0.2), rough=0.35, metal=0.9)
    leaf = k.mat_noise("vatika_leaf", (0.06, 0.22, 0.06), (0.16, 0.40, 0.10), scale=1.0, rough=0.75, bump=0.2)
    bark = k.mat("vatika_bark", (0.2, 0.13, 0.08), rough=0.88)
    PL = []
    for j, x in enumerate((-3.4, -1.6, 1.6, 3.4)):
        PL.append(k.pillar((x, 3.0 + abs(x) * 0.2, 0.0), h=5.0, r=0.32, m=stone, bands=5, name=f"pil{j}"))
        PL.append(k.torus(f"pil_ring{j}", 0.36, 0.04, (x, 3.0 + abs(x) * 0.2, 2.2), gold_trim, seg=24, minor=6))
    PL.append(k.box("lintel", (9.0, 0.6, 0.6), (0.0, 3.4, 5.1), stone))
    for j, (x, y, h) in enumerate(((-2.5, 9.0, 4.2), (1.5, 11.0, 4.6), (4.5, 8.0, 4.0), (-5.5, 10.0, 4.4), (0.0, 14.0, 5.0))):
        t, c = k.tree((x, y, 0.0), h=h, trunk_r=0.35, canopy_r=2.8, bark=bark, leaf=leaf, seed=140 + j, name=f"vatika{j}")
        PL += [t, c]
    for o in PL:
        k.tag(o, "palace")

    # Hanuman: a rigged hero re-skinned as a live-action Hanuman (TV prosthetic look) - no Hanuman rig exists.
    h = k.hero("karna", (0.0, 0.0, 0.0), face=0, pose_name="stand", scale=1.0, tag_name="hanuman")
    a1.tint_hero(h, (0.78, 0.34, 0.12), fac=0.75)
    # measured on karna/stand: chin z~1.55, eyes ~1.70, crown of head ~1.85, nose tip y~-0.14, head half-width ~0.1
    hc = Vector((0.0, -0.01, 1.70))
    fur = k.mat("hanuman_fur", (0.62, 0.26, 0.08), rough=0.7)
    muzzle_m = k.mat("hanuman_muzzle", (0.50, 0.24, 0.11), rough=0.5)
    gold = k.mat("mukuta_gold", (0.95, 0.68, 0.22), rough=0.28, metal=1.0)
    ruby = k.mat("ruby_gem", (0.8, 0.03, 0.06), rough=0.1, emit=(0.6, 0.02, 0.04), emit_strength=0.4)
    emerald = k.mat("emerald_gem", (0.03, 0.6, 0.2), rough=0.1, emit=(0.02, 0.4, 0.12), emit_strength=0.4)
    # small prosthetic vanara muzzle over mouth and upper lip, fur tufts on the cheeks, vermilion tilak
    HM = [k.sphere("muzzle", 0.042, (0.0, -0.125, 1.60), muzzle_m, seg=24, scale=(1.3, 0.75, 0.7)),
          k.box("tilak", (0.012, 0.01, 0.05), (0.0, -0.122, 1.765), k.mat("vermilion", (0.85, 0.06, 0.02), rough=0.5))]
    for sx in (-1, 1):
        HM.append(k.sphere(f"cheek_fur{sx}", 0.045, (sx * 0.095, -0.06, 1.62), fur, seg=16, scale=(0.6, 1.0, 1.4)))
    k.tag(k.join(HM, "vanara_face"), "hanuman")

    # ornate burnished gold mukuta with ruby and emerald bands, kundala earrings and a layered gold necklace
    cr = a1.kiritamukuta_crown(k, (0.0, 0.0, 1.79), gold, ruby, scale=1.05, name="mukuta")
    gems = [k.sphere("crown_ruby", 0.022, (0.0, -0.118, 1.86), ruby, seg=12)]
    for sx in (-1, 1):
        gems.append(k.sphere(f"crown_em{sx}", 0.016, (sx * 0.07, -0.095, 1.85), emerald, seg=10))
    k.tag(k.join([cr] + gems, "mukuta_all"), "crown")
    JW = []
    for sx in (-1, 1):
        JW.append(k.torus(f"kundala{sx}", 0.03, 0.007, (sx * 0.112, -0.005, 1.63), gold, rot=(0, 90, 0), seg=20, minor=6))
    for j in range(3):
        JW.append(k.torus(f"haar{j}", 0.13 + 0.035 * j, 0.008, (0.0, -0.04 - 0.02 * j, 1.47 - 0.04 * j), gold, rot=(32, 0, 0),
                          seg=40, minor=6))
    k.tag(k.join(JW, "jewels"), "hanuman")

    # glowing white-orange Brahmastra energy rope binding the arms, running across the lower frame
    core = k.emission("brahmastra_core", (1.0, 0.78, 0.42), 14.0)
    RP = []
    for j, z in enumerate((1.40, 1.33)):
        pts = [(-0.9, -0.12, z + 0.05), (-0.3, -0.26, z), (0.0, -0.28, z - 0.02), (0.3, -0.26, z), (0.9, -0.12, z + 0.04)]
        RP.append(k.ribbon(f"rope{j}", pts, [0.008, 0.011, 0.011, 0.011, 0.008], core, up=(0, 1, 0)))
    for o in RP:
        o.visible_shadow = False
        k.tag(o, "energy_rope")
    rl = k.light("POINT", (0.0, -0.5, 1.3), color=(1.0, 0.6, 0.2), energy=20, size=0.2)
    rl.visible_camera = False

    key = k.light("AREA", (-1.3, -1.9, hc.z + 0.6), color=(1.0, 0.82, 0.55), energy=110, size=1.2, target=tuple(hc))
    rim = k.light("AREA", (1.2, 1.0, hc.z + 0.5), color=(1.0, 0.7, 0.35), energy=90, size=0.8, target=tuple(hc))
    for L in (key, rim):
        L.visible_camera = False

    k.camera((0.0, -2.5, 1.78), (0.0, 0.0, 1.78), lens=50, dof_target=(0.0, -0.12, 1.70), fstop=2.4)
    k.post(mist=(10, 60, (0.70, 0.58, 0.40), 0.2), bloom=0.6, bloom_threshold=0.85, contrast=8, saturation=1.1, vignette=0.25)
