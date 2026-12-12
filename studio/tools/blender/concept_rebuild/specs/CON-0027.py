"""CON-0027 Dusk Rim-Lit Portrait Reaction: locked tight 85 mm shallow-DOF close-up of young Krishna, blazing golden rim
light cutting his hair, ear ornaments and crown against the warm blurred dusk river; strong low rear sunset sun + soft
sky fill. Stylised 3D feature-animation look."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Dusk Rim-Lit Portrait Reaction"
CHECKLIST = [
    dict(item="Tight close-up of Krishna's face", src="description / assets", tags=["krishna"], min=0.2),
    dict(item="Warm blurred dusk river and sky behind", src="description / assets", tags=["dusk"], min=0.15),
    dict(item="Locked tight 85 mm shallow depth of field", src="description / camera", cam=dict(lens_min=80, lens_max=90, dof=True)),
    dict(item="Blazing golden rim on hair and ornaments from a low rear sun + soft sky fill", src="description / lighting", visual=True),
    dict(item="Warm tenderness turning to a wide-eyed reaction beat", src="story / animation", visual=True),
]
TARGET_CELL = None
VISUAL = {3: "partial: warm gold rim on the crown, ear ornament and hair edge against a creamy blurred dusk, but the low sun flares into a blown-out white patch on frame right and the face fill reads cool lilac", 4: "partial: tight intimate portrait with tilak and lips parted reads as a quiet beat, but the eyes are not wide (no face rig controls used)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    S = A.sunset_causeway(k, seed=4, sun_elev=3.0)
    for objs in S.values():
        for o in objs:
            k.tag(o, "dusk")
    h = k.hero("krishna", (0, 3.0, 0.42), face=-12, pose_name="stand", scale=1.0, tag_name="krishna")
    head = A.bone_pt(h, ["head"]) or Vector((0, 3, 2.0))
    top = A.bone_pt(h, ["head"], "tail") or head + Vector((0, 0, 0.25))
    c = (head * 0.75 + top * 0.25)
    # golden rim: two hot area lights low behind either side, cool-violet soft fill from the front
    for sx in (-1, 1):
        k.light("AREA", tuple(c + Vector((sx * 0.9, 1.6, 0.1))), color=(1.0, 0.6, 0.22), energy=180, size=0.4, target=tuple(c))
    k.light("AREA", tuple(c + Vector((0.6, -2.0, 0.5))), color=(0.75, 0.7, 0.9), energy=25, size=1.5, target=tuple(c))
    cam = c + Vector((0.2, -1.35, 0.12))
    k.camera(tuple(cam), tuple(c + Vector((0, 0, 0.02))), lens=85, dof_target=tuple(c + Vector((0, -0.08, 0))), fstop=1.8)
    k.post(bloom=0.8, bloom_threshold=0.9, vignette=0.3, saturation=1.1, contrast=6)
