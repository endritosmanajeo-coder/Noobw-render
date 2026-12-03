import pretty_midi as pm
BPM=118; b=60/BPM; e=b/2; OFF=1.0  # 1 s pickup
M=pm.PrettyMIDI(initial_tempo=BPM)
def inst(prog, drum=False, name=""): i=pm.Instrument(program=prog, is_drum=drum, name=name); M.instruments.append(i); return i
mar, wh, piz, bas, tim, hit, glk, dr = inst(12), inst(78), inst(45), inst(32), inst(47), inst(55), inst(9), inst(0, True)
N=pm.note_name_to_number
def n(i, note, t, d, v=100): i.notes.append(pm.Note(velocity=v, pitch=N(note) if isinstance(note, str) else note, start=t, end=t+d))
# pickup: timpani roll crescendo + snare roll
for k in range(16): n(tim, "F2", OFF-1.0+k*0.0625, 0.07, 40+k*5); n(dr, 38, OFF-0.5+k*0.031, 0.03, 30+k*5) if k < 16 else None
mel = [["C5","F5","A5","F5","C6",None,"A5",None], ["D5","F5","A#5","F5","D6",None,"A#5",None],
       ["E5","G5","C6","G5","E6","D6","C6","A#5"], ["A5",None,"F5",None,"C6","A5","F6",None]]
chords = [("F2","C3"), ("A#1","F2"), ("C2","G2"), ("F2","C3")]
for bar in range(4):
    t0 = OFF+bar*4*b
    for k, p in enumerate(mel[bar]):
        if p: n(mar, p, t0+k*e, e*0.95, 105 if k % 2 == 0 else 88)
        if p and bar >= 2: n(wh, N(p)-12, t0+k*e, e*0.9, 80)
    r, f = chords[bar]
    for beat in range(4):
        n(piz, r if beat % 2 == 0 else f, t0+beat*b, b*0.5, 100); n(bas, r, t0+beat*b, b*0.45, 85)
        n(dr, 36 if beat % 2 == 0 else 39, t0+beat*b, 0.1, 110 if beat % 2 == 0 else 95)
        for s in range(2): n(dr, 82, t0+beat*b+s*e, 0.05, 60)
    if bar == 0: [n(glk, x, t0+i*0.06, 0.4, 90) for i, x in enumerate(("F6", "A6", "C7"))]
    if bar == 3: [n(dr, 38, t0+3*b+k*e/2, 0.04, 70+k*12) for k in range(4)]
# BOOM: orchestra hit + timpani + crash + low F, then glock sparkle
T = OFF+16*b
for p in ("F3", "A3", "C4", "F4"): n(hit, p, T, 1.2, 120)
n(tim, "F2", T, 1.5, 127); n(dr, 49, T, 1.5, 120); n(dr, 36, T, 0.2, 127); n(bas, "F1", T, 1.5, 110)
for i, x in enumerate(("C6", "F6", "A6", "C7", "F7")): n(glk, x, T+0.25+i*0.07, 0.6, 70)
M.write("theme.mid"); print(round(T+2.2, 2))
