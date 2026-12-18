# Layout order (from study 039), for an Unreal version of a Blender set

1. Plan first: render the Blender plan (`render_topdown_plan.py`) and lay it in at true scale. Never eyeball scale.
2. Zones: drop the manifest's staging points before any sculpting; the shots depend on them.
3. Landscape: sculpt and paint layers (earth, grass, path) over the plan; add water with the built-in water system.
4. Paths and roads: spline meshes from two small pieces, not hand-placed tiles.
5. Dressing: procedural foliage volume for edges; hand-place only hero props in camera.
6. Interiors: separate interior set, hidden until a trigger box (or the shot's camera cut) shows it. On a film set we
   usually only need it per shot: use sublevels or Sequencer visibility tracks instead of gameplay logic.
7. Licences: log every bought, commissioned or ripped asset. FilmCore used assets ripped from other games, which our
   rules forbid; only CC0 / Fab / our own meshes (`world/hermitage/LICENSES.md`).
