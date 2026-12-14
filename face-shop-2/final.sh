#!/bin/bash
# frames -> 1080x1920, captions, flash, fade, mixed audio
cd /home/claude/p8
F=$(python3 -c "import json; d=json.load(open('build/timing.json')); print(round(d['lines']['15'][0]+1.15,3))")
ffmpeg -y -loglevel error -framerate 24 -start_number 0 -i out/fr/g_%04d.jpg -i build/mix_ln.wav \
 -filter_complex "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,$F,$F+0.12)',ass=build/captions.ass,fade=t=out:st=68.75:d=0.45[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out/noobw_face_shop_2.mp4
ls -la out/noobw_face_shop_2.mp4
