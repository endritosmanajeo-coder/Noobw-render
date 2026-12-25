# one cover per part: the finished picture of the first second with the words of the part -> /dev/shm/cov/send/Cover Part N.jpg
import sys, subprocess, os; sys.argv=['finish37.py','none']; _s=open('/home/claude/p37/finish37.py').read(); exec(compile(_s[:_s.index('def part(')],'finish37','exec'))
sys.path.insert(0,'/home/claude/p39'); import parts39 as PT
F.f=lambda i: f'/dev/shm/cov/fr/g_{i:04d}.jpg'
for n,t in ((1,0.29),(2,24.42),(3,75.30),(4,85.29)):
    i=round(t*24); a=max(i-1,0)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a/24+.002:.4f}','-i','/home/claude/p37/out/master720.mkv','-frames:v','4','-vf','scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc:flags=accurate_rnd+full_chroma_int,format=yuvj444p','-q:v','1','-start_number',str(a),'/dev/shm/cov/fr/g_%04d.jpg'],check=True)
    s,off=PT.shot(i); now[0]=s; k=K.index(s); y=next(iter(F.frames(i,i+1,lo=max(FB[k],a),hi=min(FB[k+1],a+4)))); cv2.imwrite(f'/dev/shm/cov/d{n}.png',y)
    p=next(p0+(i-x) for x,z,p0 in PT.pieces(n)[0] if x<=i<z)
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','24','-t','0.05','-i',f'/dev/shm/cov/d{n}.png','-vf',f'setpts=PTS+{p/24+.002:.5f}/TB,ass=/home/claude/p39/{n}/build/captions.ass:fontsdir=/home/claude/p37/fonts','-frames:v','1','-q:v','2',f'/dev/shm/cov/send/Cover Part {n}.jpg'],check=True); print('part',n,'at',round(p/24,2),'s',flush=True)
