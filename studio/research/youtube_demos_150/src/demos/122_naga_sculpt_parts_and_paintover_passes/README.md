Demonstrates study 122's creature-sculpt habits (silhouette first, separate parts, low-poly hard accents, stamped scales) and its final Krita paintover over render passes, aimed at @karkotaka the Naga prince (S4E12 sc10, no model yet) and reusable for any hero head repair or the S1E01 key-frame paintovers.

# 122 Naga sculpt parts and paintover passes (from David P, "Blender - LEVIATHAN Creature 3D Sculpt (Timelapse)")

A wordless 11-minute timelapse. Order seen: one blob for the silhouette; separate objects for body, eyes, teeth
and tongue; multires (level 4, about 33M faces) on the body; low-poly crystal plates placed and mirrored rather
than sculpted; scales stamped with an image-texture brush; final image composed in Krita from render layers.

## Files
- `sculpt_parts_setup.py`: builds `karkotaka_sculpt_v1.blend` with a coiled body tube (remeshed, multires ready),
  eye, fang and tongue parts, mirrored low-poly hood plates, and an empty image brush texture for a scale alpha.
- `paintover_passes.py`: clay, AO, normal and mist passes as PNGs with our gold key and blue fill, for Krita.

## Run on sai's PC
```
blender -b -P sculpt_parts_setup.py -- --out C:\Users\dharm\MahabharatBuild\cast\karkotaka\karkotaka_sculpt_v1.blend
blender -b C:\Users\dharm\MahabharatBuild\cast\karkotaka\karkotaka_sculpt_v1.blend -P paintover_passes.py -- --out C:\Users\dharm\MahabharatBuild\paintover\karkotaka
```
Expect a grey coiled serpent with a raised neck, two eye spheres, fangs, a tongue and four hood plates per side.
Then sculpt by hand. Not run here (no Blender in this container). The scale alpha must be CC0 or self-made.
