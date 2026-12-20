"""Final encode: frames + mix -> captioned, loudness-normalised H.264 Short.

Replaces each episode's final.sh. Differences that fix real bugs:
  * refuses to encode if the finished frame folder has gaps or the wrong number of
    frames for the audio (ffmpeg would stop at the first gap and -shortest would
    silently cut the audio),
  * fade start computed from timing.json, never typed by hand,
  * output always stereo 48 kHz (Face Shop shipped mono 44.1k).

    python3 -m engine final <episode_dir> [--allow-mismatch]
"""
import glob, json, os, re, subprocess
from .episode import Episode

def check_frames(folder, need):
    fs = glob.glob(os.path.join(folder, 'g_*.jpg'))
    nums = sorted(int(re.search(r'g_(\d+)', os.path.basename(f)).group(1)) for f in fs)
    if not nums: return f'no frames in {folder}'
    gaps = sorted(set(range(nums[0], nums[-1] + 1)) - set(nums))
    if nums[0] != 0: return f'first frame is g_{nums[0]:04d}, expected g_0000'
    if gaps: return f'{len(gaps)} missing frames, first {gaps[:10]}'
    if abs(len(nums) - need) > 1: return f'{len(nums)} frames but the audio needs {need}'
    return None

def loudnorm_2pass(src, dst, L):
    spec = f"loudnorm=I={L['I']}:TP={L['TP']}:LRA={L['LRA']}"
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', spec + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    t = r.stderr; j = json.loads(t[t.rindex('{'):t.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af',
                    f"{spec}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
                    '-ac', '2', dst], check=True)
    return j

def run(ep: Episode, allow_mismatch=False, frames_dir=None, mix=None, captions=None):
    frames_dir = frames_dir or (ep.path(ep.cfg['dirs']['final']) if ep.cfg['dirs'].get('final') else ep.d('pp')); mix = mix or ep.d('build', 'mix.wav'); captions = captions or ep.d('build', 'captions.ass')
    err = check_frames(frames_dir, ep.nframes)
    if err and not allow_mismatch: raise SystemExit(f'REFUSING TO ENCODE: {err}. Re-render or pass --allow-mismatch.')
    ln = ep.d('build', 'mix_ln.wav'); m = loudnorm_2pass(mix, ln, ep.cfg['loudness'])
    fo = round(ep.end - ep.cfg['fade_out'], 3); out = ep.output; os.makedirs(os.path.dirname(out), exist_ok=True)
    vf = 'unsharp=5:5:0.25' + (f",ass={captions}" if os.path.exists(captions) else '') + f",fade=t=out:st={fo}:d={ep.cfg['fade_out']}"
    subprocess.run(['ffmpeg', '-hide_banner', '-y', '-loglevel', 'error', '-framerate', str(ep.fps), '-start_number', '0', '-i', os.path.join(frames_dir, 'g_%04d.jpg'),
                    '-i', ln, '-filter_complex', f'[0:v]{vf}[v]', '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(ep.cfg['crf']),
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    return out, m
