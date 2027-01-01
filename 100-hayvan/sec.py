"""Her hayvan için en net pencereyi seçer. Ölçüt: fon gürültüsüne göre belirginlik + (varsa) BirdNET tür puanı."""
import glob, importlib.util, json, os, subprocess, sys
import numpy as np
from multiprocessing import Pool
SR = 48000; W = 2.8
def oku(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-t', '150', '-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').astype(float)
ALCAK = {'Aslan', 'Fil', 'Su aygırı', 'Balina', 'Kaplan', 'Leopar', 'Mus geyiği', 'İnek', 'Bizon', 'Koala', 'Manda', 'Geyik'}
def model():
    from ai_edge_litert.interpreter import Interpreter
    d = os.path.dirname(importlib.util.find_spec('birdnetlib').origin); m = [f for f in glob.glob(d+'/models/**/*.tflite', recursive=True) if 'MData' not in f and 'FP32' in f][0]; l = [f for f in glob.glob(d+'/models/**/*abels*.txt', recursive=True)][0]
    i = Interpreter(m, num_threads=1); i.allocate_tensors(); return i, [x.strip() for x in open(l, encoding='utf8')]
def bir(r):
    h = r['h']; ad, bil = h[1], h[2]; I, LB = model(); cins = bil.split()[0]; en = []
    K = [j for j, x in enumerate(LB) if x.split('_')[0].split()[0] == cins] if bil[0].isupper() else []
    for c in r['c']:
        if 'dosya' not in c or not os.path.exists(c['dosya']): continue
        x = oku(c['dosya'])
        if len(x) < SR*.35: continue
        x = np.nan_to_num(x); S = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); S[f < (35 if ad in ALCAK else 110)] = 0; x = np.fft.irfft(S, len(x))
        n = int(.05*SR); e = 10*np.log10((x[:len(x)//n*n].reshape(-1, n)**2).mean(1)+1e-12); taban = np.percentile(e, 12); m = max(1, int(W/.05)); tur = c.get('tur') or bil; k2 = [j for j, q in enumerate(LB) if q.split('_')[0] == tur] or K
        adim = range(0, max(1, len(e)-m+1), 8); P = []
        for s in adim: w = e[s:s+m]; P.append((np.percentile(w, 85)-taban + .15*min(0, np.percentile(w, 85)+45) + 6*min(.6, (w > taban+8).mean()) - (4 if s*.05 < .25 and len(e) > 2*m else 0), s))
        P.sort(reverse=True)
        for p, s in P[:6]:
            b = -1.
            if k2:
                q = np.zeros(3*SR, np.float32); y = x[int(s*n):int(s*n)+3*SR]; q[:len(y)] = y/(np.abs(y).max()+1e-9)*.8; I.set_tensor(I.get_input_details()[0]['index'], q[None]); I.invoke(); o = I.get_tensor(I.get_output_details()[0]['index'])[0]; b = float(1/(1+np.exp(-o[k2].max())))
            en.append((p+(22*b if k2 else 0), p, round(b, 2), s*.05, c))
    if not en: return dict(ad=ad, yok=1)
    en.sort(key=lambda t: -t[0]); t = en[0]; c = t[4]
    return dict(ad=ad, bolum=h[0], bil=bil, ciz=h[3], dosya=c['dosya'], bas=round(t[3], 2), net=round(t[1], 1), tani=t[2], lis=c['lis'], kim=c['kim'], kay=c['kay'], tur=c.get('tur') or bil)
if __name__ == '__main__':
    R = json.load(open('adaylar.json'))
    for r in R:
        if r['h'][1] == 'Civciv': r['c'] = [dict(r['c'][0], dosya=f) for f in sorted(glob.glob('ses_ham/civciv_*.wav'))]
    R = [r for r in R if any('dosya' in c and os.path.exists(c['dosya']) for c in r['c'])]
    with Pool(4) as p: O = p.map(bir, R, chunksize=1)
    json.dump([o for o in O if 'yok' not in o], open('secim.json', 'w'), ensure_ascii=False, indent=0)
    print(len(O), 'yok', [o['ad'] for o in O if 'yok' in o]); print(' | '.join(f"{o['ad']} {o['net']} {o['tani']}" for o in O if 'yok' not in o))
