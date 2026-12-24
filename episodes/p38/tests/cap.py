# cap.py out.jpg W shot:t shot:t ... : packed picture + its words, as in the finished film
import sys, json, subprocess, cv2, numpy as np; C = json.load(open('/home/claude/p38/build/timeline.json'))['cuts']; out, W = sys.argv[1], int(sys.argv[2]); R = []
for q in sys.argv[3:]:
    s, t = q.split(':'); t = float(t); T = C[s] + t; n = int(round(t * 24))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'/home/claude/p38/out/arc/{s}.mkv', '-vf', f"select='eq(n,{n})',setpts=PTS-STARTPTS+{T}/TB,scale=1080:1920:flags=lanczos,subtitles=/home/claude/p38/build/captions.ass:fontsdir=/home/claude/p37/fonts,scale={W}:-2,format=bgr24", '-frames:v', '1', '-f', 'rawvideo', '-'], capture_output=True); 
    if r.stderr: print(q, r.stderr.decode()[:300])
    H = len(r.stdout) // 3 // W; im = np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3).copy(); cv2.putText(im, q, (4, 14), 0, .42, (0, 0, 255), 1, 16); R.append(im)
k = max(1, 1980 // W); R += [np.zeros_like(R[0])] * (-len(R) % k); cv2.imwrite(out, np.vstack([np.hstack(R[i:i + k]) for i in range(0, len(R), k)]), [1, 88])
