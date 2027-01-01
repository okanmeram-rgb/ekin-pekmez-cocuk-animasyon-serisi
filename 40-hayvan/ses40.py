"""Ses karışımı: gerçek kayıtlar + özgün müzik. Çıktı karisim.wav (48 kHz) ve zarf.json (30 fps)"""
import json, glob, numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import fftconvolve, butter, sosfilt
from plan import plan, SB
SR = 48000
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
SAKIN = {'shark': .55, 'butterfly': .55, 'bee': .7, 'snake': .75, 'lion': .9, 'tiger': .9, 'crocodile': 1.25, 'dolphin': 1.35, 'giraffe': 1.15, 'penguin': 1.15, 'bear': .9}
if __name__ == '__main__':
    O, T = plan(); N = int(T*SR); h = np.zeros(N); ef = np.zeros(N)
    for o in O: o['b'] = o.get('no', 1 if o['tur'] == 'giris' else 40)-1 >> 3
    mu = muzik(T, O)
    def koy(x, t, d, g=1.): i = int(t*SR); d[i:i+len(x)] += x[:max(0, N-i)]*g
    pop = lambda f: np.sin(2*np.pi*np.cumsum(np.linspace(f, f*1.9, 4000))/SR)*np.hanning(4000); rng = np.random.default_rng(2)
    for o in O:
        if o['tur'] == 'hayvan':
            f = glob.glob(f"sesler/{o['no']:02d}_*.wav")[0]; x, _ = sf.read(f); koy(x, o['t']+SB, h, SAKIN.get(o['ad'], 1)); koy(pop(430), o['t']+.6, ef, .045)
            w = rng.normal(size=int(.45*SR))*np.hanning(int(.45*SR))**2; koy(sosfilt(butter(2, [500, 2600], 'band', fs=SR, output='sos'), w), o['t']-.02, ef, .035)
        else:
            for i, n in enumerate([67, 72, 76, 79, 84]): koy(nota(n, 1.2, 'marimba'), o['t']+.5+i*.13, ef, .10)
    z = np.sqrt(np.maximum(0, uniform_filter1d(h**2, 2400))); var = uniform_filter1d((uniform_filter1d(h**2, 24000) > 1e-6).astype(float), 14400); mu *= 1-.9*np.clip(var*1.3, 0, 1)
    fd = np.ones(N); fd[:SR//2] = np.linspace(0, 1, SR//2); fd[-int(2.5*SR):] = np.linspace(1, 0, int(2.5*SR)); mu *= fd
    ir = np.random.default_rng(1).normal(size=int(.5*SR))*np.exp(-np.arange(int(.5*SR))/SR*9); ir /= np.sqrt((ir**2).sum()); mu = mu+.16*fftconvolve(mu, ir)[:N]
    for o in O:
        if o['tur'] == 'hayvan': q = slice(int((o['t']+SB)*SR), int((o['t']+SB+2.8)*SR)); print(o['en'], round(10*np.log10(np.percentile(uniform_filter1d(h[q]**2, 4800), 85)/(np.mean((mu[q]*.34)**2)+1e-12)), 1), end=' dB | ')
    x = h+mu*.34+ef; x = np.tanh(x/.8)*.8; y = np.stack([x, x], 1); d = int(.011*SR); y[d:, 1] += .05*mu[:-d]; y = np.stack([sosfilt(butter(8, 16000, 'low', fs=SR, output='sos'), y[:, c]) for c in (0, 1)], 1); y = np.clip(y, -.82, .82)
    sf.write('karisim.wav', y, SR, subtype='PCM_16'); k = np.clip(z[::SR//30]/.17, 0, 1.2); k = np.maximum(k, 0)
    for o in O:
        if o['tur'] == 'hayvan': a, b = int(o['t']*30), int((o['t']+o['s'])*30); k[a:b] = np.clip(k[a:b]/max(.05, np.percentile(k[a:b], 97)), 0, 1)
    json.dump([round(float(q), 3) for q in k], open('zarf.json', 'w')); print('süre', T, 'tepe', np.abs(y).max())
