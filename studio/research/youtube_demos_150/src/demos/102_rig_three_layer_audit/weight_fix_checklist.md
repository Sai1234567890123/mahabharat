# Weight-fix order for a TRELLIS hero (from study 102, Doodley 6:38)

Use after `rig_audit.py` flags a bad elbow, knee, shoulder or hip on the pose check.

1. Save a copy: `<hero>_hero_vN+1.blend` (never overwrite a locked rig).
2. Pose the problem limb with the audit pose (elbow 90 / knee 90). Weight-paint in pose, not in rest.
3. Work on **two joints at a time**: e.g. upper_arm + forearm. Lock every other vertex group.
4. Body side of the joint = 100% parent bone, limb side = 100% child bone, the band around the crease about 50/50.
   Keep the band about one forearm-width wide; narrow bands crease, wide bands go rubbery.
5. Dhoti and uttariya cloth: weight to the thigh / spine bones only, never to the shin (cloth is simulated or
   hand-keyed later; see the cloth layers in demo 105).
6. Normalize All (lock active off), Limit Total = 4, then re-run `rig_audit.py`.
7. Shoulder last: it is the joint most likely to need a corrective shape key rather than more weight painting.
