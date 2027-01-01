"""Açık lisanslı gerçek kayıt adaylarını toplar: ESC-50 (klip bazında CC0/CC BY), iNaturalist (CC0/CC BY), bilimsel arşivler."""
import csv, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
UA = 'kids-video/1.0'; ESC = os.environ.get('ESC', '.')
A = {'lion': ['Panthera leo'], 'tiger': ['Panthera tigris'], 'elephant': ['Elephantidae'], 'giraffe': ['Giraffa'], 'monkey': ['Cercopithecidae', 'Cebidae', 'Pan troglodytes'], 'zebra': ['Equus quagga', 'Equus zebra'], 'bear': ['Ursidae'], 'panda': [], 'wolf': ['Canis lupus'], 'fox': ['Vulpes vulpes'], 'rabbit': ['Leporidae'], 'squirrel': ['Sciurus', 'Tamiasciurus'], 'hedgehog': ['Erinaceus'], 'deer': ['Cervus elaphus', 'Cervidae'], 'horse': ['Equus caballus'], 'cow': ['Bos taurus'], 'sheep': ['Ovis aries'], 'goat': ['Capra hircus'], 'pig': ['Sus scrofa domesticus', 'Sus domesticus'], 'donkey': ['Equus asinus'], 'dog': ['Canis familiaris'], 'cat': ['Felis catus'], 'hen': ['Gallus gallus domesticus'], 'rooster': ['Gallus gallus'], 'duck': ['Anas platyrhynchos'], 'goose': ['Anser', 'Branta canadensis'], 'turkey': ['Meleagris gallopavo'], 'parrot': ['Psittacidae'], 'owl': ['Strix', 'Bubo'], 'eagle': ['Haliaeetus leucocephalus', 'Aquila'], 'penguin': ['Spheniscidae', 'Spheniscus', 'Aptenodytes', 'Pygoscelis'], 'flamingo': ['Phoenicopterus'], 'frog': ['Pelophylax', 'Hylidae'], 'snake': ['Crotalus', 'Serpentes'], 'crocodile': ['Alligator mississippiensis', 'Crocodylia'], 'dolphin': ['Delphinidae'], 'whale': ['Megaptera novaeangliae', 'Cetacea'], 'shark': [], 'bee': ['Bombus', 'Apis mellifera'], 'butterfly': []}
def J(u):
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', UA, u], capture_output=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(2+3*k)
    return {}
def ina(x):
    a, t = x; C = []
    j = J(f"https://api.inaturalist.org/v1/observations?taxon_name={t.replace(' ', '%20')}&sounds=true&sound_license=cc0,cc-by&order_by=votes&per_page=24")
    for r in j.get('results', []):
        for s in r.get('sounds', [])[:2]:
            if (s.get('license_code') or '') in ('cc0', 'cc-by') and s.get('file_url'): C.append(dict(h=a, url=s['file_url'], lis=s['license_code'], kim=s.get('attribution'), kay=f"inaturalist.org/observations/{r['id']}", tur=(r.get('taxon') or {}).get('name')))
    return C[:22]
def esc():
    M = {'dog': 'dog', 'cat': 'cat', 'cow': 'cow', 'pig': 'pig', 'sheep': 'sheep', 'rooster': 'rooster', 'hen': 'hen', 'frog': 'frog', 'sea_waves': 'shark', 'insects': 'bee', 'water_drops': 'shark', 'chirping_birds': 'butterfly'}; L = {}
    for l in open(ESC+'/LICENSE', encoding='utf8'):
        m = re.match(r'- \[(.+?)\.ogg\]: clip derived from (.*) \((http\S+)\) by (.*) \[(.*?)\]', l.strip())
        if m: L[m[1]] = m.groups()
    for r in csv.DictReader(open(ESC+'/esc50.csv')):
        k = '-'.join(r['filename'][:-4].split('-')[:3])
        if r['category'] in M and k in L and L[k][4] in ('CC0', 'CC-BY'): yield dict(h=M[r['category']], url='https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/'+r['filename'], lis=L[k][4], kim=L[k][3], kay=L[k][2], tur=r['category'])
def sabit():
    for a, no in (('giraffe', 5771502), ('tiger', 4738078), ('panda', 11226710), ('elephant', 17070701), ('bear', 0)):
        j = J(f'https://api.figshare.com/v2/articles/{no}') if no else {}
        for f in j.get('files', []):
            if re.search(r'\.(wav|mp3|mp4)$', f['name'], re.I): yield dict(h=a, url=f['download_url'], ext=f['name'].rsplit('.', 1)[1].lower(), lis=(j.get('license') or {}).get('name'), kim=j['authors'][0]['full_name'], kay=j.get('figshare_url') or f'figshare {no}', tur=f['name'])
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as p: R = [c for l in p.map(ina, [(a, t) for a, T in A.items() for t in T]) for c in l]
    R += list(esc())+list(sabit()); say = {}; gor = set(); O = []
    for c in R:
        if c['url'] in gor: continue
        gor.add(c['url']); n = say[c['h']] = say.get(c['h'], 0)+1; c['dosya'] = f"ses_ham/{c['h']}_{n:02d}.{c.get('ext') or c['url'].split('?')[0].rsplit('.', 1)[-1].lower()}"; O.append(c)
    json.dump(O, open('adaylar.json', 'w'), ensure_ascii=False, indent=0); print(say, 'eksik', [a for a in A if a not in say], flush=True)
    def al(c): 
        if not os.path.exists(c['dosya']): subprocess.run(['curl', '-sfL', '-m', '60', '--max-filesize', '45000000', '-A', UA, '-o', c['dosya'], c['url']])
    with ThreadPoolExecutor(10) as p: list(p.map(al, O))
    print('inen', len(os.listdir('ses_ham')), '/', len(O))
