#!/bin/bash
cd /c/Users/dharm/MahabharatBuild/youtube_demos; R=tools/run.sh
rm -rf out/079 out/094 out/122b out/129
SNAP=0 $R 079 shot 079_master_style_prompt_pack/ai_drive_frames.py --camera CAM_S01_hermitage_dawn --out @O
SNAP=0 $R 094 none 094_proxy_breath_skinbrush/make_skin_brush.py --out @O/brushes --res 512
SNAP=0 $R 122b C:/Users/dharm/MahabharatBuild/youtube_demos/out/122/karkotaka_sculpt_v1.blend 122_naga_sculpt_parts_and_paintover_passes/paintover_passes.py --out @O
SNAP=0 $R 129 none 129_wrap_to_base_head/wrap_to_base.py --dense C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/krishna_lo.glb --base C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/base_head.blend --landmarks C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/krishna_face_landmarks.json --out @O/wrapped --res 512
echo BATCH_F_DONE
