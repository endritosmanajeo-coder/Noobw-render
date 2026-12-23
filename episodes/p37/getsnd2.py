import sys, json, os, urllib.request; sys.path.insert(0, '/home/claude/realsnd'); import hf
OUT = '/home/claude/p37/v/real'; log = json.load(open(OUT + '/src.json'))
for a in sys.argv[1:]:
    i, q = a.split(':', 1)
    if os.path.exists(f'{OUT}/{i}.wav'): print(i, 'here'); continue
    hit = None
    for off in (0, 100):
        r = hf.search(q, 100, off)
        for x in r.get('rows', []):
            if str(x['row'].get('freesound_id')) == i: hit = x['row']; break
        if hit: break
    if not hit: print(i, 'not found'); continue
    lic = str(hit.get('license'))
    if not (lic == '0' or 'cc0' in lic.lower()): print(i, 'not CC0', lic); continue
    au = hit['audio']; u = au[0]['src'] if isinstance(au, list) else au['src']; raw = f'/dev/shm/p37/{i}.bin'; open(raw, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python'}), timeout=120).read()); os.system(f'ffmpeg -y -loglevel error -t 40 -i {raw} -ac 1 -ar 48000 {OUT}/{i}.wav && rm {raw}'); log[i] = dict(title=hit.get('title'), license='CC0-1.0', user=hit.get('username')); json.dump(log, open(OUT + '/src.json', 'w'), indent=0); print(i, hit.get('title'), 'ok')
