Demonstrates study 050's raster vs ray-traced trade-off (speed, and temporal "boiling" from low ray counts) as a Blender 5.x benchmark on the GTX 1650, first target S1E01 sc01 S02 (Vyasa close-up, a held C shot) in the hermitage set.

# 050 Raster vs trace bench (Linus Tech Tips, "Ray Tracing is MANDATORY Now")

The video's two practical points for us: "RTX on" costs real hardware time, and low ray counts accumulate over
frames and boil, which screenshots hide. Our render PC is a GTX 1650 (no RT cores). This script measures the
choice on our own frame instead of guessing.

## Files
- `raster_vs_trace_bench.py` Blender 5.x: renders the same camera and frame range in up to 4 setups
  (EEVEE raster; EEVEE with ray tracing on; Cycles 16 spp + OpenImageDenoise; Cycles 64 spp + OIDN), records
  seconds per frame, then measures *flicker* on a held shot: mean absolute pixel change between consecutive frames
  while nothing moves. Writes `bench_050.csv` and the frames, so a 3-frame loop can be eyeballed too.
- `bench_table.md` the table to fill and the decision rule.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b mahabharat\world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\050_raster_vs_trace_bench\raster_vs_trace_bench.py -- --camera CAM_S02_vyasa_cu --frames 3 --out out\050
```
At 960x540 the four setups x 3 frames take roughly 10 to 30 minutes on the GTX 1650 (Cycles on CUDA; add
`--cpu` to force CPU). Free. The set file is not saved.

## What the result should look like
`out\050\bench_050.csv` with one row per setup: seconds per frame and a flicker score. Expect EEVEE raster to be
fastest with flicker near 0; Cycles 16 spp + OIDN to show the highest flicker (denoiser guesses differently each
frame on the beard and smoke); Cycles 64 spp lower. If a setup's flicker is above the paper-grain level we add in
step 11 (about 0.004 here), it is not safe for held shots.
