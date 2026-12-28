import json, re, sys, difflib; sys.path.insert(0, 'voice'); from lines48 import LINES
T = json.load(open('times.json')); W = json.load(open('words.json')); nz = lambda s: re.sub(r"[^a-z0-9]", '', s.lower()); C = []
for v, i, tx in LINES:
    t0, t1, _ = T[i]; off = t0 - W[i]['a'] + W[i]['a']; ws = tx.split(); hw = [(nz(w), t0 + a, t0 + b) for w, a, b in W[i]['w']]; m = difflib.SequenceMatcher(None, [nz(w) for w in ws], [h[0] for h in hw], autojunk=False); st = [None] * len(ws)
    for a, b, n in m.get_matching_blocks(): [st.__setitem__(a + k, hw[b + k][1]) for k in range(n)]
    st[0] = t0; kn = [k for k, x in enumerate(st) if x is not None] + [len(ws)]; vals = [x for x in st if x is not None] + [t1]
    for a, b, x, y in zip(kn, kn[1:], vals, vals[1:]): [st.__setitem__(k, x + (y - x) * (k - a) / (b - a)) for k in range(a, b)]
    cur = []; s0 = st[0]
    for k, w in enumerate(ws):
        cur.append(w); ln = len(' '.join(cur)); nxt = len(ws[k + 1]) if k + 1 < len(ws) else 99; end = k + 1 == len(ws)
        if end or (w[-1] in '.?!' and ln > 14) or ln + nxt > 62 or (w[-1] == ',' and ln > 34): C.append([s0, st[k + 1] if not end else t1, ' '.join(cur)]); cur = []; s0 = st[k + 1] if not end else 0
f = lambda t: f"{int(t // 3600):02d}:{int(t // 60) % 60:02d}:{int(t) % 60:02d},{int(t * 1000) % 1000:03d}"
def two(s):
    if len(s) < 36: return s
    k = min((i for i, c in enumerate(s) if c == ' '), key=lambda i: abs(i - len(s) / 2)); return s[:k] + '\n' + s[k + 1:]
for k in range(len(C) - 1): C[k][1] = min(max(C[k][1] + .12, C[k][0] + .8), C[k + 1][0] - .02)
open('subs.srt', 'w').write('\n'.join(f"{k + 1}\n{f(a)} --> {f(b)}\n{two(s)}\n" for k, (a, b, s) in enumerate(C))); print(len(C), max(len(c[2]) for c in C), min(b - a for a, b, _ in C)); print('\n'.join(f'{f(a)} {s}' for a, b, s in C[:6]))
