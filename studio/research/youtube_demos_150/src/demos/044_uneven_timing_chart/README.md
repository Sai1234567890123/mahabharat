Demonstrates study 044's timing lesson (ones vs twos vs threes, and Ghibli's uneven spread of drawings: long holds, then a fast glide through the key action) as a Blender script plus per-shot timing charts for S1E01 sc01 (S01-S12, with S09 the broken-tusk snap as the S-grade example).

# 044 uneven timing chart (StudioBinder, "The History of Animation")

The video is a survey (traditional, rotoscope, anime, stop motion, cutout, 3D). Most of it is history we know. The
part we can use is the timing comparison at 11:52-13:19. US features animate on ones or twos; anime is mostly on
threes, with more detail per drawing; and a Ghibli producer describes 8 cels per second spread unevenly, one held
long and the rest spent on the motion. Our pipeline already says "block on twos, releases and impacts on ones, hold
anticipation 4-8 frames" (step 8). This demo makes that a per-shot chart that can be applied and removed in one command.

## Files
- `step_chart.py` Blender 5.x: adds Stepped Interpolation F-curve modifiers per frame range (1, 2, 3, 4 or
  `hold`) to the rig's action. Nothing is baked; delete the modifiers to go back to smooth.
- `timing_charts.json` first-pass charts for sc01 S01-S12 by grade (S/A uneven, B twos, C holds), with the reason
  for each.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <sc01 S09 shot>.blend ^
  -P youtube-study\demos\044_uneven_timing_chart\step_chart.py -- --rig <Ganesha rig or stand-in> --shot S09 --save
```
Run on a copy of the shot file. The camera is not stepped (only `--rig` and `--also` objects), so moves stay smooth,
as the anime camera does. Free, seconds.

## What the result should look like
Scrubbing S09: the failing-pen motion moves on twos, then a dead-still held drawing for 8 frames, the tusk snap
in six single frames, a 4-frame hold under the flash, then twos again. The console prints the drawings per second
(about 12 for twos shots, fewer for shots with long holds), so sai can see how much hand polish each shot needs.
