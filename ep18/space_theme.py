"""Original space/time theme (inspired feel, not a copy): organ, piano ostinato, ticking clock, strings, choir. ~60 s."""
import pretty_midi as pm, subprocess
BPM = 66; b = 60/BPM; bar = 4*b; M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
organ, piano, strings, cello, choir, dr, bells = I(19), I(0), I(48), I(42), I(52), I(0, True), I(14)
N = pm.note_name_to_number
def n(i, p, t, d, v): i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p) if isinstance(p, str) else p, start=t, end=t+d))
# A minor, slow: Am - F - C - G  then Am - F - Dm - E (longing)
PROG = [("A2", ["A3", "C4", "E4"]), ("F2", ["F3", "A3", "C4"]), ("C3", ["C4", "E4", "G4"]), ("G2", ["G3", "B3", "D4"]),
        ("A2", ["A3", "C4", "E4"]), ("F2", ["F3", "A3", "C4"]), ("D3", ["D4", "F4", "A4"]), ("E2", ["E3", "G#3", "B3"])]
BARS = 16; END = BARS*bar
for k in range(BARS):
    t0 = k*bar; root, ch = PROG[k % 8]; grow = min(1.0, k/10)
    # piano ostinato: two notes rocking like a clock, from bar 1
    for e in range(8): n(piano, ch[0] if e % 2 == 0 else ch[2], t0+e*b/2, b*0.45, 52+int(18*grow))
    # ticking clock every beat
    for e in range(4): n(dr, 75, t0+e*b, 0.04, 55)
    # organ enters at bar 3, builds
    if k >= 2:
        for p in ch: n(organ, p, t0, bar*1.0, 40+int(55*grow))
        n(organ, N(root)-12, t0, bar, 45+int(50*grow))
    # strings from bar 5, cello from bar 7
    if k >= 4: n(strings, N(ch[1])+12, t0, bar, 35+int(45*grow)); n(strings, N(ch[2])+12, t0+2*b, 2*b, 30+int(40*grow))
    if k >= 6: n(cello, root, t0, bar, 55+int(30*grow))
    # long melody on organ high register (bars 8-15): slow, yearning
    if k >= 8:
        mel = ["E5", "C5", "D5", "B4", "C5", "A4", "B4", "G#4"][k % 8]; n(organ, mel, t0, bar*0.95, 80+int(20*grow)); n(choir, N(mel)-12, t0, bar, 50+int(30*grow))
    if k in (7, 15): n(bells, ch[2], t0+3*b, 2*b, 70)
# final: everything holds on A minor -> A major lift (hope)
t = END; [n(organ, p, t, 4*b, 100) for p in ("A2", "A3", "C#4", "E4", "A4")]; [n(strings, p, t, 4*b, 80) for p in ("A4", "C#5", "E5")]; n(choir, "A4", t, 4*b, 70); n(piano, "A4", t, 2*b, 60)
M.write("music/space_theme.mid")
subprocess.run("fluidsynth -ni -g 0.85 -r 44100 -F music/space_raw.wav ../ep16/assets/sf/GeneralUser-GS.sf2 music/space_theme.mid", shell=True, capture_output=True)
subprocess.run("ffmpeg -y -loglevel error -i music/space_raw.wav -af 'aecho=0.8:0.85:400|800|1200:0.4|0.28|0.18,highpass=f=30,acompressor=threshold=-18dB:ratio=2,loudnorm=I=-14:TP=-1.5,afade=t=out:st=60:d=4' -b:a 192k music/space_theme_preview.mp3", shell=True)
print("ok", round(END+4*b, 1))
