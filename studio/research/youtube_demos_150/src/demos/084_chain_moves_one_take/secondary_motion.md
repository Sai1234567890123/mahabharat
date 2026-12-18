# Secondary motion notes (study 084, 10:17-12:22)

Two more tricks from the video that cost nothing and suit our heroes. Not scripted here; listed so the owner lane
can decide.

## Wiggle bones for hair and cloth ends (10:36)
- The video uses the free Wiggle Bones add-on: a small armature down each braid, select the bones, key them once
  on the first frame (required), Alt+click "bone tail" to set all at once, add the body mesh as collider, copy to
  selected, then reset physics on frame 1 and bake with everything selected except the parent.
- Ours: Arjuna's and Karna's hair, the angavastram (upper cloth) ends and the dhoti pleat tail. Matters in A14-A15
  (the head hit and rise) and A16 (Karna's jump). Cheaper and steadier than cloth sim for loose ends.
- Check the add-on licence and that it supports Blender 5.3 before installing on sai's PC.

## Vegetation that reacts (11:49)
- Low-poly proxy of the plants, bottom vertices in a pin group, cloth sim with the characters as colliders; the
  high-poly plants follow the proxy with Surface Deform, then Corrective Smooth removes odd bends.
- Ours: Kurukshetra grass under falling bodies and wheels in close shots (A16 Karna's sinking wheel), and the
  Khandava forest in S2E08. Only where the ground is in frame and close; the wide shots do not need it.

## Glowing plants (11:36)
- Emissive texture on a flower model with volumetric fog. The bible limits glow to fire, sun and energy, so for us
  this applies only to divine moments (for example Khandava fire light catching leaves), never to ordinary plants.
