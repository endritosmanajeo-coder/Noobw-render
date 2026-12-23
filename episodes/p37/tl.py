# tl.py (p37) NEVER PULL THE ROPE: the clock of the film -> build/timeline.json (seconds, 24 pictures per second). Everybody reads the times from there, nobody types them.
import json
P = '/home/claude/p37'; FPS = 24
PLAN = [('s1', 2.2), ('s2', 2.3), ('s3', 3.2), ('s4', 1.7), ('s5', 2.8), ('s6', 3.0), ('s7', 3.4), ('s8', 1.5), ('s9', 3.9), ('s10', 2.4), ('s11', 1.8), ('s12', 3.8), ('s13', 1.6)]
# events: shot, seconds after the start of the shot (a list = several)
EV = dict(flash=('s1', 0.0), pull=('s1', .55), ow=('s1', 1.15), drip=('s2', .35), ride=('s3', 0.0), clouds_in=('s3', 1.55), clouds_out=('s3', 2.05), eye_open=('s4', .55), pupil=('s4', .95), drag=('s5', .10), lights_off=('s5', [.45, .70, .92, 1.12, 1.30, 1.46, 1.60, 1.72, 1.82, 1.90, 1.97]), shutter=('s5', 2.45), hand_in=('s6', 0.0), tok=('s6', [.40, 1.10, 1.70, 2.15, 2.40]), slide=('s7', .10), lamp_bend=('s7', .95), nose=('s7', 1.80), drop=('s7', 2.35), away=('s7', 2.75), hic=('s8', .35), snap=('s8', .62), face_in=('s9', 0.0), point=('s10', 1.0), eyeroll=('s11', .25), grab=('s12', .10), lift=('s12', .55), clouds2_in=('s12', 1.45), clouds2_out=('s12', 1.85), body=('s12', 2.1), mouth=('s13', .15), black=('s13', 1.25))
LINES = dict(ow=('s1', 1.15), hair=('s2', .75), dad=('s5', 1.05), hic=('s8', .35), who=('s9', .75), them=('s10', 1.25), you=('s11', .80))
if __name__ == '__main__':
    t, cuts, dur = 0.0, {}, {}
    for n, d in PLAN: k = round(d * FPS); cuts[n] = round(t, 5); dur[n] = round(k / FPS, 5); t += k / FPS
    at = lambda q: [round(cuts[q[0]] + x, 4) for x in q[1]] if isinstance(q[1], list) else round(cuts[q[0]] + q[1], 4)
    json.dump(dict(end=round(t, 5), dur=dur, cuts=cuts, lines={k: at(v) for k, v in LINES.items()}, events={k: at(v) for k, v in EV.items()}), open(P + '/build/timeline.json', 'w'), indent=0); print('film', round(t, 2), 's', round(t * FPS), 'pictures')
