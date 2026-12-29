#!/bin/bash
cd /home/claude/p52; F="When the monster has a human under his bed.mp4"; python3 fin52.py "out/$F" > out/fin.log 2>&1; cd out
ffmpeg -v error -y -i "$F" -map 0:v -map 0:a -c:v libx264 -b:v 11500k -maxrate 17M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 -c:a copy -movflags +faststart send.mp4 2> /dev/null; touch built
