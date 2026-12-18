# Ep1 Scene 1 trio (vyasa, ganesha, brahma): finish NB3 c1 turnarounds. No Tripo.
# usage: bash gen_ep1_trio.sh   (run from tools/cast_refs)
FUSE="$(pwd)/nb3_fuse.py"
B="C:/Users/dharm/.gemini/antigravity/brain/e5d2a741-ff14-4964-9ff7-ed3769a8187f"
C="C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/studio/cast"
view_prompt() { # $1 view $2 name $3 extra
 [ $1 = back ] && view="EXACT BACK orthographic 3D character turnaround render (180-degree rear view)" || view="EXACT LEFT SIDE PROFILE orthographic 3D character turnaround render (90-degree left profile facing screen-left)"
 cat <<PP
Ultra-photorealistic full-body $view of the exact same $2 3D character shown in the attached front reference image, in the exact same A-pose and stance, Unreal Engine 5.8 MetaHuman / Marmoset Toolbag 4 AAA PBR lookdev quality on the EXACT SAME clean neutral charcoal-grey studio backdrop (#323438), zero 2D outlines, no text, no watermark.

STRICT 100% CONSISTENCY WITH THE FRONT REFERENCE: identical face, hair, headwear, garments, jewellery, belt, drape, footwear, colours, proportions, head-to-toe scale and vertical framing. $3
PP
}
gen() { # id name extra
 id=$1; name=$2; extra=$3; mkdir -p "$C/$id/model/tripo_in/c1_concept"
 for v in back left; do
  out="$B/${id}_nb3_c1_$v.png"; [ -f "$out" ] && continue
  view_prompt $v "$name" "$extra" > "/d/mahabharat_refs/$id/${v}_c1_prompt.txt"
  python -I "$FUSE" --out "$out" --refs "$B/${id}_nb3_c1_front.png" --prompt-file "/d/mahabharat_refs/$id/${v}_c1_prompt.txt" || echo "FAIL $id $v"
  sleep 10
 done
 for v in front back left; do [ -f "$B/${id}_nb3_c1_$v.png" ] && cp -f "$B/${id}_nb3_c1_$v.png" "$C/$id/model/tripo_in/c1_concept/${id}_c1_$v.png"; done
 echo "DONE $id"
}
# brahma: no refs on disk, so the front is designed from the canon passport alone
mkdir -p /d/mahabharat_refs/brahma
if [ ! -f "$B/brahma_nb3_c1_front.png" ]; then
 python -I build_prompt.py brahma >/dev/null
 { echo "ORIGINAL CHARACTER DESIGN from the series canon descriptor below (no reference images). Invent an original divine face; do not imitate any actor, painting, statue or logo."; echo;
   cat /d/mahabharat_refs/brahma/pbr_front_prompt.txt; echo;
   echo "EXCEPTION FOR THIS DEITY: he has FOUR faces (front face plus left and right profile faces visible, the fourth at the back) on one head under one tall gold mukuta, and FOUR arms, all four hands open and empty in the A-pose (his kamandalu, beads and palm-leaf bundle are separate props). He stands on the floor for this turnaround; the lotus seat is a separate prop. Skin is never glowing."; } > /d/mahabharat_refs/brahma/front_c1_prompt.txt
 python -I "$FUSE" --out "$B/brahma_nb3_c1_front.png" --prompt-file /d/mahabharat_refs/brahma/front_c1_prompt.txt || echo "FAIL brahma front"
 sleep 10
fi
gen vyasa "Vyasa" "Hands exactly as in the front reference."
gen ganesha "Ganesha" "Elephant head with the same tusks, trunk and ears; four arms exactly as in the front reference."
gen brahma "Brahma" "Four faces on one head (the back face visible in the rear view) and four arms with open empty hands."
echo ALLDONE
