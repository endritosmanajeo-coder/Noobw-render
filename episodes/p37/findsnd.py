import sys; sys.path.insert(0, '/home/claude/realsnd'); import hf
for q in sys.argv[1:]:
    out = []
    for off in (0, 100):
        r = hf.search(q, 100, off)
        for x in r.get('rows', []):
            w = x['row']; lic = str(w.get('license')); 
            if lic == '0' or 'zero' in lic or 'cc0' in lic.lower(): out.append(f"{w.get('freesound_id')}:{str(w.get('title'))[:44]}")
        if len(r.get('rows', [])) < 100: break
    print('##', q, len(out), ' | '.join(out[:14]))
