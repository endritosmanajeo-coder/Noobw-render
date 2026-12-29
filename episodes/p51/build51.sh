#!/bin/bash
cd /home/claude/p51; python3 sound51.py > out/snd.log 2>&1; python3 fin51.py "out/Midnight monster.mp4" > out/fin.log 2>&1; cd out
ffmpeg -v error -y -i "Midnight monster.mp4" -map 0:v -map 0:a -c:v libx264 -b:v 11500k -maxrate 17M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 -c:a copy -movflags +faststart send.mp4 2> /dev/null; touch built
