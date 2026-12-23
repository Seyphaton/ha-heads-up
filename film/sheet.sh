#!/bin/bash
# sheet.sh out.png cols t1 t2 ... : draws frames in three browsers at once and puts them on one sheet
cd "$(dirname "$0")/.."; O=$1; C=$2; shift 2; rm -f work/frames/*.png; N=$(( ($# + 2) / 3 )); A=("$@")
for i in 0 1 2; do P=("${A[@]:$((i*N)):$N}"); [ ${#P[@]} -gt 0 ] && node film/render.mjs frames "${P[@]}" & done; wait
D=$(mktemp -d); i=0; for f in $(ls work/frames | sort -n); do ln -s "$PWD/work/frames/$f" "$D/$(printf %03d $i).png"; i=$((i+1)); done
ffmpeg -loglevel error -y -i "$D/%03d.png" -vf "scale=${WIDTH:-640}:-1,tile=${C}x$(( (i + C - 1) / C )):padding=6" -frames:v 1 "$O"; rm -r "$D"; echo "$i frames"
