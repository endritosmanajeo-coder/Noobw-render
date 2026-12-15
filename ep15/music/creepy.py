import pretty_midi as pm
BPM=70; b=60/BPM; M=pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i=pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
box, box2, cel, pad, bass, dr = I(10), I(10), I(8), I(89), I(32), I(0, True)
N=pm.note_name_to_number
def n(i, p, t, d, v): i.notes.append(pm.Note(velocity=v, pitch=N(p) if isinstance(p, str) else p, start=t, end=t+d))
# earworm: A harmonic minor, 8 eighths per bar
mot = [["A5","C6","E6","D6","C6","B5","G#5","B5"], ["A5","C6","E6","D6","C6","B5","E5",None],
       ["F5","A5","C6","B5","A5","G#5","E5","G#5"], ["A5","C6","E6","G#5","A5",None,"E6",None]]
ch = [("A2","E3","A3","C4"), ("A2","E3","A3","C4"), ("F2","C3","F3","A3"), ("E2","B2","E3","G#3")]
for rep in range(2):
    for bar in range(4):
        t0 = (rep*4+bar)*4*b
        for k, p in enumerate(mot[bar]):
            if not p: continue
            v = 78 if k % 2 == 0 else 62
            n(box, p, t0+k*b/2, b*0.9, v); n(box2, N(p), t0+k*b/2+0.012, b*0.9, int(v*0.55))   # doubled -> detuned with pitch bend
            if rep == 1: n(cel, N(p)-12, t0+k*b/2, b*0.45, 50)
        for p in ch[bar]: n(pad, p, t0, 4*b, 45)
        n(bass, ch[bar][0], t0, 4*b*0.95, 60)
        for beat in (0, 2):  # slow heartbeat
            n(dr, 36, t0+beat*b, 0.1, 70); n(dr, 36, t0+beat*b+0.22, 0.1, 45)
box2.pitch_bends.append(pm.PitchBend(pitch=-260, time=0.0))  # slightly out of tune music box
# last note hangs unresolved
n(box, "E6", 8*4*b, 3*b, 70); n(pad, "E3", 8*4*b, 3*b, 40); n(pad, "G#3", 8*4*b, 3*b, 35)
M.write("creepy.mid"); print(round(8*4*b+3*b, 1))
