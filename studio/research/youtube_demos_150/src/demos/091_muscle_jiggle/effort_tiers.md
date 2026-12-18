# Effort tiers (his 1 h / 10 h / 100 h, mapped to our shot grades)

| His tier | What he did | Our grade (`studio/pipeline.md` step 4) | Spend on |
|---|---|---|---|
| 1 h | Extruded cube body, subdivision, 10 min sculpt, AO-tinted glossy shader, auto-weights, no IK | C (held pose, breath, camera move) | Reuse a hero rig as is; no new sculpt |
| 10 h | Clay blob concept, clean retopo cube + Multires, custom skin brushes, normal bake, IK rig, muscle sim, moss to blend in | B / A (blocked or polished key poses) | Multires detail, IK, `muscle_jiggle.py`, one environment trick |
| 50 to 100 h | Anatomy, eyes, hand detail, SSS, painted masks, Mixamo rig, scan of a costume, mocap, ragdoll, HDRI match, comp | S (bespoke) | Only for A01, A06, A12, A14, A19 and S1E01 S09, S11 |

Lessons he states:
- Without an IK rig, animating is painful; build IK even for a 1-hour creature.
- In a 10-hour job there is no time to backtrack: decide the concept before the first sculpt.
- Detail added with skin brushes and baked to normal maps keeps renders fast.
