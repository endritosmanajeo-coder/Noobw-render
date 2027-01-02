#!/bin/bash
# finished pictures + mix -> the film for the phone
cd /home/claude/p58 || exit 1
OUT="${1:-/home/claude/Monsters tell scary stories.mp4}"
n=$(ls out/fin/f_*.jpg | wc -l); echo "pictures $n"
ffmpeg -v error -y -framerate 24 -i out/fin/f_%04d.jpg -i build/mix.wav -map 0:v -map 1:a \
 -vf scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p \
 -c:v libx264 -preset medium -b:v 11500k -maxrate 17M -bufsize 24M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 \
 -af alimiter=limit=0.80:attack=3:release=50:level=false -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$OUT"
ls -la "$OUT"; ffprobe -v error -show_entries format=duration:stream=width,height,nb_frames,codec_name,r_frame_rate -of default=nw=1 "$OUT" | head -20
