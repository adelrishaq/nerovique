#!/bin/bash
# Needs: plates/<look>/f_XXXX.png from the PC render, assets/train_vo.mp3 (James take, 15.2 s)
set -e
OUT=${1:-/tmp/claude-0/trainreel}
rm -rf $OUT/frames && node render.cjs $OUT/frames 30 0 21.4
ffmpeg -loglevel error -y -i assets/train_vo.mp3 -i assets/vo_tail.wav -i assets/sfx.wav -filter_complex \
 "[0]aresample=48000,adelay=0|0[a];[1]adelay=15750|15750[b];[a][b]amix=inputs=2:normalize=0[v];[2]volume=0.55[s];[v][s]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79[o]" \
 -map "[o]" -t 21.4 -ar 48000 $OUT/mix.wav
ffmpeg -loglevel error -y -framerate 30 -i $OUT/frames/f_%05d.jpg -i $OUT/mix.wav -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k -shortest $OUT/nerovique-reel-train-race.mp4
echo done $OUT/nerovique-reel-train-race.mp4
