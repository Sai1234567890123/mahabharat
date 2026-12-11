# S1E01 `sc02` layout v1 (prasanna agent, 2026-12-11)

Layout pass for story scenes 07-09 (the hunter king, Kanwa's hermitage, the maiden): 13 shots, 85 s. Same method as
[`../sc01/layout.md`](../sc01/layout.md). Task T09 on the Task queue (#59).

- **Script:** [`layout_sc02.py`](layout_sc02.py). Opens `world/hermitage/hermitage_set.blend` read-only. Scenes 08-09
  play on it as Kanwa's asylum; scene 07 uses the proxy city gate and forest road from
  [`blockout_sc02.py`](blockout_sc02.py) (imported as a module, so the two scripts never drift apart). It adds
  proxies per shot (walking ones keyframed), 13 animated cameras `LAY_<id>_<panel>`, markers bound to cameras over
  frames 1-2040, and renders 13 stills and a contact sheet. Run: `blender -b -P layout_sc02.py -- --render`.
  Checked here with the `bpy` 5.3.1 wheel (Cycles CPU, 16 samples, 640x268).
- **Outputs:** `layout/` (git-ignored): stills, `contact_sheet.png`, `layout_sc02.blend` with `--save`.
- **Cameras and staging:** [`set_cameras.md`](set_cameras.md).
- **Data:** `shots.json` `blockout` now holds, for H05-H13, `on`, `cam`, `target`, `marks` (characters) and `extras`
  (minister, priest, attendant, army, seated Brahmanas), each `[x, y, facing(, x2, y2)]`. H01-H04 keep their
  blockout anchors (`on: proxy`). `blockout_sc02.py` still runs as before; it ignores the new keys.

## What the layout found

1. **Kanwa's hut had to move to the other side.** The set's only hut stands at `(-4.9, -2.0)`, frame LEFT of every
   camera that looks north over the river, with its door facing south-east. The scene's screen direction puts
   Shakuntala and her hut on the RIGHT. Looking the other way (south) shows the empty plain at the set's edge. So
   the layout adds Kanwa's hut as a copy of the set hut at `(4.6, -2.4)`, door south-west, inside the layout file
   only. The set's hut stays as a neighbour's hut. **P2 handoff:** make this a real, second hut in the set
   (`studio/handoffs/2026-12-11_P3-to-P2_kanwa-asylum-dressing.md`).
2. **One set plays two hermitages in one episode.** Vyasa's (sc01) and Kanwa's (sc02/sc03) are the same set. The
   handoff also asks for a Kanwa dressing: two or three more huts, Ganguli's "thick carpet" of fallen flowers (8655-8656),
   flowering trees, and no scribe props. The layout cameras avoid the sc01 scribe corner except H08, where sc01's
   mats and palm leaves read as the Brahmanas' seats.
3. **H08 first framing was blocked by the set hut.** The steadicam path behind the king ran past the hut wall. Moved
   south; the king, minister and priest now walk north-east past the hut toward the altar.
4. **H12 and H13 reframed.** H12 (85 mm close-up) was a profile; it now sits over Shakuntala's left shoulder for a
   three-quarter front on the king. H13 cut the king off at frame left; pulled back to hold both.
5. **The south edge.** The set is 110 m square but dressed only toward the river. Every hermitage camera looks
   north-ish; H07 (army halted on the plain) is the one shot that looks south on purpose, and the bare plain is what
   the card wants there.
6. **Scene 07 is still proxy.** There is no Blender city gate or forest road (the matched world,
   `/Game/ForestRuins`, is built in Unreal by `world/forest/`). The four shots are framed on the proxies: H01 and H03 are `ai` (driven by these frames), H02
   and H04 need a set before animation. Noted in the same handoff.

## Not changed (sai's calls carried from the canon check)

Route split (4 `ai`: H01, H03, H05, H06), the H04 hunt without killing on screen, and the H07 "signs of royalty"
staging are as `canon_check.md` proposes; the layout follows them and changes none.

## Next

sai reads this file and the contact sheet. Then the colour script ([`colour_script.md`](colour_script.md)) and the
Dushmanta and Shakuntala looks replace the proxies; P2's Kanwa dressing replaces the copied hut.
