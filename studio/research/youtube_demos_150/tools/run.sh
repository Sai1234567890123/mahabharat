#!/bin/bash
# run ID INPUT SCRIPT [args...]   env: CAM FRAME SAVE SNAP TMO
ROOT=C:/Users/dharm/MahabharatBuild/youtube_demos
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
id=$1; inp=$2; scr=$3; shift 3
O=$ROOT/out/$id; mkdir -p $O
case $inp in hero) IN=$ROOT/fixtures/fx_hero.blend;; shot) IN=$ROOT/fixtures/fx_shot.blend;; set) IN=$ROOT/repo/world/hermitage/hermitage_set.blend;; none) IN="";; *) IN=$inp;; esac
touch $ROOT/.stamp
dflt=0; [ "$inp" = none ] && dflt=1
args=(-b); [ -n "$IN" ] && args+=("$IN"); [ -z "$IN" ] && args+=(--factory-startup)
xs=(); for x in "$@"; do xs+=("${x//@O/$O}"); done; args+=(-P "$ROOT/src/demos/_common/b53_compat.py"); [ -n "$PRE" ] && args+=(-P "$ROOT/tools/$PRE"); args+=(-P "$ROOT/src/demos/$scr"); [ -n "$POST" ] && args+=(-P "$ROOT/tools/$POST"); args+=(-P "$ROOT/tools/snap_env.py" -- "${xs[@]}")
( cd $O; YD_OUT=$O YD_CAM=${CAM:-} YD_FRAME=${FRAME:-} YD_SAVE=${SAVE:-$dflt} YD_SNAP=${SNAP:-1} timeout ${TMO:-900} "$B" "${args[@]}" > $O/log.txt 2>&1; echo "EXIT $?" >> $O/log.txt )
# move anything the script dropped next to the fixtures or set
for d in $ROOT/fixtures $ROOT/repo/world/hermitage; do find $d -maxdepth 1 -newer $ROOT/.stamp -not -name "*.blend1" -not -path $d -not -name pristine | while read f; do b=$(basename "$f"); if [ -f "$ROOT/fixtures/pristine/$b" ]; then mv "$f" "$O/${b%.blend}_saved_in_place.blend"; cp "$ROOT/fixtures/pristine/$b" "$f"; else mv "$f" $O/; fi; done; rm -f $d/*.blend1; done
cd $ROOT/repo && git checkout -q -- world/hermitage 2>/dev/null; cd $ROOT
nb=$(ls $O/*.blend 2>/dev/null | wc -l); [ $nb -gt 1 ] && rm -f $O/result.blend
st=$(grep -E "^EXIT" $O/log.txt | tail -1); tb=$(grep -c "^Traceback" $O/log.txt); snap=$(grep -c YD_SNAP_OK $O/log.txt)
err=$(grep -A40 -E "File \".*src.demos" $O/log.txt | grep -E "^[A-Za-z_.]*(Error|Exception|Exit)[: ]|^Error: " | grep -v -E "boto3|LZ4|bl_rna" | tail -1 | cut -c1-200)
echo -e "$id\t$scr\t$st\tsnap=$snap\t$err" | tee -a $ROOT/results.tsv
