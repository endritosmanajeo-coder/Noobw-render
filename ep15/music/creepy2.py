import pretty_midi as pm
BPM=66; b=60/BPM; M=pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i=pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
box, pia, cho, wh, drn, dr = I(10), I(0), I(52), I(78), I(32), I(0, True)
N=pm.note_name_to_number
def n(i, p, t, d, v): i.notes.append(pm.Note(velocity=v, pitch=N(p) if isinstance(p, str) else p, start=t, end=t+d))
# winding music box: accelerating clicks
t = 0.0; gap = 0.16
for k in range(12): n(dr, 76 if k % 2 else 77, t, 0.04, 60+k*3); t += gap; gap *= 0.9
T0 = t+0.25
A = [("A5",1),("C6",1),("B5",.5),("G#5",.5),("A5",1)]; B_ = [("A5",1),("C6",1),("E6",1),("D#6",1)]
def phrase(inst, ph, t0, shift=0, v=80, legato=0.95):
    t = t0
    for p, d in ph: n(inst, N(p)+shift, t, d*b*legato, v); t += d*b
bar = 4*b
for i, ph in enumerate([A, B_, A, B_]):
    t0 = T0+i*bar; phrase(box, ph, t0, 0, 82)
    if i >= 1: phrase(pia, ph, t0, -24, 70)
    if i >= 2: n(cho, "A3", t0, bar, 55); n(cho, "E4", t0, bar, 45); n(cho, "C4" if i == 2 else "D#4", t0, bar, 45)
    n(drn, "A1", t0, bar, 75)
    n(dr, 36, t0, 0.1, 55); n(dr, 36, t0+0.24, 0.1, 35)
# whistled motif alone, like someone in the town
t1 = T0+4*bar; phrase(wh, A, t1, -12, 70, 0.85); phrase(wh, B_[:3], t1+bar, -12, 65, 0.85); n(drn, "A1", t1, 2*bar, 60)
n(box, "D#6", t1+bar+3*b, 3*b, 55); n(cho, "D#4", t1+bar+2*b, 3*b, 35)
M.write("creepy2.mid"); print(round(t1+bar+6*b, 1))
