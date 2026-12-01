"""Original anime-opening style track (D major, 175 bpm, 'royal road' IV-V-iii-vi), rendered with FluidR3_GM samples."""
import mido, subprocess
BPM = 168; TPB = 480; E = TPB//2; S = TPB//4; BAR = TPB*4
mid = mido.MidiFile(ticks_per_beat=TPB)
def track(ch, prog, vol=100):
    tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.Message("program_change", channel=ch, program=prog, time=0))
    tr.append(mido.Message("control_change", channel=ch, control=7, value=vol, time=0)); return tr
ev = {}
def note(ch, n, start, dur, vel=100): n = n+2 if ch != 9 else n; ev.setdefault(ch, []).append((start, 1, n, vel)); ev[ch].append((start+dur, 0, n, 0))
CH = {"G": (55, 59, 62), "A": (57, 61, 64), "F#m": (54, 57, 61), "Bm": (59, 62, 66), "D": (50, 54, 57), "Em": (52, 55, 59)}
ROOT = {"G": 43, "A": 45, "F#m": 42, "Bm": 47, "D": 38, "Em": 40}
form = [("intro", ["Bm", "A"]), ("verse", ["Bm", "G", "D", "A", "Bm", "G", "D", "A"]), ("chorus", ["G", "A", "F#m", "Bm", "G", "A", "F#m", "Bm"]),
        ("chorus", ["G", "A", "F#m", "Bm", "G", "A", "F#m", "Bm"]), ("outro", ["G", "A", "Bm", "Bm"])]
MEL = [[74, None, 74, 76, 78, None, 76, 74], [76, None, 76, 78, 81, None, 78, 76], [73, 74, 76, 78, 76, 74, 73, 69], [71, None, 69, 71, 74, None, None, None],
       [74, None, 74, 76, 78, None, 81, 83], [81, None, 78, 76, 78, None, 76, 73], [76, 78, 81, 78, 76, 73, 71, 69], [71, None, None, None, None, None, None, None]]
t = 0
for sec, chords in form:
    for b, c in enumerate(chords):
        tri = CH[c]; r = ROOT[c]
        # drums (ch 9)
        if sec != "intro":
            for k in range(4): note(9, 36, t+k*TPB, S, 115)
            if sec == "chorus":
                for k in (1, 3): note(9, 36, t+k*TPB+E, S, 95)
            for k in (1, 3): note(9, 38, t+k*TPB, S, 110)
            for k in range(16 if sec == "chorus" else 8): note(9, 42, t+k*(S if sec == "chorus" else E), S, 70+(15 if k % 2 == 0 else 0))
            if b == 0: note(9, 49, t, TPB, 110)
            if b == len(chords)-1:
                for k in range(8): note(9, 38 if k % 2 else 45, t+2*TPB+k*S, S, 90+k*3)
        else:
            note(9, 49, t, TPB*2, 100) if b == 0 else None
            for k in range(8): note(9, 38, t+2*TPB+k*S, S, 60+k*8) if b == 1 else None
        # bass (ch 1) driving 8ths
        for k in range(8): note(1, r, t+k*E, E-20, 105)
        # piano (ch 0) 16th arpeggios in chorus, stabs elsewhere
        if sec == "chorus":
            pat = [tri[0]+12, tri[1]+12, tri[2]+12, tri[1]+12]
            for k in range(16): note(0, pat[k % 4], t+k*S, S, 80)
        else:
            for k in (0, 3, 6): note(0, tri[0]+12, t+k*E, E, 95); note(0, tri[1]+12, t+k*E, E, 95); note(0, tri[2]+12, t+k*E, E, 95)
        # strings pad (ch 2)
        for n in tri: note(2, n+12, t, BAR, 70 if sec != "intro" else 90)
        # distorted guitar (ch 3): power chord 8ths in verse/chorus
        if sec in ("verse", "chorus", "outro"):
            for k in range(8): note(3, r+12, t+k*E, E-30, 90); note(3, r+19, t+k*E, E-30, 85)
        # lead melody (ch 4 overdrive guitar + ch 5 strings doubling) in chorus
        if sec == "chorus":
            for k, n in enumerate(MEL[b]):
                if n is None: continue
                dur = E
                j = k+1
                while j < 8 and MEL[b][j] is None: dur += E; j += 1
                note(4, n, t+k*E, dur-10, 105); note(5, n+12, t+k*E, dur-10, 75)
        t += BAR
progs = {0: (0, 90), 1: (33, 110), 2: (48, 70), 3: (30, 75), 4: (29, 100), 5: (40, 70), 9: (0, 110)}
for ch, (p, v) in progs.items():
    tr = track(ch, p, v); evs = sorted(ev.get(ch, []), key=lambda e: (e[0], e[1])); last = 0
    for (tt, on, n, vel) in evs:
        tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=n, velocity=vel, time=tt-last)); last = tt
mid.tracks[0].insert(0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
mid.save("anime3.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "44100", "-F", "audio/anime3_raw.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "anime3.mid"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/anime3_raw.wav", "-af", "acompressor=threshold=-14dB:ratio=3:attack=10:release=120,aecho=0.8:0.6:40:0.15,loudnorm=I=-14:TP=-1.5", "-ar", "44100", "audio/music_anime3.wav"], check=True)
print("ok", t/TPB*60/BPM, "s")
