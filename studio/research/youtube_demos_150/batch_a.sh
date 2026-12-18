#!/bin/bash
cd C:/Users/dharm/MahabharatBuild/youtube_demos; R=tools/run.sh
SNAP=0 $R 002 shot 002_coverage_grid/coverage_grid.py --target -1.45,0.08,0.9 --height 1.85 --out @O
SNAP=0 SAVE=1 $R 003 none 003_layered_glow_montage/glow_montage.py --out @O/ --render
SNAP=0 $R 006 shot 006_grey_previs_readability/previs_readability.py --out @O
$R 007 hero 007_mesh_audit/mesh_audit.py --out @O --checker --facing-blocks
SNAP=0 $R 008 hero 008_lookdev_light_rig/lookdev_light_rig.py --out @O --target KRISHNA_body --height 1.85 --res 540
SAVE=0 $R 010 none 010_gp_fx_on_twos/gp_fx_on_twos.py --out @O/gp_fx_library.blend
SNAP=0 $R 011 shot 011_unlit_painted_set_ref_cube/unlit_and_ref_cube.py --unlit --shots S01,S06 --ref-cube --out @O
CAM=CAM FRAME=50 SAVE=1 $R 012 hero 012_nla_layer_fix/nla_layer_fix.py --bake --tools C:/Users/dharm/MahabharatBuild/youtube_demos/repo/studio/tools/blender
CAM=CAM $R 013 hero 013_sculpt_repair_prep/sculpt_prep.py --object KRISHNA_head --voxel 0.006 --out @O/hero
SNAP=0 $R 014 hero 014_key_pose_onion_sheet/onion_sheet.py --mesh KRISHNA_body --keys 1,20,40,60 --camera CAM --out @O/shot
SNAP=0 $R 015 shot 015_painterly_set_and_post/painterly_set_post.py --camera CAM_S01_hermitage_dawn --out @O/shot
CAM=CAM_S01_hermitage_dawn $R 016 shot 016_palette_atlas/palette_atlas.py --palette C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/016_palette_atlas/palette_dawn.json --out @O/kit
$R 018 hero 018_rig_audit/rig_audit.py --out @O/rig --fix
SAVE=1 $R 019 shot 019_box_mannequins/box_mannequin.py --pose seated --place --save @O/mannequins.blend
CAM=CAM $R 020 hero 020_arc_spacing_check/arc_spacing_check.py --frames 1,72 --out @O/move --save
CAM=CAM FRAME=30 $R 021 hero 021_phone_ref_and_tracker/phone_ref_plane.py --video C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/phone_ref.mp4 --camera CAM --mode corner --save @O/ref.blend
SNAP=0 $R 022 shot 022_scene_budget_audit/scene_budget_audit.py --out @O/budget.csv
CAM=CAM_S08_writing_speed SAVE=1 $R 023 shot 023_insert_cam_rig_gobo/insert_cam_rig.py
SNAP=0 $R 024 shot 024_shot_detail_map/shot_detail_map.py --out @O/map.csv --prefix CAM_S
CAM=CAM_S01_hermitage_dawn $R 027 shot 027_card_forest_and_separation/card_forest.py --count 120 --rim --save @O/card_forest.blend
SNAP=0 $R 027b shot 027_card_forest_and_separation/separation_check.py --out @O --res 320x180
SNAP=0 $R 028 shot 028_blockout_to_backlit_reveal/backlit_reveal.py --cam CAM_S03_brahma_appears --out @O --res 640x360
SNAP=0 $R 029 shot 029_fire_flicker_and_halation/fire_flicker_and_halation.py --cam CAM_S11_the_lamp --frames 1-6 --out @O/S11_ --res 640x360
SNAP=0 TMO=1500 $R 030 shot 030_insert_shadow_reflection_passes/insert_passes.py --char KRISHNA_body --cam CAM_S06_ganesha_arrives --out @O/S06_ --samples 16
SNAP=0 $R 031 shot 031_semantic_labels_and_splat_backdrop/semantic_labels.py --out @O/scene_manifest.json --usd @O/hermitage_labelled.usda
SNAP=0 $R 031b shot 031_semantic_labels_and_splat_backdrop/splat_backdrop.py --ply C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/riverbank.ply --dist 45 --out @O/S01_splat.png
CAM=CAM_S01_hermitage_dawn FRAME=60 $R 032 shot 032_free_virtual_camera/phone_handheld_cam.py --csv C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/gyro.csv --cam CAM_S01_hermitage_dawn
CAM=CAM_S06_ganesha_arrives FRAME=40 $R 033 shot 033_petal_manifestation/petal_manifest.py --target KRISHNA_body --frames 1-72 --save @O/petals.blend
SNAP=0 $R 034 none 034_backups_and_mood_curve/mood_curve.py --stills C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/stills --out @O/mood_curve
CAM=CAM_S02_vyasa_cu $R 035 shot 035_eyelines_and_sim_preroll/eyelines_and_preroll.py --rig KRISHNA_rig --preroll 24 --save @O/eyelines.blend
SNAP=0 $R 036 shot 036_deep_focus_living_layers/living_layers.py --cams S01,S06 --render --save @O/living.blend
echo BATCH_A_DONE
