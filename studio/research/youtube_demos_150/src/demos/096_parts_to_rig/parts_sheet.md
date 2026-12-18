# Part sheets for Vyasa and Ganesha (TRELLIS.2 inputs)

Rule from the video: generate parts separately, in A-pose, and try four densities per part, then keep the one
whose wireframe reads best. Feathers/hair: generate a *less detailed* version of the image for the mesh, then
texture with the detailed one (avoids every strand becoming geometry).

| Hero | Part | Image to make (passport colours) | Density tries (faces) | Note |
|---|---|---|---|---|
| Vyasa | head + beard | front 3/4 head, matted jata, dark skin per passport | 8k, 12k, 20k, 30k | beard as a soft mass; strands come from texture |
| Vyasa | torso + arms, A-pose | bare upper body, sacred thread | 15k, 25k, 40k, 60k | hands come from `hero_hands.py`, not the generation |
| Vyasa | lower cloth (dhoti) | seated-friendly wrap, ochre | 6k, 10k, 15k, 25k | cloth sim later, keep it simple |
| Vyasa | rudraksha mala, kamandalu | props on white | 2k, 4k, 6k, 8k | separate objects |
| Ganesha | head with trunk and one whole tusk | front 3/4, passport colours | 12k, 20k, 30k, 45k | broken-tusk variant as a second mesh for S09 |
| Ganesha | body, four arms, seated | A-pose arms out | 20k, 35k, 50k, 70k | extra arms need custom bones in `hero_rig.py` |
| Ganesha | crown, ornaments | gold on white | 4k, 8k, 12k, 16k | run `colour_to_maps.py --emit-hue 0.11` lightly |
| Ganesha | stylus + palm-leaf stack | props | 1k, 2k, 4k, 6k | S08 macro insert |

Assembly in Blender: position parts, Sculpt mode Elastic Grab to close seams (the video says about 12 minutes per hero).
Then `hero_rig.py`, then the S02/S06/S09 blocking.
