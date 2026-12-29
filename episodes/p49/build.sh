#!/bin/bash
cd /home/claude/p49; python3 fin49.py "out/When Mom calls the monsters MOM.mp4" > out/fin.log 2>&1; cd out
ffmpeg -v error -y -i "When Mom calls the monsters MOM.mp4" -map 0:v -map 0:a -c:v libx264 -b:v 11500k -maxrate 17M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 -c:a copy -movflags +faststart send.mp4 2> /dev/null; touch built
