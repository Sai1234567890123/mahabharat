Demonstrates the video's Guilty Gear shading controls (dot-product light term, separate lit and shadow colours, rim term, inverted-hull outline, flattened face normals) rebuilt as a soft "painted 3D" version that keeps our bible's no-cel-shading rule, for the S1E01 sc01 Vyasa close-up S02 (85mm MCU) and the locked Krishna hero.

# 075 painted dot shader (from study 075, Noggi "Why Guilty Gear's 'Bad' 3D Models Look Perfectly 2D")

The video explains why Arc System Works' models look "broken" in Blender: every oddity gives the artist control.
Our bible says "no flat cartoon, no cel shading" but "soft broad value shapes, edges crisp on the silhouette and
soft inside it" with a gold key and blue shadow. The same controls give exactly that if the light/shadow step is a
wide soft band instead of a hard cut:

| Guilty Gear idea | Our version in this script |
|---|---|
| Dot product of normal and a light object's direction instead of Diffuse + Shader-to-RGB (8:03) | Same; the sun `KEY_SUN` drives the vector through drivers, so it works in EEVEE and Cycles and has no self-shadow speckle |
| Separate base (lit) and SSS (shadow) textures; shadow hue-shifted, not darkened (16:05) | Lit = albedo x gold `#FFC27A`; shadow = albedo hue-shifted toward blue `#3E5A86` |
| Hard "greater than" threshold | Map Range with a soft band (`--band 0.25`), threshold per material |
| View-dot-normal rim light (10:45) | Thin warm rim, strength 0.3, off by default on skin |
| Inverted hull outline, face lines pushed back by vertex colour (1:06, 2:20) | Solidify with flipped normals + backface-culled dark material; thickness from vertex group `outline_w` (paint 0 on the face) |
| Face normals copied from a plane / simple proxy (21:09, 22:03) | Data Transfer of custom normals from a `Head_proxy` UV sphere, after the Armature modifier so posing does not break it (24:33) |

## Files
- `painted_dot_shader.py` Blender 5.x. Builds the `PaintedDot` node group, wraps each target object's materials
  (keeps its Base Color image), adds the outline and the head proxy normal transfer, and optionally renders a still.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\krishna\model\rig\krishna_hero_v3.blend ^
  -P youtube-study\demos\075_painted_dot_shader\painted_dot_shader.py -- --objects Body,Head --head Head --render out\075_krishna.png
```
`--objects` takes mesh names (default: every mesh with an Armature modifier). `--head` names the mesh that gets the
proxy normals (a sphere fitted to its bounds). Without `--render` it saves `<file>_painted.blend` next to the input
(never over it). No network, no paid service.

## What the result should look like
Two big soft value shapes on the face and body: warm gold where the key hits, cool blue (not brown) in the shadow,
a soft 20-25 percent transition band, no speckled self-shadows on the nose and cheeks, and a thin dark outline on
the outer silhouette only (none across the face). Rotating `KEY_SUN` moves the light shapes. Compare with
`studio/cast/krishna/web/close_v2.png` (locked) for colour, not for detail.
