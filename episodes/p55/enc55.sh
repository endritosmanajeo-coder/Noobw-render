#!/bin/bash
# the film: pictures of fin55.py + the sound, the sound is pressed only once
cd /home/claude/p55; OUTF=${1:-out/film.mp4}
ffmpeg -v error -y -framerate 24 -i out/fin/f_%04d.jpg -i build/mix.wav -map 0:v -map 1:a -vf scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p -c:v libx264 -preset medium -b:v 11500k -maxrate 17M -bufsize 24M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 -af alimiter=limit=0.80:attack=3:release=50:level=false -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$OUTF" 2>&1 | head -5
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,bit_rate -of csv "$OUTF"
