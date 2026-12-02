import mido, subprocess
mid = mido.MidiFile(ticks_per_beat=480); B = 480
def track(prog, ch, notes, vel=80):
    tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.Message("program_change", program=prog, channel=ch)); ev = []
    for st, du, n, v in notes: ev += [(int(st*B), "on", n, v), (int((st+du)*B), "off", n, 0)]
    ev.sort(key=lambda e: (e[0], e[1] == "on")); last = 0
    for tk, ty, n, v in ev: tr.append(mido.Message("note_on" if ty == "on" else "note_off", note=n, velocity=v, channel=ch, time=tk-last)); last = tk
mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(104))]))
# A minor creepy lullaby, 3/4 feel in 8 bar loop: Am - F - Dm - E
mel = [76, 72, 69, 71, 72, 74, 76, 77, 76, 72, 69, 68, 69, 71, 72, 71, 74, 72, 69, 65, 64, 65, 68, 71]
chords = [(57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)]
M, P, S = [], [], []
for rep in range(10):
    o = rep*24
    for i, n in enumerate(mel): M.append((o+i, 0.9, n+12, 70 if i % 3 else 92))
    for c in range(4):
        ch = chords[(c+rep*0) % 4]; base = o+c*6
        for k in range(6): P.append((base+k, 0.4, ch[k % 3]-12 if k == 0 else ch[k % 3], 55))
        S.append((base, 6, ch[0]-12, 45)); S.append((base, 6, ch[2], 35))
track(10, 0, M, 80); track(45, 1, P); track(49, 2, S)
mid.save("audio/musicbox.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", "44100", "-F", "audio/music_box.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "audio/musicbox.mid"], check=True, capture_output=True)
print("ok")
