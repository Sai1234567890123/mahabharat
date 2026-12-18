# Clay motion library: base animations worth keeping (render once, reuse many times)

"Build a library of good base animations, change the look later" (study 118). Our list, all from existing scenes:

| Name | Source | Camera / frames | Reuse |
|---|---|---|---|
| S06_ganesha_arrives | `world/hermitage/hermitage_set.blend` + sc01 layout | CAM_S06, 6 s | colour script frame, paintover of Ganesha's arrival glow |
| S11_crane_up | hermitage + demo 116 camera | PREVIS_S11, 6 s | the lamp crane in any later "Vyasa recites" episode |
| arrow_release | `studio/cast/arjuna/model/rig/arjuna_hero_v4.blend` + anim_lib moves | side camera, 2 s | every archery beat, any archer hero |
| chariot_charge | `world/kurukshetra/` set + layout.json | low tracking camera, 4 s | Kurukshetra battle openers |
| bow_draw_cu | arjuna_hero_v4 | 85mm CU, 3 s | teaser hook, Karna/Arjuna mirrors |

Rules: white clay only, 480x270, keep the .json card next to the frames; never feed film or TV frames to any model.
