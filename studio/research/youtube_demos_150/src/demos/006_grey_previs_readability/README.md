Demonstrates the Higgsfield team's grey-previs rules (lock camera and timing in flat grey, and "zoom out if the frame is just big grey shapes") as a Blender readability check on the S1E01 sc01 hermitage cameras CAM_S01..CAM_S12, plus their five-block prompt structure as a template for our motion prompts.

# 006 grey previs readability (from study 006)

## Files
- `previs_readability.py` Blender 5.x. Opens the hermitage set (or any shot .blend), switches to Workbench flat
  grey with object-colour outlines, renders one still per `CAM_S*` camera, and for each camera estimates how much
  of the frame the nearest big object fills (ray grid). Writes `readability.csv` and flags "TOO CLOSE" when one
  object covers more than `--max-fill` (default 0.6) of the frame, unless the shot is listed as a planned
  close-up (`--allow S08,S12`).
- `prompt_blocks_template.md` the five prompt blocks from the video, filled for sc01 S09 (tusk snap) as an
  example of how to order our `motion_prompts.md` and shot notes.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\006_grey_previs_readability\previs_readability.py -- --out checks\previs_grey --allow S08,S12
```
## What the result should look like
12 PNGs `S01_grey.png ... S12_grey.png` (flat grey, cavity shading, black outlines, 960x540) and
`readability.csv` with columns camera, biggest_object, fill, verdict. Wide shots like S01 should read
around 0.1 to 0.3; anything above 0.6 that is not a planned close-up should be pulled back before paintover.
