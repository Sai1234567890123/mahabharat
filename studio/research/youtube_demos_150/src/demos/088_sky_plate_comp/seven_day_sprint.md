# Seven-day sprint for one shot (his order of work, mapped to S1E01 sc01 S01)

He finished a 4-minute fan short in a week by keeping each day to one job. Same order for one of our shots:

| Day | His job | Our version for S01 (dawn extreme wide, slow push-in) | Repo / tool |
|---|---|---|---|
| 1 | Block the action with the camera view always visible | Open `hermitage_set.blend`, split the viewport, lock one area to `CAM_S01`; block the push-in only | `world/hermitage/`, `sc01/set_cameras.md` |
| 2 | Pose to camera, not to the world | Set Vyasa's seated pose and breath as seen from the lens; ignore the far side | `studio/cast/vyasa/`, `anim_lib.py` |
| 3 | Dress only what the lens sees | Instance trees and huts inside the camera frustum; delete or hide the rest | Geometry Nodes, step 6 |
| 4 | Light | Gold key from the dawn side, blue fill in shadow | `studio/bible.md` |
| 5 | Render passes | Character + set with transparent film, EEVEE | step 10 |
| 6 | Comp | `sky_plate_comp.py` over the painted dawn sky; light wrap and glow | step 11 |
| 7 | Sound and export | Code-made drone bed, 1080p H.264 | step 12 |

Rule he follows: never polish anything the camera does not see.
