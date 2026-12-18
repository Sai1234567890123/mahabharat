Demonstrates the one useful lesson of ActiveMindGamer's rigging livestream (every AI-generated character must be brought to real height at object scale 1, with the armature measured separately from horns/crowns, before rigging and export) as a cast-wide scale audit for our TRELLIS heroes, targeting the S1E01 trio (Vyasa, Ganesha, Brahma) and the teaser heroes before `hero_rig.py`.

# 150 cast scale audit (from study 150, ActiveMindGamer)

In the stream, characters arrived in Unity at random sizes because each AI mesh had its own scale; he fixed them one
by one, by eye, and was misled twice because Blender's Dimensions panel shows the last selected object (mesh with
horns 2.44 m vs armature 2.04 m). Our passports already give heights ("Height 170 cm") and demo 119 renders a
line-up; what is missing is the automatic step that makes every hero file actually match.

## Files
- `scale_audit.py` Blender 5.x, headless. For each `.glb`/`.blend` given (or every file in a folder):
  1. measures the body height: ground (lowest vertex) to the crown of the head, ignoring objects whose names match
     `--ignore` (default: crown, horn, hair_up, halo, weapon, bow) so a tall crown does not shrink the hero;
  2. reads the target from the passport (`studio/cast/<hero>/passport.md`, first "Height NNN cm"), or `--height`;
  3. scales all objects about the origin so the body height matches, puts the feet on Z = 0, applies scale
     (object scale 1, including the armature), and checks that the armature height matches the mesh within 2 %;
  4. writes `scale_report.csv` (file, hero, measured m, target m, factor, armature check) and, with `--fix`,
     saves `<name>_scaled.blend` next to the input (never overwrites, folder law 1).

## Run on sai's PC
```powershell
cd C:\Users\dharm\MahabharatBuild\cast
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P scale_audit.py -- --cast-root C:\Users\dharm\MahabharatBuild\repo\studio\cast --files vyasa\vyasa_body.glb ganesha\ganesha_body.glb brahma\brahma_body.glb --fix
```
Then pass the same heights to `hero_rig.py` (its last argument) and run demo 119's line-up to see them together.

## Expected result
`scale_report.csv` with one line per hero; factors near 1.0 mean the file was already right. Anything over 5 % off
or an armature mismatch is flagged `FIX`. After `--fix`, every `_scaled.blend` shows Scale 1, 1, 1 on every object
and the right height in the N panel with the body mesh selected.
