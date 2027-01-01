"""40 sesin seçimi: [(dosya, başlangıç, süre), ...] parçaları, süzgeç. Çıktı sesler/NN_AD.wav (2,8 sn, 48 kHz)"""
import json, numpy as np, os, sys, soundfile as sf
from sestemiz import *
from plan import L
SEC = {  # ad: (parçalar, alt Hz, üst Hz, gürültü gücü)
 'lion': ([('lion_03', 1.5, 2.8)], 60, 12000, 1.2), 'tiger': ([('tiger_05', .05, 1.15), ('tiger_05', 2.95, 1.45)], 60, 12000, .8), 'elephant': ([('elephant_s03', 0, .95), ('elephant_s03', 4.95, 1.7)], 70, 14000, .7),
 'giraffe': ([('giraffe_01', .45, 2.8)], 60, 8000, 1.), 'monkey': ([('monkey_t675430', .5, 2.8)], 200, 14000, 1.3), 'zebra': ([('zebra_s02', .1, 2.8)], 150, 9000, 1.2), 'bear': ([('bear_s16', 1.2, 2.8)], 60, 9000, 1.2),
 'panda': ([('panda_06', None, 1.6), ('panda_06', None, 1.0)], 120, 12000, 1.5), 'wolf': ([('wolf_05', 8, 2.8)], 200, 9000, 1.6), 'fox': ([('fox_01', 13.5, 2.8)], 300, 12000, 1.6), 'rabbit': ([('rabbit_s04', .3, 2.8)], 200, 12000, 1.5), 'squirrel': ([('squirrel_02', None, 2.8)], 600, 14000, 1.6),
 'hedgehog': ([('hedgehog_10', 24.5, 2.8)], 200, 14000, 1.5), 'deer': ([('deer_33', 7.5, 1.25), ('deer_33', 7.5, 1.25)], 90, 9000, 1.6), 'horse': ([('horse_s01', 21.3, 2.8)], 250, 14000, 1.4), 'cow': ([('cow_39', None, 2.8)], 80, 12000, 1.3), 'sheep': ([('sheep_14', None, 2.8)], 150, 12000, 1.3),
 'goat': ([('goat_02', 11.5, 2.8)], 180, 12000, 1.5), 'pig': ([('pig_27', None, 2.8)], 90, 12000, 1.3), 'donkey': ([('donkey_s03', 1.75, 2.9)], 90, 9000, .7), 'dog': ([('dog_29', None, 2.8)], 120, 12000, 1.3), 'cat': ([('cat_27', None, 2.8)], 200, 14000, 1.3),
 'hen': ([('hen_28', None, 2.8)], 250, 12000, 1.4), 'rooster': ([('rooster_46', None, 2.8)], 250, 12000, 1.4), 'duck': ([('duck_02', None, 1.0), ('duck_02', None, 1.0), ('duck_02', None, .6)], 250, 12000, 1.5), 'goose': ([('goose_43', None, 2.8)], 200, 12000, 1.5), 'turkey': ([('turkey_15', 9, 2.8)], 250, 10000, 1.6),
 'parrot': ([('parrot_11', None, 2.8)], 400, 14000, 1.5), 'owl': ([('owl_29', None, 2.8)], 180, 5000, 1.8), 'eagle': ([('eagle_01', None, 2.8)], 700, 12000, 1.7), 'penguin': ([('penguin_28', 13.0, 2.8)], 90, 12000, .9), 'flamingo': ([('flamingo_18', None, 2.8)], 200, 9000, 1.5),
 'frog': ([('frog_40', None, 2.8)], 150, 12000, 1.4), 'snake': ([('snake_03', 4.5, 2.8)], 500, 14000, .8), 'crocodile': ([('crocodile_t272408', 32.75, 2.8)], 50, 12000, 0), 'dolphin': ([('dolphin_z93930_250kHz', 14.65, .95), ('dolphin_z93930_250kHz', 17.2, .7), ('dolphin_z93930_250kHz', 28.2, 1.0)], 3500, 20000, 2.2), 'whale': ([('whale_01', 24.5, 2.8)], 80, 9000, 1.5),
 'shark': ([('shark_46', 0, 2.8)], 80, 9000, 0), 'bee': ([('bee_20', None, 2.8)], 90, 9000, 1.2), 'butterfly': ([('butterfly_18', None, 2.8)], 900, 12000, 1.5)}
import glob
def kunye():
    K = {}
    for f in ('adaylar.json', 'adaylar2b.json', 'adaylar5.json', 'adaylar6.json'):
        for c in json.load(open(f)): K[os.path.basename(c['dosya']).rsplit('.', 1)[0]] = c
    return K
if __name__ == '__main__':
    E = {}
    for r in json.load(open('etiket.json')): n = os.path.basename(r['dosya']).rsplit('.', 1)[0]; E.setdefault(n, []).append((r['hedef']-1.5*r['kotu'], r['bas'], r['hedef']))
    os.makedirs('sesler', exist_ok=True); sec = sys.argv[1:]
    for i, (a, en, *_ ) in enumerate(L):
        if sec and a not in sec: continue
        P, lo, hi, g = SEC[a]; X = []; not_ = []
        for d, b, t in P:
            f = [q for q in glob.glob(f'ses_ham/{d}.*')][0]; b = max(E[d])[1] if b is None else b; ob = max(0, b-3); x = oku(f, ob, b-ob+t+4); x = temizle(x, lo, hi, g, .07) if g else sosfiltfilt(butter(4, [lo, hi], 'band', fs=SR, output='sos'), x); q = x[int((b-ob)*SR):int((b-ob+t)*SR)]
            if a not in ('crocodile', 'penguin') and len(P) == 1 and len(q) > SR: e = uniform_filter1d(q**2, 1200); j = int(np.argmax(e > .06*np.percentile(e, 98))); j = max(0, j-1400); b += j/SR; q = x[int((b-ob)*SR):int((b-ob+t)*SR)]
            k = min(len(q)//3, int(.03*SR)); q[:k] *= np.linspace(0, 1, k); m = min(len(q)//3, int(.18*SR)); q[-m:] *= np.linspace(1, 0, m)**1.5; X += [duzey(q), np.zeros(int(.12*SR))]; not_.append((d, round(b, 2), len(q)/SR))
        y = np.concatenate(X)[:int(2.8*SR)]; y = np.pad(y, (0, int(2.8*SR)-len(y))); sf.write(f'sesler/{i+1:02d}_{en}.wav', y, SR, subtype='PCM_16'); print(i+1, en, not_)
