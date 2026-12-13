# Krishna head: Blender pipeline (open source)

The goal is an animation-ready Krishna head that matches the approved close-up, using free, open-source tools only: Blender 5.2, MPFB2 and official Blender extensions.

The video sai shared ("Why Every AI Company Is Suddenly Obsessed With Blender", youtu.be/jjULxCOa044) could not be read here. Only its title was available, so nothing below comes from it.

## Current state (16 Oct 2026)

| Version | What it is | Match to reference |
|---|---|---|
| First TRELLIS head | Raw scan, closed mouth | 31.5% |
| 1024 head (13 Oct) | TRELLIS bust: best crown, hair and brows; closed, fused mouth | 74.0% |
| v27 | MPFB2 face inside the 1024 crown and hair; teeth, tongue, 52 ARKit keys | 65.2% |
| v35 (`k35.blend`) | v27 plus clean eyes, 1024 brows and a wider jaw; lower teeth follow the jaw | not yet audited |

The scores are averaged gemini-4-argon feature scores. They are relative measures, not pixel-accurate matches.

## Installed add-ons

All of these come from extensions.blender.org and are installed in Blender 5.2.

| Add-on | What it does for us |
|---|---|
| MPFB 2.0.18, with the CC0 system assets and faceunits01 | Clean human base head with lips, eyelids, eyes, teeth, tongue and the 52 ARKit face units |
| ARKit Blendshape Helper (`arkit_blendshape_tools`) | Checks and renames the 52 ARKit keys so the GLB works with face tracking |
| Mesh Expression Retargeter (`mesh_expression_retargeter`) | Transfers expressions from one mesh to another, for example from the MPFB face to the 1024 head |
| Shape Key Helper (`shape_key_helper`) | Mirrors and repairs shape keys, including left and right symmetry |
| ShapeKey Copy (`copyshapekeys`) | Copies shape keys between meshes |
| Apply modifier with shape keys (`apply_modifiers_with_shape_keys`) | Applies Subdivision or Smooth modifiers without losing the expression keys |
| PolyQuilt Retopology Tool (`PolyQuilt_Fork`) | Hand retopology of the lip edge loop and the crown rim |

Not usable: the Lip Sync add-on (`iocgpoly_lip_sync`) installed but needs Python 3.10 or 3.11, and Blender 5.2 uses 3.13.

Paid tools such as Faceit, Auto-Rig Pro and Quad Remesher are not used.

## Studio procedure (how artists do it)

1. **Reference lock.** Measure the approved close-up: eyes (439, 450) and (590, 450), brow line y 417, nose base (514, 624), lip line y 697, mouth corners (446, 695) and (578, 694), chin (514, 852), jaw width 310 px. These come from Agent 1's measurements.
2. **Head mesh.** Keep the 1024 head for crown, hair, brows and silhouette. Use a clean face mesh, MPFB2, for the area that has to move: lips, eyelids and jaw.
3. **Mouth.** Teeth, gums, tongue and mouth cavity are separate meshes. The upper arch is fixed to the head bone. The lower arch, tongue and lower lip follow the jaw. Artists cut the mouth opening by hand with the knife tool and add a lip edge loop. Scripts cannot do this cleanly on a scan mesh, which three attempts on 16 Oct confirmed.
4. **Expressions.** Use the 52 ARKit keys from MPFB2's faceunits. Use Mesh Expression Retargeter to carry them onto another face mesh if needed. Check each key alone at full and half value.
5. **Texture.** Project the approved photo onto the face per pixel, matched feature by feature. Remove the photo's lighting. Use dark irises and no opaque eyelash strips.
6. **Lighting for review.** Three area lights, Standard view transform, exposure −0.9. This is the "lit25" setup.
7. **Audit.** One gemini-4-argon audit per round, using GCP ADC only, comparing renders with the approved close-up.

## Script plan (next round)

These are run headless as `blender -b file.blend --python script.py`. Each works on a copy, never on the original.

1. `mouth_inner_lip.py`: push MPFB's inner upper-lip sheet 4 mm behind the upper teeth so they show when the jaw opens, and raise the tongue 3 mm. This is the open item from v35.
2. `retarget_expressions.py`: optional. Use Mesh Expression Retargeter to transfer the MPFB jawOpen, smile and pucker keys onto the 1024 face, once a hand-cut mouth exists.
3. `arkit_check.py`: run ARKit Blendshape Helper to confirm all 52 key names, then export the GLB.
4. `render_lit.py`: render closed, half and open, the 10 expressions and three views with the lit25 rig.
5. `audit.py`: one gemini-4-argon audit against the approved close-up.

## Files

- Current best: `scratchpad/v27/k35.blend`, with renders in `scratchpad/v27/out35/`.
- 1024 head with the mouth parts fitted but the cut not clean: `scratchpad/h1024/out2/krishna_1024_mouth.blend`.
- Mouth reference image: sai's open-mouth render showing teeth and tongue.
- Nothing has been pushed to PR #4.
