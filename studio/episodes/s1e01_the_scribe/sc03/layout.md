# S1E01 `sc03` layout v1 (Varsha Agent, 2026-12-11)

Layout pass for "The Scribe" scene 03 (story scenes 10-15, 35 shots, 228 s): Menaka and Viswamitra, the baby on the
Malini, the promise between Shakuntala and Dushmanta, the boy who tames lions, the king who forgot, and the voice from
heaven. Same method as `sc01` ([`../sc01/layout.md`](../sc01/layout.md)): put bodies in the frame, check that every card's
camera, staging and timing hold up, and write the cameras down before any look is locked. Nothing here needs a GPU
or a paid tool.

- **Script:** [`layout_sc03.py`](layout_sc03.py). Builds the proxy sets and cast from
  [`blockout_sc03.py`](blockout_sc03.py), adds one camera per shot (`LAY_<id>_<panel>`) keyed over its length, binds
  timeline markers (frames 1-5472), and renders one still per shot plus three contact sheets.
  `python layout_sc03.py -- --render` with the `bpy` 5.3.1 wheel (Cycles on the CPU, 16 samples, 640x268): 35 stills
  in about 45 s on 4 cores. `--write-cams` writes the cameras back into `shots.json`.
- **Outputs:** `layout/` (ignored by git): 35 stills, `contact_sheet_1.png` to `_3.png`, and `layout_sc03.blend` with
  `--save`.
- **Data:** every shot's `blockout` now carries `cam` and `target` (and `cam_end`, `target_end` for a moving camera)
  in set-local metres, listed in [`set_cameras.md`](set_cameras.md). The top level gained `layout_status`.
- **Sets:** none of sc03's locations is built (handoff to P2:
  [`studio/handoffs/2026-12-11_P3-to-P2_sc03-sets.md`](../../../handoffs/2026-12-11_P3-to-P2_sc03-sets.md)). The layout
  runs on the grey proxy sets of `blockout_sc03.py`. V35 cuts back to Vyasa's hermitage, which exists
  (`world/hermitage/hermitage_set.blend`); its proxy uses the same marks, so V35's camera transfers directly.
- **Check:** `blockout_sc03.py` had only been compiled, never run (it said so). It runs in `bpy` 5.3.1; its own
  `--render` needs EEVEE, which needs a GPU, so the layout renders with Cycles on the CPU instead.

## Staging (set-local metres; -X is frame LEFT)

| Set | Who | Mark | Shots | Notes |
|---|---|---|---|---|
| River bank | Viswamitra, seated on the tapas rock | `(0, 2.0)`, rock top 0.6 m, facing camera | V02-V04 | Ring of heat round him (proxy torus). |
| River bank | Menaka | `(-2.2, 0.4)`, facing 20° (toward him) | V03 | Enters from LEFT, as the scene note says. |
| River bank | Baby, Menaka, Kanwa | baby `(0, 0)`; Menaka `(-0.7, 0.3)`; Kanwa `(0.6, 0.9)` | V06-V09 | Kanwa from the water side. |
| Kanwa's asylum | Dushmanta LEFT, Shakuntala RIGHT | `(0, 0)` facing right; `(1.0, 0)` on the low stool, facing left | V10-V13, V16 | Same line as sc02 scene 09. |
| Kanwa's asylum | Kanwa at the hut door, Shakuntala in the doorway | `(2.3, -0.9)`; `(3.4, -0.15)` | V15 | New mark `hut_door`. |
| Kanwa's asylum | Kanwa LEFT, Shakuntala RIGHT, boy at right edge | `(0.2, -0.6)`; `(1.4, -0.6)`; `(2.0, -0.9)` | V19 | New mark `hut_yard`, as the card asks; two disciples behind. |
| Kanwa's asylum | Boy riding the lion | `(-4, 4)`, on the lion's back (0.75 m) | V17 | New mark `lion_ride`; tethered tiger, buffalo, young elephant behind. |
| Kanwa's asylum | Boy standing, Kanwa watching | `(-4, 4)`; `(-1.6, 3.4)` facing left | V18 | Kanwa frame right. |
| Court hall | Shakuntala and the boy LEFT, on the aisle | `(-3, 0)`; `(-2.6, -0.5)` | V21-V28 | Facing the throne. |
| Court hall | Dushmanta seated on the throne, RIGHT | `(8.0, 0)` on the 0.6 m dais, facing left | V21-V31, V34 | Seated, not standing in the dais as before. |
| Court hall | By the doors: Shakuntala LEFT, Dushmanta RIGHT, boy between | `(-6.6, 0)`; `(-5.2, 0)` standing; `(-6.0, -0.2)` | V29, V32, V33 | He has come down from the throne. |

