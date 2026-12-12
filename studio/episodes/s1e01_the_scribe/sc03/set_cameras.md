# S1E01 `sc03` layout cameras v1 (Varsha Agent, 2026-12-11)

Written from [`shots.json`](shots.json) `blockout` by [`layout_sc03.py`](layout_sc03.py) `--write-cams`. Every camera is
`LAY_<id>_<panel>` in the layout file. Coordinates are **set-local metres** (the proxy sets sit side by side on X in the
layout file; the script adds each set's origin), so they carry over once the worlds lane builds the real sets. Cameras
look roughly along +Y, so -X is frame LEFT. Sensor 36 mm wide, picture 2.39:1 (1280x536 stills).

A moving camera has an end pose; a locked one has none. Proxy sets and marks: [`blockout_sc03.py`](blockout_sc03.py) `SETS`.

| Shot | Panel | Set / mark | Lens | Move | Camera start | Target start | Camera end | Target end |
|---|---|---|---|---|---|---|---|---|
| `V01` | `heaven_trembles` | sky / heaven | 24mm | slow tilt up | `(0, -25.78, 6.06)` | `(0, 40, 30)` | `(0, -25.78, 6.06)` | `(0, 40, 72)` |
| `V02` | `blazing_tapas` | river_bank / tapas_rock | 35mm | locked | `(0, -6.74, 1.86)` | `(0, 2, 1.4)` | | |
| `V03` | `the_wind_takes_the_veil` | river_bank / tapas_rock | 50mm | slow arc | `(-1.95, -2.5, 1.43)` | `(-2.2, 0.4, 1.27)` | `(0.19, -1.27, 1.43)` | `(-2.2, 0.4, 1.27)` |
| `V04` | `the_sage_opens_his_eyes` | river_bank / tapas_rock | 85mm | slow push-in | `(0, 0.23, 1.57)` | `(0, 2, 1.51)` | `(0, 0.55, 1.56)` | `(0, 2, 1.51)` |
| `V05` | `seasons_as_one_day` | river_bank / valley | 24mm | locked | `(0, 14, 6)` | `(0, 40, 1.5)` | | |
| `V06` | `left_on_the_bank` | river_bank / baby_spot | 50mm | locked | `(0.76, -2.22, 1.43)` | `(-0.7, 0.3, 1.27)` | | |
| `V07` | `ring_of_birds` | river_bank / baby_spot | 28mm | slow crane down | `(0, -7.49, 4.95)` | `(0, 0, 1.87)` | `(0, -7.49, 1.54)` | `(0, 0, 0.35)` |
| `V08` | `kanwa_finds_her` | river_bank / baby_spot | 40mm | slow push-in | `(-0.57, -1.12, 1.4)` | `(0.6, 0.9, 1.27)` | `(-0.36, -0.75, 1.38)` | `(0.6, 0.9, 1.27)` |
| `V09` | `named_by_the_birds` | river_bank / baby_spot | 85mm | locked | `(-0.28, -0.63, 1.64)` | `(0.6, 0.9, 1.58)` | | |
| `V10` | `i_regard_kanwa_as_father` | hermitage / kanwa_hut | 85mm | locked | `(0.12, -1.53, 1.6)` | `(1, 0, 1.53)` | | |
| `V11` | `gandharva_proposal` | hermitage / kanwa_hut | 50mm | slow push-in | `(0.5, -3.74, 1.61)` | `(0.5, 0, 1.35)` | `(0.5, -3.07, 1.56)` | `(0.5, 0, 1.35)` |
| `V12` | `her_condition` | hermitage / kanwa_hut | 85mm | locked | `(0.12, -1.53, 1.6)` | `(1, 0, 1.53)` | | |
| `V13` | `let_it_be_so` | hermitage / kanwa_hut | 85mm | locked | `(0.88, -1.53, 1.78)` | `(0, 0, 1.72)` | | |
| `V14` | `the_king_departs` | hermitage / asylum_path | 35mm | locked | `(-3.4, -11.5, 2.4)` | `(-1.8, -1.2, 1.2)` | | |
| `V15` | `kanwa_knows_all` | hermitage / hut_door | 50mm | locked | `(4.3, -3, 1.5)` | `(2.8, -0.4, 1.3)` | | |
| `V16` | `the_boon` | hermitage / kanwa_hut | 50mm | locked | `(1.6, -3.99, 1.61)` | `(1.6, -0.25, 1.35)` | | |
| `V17` | `subduer_of_all` | hermitage / lion_ride | 24mm | tracking | `(-5.8, -2.2, 0.7)` | `(-5, 4, 1.2)` | `(-3.8, -2.2, 0.7)` | `(-3, 4, 1.2)` |
| `V18` | `named_sarvadamana` | hermitage / clearing | 50mm | locked | `(-2.7, -1.8, 1.5)` | `(-2.7, 3.7, 1.25)` | | |
| `V19` | `time_for_installation` | hermitage / hut_yard | 50mm | slow push-in | `(0.8, -4.34, 1.61)` | `(0.8, -0.6, 1.35)` | `(0.8, -3.67, 1.56)` | `(0.8, -0.6, 1.35)` |
| `V20` | `road_to_the_city` | forest_road / far_road | 24mm | slow pull-back | `(0, 3.85, 8.5)` | `(0, 30, 1)` | `(0, -9.22, 12.25)` | `(0, 30, 1)` |
| `V21` | `court_of_the_king` | court_hall / aisle | 24mm | slow push-in | `(-9.5, 0, 1.6)` | `(7.5, 0, 2)` | `(-7, 0, 1.6)` | `(7.5, 0, 2)` |
| `V22` | `this_is_thy_son` | court_hall / aisle | 50mm | locked | `(-1.54, -2.52, 1.39)` | `(-3, 0, 1.24)` | | |
| `V23` | `i_remember_nothing` | court_hall / throne | 85mm | locked | `(7.12, -1.53, 1.61)` | `(8, 0, 1.55)` | | |
| `V24` | `like_a_wooden_post` | court_hall / aisle | 85mm | locked | `(-2.12, -1.53, 1.6)` | `(-3, 0, 1.53)` | | |
| `V25` | `thy_heart_is_witness` | court_hall / aisle | 85mm | slow push-in | `(-2.12, -1.53, 1.6)` | `(-3, 0, 1.53)` | `(-2.27, -1.26, 1.59)` | `(-3, 0, 1.53)` |
| `V26` | `cast_away_twice` | court_hall / aisle | 85mm | locked | `(-2.12, -1.53, 1.3)` | `(-3, 0, 1.53)` | | |
| `V27` | `go_withersoever` | court_hall / throne | 50mm | locked | `(5.5, -1.45, 1.5)` | `(8, 0, 1.3)` | | |
| `V28` | `truth_is_god` | court_hall / aisle | 85mm | slow push-in | `(-2.12, -1.53, 1.6)` | `(-3, 0, 1.53)` | `(-2.27, -1.26, 1.59)` | `(-3, 0, 1.53)` |
| `V29` | `she_leaves` | court_hall / doors | 35mm | locked | `(9.6, -1, 2)` | `(-6.4, 0, 1.2)` | | |
| `V30` | `voice_from_the_sky` | court_hall / throne | 35mm | slow crane up | `(-1.24, 0, 1.6)` | `(7.5, 0, 2)` | `(-1.24, 0, 2.8)` | `(7.5, 0, 6)` |
| `V31` | `i_knew_him` | court_hall / throne | 50mm | locked | `(6.54, -2.52, 1.52)` | `(8, 0, 1.36)` | | |
| `V32` | `father_and_son` | court_hall / doors | 50mm | locked | `(-5.6, -3.84, 1.61)` | `(-5.6, -0.1, 1.35)` | | |
| `V33` | `i_was_thinking_of_thy_purity` | court_hall / doors | 50mm | locked | `(-5.9, -3.74, 1.61)` | `(-5.9, 0, 1.35)` | | |
| `V34` | `bharata_installed` | court_hall / throne | 35mm | locked | `(-1.24, 0, 1.6)` | `(7.5, 0, 2)` | | |
| `V35` | `the_line_of_bharata` | vyasa_hermitage / scribe | 30mm | slow pull-back | `(0, -6.22, 1.62)` | `(0, 0.2, 0.6)` | `(0, -9.43, 2.13)` | `(0, 0.2, 0.6)` |
