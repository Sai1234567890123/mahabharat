# Body animation pass

Rigs and demo animation for every 3D asset in the repo that can move, built with
the studio process in [GUIDE.md](GUIDE.md): blocking (stepped keys), spline, polish,
then baked secondary motion, with a measured contact check on every clip.

- [GUIDE.md](GUIDE.md): how film studios animate bodies, mapped to Blender 5.3 and
  UE 5.8, free tool picks, mocap licences, and the per-shot checklist.
- [INVENTORY.md](INVENTORY.md) / `INVENTORY.csv`: every 3D file in the repo,
  sorted into character, movable prop, game prop, static (with the reason), source
  mesh or superseded version. Made by `inventory.py`.
- [RESULTS.md](RESULTS.md): one row per rigged asset with its demo video and the
  contact check measured on it. Made by `results.py`.

Renders, demo `.blend` files and frames are not in git. They are written to
`/mnt/project-files/body-anim/<group>/<asset>/` (`_demo.mp4`, `_key.png`,
`_demo.blend` with the rig and named actions, and a json report).

## Scripts

All run headless with Blender as a Python module (`pip install bpy==5.3.1`), CPU
Cycles, for example `python3 -I studio/tools/blender/body_anim/props_rathas.py`.
Each script takes asset names as arguments; with none it does its whole group.

| Script | What it rigs | Clips in the demo |
|---|---|---|
| `char_demo.py` | Rigify hero (used for Karna) | idle, walk, bow draw and release |
| `char_arjuna.py` | Arjuna hero v4 | idle, walk, bow draw and release with string vibration |
| `char_arjuna_bare.py` | Arjuna bare hero | idle, walk, punch combo, grapple |
| `char_krishna.py` | Krishna hero v3 | idle, walk, chakra throw, blessing |
| `char_shalya.py` | Shalya hero | idle, walk, spear thrust |
| `char_horse.py` | white horse rig | walk into trot, hooves locked in stance |
| `passes.py` | Karna | the same shot at blocking, spline, polish and secondary, side by side |
| `retarget_bvh.py` | Arjuna | CMU mocap walk and fight retargeted and cleaned (filter, foot lock, ground fix) |
| `props_rathas.py` | 7 chariots | roll in with wheel rotation from distance over radius, flag secondary |
| `props_carts.py` | carts, yokes, wheels, tack rack | roll or carry with strap swing |
| `props_carried.py` | palkis, doli, howdahs | carried bob, body lag, curtain and tassel springs |
| `props_banners.py` | 6 dhvaja banners | wind wave on a bone chain, pole held still |
| `props_bows.py` | 3 bows, 6 arrows, volley | draw, limb bend, release, arrow flight and stick |
| `props_blades.py` | swords, shields, spears | slash, block, thrust, tassel springs |
| `props_heavy.py` | maces, axes, tridents, vajras, ankushas, plough | heavy swing with anticipation and ground impact |
| `props_divine.py` | conches, chakras, pashas | spin and return, rope chain, conch lift and settle |
| `props_regalia.py` | drum, umbrellas, chamara, targets | strike, spin, fringe and hair springs, arrow hits |
| `props_ritual.py` | dice, bells, hanging lamp, churn, pestle, winnow, garland, feather | dice roll and settle, bell clappers, chain sway, churning; the rest listed static in `static_list.csv` |
| `props_game.py` | game-ready chariot, Gandiva, mace (FBX) | drive over bumps, draw, swing |
| `arch_movables.py` | fort gate, teak door, Hastinapur banner poles | doors open with a lag between leaves, banner wind |

## What is left

- Faces belong to the facial animation work; the body rigs here leave face bones alone.
- The Hastinapur gopura and palace gates are one placeholder slab with no door
  leaves, so they stay static until the studio finish pass models the doors.
- Unreal side (Control Rig, IK Retargeter, Motion Matching) is described in the
  guide but was not run here, since there is no Unreal build on this machine.
- Demos are 400 to 640 px previews rendered on a 4-core CPU with low samples and
  on twos or threes. Final quality renders need the GPU workstation.
