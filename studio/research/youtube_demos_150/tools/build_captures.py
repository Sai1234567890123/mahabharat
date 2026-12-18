"""Stand-in for <hero>_moves_captured.blend: Krishna rig + two MOV_ actions (bow draw, block)."""
import bpy, sys
sys.path.insert(0, r"C:\Users\dharm\MahabharatBuild\youtube_demos\repo\studio\tools\blender")
from anim_lib import Hero
import moves
out = sys.argv[sys.argv.index("--") + 1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
h = Hero.load(r"C:\Users\dharm\MahabharatBuild\agy-import-wt\studio\cast\krishna\model\rig\krishna_hero_v3.blend", "KRISHNA")
for name, fn, n in (("MOV_move05_bow_draw", lambda t: moves.bow_draw(h, t), 40), ("MOV_move06_block", lambda t: moves.block(h, t), 30)):
    if h.rig.animation_data: h.rig.animation_data.action = None
    for f in range(1, n + 1):
        h.reset(); fn((f - 1) / 24); h.key_all(f)
    act = h.rig.animation_data.action; act.name = name; act.use_fake_user = True
    if h.head.data.shape_keys and h.head.data.shape_keys.animation_data and h.head.data.shape_keys.animation_data.action:
        h.head.data.shape_keys.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print("CAPTURES_OK", [a.name for a in bpy.data.actions])