The court keeps one line for scenes 14-15: Shakuntala's side LEFT, the throne RIGHT, every camera on the -Y side of
the aisle. V29 looks down the aisle from behind the throne and stays on that side (camera at y -1.0).

## What the layout found, and what changed

1. **Blocked or broken frames (9 shots), fixed in the proxy set or with new cameras in `shots.json`:**
   - V02 and V04: the tapas "heat ring" was a solid glowing ball 1.1 m across. It hid Viswamitra in V02 and filled
     V04's whole frame (the close-up camera sat inside it). Now a thin ring round him.
   - V14: a tree trunk covered the right third. Camera moved to `(-3.4, -11.5, 2.4)`, both figures in frame.
   - V15: Kanwa's mark was inside the hut wall, and the card's doorway had no mark. New `hut_door` mark; camera from
     front-right so Kanwa (LEFT) and Shakuntala in the doorway (RIGHT) both read.
   - V17: the boy and the lion stood on the same spot, and the asylum's fire altar sat in the sightline. The boy now
     rides the lion; the altar moved out of the shot. Camera tracks 2 m left to right, low.
   - V18: camera raised and pulled back so the boy and Kanwa clear the beasts.
   - V27: camera from the front-left of the throne, so the king reads as RIGHT facing left.
   - V21: the computed push-in dropped the camera from 1.6 m to 1.0 m. It now pushes level down the aisle.
   - V29: the card asks for a view from behind the throne; the computed camera looked from the side. Camera now
     behind the throne, down the aisle to the doors.
2. **Marks moved:** Dushmanta 0.9 m closer to Shakuntala at the hut (the 1.9 m gap made V11's two-shot two singles);
   Kanwa out of the hut wall; the boy off the fire altar (altar moved); Dushmanta seated on the throne in every throne
   shot (he stood inside the dais).
3. **V19 card vs the scene's line.** The card puts Kanwa LEFT and Shakuntala RIGHT, while V15 and V16 keep Shakuntala
   LEFT of Kanwa at the hut. The layout follows the card (new `hut_yard` mark). The cut from V16 to V19 is across a
   scene gap, so it reads; if sai wants one rule for the hut, flip V19 and change its card.
4. **V24, V25 and V28 share one camera** (Shakuntala's close-up on the aisle, V25 and V28 with a push). V26 is 0.3 m
   lower for its "slightly lower angle". Fine for layout; the S-grade pass may want a second angle for V28.
5. **V31 says "standing before the throne"**, but the throne mark is seated. The proxy sits for now. Either stand him
   (a new mark) or keep him seated until V32, where he comes down to the boy.
6. **V05 has no proxies.** Its `chars` is empty because the two figures are painted into the plate (route `ai`).
   The frame is the valley, river and ridges only.
7. **V30 ends on the roof beams.** The crane up goes from the hall to the beams; at the middle frame the king is
   already out of frame. That is what the card asks ("light with no figure in it").

## Dialogue fit (sai decides)

A rough check at 2.5 words per second (calm, dramatic pace) on the English lines in `shots.json`. Hindi VO runs
about the same length. These shots are 2 s or more short for their full lines:

| Shot | Length | Words | Needs about | Short by |
|---|---|---|---|---|
| V11 the proposal | 10 s | 37 | 15 s | 5 s |
| V26 cast away twice | 8 s | 30 | 12 s | 4 s |
| V30 voice from the sky | 14 s | 43 | 17 s | 3 s (the voice can run over V31's head) |
| V31 I knew him | 7 s | 23 | 9 s | 2 s |
| V25 thy heart is witness | 10 s | 30 | 12 s | 2 s |

Nine more are 1-2 s tight (V09, V12-V16, V19, V23, V33). Re-time `dialogue_cues.md` once sai picks (a) below.

## Proposed (sai decides; nothing changed yet)

| # | Proposal | Effect |
|---|---|---|
| a | Keep 228 s with the trimmed lines in `dialogue_cues.md`, **or** lengthen V11 to 14 s, V26 to 11 s, V30 to 17 s (238 s) for the full lines. | The scene runs 10 s longer (3:58). |
| b | V19: keep the card (Kanwa LEFT) or flip it to match V15-V16. | One rule for the hut. |
| c | V31: Dushmanta stands for his speech to the ministers. | Adds one mark; matches the card. |

## Next steps

sai's calls above, then the colour script ([`colour_script.md`](colour_script.md)) as painted keys over the layout
stills, then the built sets from P2 replace the proxies (the cameras carry over in set-local coordinates).
