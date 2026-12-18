Demonstrates study 119's height line-up and per-scene "anchor still" rules in Blender for S1E01 sc01 (Vyasa, Ganesha, Brahma; shots S03, S06, S10).

# 119 height line-up and anchor stills (from Jack Vs. AI, claymation AI pipeline)

The video's biggest quality jump came from two cheap steps before any video generation: a height comparison
line-up of the whole cast, and an anchor image per scene with everyone already placed. Without them the model
duplicated a child, teleported a monster and got sizes wrong. We have no AI video, but the same two pictures stop
scale and staging errors in our layout and paintover work.

## Files
- `height_lineup.py`: `--mode lineup` renders an orthographic line-up at passport heights with 10 cm bars;
  `--mode anchor --shot S06` drops seated stand-ins at their staging marks and renders the shot camera.
- `anchor_checklist.md`: what an anchor still must show before blocking starts.

## Run on sai's PC
```
blender -b C:\Users\dharm\MahabharatBuild\hermitage\hermitage_set.blend -P height_lineup.py -- --mode lineup
blender -b C:\Users\dharm\MahabharatBuild\hermitage\hermitage_set.blend -P height_lineup.py -- --mode anchor --shot S06
```
Expect `lineup_S1E01.png` (three coloured stand-ins: Vyasa shortest, Ganesha and Brahma taller) and
`anchor_S06.png` (Vyasa left, Ganesha right of the altar, 35mm wide). Not run here (no Blender in this container).
