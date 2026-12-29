# checkfilm.py film.mp4 [cuts...] : looks for single wrong pictures, black pictures, frozen pictures; loudness; the words
import cv2, sys, numpy as np, subprocess, json, warnings; warnings.filterwarnings('ignore'); f = sys.argv[1]; c = cv2.VideoCapture(f); A = []
while True:
    ok, im = c.read()
    if not ok: break
    A.append(cv2.resize(im, (108, 192), interpolation=cv2.INTER_AREA).astype(np.int16))
A = np.array(A); n = len(A); d = np.abs(A[1:] - A[:-1]).mean((1, 2, 3)); d2 = np.abs(A[2:] - A[:-2]).mean((1, 2, 3)); print('pictures', n, 'fps', c.get(5), 'size', c.get(3), c.get(4)); cuts = [i + 1 for i in range(len(d)) if d[i] > 18]; print('cuts at', cuts)
print('single wrong pictures', [i for i in range(1, n - 1) if d[i - 1] > 9 and d[i] > 9 and d2[i - 1] < .45 * min(d[i - 1], d[i])]); print('dark', [i for i in range(n) if A[i].mean() < 6][:10], 'frozen', [i for i in range(1, n) if d[i - 1] < .02][:10]); print('last to first', round(float(np.abs(A[-1] - A[0]).mean()), 1))
e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(' '.join(e.split('Summary:')[1].split()))
if len(sys.argv) < 3:
    from faster_whisper import WhisperModel; m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); import soundfile as sf, soxr, os; os.system(f'ffmpeg -v error -y -i "{f}" -ac 1 -ar 16000 /tmp/_c.wav'); s, _ = m.transcribe(sf.read('/tmp/_c.wav', dtype='float32')[0], beam_size=5, language='en', condition_on_previous_text=False); print(' | '.join(f'{q.start:.1f} {q.text.strip()}' for q in s))
