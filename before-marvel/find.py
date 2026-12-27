import json, sys, urllib.parse, urllib.request
def q(s, rows=40):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': s, 'rows': rows, 'output': 'json'}) + '&fl[]=identifier&fl[]=title&fl[]=downloads&fl[]=item_size&sort[]=downloads+desc'
    try: r = json.load(urllib.request.urlopen(u, timeout=40))['response']['docs']
    except Exception as e: print('ERR', s, e); return
    print('##', s, len(r))
    for d in r: print('  ', d['identifier'], '|', str(d.get('title'))[:90], '|', d.get('downloads'), '|', round((d.get('item_size') or 0) / 1e6), 'MB')
for s in sys.argv[1:]: q(s)
