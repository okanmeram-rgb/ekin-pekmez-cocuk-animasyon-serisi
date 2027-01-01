import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from indir import al, slug
os.makedirs('ses_ham', exist_ok=True); R = json.load(open('adaylar.json')); I = []
for r in R:
    for n, c in enumerate(r['c']):
        ad = c.get('ad', ''); e = (ad or c['url'].split('?')[0]).rsplit('.', 1)[-1].lower()
        if e not in ('wav', 'mp3', 'm4a', 'mp4', 'mov', 'ogg', 'oga', 'flac', 'mts', 'webm', 'aac', '3gp', 'mpga') or c.get('boy', 0) > 40e6 or n > 9: continue
        c['dosya'] = f"ses_ham/{slug(r['h'][1])}_{n}.{e}"; I.append((c['url'], c['dosya']))
json.dump(R, open('adaylar.json', 'w'), ensure_ascii=False, indent=0)
with ThreadPoolExecutor(8) as p: list(p.map(lambda x: al(*x), I))
print(len(I), 'istenen', sum(os.path.exists(d) and os.path.getsize(d) > 2000 for _, d in I), 'inen')
