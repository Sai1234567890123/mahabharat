#!/bin/bash
cd /c/Users/dharm/MahabharatBuild/youtube_demos; R=tools/run.sh
for d in 002 012 015 027b 031 033; do rm -rf out/$d; done
SNAP=0 $R 002 shot 002_coverage_grid/coverage_grid.py --target=-1.45,0.08,0.9 --height 1.85 --out @O
CAM=CAM FRAME=50 SAVE=1 $R 012 hero 012_nla_layer_fix/nla_layer_fix.py --bake --tools C:/Users/dharm/MahabharatBuild/youtube_demos/repo/studio/tools/blender
SNAP=0 $R 015 shot 015_painterly_set_and_post/painterly_set_post.py --camera CAM_S01_hermitage_dawn --out @O/shot
SNAP=0 $R 027b shot 027_card_forest_and_separation/separation_check.py --out @O --res 320x180
SNAP=0 $R 031 shot 031_semantic_labels_and_splat_backdrop/semantic_labels.py --out @O/scene_manifest.json --usd @O/hermitage_labelled.usda
CAM=CAM_S06_ganesha_arrives FRAME=40 $R 033 shot 033_petal_manifestation/petal_manifest.py --target KRISHNA_body --frames 1-72 --save @O/petals.blend
SNAP=0 SAVE=1 $R 004 none 004_yantra_war_machine/yantra.py --out @O
SNAP=0 SAVE=1 $R 005 none 005_streaming_lod_city/lod_city.py --out @O
SNAP=0 $R 051 shot 051_tiny_net_light_mask/tiny_net.py --out @O
SNAP=0 SAVE=1 $R 057 none 057_arrow_ballistics/arrow_ballistics.py --out @O --speed 60 --angle 12
SNAP=0 $R 112 shot 112_honest_render_label/honest_label.py --cam CAM_S01_hermitage_dawn --out @O
SNAP=0 SAVE=1 $R 133 none 133_harappan_grid_town/harappan_town.py --out @O
SNAP=0 SAVE=1 $R 134 none 134_scale_giants_lineup/giants_lineup.py --out @O
SNAP=0 $R 137 shot 137_agent_light_loop/agent_light_loop.py --cam CAM_S02_vyasa_cu --out @O
SNAP=0 SAVE=1 $R 138 none 138_vista_reveal_fortress/vista_reveal.py --out @O
SNAP=0 $R 140 none 140_image_to_blockout/image_to_blockout.py --image /c/Users/dharm/MahabharatBuild/youtube_demos/out/146/result.png --out @O
SNAP=0 $R 144 shot 144_blend_file_xray/blend_xray.py --out @O --cam CAM_S01_hermitage_dawn
SNAP=0 SAVE=1 $R 096b hero 096_parts_to_rig/colour_to_maps.py
SNAP=0 SAVE=1 $R 098 none 098_ascii_plan_blockout/plan_blockout.py --plan /c/Users/dharm/MahabharatBuild/youtube_demos/src/demos/098_ascii_plan_blockout/lakshagriha_plan.txt --render
CAM=CAM_S02_vyasa_cu $R 099 shot 099_reusable_light_systems/beat_lights.py --beats /c/Users/dharm/MahabharatBuild/youtube_demos/src/demos/099_reusable_light_systems/beats.json --save @O/beats.blend
SNAP=0 $R 099b shot 099_reusable_light_systems/gobo_leaf_key.py --target=-1.45,0.08,1.0 --render S02 --save @O/gobo.blend
rm -rf out/037 out/043
CAM=CAM FRAME=40 $R 037 hero 037_prop_weight_and_grip_layers/prop_weight_layer.py --rig KRISHNA_rig --hand hand_ik.R --mass 1.8 --grip bow_grip_L --save
CAM=CAM FRAME=50 $R 043 hero 043_secondary_wiggle_bake/wiggle_bake.py --rig KRISHNA_rig --chain "spine_fk.002>spine_fk.003>neck>head" --chain "upper_arm_fk.L>forearm_fk.L>hand_fk.L" --twos
rm -rf out/046 out/048 out/049
SNAP=0 PRE=hero_only.py TMO=1500 $R 046 shot 046_aov_photo_stack/aov_photo_stack.py --out @O/S02_ --char HERO --fx 05_BibleLighting_Cameras --plate 01_Terrain_MaliniRiver --frames 30-30 --render
SNAP=0 $R 048 shot 048_camera_move_library/camera_moves.py --shots S01,S08,S10 --variants --save @O/camera_moves.blend --render @O
SNAP=0 $R 049 shot 049_plate_match_haze/plate_match_haze.py --camera CAM_S01_hermitage_dawn --out @O --push-frames 6
rm -rf out/062
SNAP=0 $R 062 none 062_sculpt_paint_reference_sheet/reference_sheet.py --model C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/krishna_lo.glb --out @O --size 384
rm -rf out/077
SNAP=0 PRE=shot_markers.py $R 077 shot 077_dailies_loop/dailies.py --shot S02 --note "demo run" --out @O
rm -rf out/079 out/080
SNAP=0 $R 079 shot 079_master_style_prompt_pack/ai_drive_frames.py --camera CAM_S01_hermitage_dawn --out @O
CAM=CAM FRAME=20 SAVE=1 $R 080 hero 080_ref_pose_kit/ref_pose_kit.py --ref C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/phone_ref.mp4 --poses 1,20,40 --bones hand_ik.L,hand_ik.R --rig KRISHNA_rig
rm -rf out/093 out/094 out/094b out/097b out/101
SAVE=1 $R 093 none 093_flat_fire_arc/fire_arc_gp.py --save @O/fire_arc.blend
SNAP=0 $R 094 none 094_proxy_breath_skinbrush/make_skin_brush.py --out @O/brushes --res 512
CAM=CAM FRAME=30 $R 094b hero 094_proxy_breath_skinbrush/proxy_and_breath.py --body KRISHNA_body --save @O/breath.blend
SNAP=0 $R 101 shot 101_squash_control_arrival/arrival_pop.py --target KRISHNA_rig --start 1 --render CAM_S06_ganesha_arrives --save @O/arrival.blend
mkdir -p fixtures/paintover && cp inputs/pupil.png fixtures/paintover/ && touch -d '2020-01-01' fixtures/paintover fixtures/paintover/pupil.png
CAM=CAM_S02_vyasa_cu PRE=sel_head.py SAVE=1 $R 097b shot 097_camera_projected_paintover/uv_eye.py
rm -rf fixtures/paintover
rm -rf out/104b out/105 out/111
SNAP=0 $R 104b none 104_keys_holds_interp/seq_to_mp4.py --frames C:/Users/dharm/MahabharatBuild/youtube_demos/out/003 --mp4 @O/s04.mp4 --fps 24
SNAP=0 TMO=1800 $R 105 hero 105_pinned_cloth_layers/pinned_cloth_layers.py --frames 1-24 --out @O/krishna_ --save @O/cloth.blend
SNAP=0 TMO=1500 $R 111 shot 111_pass_outputs_and_photography_template/pass_outputs.py --shot S02 --render
rm -rf out/122b out/127 out/129 out/130
SNAP=0 $R 122b C:/Users/dharm/MahabharatBuild/youtube_demos/out/122/karkotaka_sculpt_v1.blend 122_naga_sculpt_parts_and_paintover_passes/paintover_passes.py --out @O
CAM=CAM_S01_hermitage_dawn $R 127 shot 127_battle_atmosphere/battle_atmosphere.py --hits C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/127_battle_atmosphere/hits_A06.json --soldiers KRISHNA --save @O/atmos.blend
SNAP=0 $R 129 none 129_wrap_to_base_head/wrap_to_base.py --dense C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/krishna_lo.glb --base C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/base_head.blend --landmarks C:/Users/dharm/MahabharatBuild/youtube_demos/out/149/landmarks.json --out @O/wrapped --res 512
SNAP=0 $R 130 none 130_ganga_river_water/ganga_water.py --out @O/ --frames 4 --fine-res 20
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
echo BATCH_D_DONE
