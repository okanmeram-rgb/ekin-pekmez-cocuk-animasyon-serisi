import json, os, numpy as np
from multiprocessing import Pool
from sec import oku, model, SR, ALCAK
from indir import J, inat, al, OK, slug
TEK = {'Tavuk': 'Gallus%20gallus&term_id=9&term_value_id=10', 'Horoz': 'Gallus%20gallus&term_id=9&term_value_id=11', 'Ördek': 'Anas%20platyrhynchos', 'Güvercin': 'Columba%20livia', 'Köpek': 'Canis%20familiaris', 'Sinek kuşu': 'Calypte%20anna', 'Sincap': 'Tamiasciurus%20hudsonicus', 'Kurt': 'Canis%20lupus', 'Pika': 'Ochotona%20princeps', 'Dağ keçisi': 'Capra', 'Bülbül': 'Luscinia%20megarhynchos', 'Civciv': ''}
def puanla(a):
    ad, s, adaylar = a; I, LB = model(); ix = I.get_input_details()[0]['index']; ox = I.get_output_details()[0]['index']
    ins = [j for j, l in enumerate(LB) if l.startswith('Human')]
    def skor(x, k): q = np.zeros(3*SR, np.float32); y = x[k:k+3*SR]; q[:len(y)] = y/(np.abs(y).max()+1e-9)*.8; I.set_tensor(ix, q[None]); I.invoke(); return 1/(1+np.exp(-I.get_tensor(ox)[0]))
    en = []
    for c in adaylar:
        if not os.path.exists(c['dosya']): continue
        x = np.nan_to_num(oku(c['dosya']))[:60*SR]
        if len(x) < SR*.5: continue
        K = [j for j, l in enumerate(LB) if l.split('_')[0] == c['tur'] or l.split('_')[0].split()[0] == c['tur'].split()[0]] + ([j for j, l in enumerate(LB) if l.startswith('Dog')] if ad == 'Köpek' else [])
        for k in range(0, max(1, len(x)-2*SR), SR):
            o = skor(x, k); w = x[k:k+3*SR]; e = 10*np.log10(np.square(w[:len(w)//2400*2400].reshape(-1, 2400)).mean(1)+1e-12); en.append((float(o[K].max()) if K else 0, float(np.ptp(np.percentile(e, [15, 90]))), k/SR, c))
    if en: 
        en.sort(key=lambda t: -(t[0]*40+min(t[1], 30))); t = en[0]
        if s is None or (t[0] > max(.3, s['tani']) or ad in ('Tavuk', 'Horoz', 'Dağ keçisi', 'Pika')): s = dict(s or {}, ad=ad, dosya=t[3]['dosya'], bas=t[2], net=round(t[1], 1), tani=round(t[0], 2), lis=t[3]['lis'], kim=t[3]['kim'], kay=t[3]['kay'], tur=t[3]['tur'])
    if s: o = skor(oku(s['dosya']), int(s['bas']*SR)); j = np.argsort(-o)[:2]; s['ust'] = [f"{LB[i].split('_')[1]} {o[i]:.2f}" for i in j]; s['insan'] = round(float(o[ins].max()), 2)
    return s
if __name__ == '__main__':
    S = json.load(open('secim.json')); D = {s['ad']: s for s in S}; A = {}
    from concurrent.futures import ThreadPoolExecutor
    def ara(ad):
        if not TEK[ad]: return ad, []
        j = J(f'https://api.inaturalist.org/v1/observations?taxon_name={TEK[ad]}&sounds=true&sound_license=cc0,cc-by&order_by=votes&per_page=14'); C = [c for r in j.get('results', []) for c in inat(r) if c['lis'] in OK][:14]
        for n, c in enumerate(C): c['dosya'] = f"ses_ham/{slug(ad)}_x{n}.{c['url'].split('?')[0].rsplit('.', 1)[-1]}"; al(c['url'], c['dosya'])
        return ad, C
    with ThreadPoolExecutor(6) as p: A = dict(p.map(ara, TEK))
    with Pool(4) as p: O = p.map(puanla, [(s['ad'], s, A.get(s['ad'], [])) for s in S], chunksize=1)
    json.dump([o for o in O if o], open('secim2.json', 'w'), ensure_ascii=False, indent=0)
    for o in O:
        if o['ad'] in TEK: print('YENİ', o['ad'], o['tani'], o['net'], o['tur'], o['ust'])
    print('İNSAN:', [(o['ad'], o['insan']) for o in O if o['insan'] > .15]); print('MEMELİ:', ' | '.join(f"{o['ad']}: {o['ust']}" for o in O if o['tani'] < .3 and o['ad'] not in TEK))
