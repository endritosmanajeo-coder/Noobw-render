import soundfile as sf, sys, subprocess
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-ac', '1', '-ar', '16000', '/tmp/_h.wav']); a = sf.read('/tmp/_h.wav', dtype='float32')[0]
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); s, _ = m.transcribe(a, word_timestamps=True, beam_size=5)
for q in s: print(round(q.start, 2), round(q.end, 2), q.text)
