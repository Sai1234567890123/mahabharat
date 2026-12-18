# Polish pass for one S or A shot (from study 080)

Order of work with `ref_pose_kit.py` open on the hero. Grades from `shots.json`; B and C shots skip steps 4-6.

1. **Reference first.** The take plays beside the hero in camera view. Mark contact, release and hold frames on the
   timeline (M) before touching a key.
2. **Pose to pose.** Key the 3-6 storytelling poses only (pose assets make this click-and-blend). Step interpolation
   (graph editor, T > Constant) to judge timing alone. Pipeline step 8: on twos; impacts and releases on ones;
   anticipation 4-8 frames.
3. **Camera test.** Judge each pose only through the shot camera (`demos/078_per_hero_light_rig/camera_test.md`).
4. **Splines.** Back to Bezier; read the motion paths on wrists and weapon tip; fix arcs, not curves.
5. **Layered live passes.** Auto-key on, keying set = one channel group (e.g. head rotation), play and move the
   control by hand for a natural pass; then Alt+O to smooth. Never record on top of keyed channels of the same set.
6. **Secondary.** Wiggle bones on hair, dhoti ends, banners, then bake to a duplicate action (study 069 demo).
7. **Dailies.** Render a version with `demos/077_dailies_loop/dailies.py`.

Check before dailies: no foot slide on planted feet; hands meet the bow where the reference does; the hold at the
end of the shot is a real hold (2-4 frames of moving hold, not frozen).
