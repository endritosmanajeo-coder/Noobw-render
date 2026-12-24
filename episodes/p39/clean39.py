# clean39.py SHOT SHOT ...: finished 1080 x 1920 pictures of film 1 without words, one small film per shot (/dev/shm/p39/c)
import sys, os, subprocess; A = sys.argv[1:]; sys.argv = ['finish37.py', 'none']; _s = open('/home/claude/p37/finish37.py').read(); exec(compile(_s[:_s.index('def part(')], 'finish37', 'exec')); F.f = lambda i: f'/dev/shm/p39/fr/g_{i:04d}.jpg'
for s in A or K:
    o = f'/dev/shm/p39/c/{s}.mkv'
    if os.path.exists(o) or os.path.exists(o + '.lock'): continue
    open(o + '.lock', 'w').close(); k = K.index(s); now[0] = s; c = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-g', '24', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', o + '.tmp.mkv'], stdin=subprocess.PIPE)
    for y in F.frames(FB[k], FB[k + 1]): c.stdin.write(y.tobytes())
    c.stdin.close(); c.wait(); os.replace(o + '.tmp.mkv', o); os.remove(o + '.lock'); print(s, FB[k + 1] - FB[k], round(os.path.getsize(o) / 1e6, 1), 'MB', flush=True)
