Demonstrates the video's strongest staging (hero seen from behind, small against a huge source of light) rebuilt as a free Blender layout for our episode 13 key frame: Hanuman reveals his great form to Bhima (Vana Parva, B03C145-151), plus release-packaging notes.

# 142 colossal reveal, back view (from study 142, KTimelines AI Hanuman film)

No AI video and no frame from the video is used. This is our own layout following the bible's "tiny figure
against colossal sky" and "locked symmetrical frames for the sacred" rules.

## Files
- `colossal_reveal.py` Blender 5.x script that builds the frame in an empty scene or on an opened set:
  - Bhima stand-in (or `--hero <object>` if a rig is loaded) at frame-left third, seen from behind, 1.85 m.
  - Hanuman's great form as a 40 m silhouette (simple primitive body + tail curve) on the far ridge, lit from
    behind by a low sun so it reads as a rim of gold (`#FFF1C2` core, `#FF8A1E` rim, the bible's sun glow).
  - Painted-sky stand-in: gradient world cream to blue (`#F4E6C8` to `#A9C4DD`), volume haze between hero and
    giant for scale, banana-grove (kadali) cards in the foreground per the Vana Parva setting.
  - Camera 24 mm, low, locked, centred on the giant (sacred = symmetric); renders 1280x720 EEVEE and a 9:16
    crop check (subject inside the centre band).
- `release_packaging.md` chapters, subtitles and title rules taken from the video's packaging.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup ^
  -P youtube-study\demos\142_colossal_reveal_backview\colossal_reveal.py -- --out renders\e13_reveal
```

## What the result should look like
`e13_reveal_16x9.png`: a dark small Bhima from behind at lower left, a banana-leaf frame in the corner, haze
layers, and a huge seated monkey silhouette on the ridge with a hot gold rim and a soft halo; `e13_reveal_9x16.png`
shows the giant fully inside the vertical band. It is a layout for sai's paint-over (step 3), not a final.
