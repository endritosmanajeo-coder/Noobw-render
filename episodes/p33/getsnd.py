# getsnd.py: free recordings (CC0 only) by title from the freesound copy on Hugging Face -> build/real/ID.wav
import sys, json, os, urllib.request; sys.path.insert(0, '/home/claude/realsnd'); import hf
OUT = '/home/claude/p33/build/real'; os.makedirs(OUT, exist_ok=True); log = json.load(open(OUT + '/src.json')) if os.path.exists(OUT + '/src.json') else {}
want = dict(a.split(':', 1) for a in sys.argv[1:])
for i, q in want.items():
    if os.path.exists(f'{OUT}/{i}.wav'): continue
    hit = None
    for off in (0, 100, 200):
        r = hf.search(q, 100, off)
        for x in r.get('rows', []):
            w = x['row']
            if str(w.get('id') or w.get('sound_id') or w.get('freesound_id')) == i: hit = w; break
        if hit or 'rows' not in r or len(r['rows']) < 100: break
    if not hit: print(i, 'not found', list(r.keys())[:4], str(r)[:160]); continue
    a = hit['audio']; u = a[0]['src'] if isinstance(a, list) else a['src']; lic = hit.get('license'); print(i, hit.get('title'), lic, u[:60])
    if 'zero' not in str(lic) and 'cc0' not in str(lic).lower(): print('  not CC0, skipped'); continue
    raw = f'{OUT}/{i}.bin'; open(raw, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python'}), timeout=120).read()); os.system(f'ffmpeg -y -loglevel error -i {raw} -ar 48000 {OUT}/{i}.wav && rm {raw}'); log[i] = dict(title=hit.get('title'), license=str(lic), user=hit.get('username')); json.dump(log, open(OUT + '/src.json', 'w'), indent=0)
