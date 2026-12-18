# Rig rules card (study 018)

1. Mesh before rigging: centred at origin, feet on Z=0, facing -Y, A or T pose, scale 1, rotation 0 (ours: hero_rig.py step 1).
2. Name every side bone `.L` / `.R`; build the left, then Symmetrize. Keep X-axis mirror on while editing.
3. Bone heads are pivots; set roll so the bend axis is consistent down each chain.
4. Knees and elbows slightly pre-bent in the rest pose, in the direction they bend; otherwise IK flips.
5. IK on the shin (or forearm), chain length 2, pole target; adjust pole angle (often -90) until the leg returns to rest.
6. IK target placed exactly at the ankle (cursor to joint, selection to cursor) so the leg does not jump.
7. Foot follows the IK control; Copy Location on the foot to the shin tail (head/tail = 1) so it cannot detach.
8. Mechanism bones (root, IK targets, poles, MCH-) have Deform OFF; recompute or repaint weights after changing that.
9. Weight paint with Auto-Normalize ON, Add brush at strength 0.2, Ctrl to subtract, Shift to smooth. Mirror groups only if the mesh is truly symmetric (our TRELLIS bodies often are not).
10. One root bone parents every top-level control; move characters only by the root; root keys linear for steady walks.
11. Custom shapes + colours (centre yellow, left red, right blue, root purple); hide never-animated bones in a bone collection.
12. Test with Alt+G / Alt+R / Alt+S to reset; a walk is contact, down, passing, up, then paste flipped.
