# say3.py - the voice of film 2 (the Spider Queen): same storyteller, two takes a line. Run it only when no pictures are being drawn (3 GB).
s = open('/home/claude/p44/say.py').read(); a = s.index('L = dict('); b = s.index("if __name__")
from cut2 import LINES
L2 = {n: LINES[n] for n in LINES}
s = s[:a] + 'L = L2\n' + s[b:]; s = s.replace("for k in (1, 2, 3):", "for k in (1, 2):").replace("fv.say(t, seed=100 * k + int(n[1:])", "fv.say(t, seed=300 * k + int(n[1:])"); exec(compile(s, 'say3', 'exec'))
