"""Cycles CPU key stills of the blocking .blend (640x360, 12 samples). Run after block_duel.py:
    python3 studio/choreography/battle_mace_duel/blocking/render_stills.py [blend] [out_dir]"""
import sys
import bpy

blend = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/choreography/blend/battle/mace_duel_blocking.blend"
out = sys.argv[2] if len(sys.argv) > 2 else "/mnt/project-files/choreography/renders/battle"
STILLS = [(9.0, "B1_first_clash", "CAM_follow"), (38.0, "B3_head_blow_bhima_unmoved", "CAM_follow"),
          (45.0, "B3_handoff_guard", "CAM_wide"), (51.0, "B4_kausika_jump", "CAM_follow"),
          (72.25, "B5_sala_tree_fall", "CAM_follow"), (82.0, "B6_roar_flowers", "CAM_follow")]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 12
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.image_settings.file_format = "PNG"
for t, name, cam in STILLS:
    sc.camera = bpy.data.objects[cam]
    sc.frame_set(round(t * 24))
    sc.render.filepath = f"{out}/maceduel_blocking_{round(t * 24):04d}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print("still", sc.render.filepath)
