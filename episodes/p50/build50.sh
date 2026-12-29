#!/bin/bash
cd /home/claude/p50; python3 sound50.py > out/snd.log 2>&1; python3 fin50.py "out/The machine knows.mp4" > out/fin.log 2>&1; cd out
ffmpeg -v error -y -i "The machine knows.mp4" -map 0:v -map 0:a -c:v libx264 -b:v 9500k -maxrate 15M -bufsize 20M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 -c:a copy -movflags +faststart send.mp4 2> /dev/null; touch built
