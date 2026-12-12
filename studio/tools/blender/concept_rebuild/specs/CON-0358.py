"""CON-0358 Elder monologue facial reference (16:9, monochrome stage portrait). Vyasa speaks to the court: a locked
chest-up portrait of a bearded elder, curly white hair and a full white beard, dark patterned angavastram over his
chest, right hand raised open in emphasis. A hard overhead/front stage key carves hair, beard and face out of a
pitch-black backdrop. Straight-on, slightly below eye level, static tripod. Pure greyscale. The source's handheld
mic and rosette badge are left out (modern props); the open-hand gesture stays."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vyasa's monologue: monochrome stage portrait"
TARGET_CELL = None
# elder min 0.06: face, hair and arms count as elder. kurta min 0.015: the rig's own patterned costume, darkened by a
# multiply tint, is the kurta but is tagged elder; only the angavastram sash carries the kurta tag
CHECKLIST = [
    dict(item="Bearded elder (Vyasa) in a locked chest-up portrait, centred", src="description / style", tags=["elder"], min=0.06,
         where="center"),
    dict(item="Curly white hair and full white beard caught by the key light", src="lighting / palette", tags=["hair_beard"],
         min=0.02),
    dict(item="Dark patterned kurta / angavastram over the chest", src="palette", tags=["kurta"], min=0.015),
    dict(item="Straight-on, slightly below eye-level static camera, portrait lens", src="camera_plan",
         cam=dict(z_max=1.6, pitch_min=0, pitch_max=8, lens_min=50)),
    dict(item="Strong overhead/front stage key carving hair, beard and face out of a pitch-black background", src="lighting",
         visual=True),
    dict(item="Pure greyscale: pitch-black backdrop, crisp white hair/beard, mid-grey skin, dark patterned kurta",
         src="palette", visual=True),
    dict(item="Earnest, passionate storytelling: open-hand emphasis, intense focus", src="atmosphere / animation", visual=True),
]
VISUAL = {4: "pass: one hard overhead/front spot carves the face, white hair and beard out of a pure black backdrop with no spill",
          5: "partial: pure greyscale with black backdrop, white hair/beard and mid-grey skin; the 'kurta' is the rig's patterned armour darkened plus a striped sash, so it reads as armour, not cloth (stale PNG: sash shrunk, beard enlarged after the last render)",
          6: "partial: centred locked portrait with the right hand raised open beside his head; the face is the young Arjuna rig under a white beard/hair (no elder rig, no lip/brow control), so the intensity is in pose and light, not expression"}


def build(k):
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(358)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    # pitch-black stage backdrop
    k.tag(k.plane("backdrop", 30, 20, (0, 4, 4), k.mat("black_velvet", (0.004, 0.004, 0.004), 1.0, spec=0.0),
                  rot=(90, 0, 0)), "backdrop")
    A.register_poses2(k)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="counsel", tag_name="elder")
    A.no_hero_subsurf()
    A.tint_hero(h, (0.5, 0.5, 0.5), fac=1.0, blend="SATURATION")
    bpy.context.view_layer.update()
    head = A.bone_world(h, "head")
    top = A.bone_world(h, "head", tail=True)
    hz = top.z - head.z
    # curly white hair (crown of small blobs) and a full white beard
    white = k.mat_noise("white_hair", (0.6, 0.6, 0.6), (0.9, 0.9, 0.9), scale=40, rough=0.55, bump=0.8)
    from mathutils import Matrix

    def blob(name, loc, sc, strength, size):
        o = k.sphere(name, 1.0, loc, white, seg=40)
        o.data.transform(Matrix.Diagonal((*sc, 1)))       # bake the scale before displacing (trap: displace x scale)
        k.displace(o, strength, size, seed=len(name))
        return o

    hair = [blob("hair_mass", (head.x, head.y + 0.035, head.z + hz * 0.45), (0.125, 0.12, 0.13), 0.035, 0.025),
            blob("hair_fall", (head.x, head.y + 0.06, head.z - 0.1), (0.16, 0.08, 0.15), 0.03, 0.025),
            blob("beard", (head.x, head.y - 0.075, head.z - 0.13), (0.085, 0.06, 0.19), 0.025, 0.02),
            blob("moustache", (head.x, head.y - 0.1, head.z + 0.03), (0.05, 0.015, 0.014), 0.006, 0.01)]
    k.tag(k.join(hair, "hair_beard"), "hair_beard")
    # dark patterned kurta: the rig's patterned costume darkened (multiply) plus a dark angavastram sash across the chest
    A.tint_hero(h, (0.3, 0.3, 0.3), fac=1.0, blend="MULTIPLY")
    kurta = A.stripe_mat("kurta_pattern", (0.012, 0.012, 0.012), (0.07, 0.07, 0.07), n=7, axis="X", lo=-0.15, hi=0.15)
    ch = A.bone_world(h, "chest")
    sash = A.drape(k, "angavastram", 0.17, 0.5, (head.x + 0.17, head.y - 0.19, ch.z - 0.45), 0, kurta, folds=2, depth=0.006)
    sash.rotation_euler[1] = -0.5
    k.tag(sash, "kurta")
    # hard overhead/front stage key, faint side kicker, nothing on the backdrop
    k.light("SPOT", (0.3, -1.6, 3.4), color=(1, 1, 1), energy=1300, size=0.15, target=(0, 0, head.z), spot=22, blend=0.3)
    k.light("SPOT", (-1.4, 0.6, 2.4), color=(1, 1, 1), energy=150, size=0.1, target=(0, 0, head.z), spot=20, blend=0.4)
    cam = (0, -2.6, head.z - 0.12)
    k.camera(cam, (0, 0, head.z - 0.06), lens=55)
    k.post(bloom=0.15, vignette=0.35, saturation=0.0, contrast=18, grain=0.03)
