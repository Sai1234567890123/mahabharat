Demonstrates study 043's "wiggle on top of mocap/keys" secondary-motion layer as a Blender bake for our heroes' sashes, dhotis, scarves and banners (teaser shots A04-A08 chariot and draw shots; S1E01 sc01 S09 Ganesha and S11 crane up), plus the Unreal physics-asset route he used for tails.

# 043 secondary wiggle bake (FilmCore, "I Remade the BEST Godzilla Scene")

FilmCore remade a game intro in 30 days: hand-sculpted scales in ZBrush, Xsens mocap retargeted to a monster rig,
then "the special sauce": wiggle bones on spines and thighs so the creatures feel heavy, and a physics asset in
Unreal for the tails whose motion he recorded and applied back. Other monsters were keyed by hand; a MetaHuman
fisherman got mocap too. For us the transferable piece is the secondary layer: our hero cloth ends and the
chariot banners are keyed or blocked on twos and look stiff without follow-through.

## Files
- `wiggle_bake.py` Blender 5.x: damped-spring lag on any bone chains, baked to an NLA Combine track `WIGGLE`
  (non-destructive; `--twos` keys it on twos with constant interpolation). Settings mirror the Wiggle Bone panel.
- `ue_tail_physics_record.md` the Unreal 5.9 physics-asset + Take Recorder route for set-reactive cloth.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <shot>.blend -P ^
  youtube-study\demos\043_secondary_wiggle_bake\wiggle_bake.py -- --rig arjuna_hero_v4 ^
  --chain "<sash bone 1>><sash bone 2>><sash bone 3>" --stiffness 0.2 --damping 0.2 --amp 30 --gravity 0.5 --twos --save
```
List the chain bone names first (Outliner > Armature; our rigs may need 2-4 extra bones added on the sash and the
dhoti back panel by `studio/tools/blender/hero_rig.py`). For banners built by `studio/tools/blender/banners.py`,
use the cloth bones it creates. Free, seconds per shot. Use `--save` only on a copy of the shot file.

## What the result should look like
Playing the shot, the sash ends now trail the torso turn by a few frames, overshoot slightly and settle; during the
chariot gallop the banner cloth sways behind the pole instead of moving rigidly with it. Muting the `WIGGLE` track in
the NLA editor returns the original animation exactly. Raise `--stiffness` for silk (fast, small), lower it and
raise `--gravity` for heavy cotton or the trunk tip.
