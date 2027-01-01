"""Gerçek kayıt kesitleri + özgün hafif müzik. Çıktı: karisim.wav, zarf.npz (hareket eşleme)."""
import json, subprocess, sys
import numpy as np
from multiprocessing import Pool
from scipy.signal import stft, istft, butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import uniform_filter1d, gaussian_filter
from plan import plan, SES, SESB
SR = 48000; L = 3.0
ALCAK = {'Aslan', 'Fil', 'Su aygırı', 'Balina', 'Kaplan', 'Leopar', 'Mus geyiği', 'İnek', 'Bizon', 'Koala', 'Manda', 'Geyik', 'Zürafa'}
def kesit(a):
    s = SES[a]; b = max(0, s['bas']-.4); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(b), '-t', '4.2', '-i', s['dosya'], '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').astype(float); x = np.nan_to_num(x)
    x = sosfilt(butter(3, 50 if a in ALCAK else 1500 if a == 'Yunus' else 140, 'high', fs=SR, output='sos'), x)
    x = sosfilt(butter(8, 13500, 'low', fs=SR, output='sos'), x)
    f, t, Z = stft(x, SR, nperseg=min(2048, len(x)//2)); M = np.abs(Z); g = np.percentile(M, 15, axis=1, keepdims=True); k = np.clip((M-1.6*g)/(M+1e-9), .18, 1); Z *= gaussian_filter(k, (1, 1)); _, x = istft(Z, SR, nperseg=min(2048, len(x)//2))
    e = uniform_filter1d(x**2, 1200); n = int(L*SR)
    if len(x) > n: # en dolu 3 sn; başta sessizlik kalmasın
        c = np.cumsum(np.minimum(e, np.percentile(e, 95))); i = int(np.argmax(c[n:]-c[:-n])); x = x[i:i+n]; e = e[i:i+n]
    act = np.where(e > e.max()*.03)[0]; i = max(0, act[0]-1400); x = x[i:]
    if len(x) < 1.3*SR: x = np.concatenate([x, np.zeros(int(.25*SR)), x])[:n]   # kısa kayıt iki kez çalınır
    a1, a2 = min(900, len(x)//4), min(9600, len(x)//3); x[:a1] *= np.linspace(0, 1, a1); x[-a2:] *= np.linspace(1, 0, a2)**1.3
    e = uniform_filter1d(x**2, 9600); r = np.sqrt(np.percentile(e, 92)); x = x/r*.16; x = np.tanh(x/.62)*.62; return a, x[:n].astype(np.float32)
def hz(m): return 440*2**((m-69)/12)
def nota(m, d, tur):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    if tur == 'marimba': y = np.sin(2*np.pi*f*t)*np.exp(-t*5)+.22*np.sin(2*np.pi*f*3.9*t)*np.exp(-t*16)
    elif tur == 'telli': y = sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(2.4+k*1.1))/k**1.5 for k in range(1, 7))*.7
    elif tur == 'bas': y = (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.exp(-t*3)
    else: y = np.sin(2*np.pi*f*t)*np.exp(-t*3.5)+.4*np.sin(2*np.pi*f*2*t)*np.exp(-t*5)
    y[:96] *= np.linspace(0, 1, 96); k = min(len(y), 1200); y[-k:] *= np.linspace(1, 0, k); return y
def muzik(T, O):
    m = np.zeros(int((T+6)*SR)); BL = list(dict.fromkeys(o['b'] for o in O)); AK = [[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14]]; EZ = [[7, 4, 2, 4], [9, 7, 4, 0], [5, 9, 12, 9], [7, 11, 9, 7], [12, 9, 7, 4], [4, 7, 9, 12], [9, 5, 9, 12], [14, 11, 7, 2]]
    def ek(t, y, g): i = int(t*SR); m[i:i+len(y)] += y[:max(0, len(m)-i)]*g
    for bi, b in enumerate(BL):
        pr = [o for o in O if o['b'] == b and not (o['tur'] == 'cikis')]; t0, t1 = pr[0]['t'], pr[-1]['t']+pr[-1]['s']+(9 if b == 'gece' else 0); kok = [60, 57, 62, 65, 60, 57, 62, 65, 55][bi]; bpm = [104, 92, 108, 96, 100, 104, 90, 94, 74][bi]; v = 60/bpm; en = ['telli', 'marimba', 'telli', 'zil', 'marimba', 'marimba', 'telli', 'zil', 'zil'][bi]; rng = np.random.default_rng(bi); t = t0; k = 0
        while t < t1-v:
            A = AK[k % 4]; ek(t, nota(kok-24+A[0] % 12, v*2, 'bas'), .30); ek(t+2*v, nota(kok-24+A[2] % 12, v*2, 'bas'), .22)
            for q in range(4):
                for n in A[:3]: ek(t+(q+.5)*v+.012*n/4, nota(kok-12+n, v*1.2, 'telli'), .07)
            E = EZ[(k % 4)+4*((k//4) % 2)]; R = [0, 1, 1.5, 3] if k % 2 else [0, .5, 2, 3]
            for r, n in zip(R, E):
                if rng.random() < .88: ek(t+r*v, nota(kok+12+n, v*2, en), .15)
            t += 4*v; k += 1
    return m[:int(T*SR)]
if __name__ == '__main__':
    O, T = plan()
    with Pool(4) as p: K = dict(p.map(kesit, list(SES), chunksize=4))
    N = int(T*SR); h = np.zeros(N); mu = muzik(T, O); ef = np.zeros(N)
    def koy(x, t, d, g=1.): i = int(t*SR); d[i:i+len(x)] += x[:max(0, N-i)]*g
    pop = lambda f: np.sin(2*np.pi*np.cumsum(np.linspace(f, f*1.9, 4000))/SR)*np.hanning(4000)
    for o in O:
        if o['tur'] == 'hayvan': koy(K[o['ad']], o['t']+SESB, h); koy(pop(420), o['t']+.95, ef, .05)
        if o['tur'] == 'oyun':
            a = o['uc'][o['dogru']][0]; koy(K[a], o['t']+1.7, h)
            for i, n in enumerate([72, 76, 79, 84]): koy(nota(n, .9, 'zil'), o['t']+5.6+i*.11, ef, .09)
        if o['tur'] in ('kart', 'giris'):
            for i, n in enumerate([67, 72, 76, 79]): koy(nota(n, 1.1, 'marimba'), o['t']+.35+i*.13, ef, .10)
    for i, a in enumerate(['İnek', 'Horoz', 'Köpek', 'Baykuş']): koy(K[a][:int(1.15*SR)]*np.linspace(1, .0, int(1.15*SR))**.4, 2.0+i*1.15, h, .7)
    z = np.sqrt(np.maximum(0, uniform_filter1d(h**2, 2400))); var = uniform_filter1d((uniform_filter1d(h**2, 24000) > 1e-6).astype(float), 14400); mu *= 1-.72*np.clip(var*1.3, 0, 1)
    fd = np.ones(N); fd[:SR] = np.linspace(0, 1, SR); fd[-3*SR:] = np.linspace(1, 0, 3*SR); mu *= fd
    ir = np.random.default_rng(1).normal(size=int(.5*SR))*np.exp(-np.arange(int(.5*SR))/SR*9); ir /= np.sqrt((ir**2).sum()); mu = mu+.16*fftconvolve(mu, ir)[:N]
    x = h+mu*.34+ef; x = np.tanh(x/.8)*.8; y = np.stack([x, x], 1); d = int(.011*SR); y[d:, 1] += .05*mu[:-d]; y = np.clip(y, -.84, .84)
    y = np.stack([sosfilt(butter(8, 15500, 'low', fs=SR, output='sos'), y[:, c]) for c in (0, 1)], 1)
    from scipy.io import wavfile; wavfile.write('karisim.wav', SR, (y*32767).astype(np.int16)); kare = z[::SR//24]; np.save('zarf.npy', np.clip(kare/.17, 0, 1.2)); print('süre', T, 'tepe', np.abs(y).max())
