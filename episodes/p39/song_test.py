import sys; sys.path.insert(0, '/home/claude/p39'); from song import *; import soundfile as sf, subprocess
def out(y, name, fi=.02, fo=1.6):
    n = len(y); y = y.copy(); a, b = int(fi * SR), int(fo * SR); y[:a] *= np.linspace(0, 1, a)[:, None]; y[-b:] *= np.linspace(1, 0, b)[:, None]; y, lu, tp = S.master(y); sf.write('/dev/shm/t.wav', y, SR, subtype='PCM_24'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/dev/shm/t.wav', '-b:a', '256k', f'/home/claude/p39/t/{name}.mp3']); print(name, round(n / SR, 1), 's', round(lu, 1), 'LUFS'); return y
if __name__ == "__main__": out(slow(-2, 0, 16, .42, 8500, .26), 'Song slow 1'); out(slow(-4, 0, 16, .55, 6500, .36, .30), 'Song slow 2')
