#!/bin/bash
# frames (1080x1920) -> captions, fade, two-pass loudnorm -14 LUFS, high-quality H.264
set -e; cd /home/claude/p11
END=$(python3 -c "import json; print(json.load(open('build/timing_cut.json'))['end'])"); FO=$(python3 -c "print(round($END-0.45,3))")
ffmpeg -hide_banner -i build/mix_cut.wav -af loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json -f null - 2> build/ln1.txt
read IL ITP ILRA ITH OFF < <(python3 -c "
import json,re; t=open('build/ln1.txt').read(); j=json.loads(t[t.rindex('{'):t.rindex('}')+1])
print(j['input_i'],j['input_tp'],j['input_lra'],j['input_thresh'],j['target_offset'])")
ffmpeg -y -loglevel error -i build/mix_cut.wav -af loudnorm=I=-14:TP=-1.2:LRA=11:measured_I=$IL:measured_TP=$ITP:measured_LRA=$ILRA:measured_thresh=$ITH:offset=$OFF:linear=true,aresample=48000 build/mix_cut_ln.wav
ffmpeg -y -loglevel error -framerate 24 -start_number 0 -i out/cut/g_%04d.jpg -i build/mix_cut_ln.wav \
 -filter_complex "[0:v]unsharp=5:5:0.25,ass=build/captions_cut.ass,fade=t=out:st=$FO:d=0.45[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart out/noobw_the_wrapper.mp4
ls -la out/noobw_the_wrapper.mp4
