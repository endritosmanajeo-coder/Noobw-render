import sys; sys.argv = ['x']; s = open('/home/claude/p53/pick53.py').read(); exec(compile(s[:s.rindex("if __name__ == '__main__'")], 'pk', 'exec'))
from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
for n, tp, st, low, wet in (('12_1', .75, -5, .4, .3), ('12_1', .65, -7, .4, .3), ('12_2', .80, -7, .4, .3), ('12_2', .72, -8, .35, .3), ('16_1', 1.15, -6, .25, .2), ('16_1', 1.1, -7, .15, .15), ('13_1', .9, -8, .2, .2)):
    y = giant(rb(edge(load(n)), tp, st, False), wet, -10, low, 1.5); print(n, tp, st, round(len(y) / SR, 2), ' '.join(q[0] for q in VX.words(wm, y.mean(1).astype(np.float32), SR)))
