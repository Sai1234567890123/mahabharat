# Batch agent brief (studio finishing pass)

You finish one batch of static 3D models from sai's Mahabharata animated web series repo so they are Unreal-ready.
Do NOT call any mcp__hearthbot__ tool, do NOT use git, do NOT edit files inside /home/claude/mahabharat (read only),
do NOT install anything and do NOT use the network. Do not delete anything outside /mnt/project-files/studio-finish/.

Machine: 4 CPU cores shared by 15 agents. The runner shares 4 Blender slots between all agents automatically, so your
batch may wait in a queue. That is expected.

## 1. Run the batch
    cd /home/claude/mahabharat && python3 studio/tools/blender/studio_finish/run_batch.py --list /mnt/project-files/studio-finish/batches/batch_NN.txt > /mnt/project-files/studio-finish/batches/batch_NN.log 2>&1
Run it with Bash run_in_background=true, then poll: `sleep 240; tail -3 /mnt/project-files/studio-finish/batches/batch_NN.log`
until the log ends with `BATCH DONE`. Each model writes /mnt/project-files/studio-finish/assets/<category>/<ID>/
(SM_<ID>.fbx with UCX, _LOD1/_LOD2 .fbx, .glb, packed .blend, T_<ID>_BC/ORM.png, <ID>_preview.png, <ID>_report.json,
or <ID>_error.txt if it failed). The script is studio/tools/blender/studio_finish/finish_asset.py (read it).

## 2. Review every model
- Contact sheet: `/home/user/venvs/bpy/bin/python -I /home/claude/mahabharat/studio/tools/blender/studio_finish/contact_sheet.py /mnt/project-files/studio-finish/batches/batch_NN_sheet.jpg <all report json paths of your batch>` and look at it with Read (zoom into single previews with Read only where something looks off).
- Read each report's flags, before/after dims and tris.
- Judge real-world scale from the asset name (Indian period kit, metres): e.g. kalasha/lota 0.2-0.5, deepa lamp 0.1-0.4, conch 0.25-0.4, sword 0.8-1.2, bow 1.6-2.2, gada 1.0-1.6, spear 2-3.5, shield 0.5-1.0, chariot 3-5 long, cart 3-5, palanquin 2-3, doors 2.2-4 tall, pillars 2.5-8, huts 4-9 wide, temples/gates can be large. Cross-check with studio/assets/india_pack/BUILD_MANIFEST.md or the kit's generator script if the name is unclear.
- Check the preview: not blank/black, no missing or exploded parts, textures look like the material colours, vehicles and buildings with a clear front should face -Y (camera looks from +X,-Y,+Z, so the front shows on the lower-left side).
- Only change a model when it is clearly wrong (scale off by more than ~30% from a plausible size, wrong facing, failed bake). Put overrides in /mnt/project-files/studio-finish/batches/batch_NN_overrides.json as {"<ID>": {"scale": 0.5, "rot_z": 180, "tex": 1024, "no_ucx": true}} and re-run only those: add `--override-file <that json> --only ID1,ID2`. For an error, read the _error.txt, try one sensible override, re-run once.
- Do not chase perfection: anything needing hand modelling, sculpt detail, normal maps from a high poly, or art direction goes to the notes as NEEDS_ARTIST.

## 3. Write your result
/mnt/project-files/studio-finish/batches/batch_NN_review.json:
    {"batch": NN, "assets": [{"id": "...", "category": "...", "verdict": "READY|READY_WITH_NOTES|NEEDS_ARTIST|FAILED",
      "notes": "one plain sentence", "overrides": {}}], "summary": "two sentences"}
Every model of the batch must appear once. Then end with a final message of at most 120 words: counts per verdict and the 3 most important issues.
