# Bench table (study 050), GTX 1650, 960x540, CAM_S02_vyasa_cu, held 3 frames

| setup | sec/frame | flicker | looks right? | use for |
|---|---|---|---|---|
| eevee | | | | drafts, held C shots |
| eevee_rt | | | | gold armour reflections if stable |
| cycles16 + OIDN | | | | only moving shots, if any |
| cycles64 + OIDN | | | | finals on SheepIt / rented GPU |

Decision rule: a setup is allowed on a held shot only if flicker <= the grain we add in step 11 (start at 0.004).
Pick the cheapest setup that matches the step 3 key frame; Cycles only where bounce or reflections are visibly needed.
Unreal on the 1650: software Lumen only (no RT cores); hardware RT and path tracing tests go to Naveen's 5090.
