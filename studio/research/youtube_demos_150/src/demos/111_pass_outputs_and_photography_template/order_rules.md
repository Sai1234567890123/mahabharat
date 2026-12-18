# Order rules from study 111, mapped to us

| # | Rule in the video (time) | Why | Ours |
|---|---|---|---|
| 1 | Same folder template for every project (0:52) | Output paths can be automated | `scaffold_shots.py` (demo 121) per shot |
| 2 | Linear colour from the start, EXR all the way (2:06, 3:06, 10:11) | No clipping or banding between apps | Render EXR; only the selects are PNG |
| 3 | Neutralise sources with a colour chart, apply the inverse on the CG later (4:24, 8:21) | Two sources match without changing the original | Our "plate" is a painted key frame: match CG to it, never repaint the key |
| 4 | Expose the world light by a CG grey chart against the real one (6:11) | Correct exposure, not guesswork | Put a 18 % grey card in each set and keep it at the same value across shots |
| 5 | Beauty + utility outputs from file-output nodes with path rules (7:17) | Comp can regrade without re-rendering | `pass_outputs.py` |
| 6 | Comp template: unpremult, grade, premult (8:06) | No dark edges | `photography_comp.py` |
| 7 | Match black point and grain to the plate (8:51, 9:57) | CG stops looking pasted on | Blacks lifted toward bible blue; paper grain |
| 8 | Glow only from isolated sources (emission / keyed highlights) (9:30, 9:54) | Controlled bloom | Glare on the Emit pass: lamps, Agni, divine light |
| 9 | Fixed power-grade node tree for every shot (10:27) | One look across the edit | One `photography_v1` chain; change values per sequence, never the order |
