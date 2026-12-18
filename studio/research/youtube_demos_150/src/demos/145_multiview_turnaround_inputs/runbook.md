# Billed step runbook (needs sai's approval line first)

Where: the spot L4 VM `krk-trellis-l4` (see `studio/tools/trellis/README.md`, about USD 0.25 to 0.30/h) or the 5090.
Not the GTX 1650 (4 GB; Pixal3D multiview needs 8 to 12 GB, 6 to 8 GB with texturing bypassed).

1. Install/update ComfyUI and VisualBruno's ComfyUI-Trellis2 nodes; download Pixal3D multiview, TRELLIS.2
   shape/texture VAEs, DINOv3 (int8 where offered).
2. Mesh texturing workflow: mesh = our GLB exported from the rig (must have a material), images = `mv_0..3.png`,
   config = azimuths `0,180,90,-90`, elevations `0,0,0,0`, fov 20 (from `multiview_config.json`), UVs on.
3. Or shape generation from views (new prop or side character): shape steps 50, sparse structure steps 50,
   texture steps 50; fill holes with meshlib on.
4. Copy back GLB + log; stop the VM; log minutes and cost in `studio/log.md`. 60-minute ceiling.
5. In Blender: check faces (faceting), fill holes, retopo before rigging; never animate the raw mesh.
