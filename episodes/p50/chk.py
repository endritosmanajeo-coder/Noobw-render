import soundfile as sf, soxr, json, numpy as np, subprocess, sys, warnings; warnings.filterwarnings('ignore'); P = '/home/claude/p50'
L = json.load(open(P + '/build/timeline.json'))['lines']; st = np.load(P + '/build/stems.npy'); print('stems', st.shape); x, sr = sf.read(P + '/build/mix.wav', dtype='float32')
S = st if st.shape[-1] == 2 else st.transpose(0, 2, 1) if st.shape[1] == 2 else st
r = lambda q: 20 * np.log10(np.sqrt((q.astype(np.float64) ** 2).mean()) + 1e-9)
for k, q in L.items():
    a, b = int(q['t'] * sr), int((q['t'] + q['len']) * sr); print(k, 'voice', round(r(S[0][a:b]), 1), 'music', round(r(S[1][a:b]), 1), 'fx', round(r(S[2][a:b]), 1), 'mix', round(r(x[a:b]), 1))
print(subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', P + '/build/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[1].replace('\n', ' '))
from faster_whisper import WhisperModel; m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); y = x.mean(1); G, _ = m.transcribe(soxr.resample(y, sr, 16000), beam_size=5, language='en', condition_on_previous_text=False); print(' | '.join(f'{s.start:.1f} {s.text.strip()}' for s in G))
