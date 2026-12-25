#!/bin/sh
# web/film.sh <how-it-works|assembly> [parallel browsers]   ->  film/<name>.mp4   (needs Google Chrome, node and ffmpeg)
set -e; cd "$(dirname "$0")/.."; n=$1; p=${2:-4}; t=$(mktemp -d); mkdir -p film
c=$(node web/film.mjs $n info 0 $t); node web/film.mjs $n sound 0 $t; i=0
while [ $i -lt $p ]; do node web/film.mjs $n $((c*i/p)) $((c*(i+1)/p-1)) $t & i=$((i+1)); done; wait
k=$(ls $t/*.jpg | wc -l | tr -d ' '); [ "$k" = "$c" ] || { echo "only $k of $c pictures"; exit 1; }
ffmpeg -y -loglevel error -framerate 30 -i $t/%05d.jpg -i $t/sound.wav -vf "format=gbrp,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" -c:v libx264 -preset slow -crf 21 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -movflags +faststart -shortest film/$n.mp4
rm -rf $t; echo "film/$n.mp4: $c pictures"
