# word-by-word pop captions (ASS, 1080x1920), colour per speaker, key words in yellow
import json, re
d = json.load(open('build/timing.json')); W = d['words']
COL = {'noob': '&H00FFFFFF', 'lily': '&H00AE6FFF', 'dash': '&H001A8CFF', 'grandpa': '&H00B3DEF5', 'mayor': '&H00FFA6D7', 'whisper': '&H00C8C8C8'}
KEY = {'face', 'faces', 'new', 'old', 'hand', 'hurt', 'wall', 'help', 'door', 'eyes', 'run', 'shell', 'up', 'tomorrow', 'already', 'whose', 'sparkly', 'cool', 'him', 'bigger', 'lily', "lily's", 'photo', 'ten', 'tenth'}
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f'{h}:{m:02d}:{s:05.2f}'
out = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', '', '[V4+ Styles]',
 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: W,Luckiest Guy,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,8,4,2,60,60,560,1', '', '[Events]',
 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
ev = []; i = 0
while i < len(W):
    w, t0, t1, who = W[i]; txt = w
    if len(re.sub(r'\W', '', w)) <= 3 and i + 1 < len(W) and W[i + 1][3] == who and W[i + 1][1] - t1 < 0.25 and len(re.sub(r'\W', '', W[i + 1][0])) <= 6:
        txt = w + ' ' + W[i + 1][0]; t1 = W[i + 1][2]; i += 1
    ev.append([txt, t0, t1, who]); i += 1
for j, (txt, t0, t1, who) in enumerate(ev):
    nxt = ev[j + 1][1] if j + 1 < len(ev) else t1 + 0.4; end = nxt if nxt - t1 < 0.55 else t1 + 0.3
    clean = re.sub(r"[^\w' ?!]", '', txt).upper(); key = any(re.sub(r"[^\w']", '', x).lower() in KEY for x in txt.split())
    col = '&H0030CDF5' if key and who != 'whisper' else COL.get(who, '&H00FFFFFF'); it = '\\i1' if who == 'whisper' else ''
    sz = '\\fs124' if key else ''
    out.append(f'Dialogue: 0,{ts(t0)},{ts(end)},W,,0,0,0,,{{\\c{col}{it}{sz}\\fscx60\\fscy60\\t(0,80,\\fscx114\\fscy114)\\t(80,160,\\fscx100\\fscy100)}}{clean}')
open('build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(ev), 'caption events')
