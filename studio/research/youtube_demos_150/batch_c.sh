#!/bin/bash
cd C:/Users/dharm/MahabharatBuild/youtube_demos; R=tools/run.sh
SNAP=0 SAVE=1 $R 087 none 087_cell_bomb_ground/cell_bomb.py --demo --out @O --render
CAM=CAM_S01_hermitage_dawn $R 088 shot 088_sky_plate_comp/sky_plate_comp.py --plate C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/sky.png --wrap 0.3 --glare 1
CAM=CAM_S10_the_knots $R 089 shot 089_weathering_masks/weathering_masks.py --object Homa --subdiv 2
CAM=CAM FRAME=40 $R 091 hero 091_muscle_jiggle/muscle_jiggle.py --body KRISHNA_body --rig KRISHNA_rig --strength 0.6
CAM=CAM_S01_hermitage_dawn $R 092 shot 092_camera_only_dressing/camera_cull.py --hide --save @O/culled.blend
CAM=CAM_S01_hermitage_dawn PRE=make_path.py $R 092b shot 092_camera_only_dressing/path_scatter.py --source Ashram_KusaHut_Root --path VillagePath --count 5 --offset 3 --save @O/scatter.blend
SAVE=1 $R 093 none 093_flat_fire_arc/fire_arc_gp.py --save @O/fire_arc.blend
SNAP=0 $R 094 none 094_proxy_breath_skinbrush/make_skin_brush.py --out @O/brushes --res 512
CAM=CAM FRAME=30 $R 094b hero 094_proxy_breath_skinbrush/proxy_and_breath.py --body KRISHNA_body --save @O/breath.blend
CAM=CAM_S01_hermitage_dawn $R 095 shot 095_light_isolation_eevee/eevee_finals.py --steps 8 --save @O/finals.blend
SNAP=0 $R 095b shot 095_light_isolation_eevee/light_audit.py --cams CAM_S01_hermitage_dawn,CAM_S02_vyasa_cu --out @O --res 480
SNAP=0 POST=call_096.py $R 096 hero 096_parts_to_rig/pose_ref.py
CAM=CAM_S02_vyasa_cu PRE=sel_head.py SAVE=1 $R 097b shot 097_camera_projected_paintover/uv_eye.py
CAM=CAM FRAME=40 $R 100 hero 100_weight_audit_ik_pin/ik_pin_to_prop.py --side R --save @O/ik_pin.blend
CAM=CAM $R 100b hero 100_weight_audit_ik_pin/weight_audit.py --body KRISHNA_body --save @O/weights.blend
SNAP=0 $R 101 shot 101_squash_control_arrival/arrival_pop.py --target KRISHNA_rig --start 1 --render CAM_S06_ganesha_arrives --save @O/arrival.blend
SNAP=0 $R 101b hero 101_squash_control_arrival/rotation_mode_check.py --save @O/rotation.blend
SNAP=0 $R 102 hero 102_rig_three_layer_audit/rig_audit.py --report @O/rig_audit.json --pose @O/pose.png
CAM=CAM_S02_vyasa_cu $R 103 shot 103_stepped_per_cut_and_linked_lights/linked_character_lights.py --chars KRISHNA_body,KRISHNA_head --save @O/linked.blend
CAM=CAM FRAME=30 $R 103b hero 103_stepped_per_cut_and_linked_lights/stepped_per_cut.py --shots C:/Users/dharm/MahabharatBuild/youtube_demos/repo/studio/episodes/s1e01_the_scribe/sc01/shots.json --rig KRISHNA_rig
SNAP=0 $R 104 shot 104_keys_holds_interp/blocking_pass.py --shot both --render --out @O --save @O/blocking.blend
SNAP=0 $R 104b none 104_keys_holds_interp/seq_to_mp4.py --frames C:/Users/dharm/MahabharatBuild/youtube_demos/out/003 --mp4 @O/s04.mp4 --fps 24
SNAP=0 TMO=1800 $R 105 hero 105_pinned_cloth_layers/pinned_cloth_layers.py --frames 1-24 --out @O/krishna_ --save @O/cloth.blend
SNAP=0 $R 106 none 106_plan_to_set_agent_loop/build_from_plan.py --plan C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/106_plan_to_set_agent_loop/hut_plan.json --out @O
SNAP=0 $R 107 hero 107_growing_asymmetry_bands/asymmetry_bands.py --obj KRISHNA_head --max 4 --save @O/asym.blend --render @O/heat.png
SNAP=0 SAVE=0 $R 108 none 108_parts_first_creature_rig_loop/horse_rig_trot.py --repo C:/Users/dharm/MahabharatBuild/youtube_demos/repo --frames 12 --save @O/horse_trot.blend --render @O/horse.png
CAM=CAM_S01_hermitage_dawn $R 109 shot 109_scale_cues_kit/scale_cues.py --subject Banyan_MainTrunk --repeat Ashram_KusaHut_Root --n 5 --render @O/scale.png --save @O/scale.blend
SNAP=0 $R 110 none 110_matte_phone_reference_ghost/key_phone_ref.py --clip C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/phone_ref.mp4 --out @O/ghost/ --frames 1-24
CAM=CAM_S02_vyasa_cu $R 110b shot 110_matte_phone_reference_ghost/ref_ghost_plane.py --seq C:/Users/dharm/MahabharatBuild/youtube_demos/out/110/ghost/ref_0001.png --camera CAM_S02_vyasa_cu
SNAP=0 TMO=1500 $R 111 shot 111_pass_outputs_and_photography_template/pass_outputs.py --shot S02 --render
SNAP=0 $R 113 shot 113_silhouette_value_keys_and_camera_budget/camera_detail_budget.py --prefix CAM_ --close 6
SNAP=0 $R 113b shot 113_silhouette_value_keys_and_camera_budget/value_silhouette_pass.py --cams CAM_S01_hermitage_dawn,CAM_S03_brahma_appears
SNAP=0 SAVE=0 $R 114 none 114_gandiva_object_biography/gandiva_from_the_water.py --repo C:/Users/dharm/MahabharatBuild/youtube_demos/repo --save @O/sc12_gandiva_layout.blend --render @O/gandiva.png
CAM=CAM_S03_brahma_appears FRAME=60 $R 115 shot 115_indra_varuna_light_registers/deity_light_registers.py --register indra --target KRISHNA_body --frames 1-120 --save @O/indra.blend
SNAP=0 $R 116 shot 116_camera_only_previs/camera_only_previs.py --mode draft
SAVE=1 $R 117 none 117_daily_drill_gp/drill_scene.py --drill d01_ghee_drop --out @O/d01.blend
SNAP=0 $R 118 shot 118_clay_base_library/clay_base_pass.py --name S06 --camera CAM_S06_ganesha_arrives --frames 1-3
SNAP=0 $R 119 shot 119_height_lineup_anchor_stills/height_lineup.py --mode lineup
SNAP=0 $R 119b shot 119_height_lineup_anchor_stills/height_lineup.py --mode anchor --shot S06
SNAP=0 $R 120 shot 120_camera_brief_to_blender/camera_move.py --draft
SNAP=0 $R 121 shot 121_shot_folders_and_logs/render_to_sequence.py --root @O/s1e01 --shot S09_pen_failing_mid_verse --scene 03 --from 1 --to 3
SNAP=0 SAVE=0 $R 122 none 122_naga_sculpt_parts_and_paintover_passes/sculpt_parts_setup.py --out @O/karkotaka_sculpt_v1.blend
SNAP=0 $R 122b C:/Users/dharm/MahabharatBuild/youtube_demos/out/122/karkotaka_sculpt_v1.blend 122_naga_sculpt_parts_and_paintover_passes/paintover_passes.py --out @O
SNAP=0 $R 123 hero 123_rig_picker/mb_picker.py --check
SNAP=0 $R 124 hero 124_unimate_inbetween/pose_bridge.py --export --start 1 --end 24 --out @O
SNAP=0 $R 125 none 125_painted_layers_parallax/layers_to_parallax.py --layers C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/146_layered_projection_backdrop/layers --seconds 2 --push 2 --out @O/
CAM=CAM FRAME=30 $R 126 hero 126_hero_wardrobe/wardrobe.py --wardrobe C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/126_hero_wardrobe/wardrobe_arjuna.json --save @O/wardrobe.blend
CAM=CAM_S01_hermitage_dawn $R 127 shot 127_battle_atmosphere/battle_atmosphere.py --hits C:/Users/dharm/MahabharatBuild/youtube_demos/src/demos/127_battle_atmosphere/hits_A06.json --soldiers KRISHNA --save @O/atmos.blend
CAM=CAM_S01_hermitage_dawn $R 128 C:/Users/dharm/MahabharatBuild/youtube_demos/out/090/fx_shot_cards.blend 128_crowd_motion_variety/crowd_variety.py --clips MOV_bow_draw_release:1 --match KRISHNA --save @O/crowd.blend
SNAP=0 $R 129 none 129_wrap_to_base_head/wrap_to_base.py --dense C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/krishna_lo.glb --base C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/fx_hero.blend --landmarks C:/Users/dharm/MahabharatBuild/youtube_demos/out/149/landmarks.json --out @O/wrapped --res 512
SNAP=0 $R 130 none 130_ganga_river_water/ganga_water.py --out @O/ --frames 4
SNAP=0 $R 131 hero 131_crew_long_run/round_snapshot.py --note "demo run" --turntable
CAM=CAM_S01_hermitage_dawn FRAME=40 $R 132 shot 132_previz_beats/previz_retime.py --object CAM_S01_hermitage_dawn --ramp 1-30:1.0,31-44:0.35,45-52:2.5,53-96:1.0 --save @O/retimed.blend
SNAP=0 $R 135 shot 135_hybrid_3d_set_2d_figure/orbit_flythrough.py --out @O --res 480x270 --step 24
SNAP=0 SAVE=1 $R 141 shot 141_gp_sketch_over_set/gp_sketch_setup.py --out @O --thumbs-only
SNAP=0 SAVE=1 $R 142 none 142_colossal_reveal_backview/colossal_reveal.py --out @O
CAM=CAM FRAME=30 $R 148 hero 148_correctives_and_face_controls/correctives_face_controls.py --stage rom --stage correctives --stage face --save @O/correctives.blend
SNAP=0 $R 150 none 150_cast_scale_audit/scale_audit.py --files C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/krishna_lo.glb C:/Users/dharm/MahabharatBuild/youtube_demos/fixtures/fx_hero.blend --height 1.75
python src/demos/151_painted_ring_halo_fx/make_ring_texture.py --out C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/halo_rings.png --size 1024
CAM=CAM_S03_brahma_appears FRAME=40 $R 151 shot 151_painted_ring_halo_fx/halo_fx.py --tex C:/Users/dharm/MahabharatBuild/youtube_demos/inputs/halo_rings.png --cam CAM_S03_brahma_appears --save @O/halo.blend
echo BATCH_C_DONE
