# Guidance and seed sweep card (study 047)

Why: guidance scale = how hard the prompt (or input image) direction is amplified; too low gives "averaged",
mushy results (the blurry tree), too high gives brittle, over-contrasted detail. Seeds are separate draws from
the same distribution, so compare seeds before rewriting a prompt.

## A. TRELLIS.2 prop (Naveen's 5090 or sai's PC, free)
Prop: `studio/cast/karna/model/trellis_in/karna_bow.png` (already prepared).
1. Check the guidance argument names in the installed pipeline first:
   `python -c "import inspect, trellis2.pipelines as p; print(inspect.signature(p.Trellis2ImageTo3DPipeline.run))"`
   (TRELLIS v1 calls them `sparse_structure_sampler_params={'cfg_strength': ...}` and `slat_sampler_params`).
2. Run seeds 1, 2, 3 at the default strength, then the best seed at default x0.6 and x1.5.
3. Name outputs `karna_bow_1024_s<seed>_g<strength>.glb`; render a turntable still of each (same light) into one folder.
4. Lay them out with `variant_sheet.py`; log below.

| file | seed | guidance | carved detail | silhouette clean | pick |
|---|---|---|---|---|---|
| | | | | | |

## B. NB3 frame (Gemini app, inside sai's existing plan, no extra spend)
NB3 has no negative field and no guidance slider: use the POSITIVE prompt from `prompt_pack_047.md`, ask for
4 variations, keep the prompt fixed and change only the variation draw. Save as `S01_v1.png ... S01_v4.png`.
Compare against the old prompt's 4 variations on one `variant_sheet.py` board: does "plastic 3D" creep in less?

## Rule of thumb from the video
- Mushy / averaged picture -> more draws or a little more guidance, not more words.
- Over-sharp, cartoonish parts that do not fit together -> lower guidance or add the trait to the NEGATIVE list.
