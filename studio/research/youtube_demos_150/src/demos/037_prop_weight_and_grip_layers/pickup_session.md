# Pickup session card (study 037: cheap capture for placeholders and pickups, never the whole film)

Use for: phone or low-cost sensor capture of one move, as a placeholder or a pickup for a library move
(`studio/tools/blender/moves.py`). The real performance still gets hand polish on S and A shots.

## Before you record
- [ ] Prop has real weight: a broom handle with 1.5 kg taped at the grip for the bow (A04, A06); a 20 cm dowel for
      Ganesha's stylus (S08); a cushion at seated height for Vyasa (S01, S02, S10). Panel advice: plastic props make
      arms too fast; tape weights on.
- [ ] Furniture at the right height: mat = floor, Ganesha's writing board 0.2 m.
- [ ] One clear eyeline mark per shot (study 035 pitch angles: S03 Vyasa looks up about 28 degrees).
- [ ] Three takes minimum; name them `<shot>_<move>_t1..t3`.

## After
- [ ] Hands: do not trust captured fingers. Apply a grip from `grip_library.json` with `prop_weight_layer.py --grip`.
- [ ] If the prop was light, add `--mass` so the arm lags and sags like the real object.
- [ ] Clean feet (lock to floor) before anything else; then timing; then secondary motion by hand.
- [ ] Keep the raw take; all fixes live on NLA layers (study 012 demo).
