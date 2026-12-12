"""REF-0346 as a Mahabharata frame (9:16): Krishna's head bust in a Blender-style viewport, three-quarter view, his
sculpted hair curls built as chunky clumps that carry a blue-root to red-tip weight-paint heatmap, a chain of
octahedral jiggle bones running down each clump, dark-grey viewport backdrop with UI header/side panels, and a soft
warm key light on the face (the final-render preview beat)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Krishna's curls: jiggle-bone weight paint"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Stylized character head bust, tight centred close-up", src="art_style / shot_scale",
         tags=["hero"], min=0.06, where="center"),
    dict(item="Chunky sculpted hair clumps", src="art_style / mahabharata_application", tags=["hair"], min=0.03),
    dict(item="Bone chain extruded along each hair clump", src="start_beats", tags=["bones"], min=0.003),
    dict(item="Dark Blender UI panels framing the viewport", src="shot_scale / palette", tags=["ui"], min=0.04),
    dict(item="Three-quarter close-up lens", src="camera_angle", cam=dict(lens_min=50)),
    dict(item="Blue-to-red weight-paint heatmap on the clumps (locked roots blue, heavy tips red)", src="middle_beats / lighting",
         visual=True),
    dict(item="Dark UI grey, warm skin and soft warm key light", src="palette / lighting / atmosphere", visual=True),
]
VISUAL = {5: "partial: clumps carry a clear blue-root to red-tip weight-paint ramp with blue bone chains, but they merge into one curtain behind the head instead of separate curls", 6: "partial: dark viewport grey UI panels and warm key read, but the hero's baked texture renders the face pale rather than warm"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(346)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.03, 0.032), horizon=(0.04, 0.04, 0.042), ground=(0.02, 0.02, 0.02), strength=1.0)
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="stand", tag_name="hero")
    bpy.context.view_layer.update()
    a = a4.head_point(h, 0.0)
    b = a4.head_point(h, 1.0)
    hl = (b - a).length
    c = a.lerp(b, 0.4)
    R = 0.085                                    # head bone is long (crown included): fixed head radius
    # hair clumps hanging from the crown/back of the head, each with a weight-paint ramp (tip red, root blue)
    heat = [(0.0, (0.9, 0.04, 0.02)), (0.3, (0.95, 0.2, 0.02)), (0.5, (1.0, 0.75, 0.02)), (0.68, (0.1, 0.85, 0.15)),
            (0.86, (0.02, 0.35, 1.0)), (1.0, (0.05, 0.02, 0.6))]
    bone_m = k.emission("bone_sel", (0.45, 0.75, 1.0), 2.5)
    clumps = []
    for i in range(11):
        ang = math.radians(-20 + i * 22)            # around the back half (front of the face is -Y = -90 deg)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        if d.y < -0.6:
            continue
        root = c + d * R * 1.15 + Vector((0, 0, -R * 0.2))
        L = R * rnd.uniform(1.7, 2.4)
        pts = [root]
        for j in range(1, 5):
            t = j / 4
            pts.append(root + d * R * (0.6 * t + 0.25 * math.sin(t * 3.0)) + Vector((0, 0, -L * t)) +
                       Vector((0, 0.1 * R * math.sin(t * 6 + i), 0)))
        m = a4.ramp_mat(f"heat{i}", heat, axis="Z", emit=0.9)
        cl = a4.tube(k, pts, R * 0.34, R * 0.14, m, name=f"clump{i}", seg=10)
        clumps.append(cl)
        k.tag(cl, "hair")
        # octahedral bones just outside each clump
        out = d * R * 0.38 + Vector((0, -0.12 * R, 0))
        for j in range(4):
            bo = a4.bone_octa(k, pts[j] + out, pts[j + 1] + out, bone_m, name=f"bone{i}_{j}")
            bo.visible_shadow = False
            k.tag(bo, "bones")
    # viewport backdrop: dark grey radial-ish gradient card behind the head
    bg = a4.ramp_mat("viewport_bg", [(0.0, (0.018, 0.018, 0.02)), (1.0, (0.06, 0.06, 0.065))], axis="Y", emit=1.0)
    card = k.plane("viewport", 6, 6, (c.x + 1.0, c.y + 2.0, c.z), bg, rot=(90, 0, 25))
    card.visible_shadow = False
    # warm soft key from camera left, cool rim from behind
    k.light("AREA", (c.x - 1.2, c.y - 1.2, c.z + 0.9), color=(1.0, 0.82, 0.62), energy=55, size=1.2, target=tuple(c))
    k.light("POINT", (c.x + 0.6, c.y + 0.9, c.z + 0.5), color=(0.7, 0.8, 1.0), energy=25, size=0.5)
    cam_loc = c + Vector((-0.62, -1.05, 0.06))
    cam = k.camera(tuple(cam_loc), tuple(c + Vector((0.02, 0, -0.1 * R))), lens=55, dof_target=tuple(c), fstop=5.6)
    # Blender UI chrome: header bar, tool shelf, properties panel, timeline strip
    ui = a4.cam_overlay(k, cam, [
        (0.0, 0.955, 1.0, 1.0, (0.045, 0.045, 0.05), 1.0),
        (0.0, 0.0, 0.07, 0.955, (0.035, 0.035, 0.04), 1.0),
        (0.80, 0.08, 1.0, 0.955, (0.05, 0.05, 0.055), 1.0),
        (0.0, 0.0, 1.0, 0.08, (0.03, 0.03, 0.035), 1.0),
        (0.82, 0.86, 0.98, 0.88, (0.25, 0.45, 0.85), 1.0),     # highlighted "Bone Jiggle" row
        (0.82, 0.80, 0.98, 0.815, (0.12, 0.12, 0.13), 1.0),
        (0.82, 0.76, 0.98, 0.775, (0.12, 0.12, 0.13), 1.0),
        (0.02, 0.85, 0.05, 0.88, (0.2, 0.2, 0.22), 1.0),
        (0.02, 0.80, 0.05, 0.83, (0.2, 0.2, 0.22), 1.0),
        (0.10, 0.035, 0.78, 0.04, (0.9, 0.55, 0.15), 1.0),     # keyframe track
    ], d=0.3, name="ui")
    for o in ui:
        k.tag(o, "ui")
    k.post(bloom=0.1, vignette=0.1, contrast=6, saturation=1.05)
