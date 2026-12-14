"""CON-0210 Wide moonlit clearing 2-shot: white-robed Guru Parashurama left facing golden-armored Karna right."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Moonlit Clearing: Parashurama & Karna 2-Shot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="White-robed ascetic Guru Parashurama standing on screen left", src="camera_plan / story_purpose", tags=["guru"], min=0.025, where="left"),
    dict(item="Golden-armored Karna standing opposite on screen right", src="camera_plan / lighting_plan", tags=["karna"], min=0.025, where="right"),
    dict(item="Moonlit pine forest clearing and dark charcoal pines behind", src="camera_plan / lighting_plan", tags=["clearing"], min=0.30),
    dict(item="Cobalt-sapphire moonlight haze and glowing moon halo", src="lighting_plan / style", tags=["moonlight"], min=0.01),
    dict(item="Eye-level wide theatrical 2-shot", src="camera_plan", cam=dict(lens_max=36, z_max=1.8)),
    dict(item="Cool cobalt moonlight rim across clearing contrasted with warm gold armor highlights", src="lighting_plan", visual=True),
    dict(item="Stylized 2D/3D Indian mythological night-clearing look", src="style", visual=True),
]
VISUAL = {
    5: "pass: cobalt moonlit clearing with charcoal pines, a small cold moon and faint blue ground fog; the ash-ivory guru is rim-lit cool on the left while a warm gold key catches Karna's armour on the right",
    6: "partial: clean, readable night-clearing two-shot with a frosted floor and fine snow; Parashurama is a mirrored, ivory-tinted bake of the Karna body with added beard, jata and parashu (no sage rig), so his build and crown echo Karna's",
}

# a3 redo (14 Dec): the cylinder guru is replaced by a bake of the hero rig in a blessing (mudra) pose, mirrored to
# face Karna and tinted ash-ivory (_agent3.mirror_baked; still one rig), with a white beard, matted jata bun and his
# parashu axe; the rig is then re-posed standing as Karna. Moon is a small crisp sphere, cobalt ground fog cards
# between the pines, frosted moonlit clearing floor, fewer and finer snow motes.


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent3
    rnd = random.Random(210)
    k.render_setup(samples=20, style="3d", exposure=-0.05)
    k.world_sky(zenith=(0.015, 0.035, 0.10), horizon=(0.05, 0.11, 0.24), ground=(0.015, 0.025, 0.045),
                strength=0.65, stars=2.0, star_color=(0.8, 0.9, 1.0))

    # moonlit pine forest clearing: frosted floor, charcoal pines
    k.ground(size=200, c1=(0.04, 0.06, 0.10), c2=(0.12, 0.17, 0.26), scale=1.5, rough=0.85, bump=0.35)
    bark = k.mat("pine_bark", (0.025, 0.02, 0.025), rough=0.9)
    needle = k.mat("pine_needle", (0.018, 0.038, 0.055), rough=0.82)
    snow = k.mat("moon_frost", (0.32, 0.42, 0.55), rough=0.7)
    for i in range(18):
        px = rnd.uniform(-16, 16)
        py = rnd.uniform(6.0, 26.0)
        if abs(px) < 2.6 and py < 11.0:
            px += 4.0 if px >= 0 else -4.0
        p = _agent3.pine(k, (px, py, 0), h=rnd.uniform(9, 15), r=rnd.uniform(1.8, 2.8), bark=bark, needle=needle,
                         snow=snow, seed=i, name=f"cpine_{i}")
        k.tag(p, "clearing")

    # one rig: pose it as the blessing guru, bake, mirror to screen left; then re-pose it as Karna
    kar = k.hero("karna", (1.7, 2.0, 0.0), face=-84, pose_name="mudra", tag_name="karna")
    bpy.context.view_layer.update()
    head = (kar.rig.matrix_world @ kar.pb["head"].matrix).translation.copy()
    meshes = A.bake_hero(kar)
    G = _agent3.mirror_baked(meshes, (-1.7, 2.0, 0.0), name="parashurama", tint=(0.86, 0.84, 0.78), fac=0.8)
    gh = Vector((-1.7 - (head.x - 1.7), head.y, head.z))   # guru head (mirrored)
    hair = k.mat("guru_hair", (0.42, 0.41, 0.4), rough=0.8)
    wood = k.mat("staff_wood", (0.14, 0.09, 0.05), rough=0.65)
    steel = k.mat("parashu_steel", (0.09, 0.1, 0.11), rough=0.55, metal=0.6)
    G += [k.sphere("guru_jata", 0.08, tuple(gh + Vector((-0.03, 0, 0.25))), hair, seg=14, scale=(1.0, 1.0, 1.25)),
          k.cyl("guru_beard", 0.07, 0.24, tuple(gh + Vector((0.07, 0, 0.04))), hair, seg=10, r2=0.012, rot=(180, -15, 0)),
          k.cyl("parashu_haft", 0.025, 1.9, (-1.25, 1.75, 0.0), wood, seg=8),
          k.sphere("parashu_blade", 0.15, (-1.15, 1.75, 1.7), steel, seg=16, scale=(0.8, 0.08, 0.9))]
    for o in G:
        k.tag(o, "guru")
    kar.reset()
    k.POSES["stand"](kar)
    kar.turn("head", "X", 8)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # small crisp moon, cobalt ground fog between the pines, fine snow motes
    cam_pos = (0.0, -3.6, 1.3)
    moon = k.sphere("moon", 1.3, (-4.0, 60.0, 15.0), k.emission("moon_m", (0.82, 0.9, 1.0), 6.0), seg=24)
    import _agent5 as a5
    fog_m = a5.mist_card_mat("moon_fog_m", color=(0.35, 0.55, 0.95), alpha=0.3, strength=0.5, scale=0.08, axis_fade="Z")
    fogs = [k.plane(f"moon_fog{j}", w, 2.4, (x, y, 1.1), fog_m, rot=(90, 0, 0))
            for j, (x, y, w) in enumerate(((-4.0, 8.0, 10.0), (5.0, 10.0, 12.0), (0.0, 14.0, 26.0)))]
    for o in fogs:
        o.visible_shadow = False
    mist_motes = k.motes((0, 2.5, 1.4), (5.0, 3.0, 1.4), n=60, r=(0.006, 0.012), color=(0.7, 0.85, 1.0), strength=3.0, seed=3)
    for o in [moon, mist_motes] + fogs:
        k.tag(o, "moonlight")

    # cool cobalt moonlight rim + warm golden highlight on Karna's armour
    k.sun(azimuth=175, elevation=22, color=(0.38, 0.64, 1.0), strength=3.4, angle=4.0)
    for L in (k.light("SPOT", (3.6, -1.5, 2.6), color=(1.0, 0.75, 0.34), energy=900, size=0.6, target=(1.7, 2.0, 1.3), spot=38),
              k.light("SPOT", (-3.2, -1.0, 3.0), color=(0.55, 0.7, 1.0), energy=500, size=0.8, target=(-1.7, 2.0, 1.2), spot=35),
              k.light("AREA", (0.0, -4.0, 4.0), color=(0.30, 0.48, 0.88), energy=320, size=5.0, target=(0.0, 2.0, 1.2))):
        L.visible_camera = False

    k.camera(cam_pos, (0.0, 2.0, 1.25), lens=30)
    k.post(mist=(10, 60, (0.05, 0.11, 0.24), 0.5), bloom=0.45, bloom_threshold=0.9, contrast=8, vignette=0.3)
