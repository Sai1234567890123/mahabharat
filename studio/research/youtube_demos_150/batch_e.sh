#!/bin/bash
cd /c/Users/dharm/MahabharatBuild/youtube_demos; R=tools/run.sh
rm -rf out/132
CAM=CAM FRAME=40 $R 132 hero 132_previz_beats/previz_retime.py --object KRISHNA_rig --ramp 1-30:1.0,31-44:0.35,45-52:2.5,53-96:1.0 --save @O/retimed.blend
rm -rf out/033 out/043 out/057 out/134 out/137 out/138 out/140
CAM=CAM_S06_ganesha_arrives FRAME=40 $R 033 shot 033_petal_manifestation/petal_manifest.py --target KRISHNA_body --frames 1-72 --save @O/petals.blend
CAM=CAM FRAME=50 $R 043 hero 043_secondary_wiggle_bake/wiggle_bake.py --rig KRISHNA_rig --chain "spine_fk.002>spine_fk.003>neck>head" --chain "upper_arm_fk.L>forearm_fk.L>hand_fk.L" --twos
SNAP=0 SAVE=1 $R 057 none 057_arrow_ballistics/arrow_ballistics.py --out @O --speed 60 --angle 12
SNAP=0 SAVE=1 $R 134 none 134_scale_giants_lineup/giants_lineup.py --out @O
SNAP=0 $R 137 shot 137_agent_light_loop/agent_light_loop.py --cam CAM_S02_vyasa_cu --out @O
SNAP=0 SAVE=1 $R 138 none 138_vista_reveal_fortress/vista_reveal.py --out @O
SNAP=0 $R 140 none 140_image_to_blockout/image_to_blockout.py --image /c/Users/dharm/MahabharatBuild/youtube_demos/out/146/result.png --out @O
echo BATCH_E_DONE
