# Fix-layer rule card (polish pass, S and A shots)

From study 012. Use for any baked move (moves.py), any mocap from sai's phone reference, any library clip.

1. Never edit the base keys. Push the action down to the NLA first (Push Down button or the script).
2. New layer blending = **Combine** (adds rotations as quaternions, locations as offsets). Replace would overwrite.
3. A fix is four keys: hold (current pose) - offset - offset - hold. Space the first two to set how fast it eases in.
4. Copy the first key to the end to close the fix; the move returns exactly to the base.
5. One layer per idea (hand clearance, head turn, crouch depth). Name the track after the idea; mute to compare.
6. Stitching clips: line up the most similar poses (same foot down, same draw arm), key the root bone offset at the
   join, then 4 to 8 frames Blend In on the upper strip. Extrapolation Nothing on both strips.
7. Mocap jitter: select the bad bone, box-select the frames, Key > Decimate (or the script's `--decimate`).
   Check after: decimating across a contact can slide the foot.
8. Props: bow, staff and stylus ride a hand with Child Of (bows.py already does this); the other hand gets IK to an
   empty parented to the prop, chain length 2 (arm) and Rotation on, as in the video at 13:40.
9. Keep our timing rules on top: on twos for blocking, ones only for releases and impacts (pipeline step 8).
