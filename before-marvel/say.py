# say.py: the storyteller. One good take of our own invented voice (v_B.wav) is the model for all lines, so he always sounds like the same person.
import os, sys, time, json; os.environ['QBASE'] = '/home/claude/p42/m/base'; import numpy as np, soundfile as sf, importlib.util as IU; _s = IU.spec_from_file_location('fixvoice', '/home/claude/noobw-render/blender/fixvoice.py'); fixvoice = IU.module_from_spec(_s); _s.loader.exec_module(fixvoice)
REF = "Doctor Doom won. So what happens after Doomsday? Marvel already told us, in a comic from twenty fifteen. And now it gets insane. You see that sun? That's not a sun. That's the Human Torch."
L = dict(l01="Spider-Man did not invent the web shooters.",
 l02="She did. In nineteen forty-one. He came twenty-one years later.",
 l03="And she's not the only one.",
 l04="Iron Man. Nineteen thirty-nine. A giant made of steel, and the hero climbs inside.",
 l05="Thor. Nineteen forty. He throws his hammer, and it comes back.",
 l06="Black Panther. Nineteen forty-one. One single story, and then he was gone.",
 l07="And now, the crazy one. Doctor Doom. The villain of Doomsday.",
 l08="Nineteen forty. He shrinks two people to the size of bugs. Their names?",
 l09="Jan. And Wanda.",
 l10="Not one of them was Marvel. Every page is real, and almost nobody knows.",
 l11="So, who copied who?")
if __name__ == '__main__':
    fv = fixvoice.Fix('/home/claude/p42/v_B.wav', REF); print('loaded', flush=True)
    for k in (1, 2, 3):
        for n, t in L.items():
            f = f'/home/claude/p44/vo/{n}_{k}.wav'
            if os.path.exists(f): continue
            a = time.time(); x, sr = fv.say(t, seed=100 * k + int(n[1:]), max_new_tokens=60 + int(len(t) * 1.6)); sf.write(f, x, sr); print(n, k, round(len(x) / sr, 2), 's in', round(time.time() - a), flush=True)
    print('ALLDONE', flush=True)
