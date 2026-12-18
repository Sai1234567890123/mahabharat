Demonstrates the video's mocap stitching trick (separately recorded actions copied onto one armature, lined up in time, the root kept in one spot, baked, seams smoothed with Alt+O) as a script for our moves pipeline: Arjuna's move05 head_hit_kneel flowing straight into move06 rise_hair_bow, for ep01 "Arjuna vs Karna" A14 -> A15 played as one take (or as a matched cut with no pose pop).

# 084 chain moves into one take (from study 084, FxForge "I try to remake avatar with free software")

`assemble_shot.py` puts one `MOV_<folder>` action per hero on an NLA strip per shot. When two moves are back to
back for the same hero (A14 kneel then A15 rise, or A16 wheel heave then A17 wait-palm for Karna), playing them in
separate shots is fine for a hard cut, but any shot that holds across both (a oner, a slow-motion bridge, or the
A14/A15 cut on action) shows a pop: the root lands somewhere else and the limbs snap. The video fixes this by
copying all actions onto one rig, lining up the timing, keying the root so every action happens in one spot,
baking, then smoothing the joins.

## Files
- `chain_moves.py` Blender 5.x. Reads `<captures>/<hero>_moves_captured.blend` (read only), puts the moves on
  stacked NLA tracks with an `--overlap` crossfade, measures the root (`torso`) at the end of A and the start of B
  and adds the floor-plane difference to B only (weighted by the crossfade, so A does not slide), bakes one action
  `CHAIN_move05_move06`, smooths a `--smooth` frame window around each seam (scripted Alt+O), and writes
  `<out>.chain.json` with the seam frame, the root jump that was removed and the largest rotation step left.
- `secondary_motion.md` the video's other two tricks mapped to our heroes: wiggle bones for hair and cloth ends,
  and a pinned cloth proxy that drives high-poly grass by Surface Deform.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P youtube-study\demos\084_chain_moves_one_take\chain_moves.py -- ^
  --captures renders\captures --hero arjuna --moves move05_head_hit_kneel,move06_rise_hair_bow ^
  --overlap 8 --smooth 6 --out renders\chain\A14_A15_arjuna.blend
```
Seconds, CPU only. No network, no paid service. The captures folder is whatever the retarget run wrote
(`assemble_shot.py --captures`). For Karna: `--hero karna --moves move07_jump_wheel_heave,move08_wait_palm`.

## What the result should look like
Open the .blend and scrub: Arjuna takes the hit and kneels, and without any jump in position he plants a hand,
rises and reaches for his hair and bow; around the seam frame the motion eases rather than snapping. The JSON
shows `root_jump_m_before` (how far B would have started from where A ended, often 0.1-0.4 m for a kneel) and
`max_rot_step_at_seam` (radians per frame; under about 0.15 reads as smooth). If the seam still pops, raise
`--overlap` to 12 or `--smooth` to 8; if the kneel loses weight, lower `--passes`.
