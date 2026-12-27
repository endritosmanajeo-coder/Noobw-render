import json, sys
C = json.load(open('/home/claude/p41/snd/cc0.json')); n = 9
for q in sys.argv[1:]:
    ws = q.lower().split('+'); r = [(i, c) for i, c in C.items() if all(w in (c['t'] + ' ' + c['d'] + ' ' + str(c['tags']) + ' ' + c['l']).lower() for w in ws)]
    print('##', q, len(r)); [print('  ', i, c['t'][:52], '|', c['d'][:80].replace('\r', ' ').replace('\n', ' '), '|', c['l'][:40]) for i, c in r[:n]]
