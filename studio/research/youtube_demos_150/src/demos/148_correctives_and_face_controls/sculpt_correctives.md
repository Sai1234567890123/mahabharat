# Sculpting the correctives (manual, about 10 minutes per hero)

1. Action `ROM_test`, frame 30 (both elbows at 140 degrees). Select the body, Shape Keys, pick `fix_elbow_L`.
2. Shape key panel: enable "Edit mode shape key" (pin) so you sculpt on the deformed mesh.
3. Sculpt mode, Grab + Inflate, small radius: make the elbow point protrude and pull the overlap of upper and lower arm
   apart. Mirror X for `fix_elbow_R`, or repeat.
4. Frame 50 (knees 120 degrees): same for `fix_knee_L/R` (point the knee, restore the back-of-knee crease).
5. Check: scrub 1-80. Values should go 0 to 1 smoothly; if the fix pops, widen the driver range in the script.

Rules from the course: correctives only after modelling, rigging and weights are final; weight problems are fixed with
weights first (front faces only off, projected falloff, smooth with 1 iteration, normalise), shapes only for what
weights cannot do (volume, pointy elbows). Keep the deform bones (DEF) separate from controls and mechanics (CTL, MCH);
Rigify already does this.
