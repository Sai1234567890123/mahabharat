"""REF-0395 Elder monologue facial reference (9:16 reel, monochrome stage portrait). Vyasa speaks to the court: a locked
chest-up portrait of a bearded elder, curly white hair and a full white beard, dark patterned angavastram over his
chest, right hand raised open in emphasis. A hard overhead/front stage key carves hair, beard and face out of a
pitch-black backdrop. Straight-on, slightly below eye level, static tripod. Pure greyscale. Same set as CON-0358
(reused through its build), re-framed for 9:16. The source's handheld mic and rosette badge are left out."""
import importlib.util
import pathlib
import sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TITLE = "Vyasa's monologue: monochrome stage portrait (reel)"
TARGET_CELL = None
# kurta min 0.015: only the angavastram sash carries the kurta tag (the rig's darkened costume is tagged elder)
CHECKLIST = [
    dict(item="Bearded elder (Vyasa) in a locked chest-up portrait, centred", src="start_beats / shot_scale", tags=["elder"],
         min=0.08, where="center"),
    dict(item="Curly white hair and full white beard caught by the key light", src="lighting / palette", tags=["hair_beard"],
         min=0.02),
    dict(item="Dark patterned kurta / angavastram over the chest", src="palette", tags=["kurta"], min=0.015),
    dict(item="Straight-on, slightly below eye-level locked camera, portrait lens", src="camera_angle / camera_movement",
         cam=dict(z_max=1.6, pitch_min=0, pitch_max=8, lens_min=50)),
    dict(item="Strong overhead/front stage key carving hair, beard and face out of a pitch-black background", src="lighting",
         visual=True),
    dict(item="Pure greyscale: pitch-black backdrop, crisp white hair/beard, mid-grey skin, dark patterned kurta",
         src="palette", visual=True),
    dict(item="Earnest, passionate storytelling: open-hand emphasis, intense focus", src="atmosphere / end_beats", visual=True),
]
VISUAL = {
    4: "pass: hard overhead/front key carves the face, white hair fringe and beard out of a pitch-black backdrop",
    5: "partial: pure greyscale with a black backdrop, mid-grey skin and white hair/beard; the beard is a soft white mass rather than curly, and the dark kurta reads as armour with a striped sash",
    6: "partial: steady straight-on focus, but the face is the young Arjuna rig (no elder rig) and the raised open hand sits dark and cut off at the left edge, so the open-hand emphasis is weak",
}


def build(k):
    import bpy
    spec = importlib.util.spec_from_file_location("con0358", HERE / "CON-0358.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.build(k)
    cam = bpy.context.scene.camera
    hz = cam.location.z + 0.12          # CON-0358 puts the camera 0.12 m under the head bone
    # 9:16 (sensor fit on height): 70 mm at 2.6 m shows ~1.3 m tall x 0.75 m wide, hair top to mid-chest
    k.camera((0, -2.6, hz - 0.2), (0, 0, hz - 0.1), lens=70)
