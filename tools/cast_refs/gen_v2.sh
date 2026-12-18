# usage: gen_v2.sh <id> "<display name>"  -> brain/<id>_nb3_c1_{front,back,left}.png from D:/mahabharat_refs/<id>/v2/raw
ch=$1; name=$2
R=/d/mahabharat_refs/$ch; V=$R/v2; FUSE="C:/Users/dharm/AppData/Local/Temp/claude/s/361449533125/scratchpad/nb3_fuse.py"
B="C:/Users/dharm/.gemini/antigravity/brain/e5d2a741-ff14-4964-9ff7-ed3769a8187f"; C="C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/studio/cast"
M="$B/scratch/ref_moodboards/$ch"; P="$M/pbr_v2_front_prompt.txt"; [ -f "$P" ] || P=$R/pbr_front_prompt.txt; [ -f "$P" ] || P="$M/pbr_front_prompt.txt"
[ -f "$P" ] || { python -I build_prompt.py $ch >/dev/null 2>&1; P=$R/pbr_front_prompt.txt; }; [ -f $P ] || { echo "NOPROMPT $ch"; exit 1; }
{ echo "ORIGINAL CHARACTER DESIGN. The attached images are mood references only: the first two are TV-serial costume references, the rest are concept art. Synthesize the best design ideas across ALL of them (crown, armour, drape, jewellery, colour palette, silhouette, build) into ONE new original design. Do NOT copy any single image, any real actor's face or likeness, any logo or watermark. Invent an original face that fits the character's age and role."; echo; cat "$P"; } > $V/front_prompt.txt
RR=""; for n in 001 002 011 012 013 014 015 016 017 018; do [ -f $V/raw/$n.jpg ] && RR="$RR $V/raw/$n.jpg"; done
for v in back left; do
 [ $v = back ] && view="EXACT BACK orthographic 3D character turnaround render (180-degree rear view)" || view="EXACT LEFT SIDE PROFILE orthographic 3D character turnaround render (90-degree left profile facing screen-left)"
 cat > $V/${v}_prompt.txt <<PP
Ultra-photorealistic full-body $view of the exact same $name 3D character shown in the first attached front reference image, in the exact same A-pose and stance with open empty hands, Unreal Engine 5.8 MetaHuman / Marmoset Toolbag 4 AAA PBR lookdev quality on the EXACT SAME clean neutral charcoal-grey studio backdrop (#323438), zero 2D outlines, no text, no watermark.

STRICT 100% CONSISTENCY WITH THE FRONT REFERENCE: identical face, hair, headwear, armour or garments, jewellery, belt, drape, footwear, colours, proportions, head-to-toe scale and vertical framing. Hands empty.
PP
done
[ -s $V/back_prompt.txt ] || { echo "NOVIEWPROMPT $ch"; exit 1; }
[ -f "$B/${ch}_nb3_c1_front.png" ] || python "$FUSE" --out "$B/${ch}_nb3_c1_front.png" --refs $RR --prompt-file $V/front_prompt.txt || exit 1
sleep 15
for v in back left; do [ -f "$B/${ch}_nb3_c1_$v.png" ] && continue; python "$FUSE" --out "$B/${ch}_nb3_c1_$v.png" --refs "$B/${ch}_nb3_c1_front.png" $V/raw/011.jpg --prompt-file $V/${v}_prompt.txt; sleep 15; done
mkdir -p "$C/$ch/model/tripo_in/c1_concept"; for v in front back left; do cp -f "$B/${ch}_nb3_c1_$v.png" "$C/$ch/model/tripo_in/v2_concept/${ch}_c1_$v.png" 2>/dev/null; done
echo "NB3C1_DONE $ch"
