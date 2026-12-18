# Detail tiers from the detail map (study 024)

| Tier | Rule (best in-focus coverage in any shot) | Gets |
|---|---|---|
| A | 8 % of frame or more | Hand-painted texture pass, bevels on every hard edge, wear only where the key light hits; check in the shot camera, not the viewport |
| B | 2 to 8 % | Painted base colour and one breakup layer; no fine wear |
| C | under 2 %, or only out of focus | Flat painted colour from the palette atlas (study 016); no texture work at all |
| Never on screen | listed as "never on screen" | Hide or delete from the set before render |

Expected A objects for sc01 (check against the CSV): Vyasa and Ganesha mats, the scribe board and palm-leaf strip (S08), the fire altar (S01, S03), the diya (S11, S12).
Rule from the video: lock cameras and depth of field before texturing; texture only after the detail map exists.
Physics note from the same video: rigid-body sims misbehave on very small objects; if leaves or sticks must fall, simulate at 10x scale, bake, then scale down.
