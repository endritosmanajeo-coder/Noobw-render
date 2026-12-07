"""Backrooms-style recurring creepy loop: hypnotic detuned 4-note music box, liminal pad, fluorescent hum, muffled beat 'from another room'."""
import pretty_midi as pm, json, subprocess, sys
LOOP = len(sys.argv) > 1 and sys.argv[1] == "loop"
BPM = 78; b = 60/BPM; bar = 4*b; s16 = b/4
if LOOP: END = 8*bar; E = {}
else: TL = json.load(open("timeline.json")); E = TL["ev"]; END = TL["end"]
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
box, box2, piano, pad, choir, bass, dr, bowed = I(10), I(10), I(0), I(95), I(91), I(32), I(0, True), I(92)
box2.pitch_bends.append(pm.PitchBend(pitch=-330, time=0.0))  # second music box ~quarter-tone flat: wrong, unsettling
N = pm.note_name_to_number
def n(i, p, t, d, v):
    if t >= END-0.01 or t < 0: return
    i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p) if isinstance(p, str) else p, start=t, end=min(t+d, END)))
MOTIF = ["D4", "F4", "A4", "G#4"]  # the recurring 4-note hook: ends on the 'wrong' note
CH = [["D3", "F3", "A3"], ["D3", "F3", "G#3"], ["Bb2", "D3", "F3"], ["A2", "C#3", "G#3"]]
def loop_(a, z, beat=True, motif=True, v=1.0, bright=False):
    k = 0; t0 = a
    while t0 < z-1e-6:
        ch = CH[k % 4]
        for p in ch: n(pad, p, t0, bar*1.05, int(46*v)); n(choir, N(p)+12, t0, bar, int(22*v))
        n(bass, ch[0], t0, bar*0.95, int(48*v)); n(bass, N(ch[0])-12, t0, bar*1.02, int(40*v))
        if motif:
            for r in range(2):  # the motif twice per bar, hypnotic
                for j, p in enumerate(MOTIF):
                    tt = t0+r*2*b+j*b/2; n(box, p, tt, b*0.9, int(66*v)); n(box2, p, tt+0.02, b*0.9, int(34*v))
                    if bright: n(box, N(p)+12, tt, b*0.5, int(40*v))
        n(piano, ch[0], t0+3*b, b*2, int(30*v)); n(piano, N(ch[0])-12, t0+3*b, b*2, int(26*v))  # low lonely piano drop
        if k % 2 == 1: n(bowed, ch[-1], t0, bar*2, int(28*v))
        if beat:  # muffled beat, like music playing in another room
            for st in (0, 6, 8): n(dr, 36, t0+st*s16, .1, int(85*v))
            for st in (4, 12): n(dr, 38, t0+st*s16, .08, int(60*v))
            for st in range(0, 16, 2): n(dr, 42, t0+st*s16, .03, int(22*v))
        k += 1; t0 += bar
if LOOP: loop_(0, END)
else:
    loop_(0, E["cold_end"], beat=False, v=0.9)
    loop_(E["cold_end"], E["press"])
    for i_ in range(int((E["open"]-E["press"])/0.25)): n(box2, "G#5", E["press"]+i_*0.25, 0.2, 60)
    loop_(E["open"], E["count"], beat=False, v=0.9)
    n(box2, "G#6", E["turn"], 2.5, 85); n(box, "D6", E["turn"], 2.5, 60)
    loop_(E["count"], E["stuck"], v=1.0)
    loop_(E["stuck"], E["run"], v=1.15)
    for i_ in range(int((E["run"]-E["stuck"])/0.5)): n(dr, 36, E["stuck"]+i_*0.5, .1, 100); n(dr, 36, E["stuck"]+i_*0.5+0.18, .1, 70)  # heartbeat
    n(bowed, "D2", E["grab"], E["run"]-E["grab"], 70)
    loop_(E["safe"], E["b14"], beat=False, v=0.75)
    n(box2, "G#5", E["b14"], 3.0, 80); n(box, "D5", E["b14"], 3.0, 60)
    loop_(E["b14"]+0.5, END, beat=False, v=0.85)
tag = "backrooms_loop" if LOOP else "score17"; M.write(f"music/{tag}.mid")
subprocess.run(f"fluidsynth -ni -g 0.85 -r 44100 -F music/{tag}_raw.wav assets/sf/GeneralUser-GS.sf2 music/{tag}.mid", shell=True, capture_output=True)
D = END+2
mus = "vibrato=f=0.35:d=0.18,aecho=0.8:0.75:310|620|930:0.42|0.3|0.2,lowpass=f=4200,highpass=f=35,bass=g=4:f=70"
# drums are inside the mix; the global 'other room' feel comes from the lowpass + long echo. Fluorescent hum: 120 Hz buzz with harmonics, flickering.
hum = f"sine=f=120:d={D:.1f}[a];sine=f=240:d={D:.1f}[b2];sine=f=360:d={D:.1f}[c];[a][b2][c]amix=inputs=3,volume=0.012,tremolo=f=0.7:d=0.4"
out = "music/in_this_town_backrooms.mp3" if LOOP else "music/score.wav"
subprocess.run(f"ffmpeg -y -loglevel error -i music/{tag}_raw.wav -f lavfi -i 'anoisesrc=c=pink:a=0.006:d={D:.1f}' "
               f"-filter_complex \"[0:a]{mus}[m];[1:a]lowpass=f=2200[h];{hum}[hm];[m][h][hm]amix=inputs=3:normalize=0,acompressor=threshold=-20dB:ratio=2.5,loudnorm=I=-14:TP=-1.5\" "
               f"-ar 44100 {'-b:a 192k' if LOOP else '-ac 1'} -t {END:.3f} {out}", shell=True)
print("ok", out, round(END, 1))
