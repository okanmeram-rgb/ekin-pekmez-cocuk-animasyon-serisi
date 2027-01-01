import json, numpy as np, os
from sec import model, oku, SR
from indir import J, inat, al, OK
S = {s['ad']: s for s in json.load(open('secim2.json'))}; E = {s['ad']: s for s in json.load(open('secim.json'))}; R = {r['h'][1]: r for r in json.load(open('adaylar.json'))}; S['Dağ keçisi'] = E['Dağ keçisi']
I, LB = model(); ix = I.get_input_details()[0]['index']; ox = I.get_output_details()[0]['index']; ins = [j for j, l in enumerate(LB) if l.startswith('Human')]
def pen(x, k): q = np.zeros(3*SR, np.float32); y = x[k:k+3*SR]; q[:len(y)] = y/(np.abs(y).max()+1e-9)*.8; I.set_tensor(ix, q[None]); I.invoke(); return 1/(1+np.exp(-I.get_tensor(ox)[0]))
def sec(ad, C, f=None):
    en = []
    for c in C:
        if not c.get('dosya') or not os.path.exists(c['dosya']): continue
        x = np.nan_to_num(oku(c['dosya']))[:60*SR]
        for k in range(0, max(1, len(x)-2*SR), SR):
            o = pen(x, k); w = x[k:k+3*SR]; 
            if len(w) < SR: continue
            e = 10*np.log10(np.square(w[:len(w)//2400*2400].reshape(-1, 2400)).mean(1)+1e-12); j = int(np.argmax(o)); en.append((min(30, float(np.ptp(np.percentile(e, [15, 90]))))-40*float(o[ins].max())-20*(float(o[j]) if j not in ins and not f else 0)+(40*float(o[f].max()) if f else 0), k/SR, c, LB[j].split('_')[1], float(o[j]), float(o[ins].max())))
    en.sort(key=lambda t: -t[0])
    if en: t = en[0]; c = t[2]; S[ad] = dict(ad=ad, dosya=c['dosya'], bas=t[1], lis=c['lis'], kim=c['kim'], kay=c['kay'], tur=c.get('tur') or ad, tani=0, insan=t[5]); print(ad, c.get('tur'), t[1], t[3:], len(en))
L = lambda ad: R[ad]['c']
for c in L('Civciv'): c['dosya'] = 'ses_ham/civciv_0.wav'
sec('Civciv', L('Civciv')[:1]); W = [j for j, l in enumerate(LB) if l.startswith('Canis lupus')]; print('kurt adayları', [c.get('tur') for c in L('Kurt')], W); sec('Kurt', [c for c in L('Kurt') if 'lupus' in (c.get('tur') or '') and 'famil' not in c['tur']], W or None)
for ad in ('At', 'Domuz', 'Geyik', 'Manda', 'Balina', 'Katil balina', 'Dağ keçisi', 'Zebra', 'Leopar', 'Yunus'): sec(ad, L(ad))
json.dump([S[a] for a in [r for r in R] if a in S], open('secim3.json', 'w'), ensure_ascii=False, indent=0); print(len(S))
