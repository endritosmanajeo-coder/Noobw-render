# last checks on the finished file:  python3 check37.py FILM.mp4
import sys, subprocess as sp, json, re
f = sys.argv[1]; j = json.loads(sp.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_read_packets,pix_fmt,duration,sample_rate,channels,color_space:format=duration,size,bit_rate', '-of', 'json', f], capture_output=True, text=True).stdout)
for s in j['streams']: print({k: s[k] for k in s})
print(j['format'])
e = sp.run(['ffmpeg', '-hide_banner', '-v', 'info', '-i', f, '-vf', 'scale=270:-2,blackdetect=d=0.12:pix_th=0.06,freezedetect=n=-58dB:d=0.7', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
for l in e.splitlines():
    if re.search(r'black_start|freeze_|[Ee]rror|corrupt|Invalid', l): print(l.strip()[:160])
print(e[e.rfind('Integrated loudness'):][:420])
