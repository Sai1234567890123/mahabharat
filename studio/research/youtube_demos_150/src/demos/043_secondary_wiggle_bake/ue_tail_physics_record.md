# Unreal 5.9 alternative (video 3:48-4:06): physics asset, simulate, record, apply back

Use when the secondary motion must react to the set (a banner hitting a chariot rail, a scarf on Karna's
shoulder in wind) rather than only to the body.

1. Content Browser: right-click the hero's Skeletal Mesh > Create > Physics Asset. Keep bodies only on the chain
   (sash, banner cloth bones); set the body bones to Kinematic and the chain to Simulated.
2. Constraints: limit swing to about 30 degrees (same as the wiggle amplitude) and add angular damping 0.2.
3. Place the hero in the shot's Level Sequence with the body animation; on the Skeletal Mesh component set
   "Simulate Physics" only for the chain via "Set All Bodies Below Simulate Physics" in the actor's Construction Script.
4. Window > Cinematics > Take Recorder: add the actor, record the play-in-editor run of the shot.
5. Bake the recorded take to an Animation Sequence and drop it on the hero's track as an additive layer, or export
   FBX back to Blender and keep it in the shot .blend as the 'WIGGLE' NLA track.
Cost: free. Keep the chain on twos after baking if the shot is blocked on twos (bible step 8).
