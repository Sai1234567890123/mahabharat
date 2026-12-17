# usage: gen_nb3.sh <id> "<display name>" <ref1> <ref2> ...   (front prompt must exist at D:/mahabharat_refs/<id>/pbr_front_prompt.txt)
ch=$1; name=$2; shift 2; refs="$@"
R=/d/mahabharat_refs/$ch; FUSE="C:/Users/dharm/AppData/Local/Temp/claude/s/361449533125/scratchpad/nb3_fuse.py"
B="C:/Users/dharm/.gemini/antigravity/brain/e5d2a741-ff14-4964-9ff7-ed3769a8187f"; C="C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/studio/cast"
for v in back left; do
 [ $v = back ] && view="EXACT BACK orthographic 3D character turnaround render (180-degree rear view)" || view="EXACT LEFT SIDE PROFILE orthographic 3D character turnaround render (90-degree left profile facing screen-left)"
 cat > $R/pbr_${v}_prompt.txt <<P
Ultra-photorealistic full-body $view of the exact same $name 3D character shown in the first attached front reference image, in the exact same A-pose and stance with open empty hands, Unreal Engine 5.8 MetaHuman / Marmoset Toolbag 4 AAA PBR lookdev quality on the EXACT SAME clean neutral charcoal-grey studio backdrop (#323438), zero 2D outlines, no text, no watermark.

STRICT 100% CONSISTENCY WITH THE FRONT REFERENCE: identical face, hair, headwear, armour or garments, jewellery, belt, drape, footwear, colours, proportions, head-to-toe scale and vertical framing. Hands empty.
P
done
RR=""; for n in $refs; do RR="$RR $R/raw/$n.jpg"; done
[ -f "$B/${ch}_nb3_v1_front.png" ] || python "$FUSE" --out "$B/${ch}_nb3_v1_front.png" --refs $RR --prompt-file $R/pbr_front_prompt.txt || exit 1
sleep 20; set -- $refs
for v in back left; do [ -f "$B/${ch}_nb3_v1_$v.png" ] && continue; python "$FUSE" --out "$B/${ch}_nb3_v1_$v.png" --refs "$B/${ch}_nb3_v1_front.png" ${1:+$R/raw/$1.jpg} --prompt-file $R/pbr_${v}_prompt.txt; sleep 20; done
mkdir -p "$C/$ch/model/tripo_in/v1_serial"; for v in front back left; do cp -f "$B/${ch}_nb3_v1_$v.png" "$C/$ch/model/tripo_in/v1_serial/${ch}_v1_$v.png"; done
echo "NB3_DONE $ch"
