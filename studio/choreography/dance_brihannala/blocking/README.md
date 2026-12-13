# Brihannala's Lesson: animation blocking (S4E15 sc03, E15-03-01)

75 s at 24 fps, frames 1-1800 (frame 1 = 0.0 s; `moves.json` counts frame 0 = 0.0 s, so add 1).
Six dancers: Brihannala 1.80 m, Uttara 1.58 m, four maidens 1.55-1.58 m (heights from `../moves.json`).

## Files
- `block_dance.py`: builds the rigs, blocks the dance, keys every frame, runs the checks, saves the .blend,
  one FBX per dancer and `blocking_report.json`. Run: `python3 block_dance.py [--out DIR] [--no-fbx]`.
- `playblast.py`: Pillow playblast from the front-wide camera, 640x360, 24 fps, burned-in time, frame,
  cycle/count, section (D1-D5, "x2" for double time) and count dots (red = the sam); muxes
  `audio/score/dance_temp.wav` when it exists.
- `render_stills.py`: a few Cycles CPU stills (12 samples) of the saved .blend.

Heavy outputs (not in the repo): `/mnt/project-files/choreography/blend/dance/` (.blend, FBX x6, report,
playblast data) and `/mnt/project-files/choreography/previews/dance/` (MP4, PNG/JPEG stills).

## Rigs
`retarget_freemocap_10moves.build_standin_rig` (imported, not copied), scaled to each height: Rigify FK names
(torso, hips, chest, neck, head, shoulder/upper_arm_fk/forearm_fk/hand_fk, thigh_fk/shin_fk/foot_fk/toe_fk),
3-joint index/middle/ring/little fingers and thumb, so hastas read through finger curls (pataka, tripataka,
alapadma, mayura, mushti for kapittha). Proxy capsules are bone-parented; a long skirt cone (waist to ankle) and a
fitted top give a modest full costume. Brihannala is a neutral grey proxy (costume sheet not approved yet).

## How the blocking is made
- Music grid: 96 BPM, count = 0.625 s = 15 frames, cycle = 8 counts = 5.0 s; double time = 7.5 frames.
- Floor paths, facings and hastas follow `../moves.json` (per-count keys for each dancer) when it exists;
  its pose names map to arm lines and aramandi in `POSE_ARMS`. Without it, `choreograph()` blocks D1-D5 from the
  brief alone (line -> V -> circle, double time from 40 s, two turns in D4, final pose on 70.0 s).
- Legs are solved by two-bone IK each frame (hip lowered for aramandi, knees out, feet turned out 45 deg), so the
  feet stay on the floor; stamps lift one foot and land it exactly on the count frame.
- Bhramari turns add a full turn to the yaw; Brihannala claps on every count (double time from 40 s).
- The hips bone is never animated (no hip emphasis). Teacher and pupil only.

## Checks (blocking_report.json)
- stamps: 523 stamps, worst landing error 0.5 frame (double-time counts fall between frames).
- spacing: min torso distance between any two dancers 0.99 m (>= 0.6 m).
- feet: lowest ankle/toe 0.1 mm below rest (floor contact holds).

## Known gaps
- Arm lines are aimed by direction only (no forearm twist), so palms do not always face the right way.
- Feet slide while a dancer travels or turns (no foot locking during travel yet).
- FINAL_KNEEL poses are blocked as deep aramandi (no kneel); the wrist touch in cycle 5 is not a contact.
- Finger curl direction is not checked against the palm side on every hand.
