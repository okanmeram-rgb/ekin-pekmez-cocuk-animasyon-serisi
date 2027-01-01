"""freesound.org: yalnız CC0 / CC-BY kayıtlar; önizleme mp3 indirir."""
import subprocess, re, json, urllib.parse, html, os
from concurrent.futures import ThreadPoolExecutor
def g(u, o=None): return subprocess.run(['curl', '-sL', '-m', '25', '-A', 'Mozilla/5.0 kids-video/1.0']+(['-o', o] if o else [])+[u], capture_output=True).stdout.decode('utf8', 'ignore')
A = {'donkey': 'donkey bray', 'zebra': 'zebra', 'elephant': 'elephant trumpet', 'bear': 'bear growl', 'dolphin': 'dolphin', 'horse': 'horse whinny', 'monkey': 'monkey', 'rabbit': 'rabbit', 'crocodile': 'crocodile', 'giraffe': 'giraffe'}
def ara(k):
    a, q = k; O = []
    for lis, ad in (('"Creative Commons 0"', 'CC0'), ('"Attribution"', 'CC BY')):
        t = g('https://freesound.org/search/?q='+urllib.parse.quote(q)+'&f='+urllib.parse.quote('license:'+lis+' duration:[0.5 TO 60]')+'&s='+urllib.parse.quote('Rating (highest first)'))
        for m in re.finditer(r'<div[^>]*class="bw-player"[^>]*>', t):
            d = dict(re.findall(r'data-([\w-]+)="([^"]*)"', m.group(0))); O.append((ad, d))
        if not O: print('!!', a, len(t), re.sub(r'\s+', ' ', t[:300]))
    return a, O
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as p: R = list(p.map(ara, A.items()))
    L = []
    for a, O in R:
        for i, (l, d) in enumerate(O[:26]): L.append(dict(hayvan=a, dosya=f'ses_ham/{a}_s{i:02d}.mp3', url=d.get('mp3', ''), lis=l, kim='', tur=html.unescape(d.get('title', '')), kay='freesound.org/s/'+d.get('sound-id', '')))
    with ThreadPoolExecutor(6) as p: list(p.map(lambda c: g(c['url'], c['dosya']), [c for c in L if c['url']]))
    L = [c for c in L if os.path.exists(c['dosya']) and os.path.getsize(c['dosya']) > 3000]; json.dump(L, open('adaylar4.json', 'w'), ensure_ascii=False, indent=0)
    for a in A: print(a, [c['tur'][:28] for c in L if c['hayvan'] == a])
