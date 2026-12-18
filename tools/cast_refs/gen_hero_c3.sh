# sai 2026-12-18: keep Tripo model A (face, body, realism) and add model B's features + textures by Nano Banana image EDIT.
# Image 1 = render of A (the image to edit). Other images = B (our locked Blender hero v4 / web design) for features only.
FUSE="$(pwd)/nb3_fuse.py"
C="C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/studio/cast"
for ch in arjuna karna; do
 O="$C/$ch/model/tripo_in/c3_A_plus_B"
 B1="$C/$ch/model/rig/${ch}_hero_v4_detail_checks.jpg"
 if [ $ch = arjuna ]; then
  B2="$C/arjuna/web/full_v4.png"
  FEAT="replace the bronze leather chest armour with B's silver-steel sculpted cuirass with gold trim; add B's silver shoulder plates and silver bracers with gold bands; replace the gold helmet with B's tall silver crown with the red jewel and gold fan crest; change the cream dhoti to B's deep blue silk dhoti with gold border; keep the green silk sash at the waist but in B's pattern; add B's small red tilak dot; remove the quiver and arrows from his back; bare feet as in B"
 else
  B2="$C/karna/web/full_v2.png"
  FEAT="replace the chest armour with B's gold cuirass that has a large embossed sun face on the chest (his divine kavacha); add B's gold sun-disc earrings (kundala); replace the helmet with B's tall gold crown with the sun-ray crest and sun medallion; use B's plain gold bracers; change the dhoti to B's bright saffron-orange silk dhoti with B's black waist sash hanging in front; keep sandals"
 fi
 for v in front left back; do
  out="$O/${ch}_c3_$v.png"; [ -f "$out" ] && continue
  REFS="$O/${ch}_A_$v.png"
  [ $v != front ] && [ -f "$O/${ch}_c3_front.png" ] && REFS="$REFS $O/${ch}_c3_front.png"
  REFS="$REFS $B1 $B2"
  cat > "$O/${v}_c3_prompt.txt" <<PP
IMAGE EDIT. Image 1 is a 3D render of our character model A ($v view). Edit image 1 only.
KEEP EXACTLY from image 1: the same person, face, skin tone, hair, body build, proportions, A-pose, camera angle, orthographic framing, head-to-toe scale, the grey studio background, and the realistic 3D PBR render quality (real metal, real silk, real skin).
CHANGE ONLY the costume features and textures to match model B (the other reference images: our locked series design): $FEAT.
$( [ $v != front ] && echo "Image 2 is the already-edited FRONT view: match its costume exactly from this $v angle." )
Hands empty, no weapons. Photoreal Unreal Engine 5 / Marmoset turnaround render, not painted, not cartoon. No text, no watermark.
PP
  python -I "$FUSE" --out "$out" --aspect 3:4 --refs $REFS --prompt-file "$O/${v}_c3_prompt.txt" || echo "FAIL $ch $v"
  sleep 5
 done
 echo "DONE $ch"
done
echo ALLDONE
