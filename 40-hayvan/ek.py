import json, time, urllib.parse, re, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from bul import J, ina, UA
T = [('bear', t) for t in ('Ursus americanus', 'Ursus arctos', 'Ursus')]+[('elephant', t) for t in ('Loxodonta africana', 'Elephas maximus', 'Loxodonta')]+[('donkey', t) for t in ('Equus africanus asinus', 'Equus asinus asinus', 'Equus africanus')]+[('zebra', t) for t in ('Equus quagga burchellii', 'Equus grevyi')]+[('dolphin', t) for t in ('Tursiops truncatus', 'Tursiops', 'Orcinus orca', 'Delphinus', 'Stenella')]+[('monkey', t) for t in ('Macaca', 'Papio', 'Chlorocebus', 'Cercopithecus', 'Sapajus', 'Cebus', 'Trachypithecus')]+[('rabbit', t) for t in ('Oryctolagus cuniculus', 'Sylvilagus')]+[('horse', t) for t in ('Equus ferus caballus', 'Equus')]+[('tiger', 'Panthera tigris tigris')]
Q = {'elephant': ['elephant', 'Loxodonta'], 'zebra': ['zebra'], 'bear': ['bear growling', 'grizzly'], 'donkey': ['donkey', 'braying'], 'dolphin': ['dolphin', 'Tursiops'], 'monkey': ['monkey', 'macaque', 'howler'], 'rabbit': ['rabbit'], 'horse': ['neigh', 'whinny'], 'tiger': ['tiger'], 'lion': ['lion'], 'crocodile': ['alligator', 'crocodile'], 'butterfly': ['butterfly'], 'giraffe': ['giraffe'], 'panda': ['panda'], 'penguin': ['penguin'], 'squirrel': ['squirrel'], 'eagle': ['eagle']}
def com():
    O = []
    for a, L in Q.items():
        for q in L:
            j = J('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=40&prop=imageinfo&iiprop=url|size|extmetadata&iiextmetadatafilter=LicenseShortName|Artist&gsrsearch='+urllib.parse.quote('filetype:audio '+q))
            for p in (j.get('query') or {}).get('pages', {}).values():
                i = p['imageinfo'][0]; m = i.get('extmetadata', {}); l = m.get('LicenseShortName', {}).get('value', '?')
                if re.search(r'LL-Q|^File:(En|De|Fr|Pl|Nl|Es|It|Ru|Sv|Uk|Ko|Ja|Zh|Cs|Hu|Ca|Da|Fi|No|Pt|Ro|Sr|Tr|Be|Ka|Wikt)-|anthem|march|song|waltz|podcast|phleng|chapter|librivox|spoken|pronun', p['title'], re.I) or i['size'] > 3e7: continue
                O.append(dict(h=a, url=i['url'], lis=l, kim=re.sub('<.*?>', '', m.get('Artist', {}).get('value', ''))[:80], kay='commons.wikimedia.org/wiki/'+p['title'].replace(' ', '_'), tur=p['title'][5:]))
            time.sleep(1.2)
    return O
with ThreadPoolExecutor(4) as p: f = p.submit(com); R = [c for l in p.map(ina, T) for c in l]; R += f.result()
gor = {c['url'] for c in json.load(open('adaylar.json'))}; say = {}; O = []
for c in R:
    if c['url'] in gor: continue
    gor.add(c['url']); n = say[c['h']] = say.get(c['h'], 0)+1; c['dosya'] = f"ses_ham/{c['h']}_e{n:02d}.{c['url'].split('?')[0].rsplit('.', 1)[-1].lower()}"; O.append(c)
json.dump(O, open('adaylar2.json', 'w'), ensure_ascii=False, indent=0); print(say)
def al(c):
    if not os.path.exists(c['dosya']): subprocess.run(['curl', '-sfL', '-m', '40', '-A', UA, '-o', c['dosya'], c['url']]); 
with ThreadPoolExecutor(5) as p: list(p.map(al, O))
print(sum(os.path.exists(c['dosya']) for c in O), len(O)); [print(c['h'], c['dosya'][8:], c['tur'][:70], c['lis']) for c in O if 'commons' in c['kay']]
