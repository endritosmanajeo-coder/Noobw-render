#!/bin/bash
cd /home/claude/p53; F="When Mom meets the biggest monster.mp4"; python3 fin53.py "out/$F" > out/fin.log 2>&1; cd out
ffmpeg -v error -y -i "$F" -i ../build/mix.wav -map 0:v -map 1:a -shortest -c:v libx264 -b:v 11500k -maxrate 17M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 -af alimiter=limit=0.80:attack=3:release=50:level=false -c:a aac -b:a 320k -ar 48000 -movflags +faststart send.mp4 2> /dev/null; touch built
