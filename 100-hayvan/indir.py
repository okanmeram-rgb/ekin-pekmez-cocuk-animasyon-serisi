import json, os, re, time, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from liste import H
OK = {'cc0', 'cc-by', 'pd'}; UA = 'video-maker/1.0'; D = 'ses_ham'
def J(u):
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-m', '40', '-A', UA, u], capture_output=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(3+4*k)
    return {}
def al(u, p): 
    if not os.path.exists(p): subprocess.run(['curl', '-sL', '-m', '150', '--max-filesize', '60000000', '-A', UA, '-o', p, u])
def slug(s): return s.lower().translate(str.maketrans('çğıöşüİ ', 'cgiosui_')).replace('i̇', 'i')
def inat(r): return [dict(url=s['file_url'], lis=(s.get('license_code') or 'hak saklı').lower(), kim=s.get('attribution') or '', kay=f"inaturalist.org/observations/{r['id']}", tur=(r.get('taxon') or {}).get('name')) for s in r.get('sounds', []) if s.get('file_url')]
def bir(h):
    k, ad, bil, ciz, ref = h; C = []
    if ref[:1] == 'i':
        for r in J('https://api.inaturalist.org/v1/observations/'+ref[1:]).get('results', []): C += inat(r)
    elif ref[:1] == 'z': 
        j = J('https://zenodo.org/api/records/'+ref[1:]); C += [dict(url=f['links']['self'], ad=f['key'], boy=f['size'], lis=j.get('metadata', {}).get('license', {}).get('id', '?'), kim=j['metadata']['creators'][0]['name'], kay='zenodo.org/records/'+ref[1:]) for f in j.get('files', [])]
    elif ref[:1] == 'f':
        j = J('https://api.figshare.com/v2/articles/'+ref[1:]); C += [dict(url=f['download_url'], ad=f['name'], boy=f['size'], lis=(j.get('license') or {}).get('name', '?'), kim=(j.get('authors') or [{}])[0].get('full_name', ''), kay='figshare '+ref[1:]) for f in j.get('files', [])]
    if not C or ref[:1] in ('i', 'n') and not [c for c in C if c['lis'] in OK] or not ref:
        j = J(f"https://api.inaturalist.org/v1/observations?taxon_name={bil.replace(' ', '%20')}&sounds=true&sound_license=cc0,cc-by&order_by=votes&per_page=12")
        C += [c for r in j.get('results', []) for c in inat(r) if c['lis'] in OK][:7]
    return h, C
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as p: R = list(p.map(bir, H))
    json.dump([dict(h=h, c=c) for h, c in R], open('adaylar.json', 'w'), ensure_ascii=False, indent=0)
    for h, c in R: print(h[1], h[4], len(c), [x['lis'] for x in c][:3], [x.get('ad', '')+':'+str(x.get('boy', 0)//1000) for x in c if 'ad' in x][:4])
