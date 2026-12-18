# Arjuna + Karna "c2": Tripo-A realism with the locked web-series design (B). NB3 only, no Tripo.
# usage (from tools/cast_refs): bash gen_hero_c2.sh
FUSE="$(pwd)/nb3_fuse.py"
C="C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/studio/cast"
S="C:/Users/dharm/AppData/Local/Temp/claude/s/872799976660/scratchpad"
for ch in arjuna karna; do
 O="$C/$ch/model/tripo_in/c2_locked_real"; mkdir -p "$O"
 if [ $ch = arjuna ]; then
  NAME="Arjuna"; DESIGN="Arjuna exactly as in the locked web-series design references (images 1-2): silver-steel sculpted cuirass with gold trim, silver shoulder plates and silver bracers, tall silver crown with a red jewel and gold fan crest, deep blue silk dhoti with gold border, green silk sash at the waist, a small red tilak dot, black shoulder-length hair, a lean athletic archer's build, fair-brown skin, barefoot. Original handsome face, about 30, clean-shaven with a thin moustache."
  R1="$C/arjuna/web/full_v4.png"; R2="$C/arjuna/web/close_v4.png"
 else
  NAME="Karna"; DESIGN="Karna exactly as in the locked web-series design references (images 1-2): gold sculpted cuirass with a large embossed sun face on the chest (his divine kavacha), gold sun-disc earrings (kundala), tall gold crown with a sun-ray crest and sun-disc medallion, gold bracers, black waist sash over a saffron-orange silk dhoti, leather sandals, heavy black moustache, black hair to the shoulders, a powerful broad warrior's build, warm brown skin. Original face, about 35."
  R1="$C/karna/web/full_v2.png"; R2="$C/karna/web/close_v1.png"
 fi
 R3="$S/tripo_${ch}_1.png"
 cat > "$O/front_prompt.txt" <<PP
Ultra-photorealistic full-body front orthographic 3D character turnaround render in a strict symmetric A-pose (arms 40 degrees down, open relaxed EMPTY hands, feet shoulder-width apart, facing straight forward), Unreal Engine 5.8 MetaHuman / Marmoset Toolbag 4 AAA PBR lookdev on a clean neutral charcoal-grey studio backdrop (#323438), balanced studio lighting, real skin pores, real forged metal with engraving, real handloom silk with weave and folds, zero 2D outlines, zero painterly or cartoon look, no text, no watermark.

DESIGN (follow exactly): $DESIGN

REFERENCE USE: images 1 and 2 are the LOCKED DESIGN (costume, colours, crown, armour shapes, face character): copy the design faithfully. Image 3 is only the target RENDER QUALITY (realistic proportions, realistic material response): do not copy its costume or colours. No weapon, bow or quiver held or worn; full body head to toe with margin.
PP
 [ -f "$O/${ch}_c2_front.png" ] || python -I "$FUSE" --out "$O/${ch}_c2_front.png" --refs "$R1" "$R2" "$R3" --prompt-file "$O/front_prompt.txt" || echo "FAIL $ch front"
 sleep 5
 for v in back left; do
  [ $v = back ] && view="EXACT BACK orthographic view (180-degree rear)" || view="EXACT LEFT SIDE PROFILE orthographic view (90 degrees, facing screen-left)"
  printf "Ultra-photorealistic full-body %s of the exact same %s 3D character in the attached front image, same A-pose, same charcoal-grey studio backdrop (#323438), Unreal Engine 5.8 AAA PBR lookdev, no text, no watermark. STRICT CONSISTENCY: identical face, hair, crown, armour, garments, jewellery, colours, proportions and framing. Hands empty.\n" "$view" "$NAME" > "$O/${v}_prompt.txt"
  [ -f "$O/${ch}_c2_$v.png" ] || python -I "$FUSE" --out "$O/${ch}_c2_$v.png" --refs "$O/${ch}_c2_front.png" "$R1" --prompt-file "$O/${v}_prompt.txt" || echo "FAIL $ch $v"
  sleep 5
 done
 echo "DONE $ch"
done
echo ALLDONE
