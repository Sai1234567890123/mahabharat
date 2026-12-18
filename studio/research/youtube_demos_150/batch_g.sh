#!/bin/bash
cd /c/Users/dharm/MahabharatBuild/youtube_demos; R=tools/run.sh
rm -rf out/122b out/134 out/137 out/138
SNAP=0 $R 122b C:/Users/dharm/MahabharatBuild/youtube_demos/out/122/karkotaka_sculpt_v1.blend 122_naga_sculpt_parts_and_paintover_passes/paintover_passes.py --out @O
SNAP=0 $R 137 shot 137_agent_light_loop/agent_light_loop.py --cam CAM_S02_vyasa_cu --out @O
SNAP=0 SAVE=1 $R 134 none 134_scale_giants_lineup/giants_lineup.py --out @O
SNAP=0 SAVE=1 $R 138 none 138_vista_reveal_fortress/vista_reveal.py --out @O
echo BATCH_G_DONE
