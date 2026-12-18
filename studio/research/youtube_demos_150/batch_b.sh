#!/bin/bash
cd C:/Users/dharm/MahabharatBuild/youtube_demos; R=tools/run.sh
CAM=CAM FRAME=40 $R 037 hero 037_prop_weight_and_grip_layers/prop_weight_layer.py --rig KRISHNA_rig --hand hand_ik.R --mass 1.8 --grip C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/037_prop_weight_and_grip_layers/grip_library.json --save
SNAP=0 $R 039 shot 039_map_overlay_set_layout/render_topdown_plan.py --size 24 --px 1024 --out @O/hermitage_plan.png
SNAP=0 $R 041 shot 041_screen_direction_check/screen_direction_check.py
SNAP=0 $R 042 hero 042_hero_head_to_metahuman/prepare_head_for_metahuman.py --mesh KRISHNA_head --neck-z 1.40 --out @O/krishna_head
CAM=CAM FRAME=50 $R 043 hero 043_secondary_wiggle_bake/wiggle_bake.py --rig KRISHNA_rig --chain spine_fk.002,spine_fk.003,neck,head --chain upper_arm_fk.L,forearm_fk.L,hand_fk.L --twos
CAM=CAM FRAME=40 $R 044 hero 044_uneven_timing_chart/step_chart.py --rig KRISHNA_rig --ranges 1-20:2,21-40:1,41-72:3 --save
CAM=CAM_S01_hermitage_dawn $R 045 shot 045_scale_atmosphere_layers/scale_atmosphere_layers.py --camera CAM_S01_hermitage_dawn --subject Banyan_MainTrunk --render @O/scale.png --save
SNAP=0 PRE=hero_only.py TMO=1500 $R 046 shot 046_aov_photo_stack/aov_photo_stack.py --out @O/S02_ --char HERO --fx 05_BibleLighting_Cameras --plate 01_Terrain_MaliniRiver --frames 30-30 --render
SNAP=0 $R 047 none 047_negative_prompt_split/variant_sheet.py --dir C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/stills --out @O/variants.png --cols 3
SNAP=0 $R 048 shot 048_camera_move_library/camera_moves.py --shots S01,S08,S10 --variants --save @O/camera_moves.blend --render @O
SNAP=0 $R 049 shot 049_plate_match_haze/plate_match_haze.py --camera CAM_S01_hermitage_dawn --out @O --push-frames 6
SNAP=0 TMO=1800 $R 050 shot 050_raster_vs_trace_bench/raster_vs_trace_bench.py --camera CAM_S02_vyasa_cu --frames 2 --out @O --cpu --setups eevee,eevee_rt,cycles16
SNAP=0 $R 052 none 052_alpha_fringe_check/fringe_check.py --dir C:/Users/dharm/MahabharatBuild/youtube_demos/out/145/views --out @O
SNAP=0 TMO=1800 $R 053 shot 053_bounce_roughness_ladder/bounce_ladder.py --mode bounces --out @O --samples 16
SNAP=0 TMO=1800 $R 054 shot 054_many_lights_sampling/many_lights_test.py --embers 40 --out @O
SNAP=0 TMO=1800 $R 055 none 055_lookdev_test_chamber/test_chamber.py --mode chamber --out @O --samples 32
SNAP=0 $R 056 shot 056_lambert_gold_blue_shader/painted_lambert.py --apply --objects krishna --out @O
SAVE=1 $R 058 none 058_face_flipbook_rig/face_flipbook.py --test
SNAP=0 $R 059 shot 059_lens_ladder/lens_ladder.py --camera CAM_S07_the_condition --target=-1.45,0.08,1.2 --out @O
SNAP=0 $R 060 none 060_sc01_transition_plan/vse_transitions.py --plan C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/060_sc01_transition_plan/transition_plan.json --clips C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/stills --out @O/sc01_transitions.blend
CAM=CAM_S01_hermitage_dawn $R 061 shot 061_chariot_path_and_projection/project_matte.py --image C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/stills/S03.png --out @O --save @O/matte.blend
SNAP=0 $R 062 none 062_sculpt_paint_reference_sheet/reference_sheet.py --model C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/krishna_lo.glb --out @O --size 384
SNAP=0 $R 063 shot 063_agent_asset_loop/asset_check.py --object Brass_InkWater_Ganesha_CC0 --expect-height 0.22 --tri-budget 8000 --out @O
SNAP=0 $R 065 hero 065_expression_far_read_check/far_read_check.py --object KRISHNA_head --out @O --zmin 1.38 --zmax 1.62
SNAP=0 $R 066 shot 066_scene_weight_budget/scene_budget.py --out @O/budget --camera CAM_S01_hermitage_dawn
SNAP=0 TMO=1800 $R 067 shot 067_cine_light_recipes/cine_lights.py --camera CAM_S02_vyasa_cu --out @O --samples 16 --size 640x360
$R 068 none 068_hut_kit_blockout/hut_kit.py --out @O --render
CAM=CAM FRAME=50 $R 069 hero 069_wiggle_followthrough/wiggle_bake.py --armature KRISHNA_rig --chain spine_fk.002,spine_fk.003,neck,head
SAVE=1 $R 070 none 070_gp_fx_on_twos/gp_impact_fx.py --out @O/impact_fx.blend
SNAP=0 $R 071 hero 071_deform_stretch_map/stretch_map.py --out @O --mesh KRISHNA_body --render
SNAP=0 $R 073 shot 073_prop_sheet_review_loop/prop_sheet.py --collection 02_VedicHut_Props --out @O/prop_sheet
SNAP=0 $R 074 none 074_vishvarupa_reveal/vishvarupa_reveal.py --krishna C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/fx_hero.blend --out @O --still 60 --save
SNAP=0 $R 076 none 076_tunnel_dread_lamps/tunnel_dread.py --out @O --still 120 --save
SNAP=0 $R 077 shot 077_dailies_loop/dailies.py --shot S02 --note "demo run" --out @O
SNAP=0 $R 079 shot 079_master_style_prompt_pack/ai_drive_frames.py --camera CAM_S01_hermitage_dawn --out @O
CAM=CAM FRAME=20 SAVE=1 $R 080 hero 080_ref_pose_kit/ref_pose_kit.py --ref C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/phone_ref.mp4 --poses 1,20,40 --bones hand_ik.L,hand_ik.R --rig KRISHNA_rig
SNAP=0 $R 081 shot 081_beat_grade_value_check/beat_grade.py --out @O --fog 0.35
SNAP=0 TMO=1800 $R 082 none 082_lac_house_collapse/lac_house_collapse.py --out @O --render --save
SNAP=0 $R 083 none 083_gradient_volume_fog/hermitage_mist.py --repo C:/Users/dharm/MahabharatBuild/youtube_demos/repo --out ../out/083 --render --trees 80
SNAP=0 $R 084 none 084_chain_moves_one_take/chain_moves.py --captures C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/captures --hero krishna --moves move05_bow_draw,move06_block --out @O/chain.blend
SNAP=0 TMO=1800 $R 085 none 085_dynamic_paint_ground/ground_paint.py --shot A16 --out @O --frames 1-40 --res 120 --render
SNAP=0 $R 086 none 086_chariot_speed_cheat_rig/chase_rig.py --out @O --seconds 6
echo BATCH_B_DONE
