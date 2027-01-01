"""Özgün müzik ve efektler (tamamı sentez), değiştirilmemiş Brielle kaydıyla karışım.
Pekmez'in sesi klarnet, Ekin'in gülüşü marimba, Yıldız'ınki çelesta ile çalınır."""
import json, subprocess, sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; RNG = np.random.default_rng(7); B = 60/88
def hz(m): return 440*2**((m-69)/12)
def env(n, a, r): t = np.arange(n)/SR; return np.minimum(1, t/a)*np.clip((n/SR-t)/r, 0, 1)
def note(m, d, k):
    t = np.arange(int(d*SR))/SR; f = hz(m); s = lambda q, a, dc: a*np.sin(2*np.pi*f*q*t)*np.exp(-dc*t)
    if k == 'kutu': x = s(1, 1, 2.6)+s(3.01, .25, 7)+s(5.4, .08, 14); e = env(len(t), .003, .08)
    elif k == 'celesta': x = s(1, 1, 2.2)+s(4, .22, 6)+s(8.1, .06, 12); e = env(len(t), .002, .1)
    elif k == 'marimba': x = s(1, 1, 7)+s(3.93, .3, 18)+s(9.2, .08, 40); e = env(len(t), .002, .03)
    elif k == 'pizz': x = sum(s(q, 1/q**1.3, 7+3*q) for q in range(1, 7)); e = env(len(t), .003, .03)
    elif k == 'ped': x = sum(np.sin(2*np.pi*f*c*t+c*90)+.35*np.sin(4*np.pi*f*c*t)+.12*np.sin(6*np.pi*f*c*t) for c in (.9965, 1, 1.0035))/3; e = env(len(t), .6, .9)
    elif k == 'celo': v = 1+.004*np.sin(2*np.pi*5.2*t)*np.minimum(1, t/.5); p = 2*np.pi*f*np.cumsum(v)/SR; x = sum(np.sin(q*p)/q**1.5 for q in range(1, 9)); e = env(len(t), .18, .4)
    else: x = np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t); x *= np.exp(-1.8*t); e = env(len(t), .01, .1)
    return x*e
def klarnet(ms, ds, g=1.):
    """Kaymalı, konuşur gibi klarnet cümlesi: Pekmez."""
    f = np.concatenate([np.full(int(d*SR), float(m)) for m, d in zip(ms, ds)]); w = int(.045*SR); f = np.convolve(np.pad(f, (w, w), 'edge'), np.ones(w)/w, 'same')[w:-w]; t = np.arange(len(f))/SR; p = np.cumsum(hz(f+.12*np.sin(2*np.pi*5*t)))*2*np.pi/SR
    x = np.sin(p)+.42*np.sin(3*p)+.18*np.sin(5*p)+.06*np.sin(7*p); i = 0; a = np.ones(len(f))
    for d in ds: n = int(d*SR); q = np.arange(n)/SR; a[i:i+n] = np.minimum(1, q/.03)*np.clip((d-q)/.05, .25, 1); i += n
    return x*a*env(len(f), .02, .06)*g
def nse(d, lo, hi, a, r): n = int(d*SR); return sosfilt(butter(2, (lo, hi), 'band', fs=SR, output='sos'), RNG.normal(size=n))*env(n, a, r)
class Mix:
    def __init__(s, T): s.n = int(T*SR); s.L = {k: np.zeros((s.n+4*SR, 2)) for k in ('kuru', 'oda')}
    def add(s, x, t, g=.1, pan=.5, rev=.5):
        i = int(max(0, t)*SR); x = x[:max(0, s.n+4*SR-i)]; p = np.array([np.cos(pan*np.pi/2), np.sin(pan*np.pi/2)])
        s.L['kuru'][i:i+len(x)] += x[:, None]*p*g; s.L['oda'][i:i+len(x)] += x[:, None]*p*g*rev
    def out(s):
        n = int(2.2*SR); ir = RNG.normal(size=(n, 2))*np.exp(-np.arange(n)/SR*3.2)[:, None]; ir[:int(.012*SR)] = 0; ir = sosfilt(butter(1, 4200, fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
        return (s.L['kuru']+.55*np.stack([fftconvolve(s.L['oda'][:, c], ir[:, c])[:s.n+4*SR] for c in (0, 1)], 1))[:s.n]
def muzik(st, T):
    m = Mix(T); C = {'C': (48, 55, 64, 67, 71), 'Am': (45, 52, 60, 64, 67), 'F': (41, 53, 57, 60, 64), 'G': (43, 50, 59, 62, 67), 'Em': (40, 52, 59, 64, 67), 'Dm': (38, 50, 57, 62, 65)}
    TEMA = [[76, 0, 79, 84, 0, 83, 79, 0], [81, 0, 79, 76, 0, 72, 0, 0], [77, 0, 81, 84, 0, 81, 79, 0], [79, 0, 74, 79, 0, 0, 0, 0], [76, 0, 79, 84, 0, 88, 86, 0], [84, 0, 81, 79, 0, 76, 0, 0], [77, 76, 74, 72, 0, 74, 76, 0], [72, 0, 0, 0, 0, 0, 0, 0]]
    PR = ['C', 'Am', 'F', 'G', 'C', 'Am', 'Dm', 'G']; SAD = ['Am', 'F', 'Dm', 'Em', 'Am', 'F', 'Dm', 'G']
    # (başlangıç, kutu, ped, bas, pizz, üzgün mü)
    P = [(0, .45, .5, 0, 0, 0), (st[3], .8, .45, .5, .5, 0), (st[5], .25, .25, .6, 1, 0), (st[9], .2, .4, .2, .5, 0), (st[12], .0, .7, .3, .7, 1), (st[15], .3, 1., 0, 0, 0), (st[17], .9, .6, .5, .5, 0), (st[20], .0, .9, 0, 0, 1), (st[22], .15, .5, .5, .9, 1), (st[25], .7, .8, .6, .6, 0), (st[29], 1.1, 1., .9, .7, 0), (st[30], .5, .9, .2, 0, 0), (st[32], .8, 1.1, .5, .2, 0), (st[35], .6, .6, 0, 0, 0), (st[38], .0, .6, 0, 0, 1), (st[40]+2.4, .8, .8, .3, 0, 0)]
    b4 = 4*B; k = 0
    while k*b4 < T-.5:
        t = k*b4; _, mu, pe, ba, pz, sd = [p for p in P if p[0] <= t+.3][-1]; ch = C[(SAD if sd else PR)[k % 8]]
        for j, q in enumerate(ch[1:]): m.add(note(q, b4+.9, 'ped'), t, .020*pe, .25+.16*j, .8)
        if ba: [m.add(note(ch[0], 1.3, 'bas'), t+v*B, .085*ba, .5, .2) for v in (0, 2)]
        if pz: [m.add(note(ch[1+(v*2) % 4]+(12 if v % 2 else 0), .5, 'pizz'), t+(v+.5)*B, .030*pz, .35+.1*v, .4) for v in range(4)]
        if mu: [m.add(note(q, 2.2, 'kutu'), t+v*B/2+.006*RNG.random(), .060*mu, .6, .9) for v, q in enumerate(TEMA[k % 8]) if q]
        k += 1
    return m.out()
def efekt(st, T, D, RAW):
    m = Mix(T); at = lambda n, t: st[n]+t*D[n-1]/RAW[n-1]; cel = lambda n, t, ms, dt=.09, g=.07: [m.add(note(q, 1.8, 'celesta'), at(n, t)+i*dt, g, .62, 1.) for i, q in enumerate(ms)]; mar = lambda n, t, r=3, g=.09: [m.add(note([79, 83, 86, 84, 88, 86][i % 6]+(i//6)*0, .4, 'marimba'), at(n, t)+i*.105, g*(1-.04*(i % 4)), .36, .5) for i in range(r*3)]; kl = lambda n, t, ms, ds, g=.05: m.add(klarnet(ms, ds, g), at(n, t), 1, .6, .5); pz = lambda n, t, ms, dt=.16, g=.09: [m.add(note(q, .45, 'pizz'), at(n, t)+i*dt, g, .55, .5) for i, q in enumerate(ms)]
    hav = lambda a, b, lo, hi, g: m.add(nse(b-a, lo, hi, 1.5, 1.5)*(.7+.3*np.sin(np.arange(int((b-a)*SR))/SR*.7)), a, g, .5, .2)
    hav(0, st[21]+1, 250, 900, .010)   # yaprak/rüzgâr
    for t in np.cumsum(RNG.uniform(1.6, 4.2, 70)):   # kuşlar
        if t < st[21]-3 and t > 10.5:
            for i in range(RNG.integers(2, 5)): q = np.arange(int(.085*SR))/SR; f = RNG.uniform(2600, 3600); m.add(np.sin(2*np.pi*(f*q+2600*q*q*(1 if i % 2 else -1)))*env(len(q), .012, .04), t+i*.13, .011, RNG.random(), 1.)
    for t in np.arange(st[21]+.5, st[33]-1, .92): [m.add(np.sin(2*np.pi*4300*np.arange(int(.03*SR))/SR)*env(int(.03*SR), .006, .015), t+i*.048, .0045, .2+.6*(int(t*7) % 2), .6) for i in range(3)]  # cırcır böceği
    cel(1, 1.2, (84, 88, 91), .14, .035); cel(4, .3, (88, 91, 96, 91)); cel(4, 3.5, (91, 88, 84)); kl(4, 2., (67, 71), (.22, .4)); kl(3, 1.2, (60, 64, 67, 72), (.24, .24, .24, .5)); mar(3, 5.2)
    pz(5, .6, (48, 50, 48, 50, 48, 50, 52, 53), .2); kl(5, 2.75, (60, 76, 67), (.12, .25, .2)); cel(5, 3.1, (84, 91, 96)); pz(6, 1.1, (64, 67)); pz(6, 2.7, (67, 71)); kl(6, 3.9, (67, 66, 71), (.25, .2, .5)); mar(7, 1.2, 4); kl(7, 3.8, (64, 64, 76), (.14, .14, .6)); cel(7, 3.6, (88, 93))
    pz(8, .1, [60, 62, 64, 65, 67, 69, 71, 72]*3, .17, .06); mar(8, .8, 5, .06); cel(8, 3.9, (84, 86, 88, 91, 93, 96), .2); cel(9, .6, (96, 93, 91, 88, 86, 84), .24, .045); kl(9, 2., (65, 64), (.3, .7)); kl(10, .4, (60, 62, 64, 66, 68), (.34, .34, .34, .34, .25))
    m.add(nse(.22, 900, 5200, .004, .18), at(10, 2.38), .11, .55, .5); m.add(klarnet((84, 72), (.07, .12), .06), at(10, 2.36), 1, .55, .5); cel(10, 2.6, (84, 88, 91, 96, 100), .06); mar(11, .3, 9); cel(12, 1.4, (84, 91), .5, .05); cel(12, 4.5, (86, 93), .5, .05); kl(12, 2.5, (67, 71), (.3, .6)); pz(13, .3, [52, 55, 59, 55]*4, .36, .07); cel(13, 3.2, (91, 93, 91, 96, 93, 98), .12, .035)
    kl(14, 1.8, (48, 50, 52), (.5, .4, .9), .045); kl(14, 4.3, (67, 72), (.18, .5)); cel(15, .8, (72, 76, 79, 84, 88, 91, 96), .6, .05); cel(16, .5, (84,), .1, .05); cel(16, 2.4, (79, 84, 88, 91, 96), .16); cel(16, 4.6, (88, 91, 88), .2, .05); kl(17, 2., (60, 79), (.07, .5)); cel(17, 3.3, (84, 96, 91), .08, .08); mar(17, 5., 1); cel(18, .8, (84, 88, 86, 91, 88, 93), .5, .045); mar(19, 2.8, 3); cel(19, 1.8, (84, 88, 91), .2, .05)
    [m.add(note(q, d, 'celo'), at(20, t), .034, .42, .9) for q, t, d in ((57, 1.2, 1.6), (60, 2.7, 1.4), (59, 4., 1.5), (52, 5.5, 2.2))]; cel(20, 1.4, (88, 86, 84, 81, 79), .55, .035); [m.add(note(q, d, 'celo'), at(21, t), .030, .42, .9) for q, t, d in ((57, .8, 1.8), (62, 2.7, 1.8), (64, 4.6, 2.4))]
    m.add(nse(1.1, 400, 2200, .15, .5), at(22, 2.85), .035, .5, .4); kl(22, 1.9, (60, 67), (.3, .3)); kl(22, 4.8, (64, 60), (.25, .6)); [m.add(nse(.16, 1500, 6000, .05, .09), at(23, .9+i*.26), .018, .5+.2*(i % 2), .3) for i in range(16)]; cel(23, 1.6, (91, 93, 91, 95, 91, 93, 96), .16, .04); kl(23, 6.1, (64, 60), (.25, .6)); kl(24, .9, (67, 72, 76, 79), (.13, .13, .13, .8), .055); pz(24, 1.6, (60, 64, 67, 72), .02, .07); kl(24, 4., (79, 76, 73, 70, 67), (.13, .13, .13, .13, .4))
    mar(25, 1.75, 10, .10); cel(26, .6, (72, 76, 79, 84, 88, 91, 96), .5, .06); mar(26, 1.5, 6, .06); cel(27, 3., (84, 88, 91, 96), .08); kl(27, 3.1, (67, 72, 79), (.15, .15, .7)); kl(28, .7, (72, 69, 65, 62, 60), (.22, .22, .22, .22, .5)); mar(28, 2., 7, .07); mar(29, .2, 14, .07); cel(29, 1., (84, 88, 91, 96, 91, 88, 93, 96, 100, 96), .42, .05)
    cel(30, 2.5, (91, 88, 84), .2, .06); cel(31, 2., (88, 96), .12, .06)
    def mir(n, t, d, g=.05): q = np.arange(int(d*SR))/SR; x = sosfilt(butter(2, (60, 420), 'band', fs=SR, output='sos'), RNG.normal(size=len(q)))*(np.maximum(0, np.sin(2*np.pi*25*q))**2)*(.55+.45*np.sin(2*np.pi*.62*q)); m.add(x*env(len(q), .5, .8), at(n, t), g, .55, .15)
    mir(31, 1.5, 4.5, .10); cel(32, .8, (72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 100), .5, .05); cel(33, 1., (84, 88, 91, 96, 88, 93, 96, 100), .55, .05); [cel(33, 6.3+i*.12, (q,), .1, .05) for i, q in enumerate((84, 88, 91, 96, 100, 103))]; cel(34, 1.4, (88, 91, 96), .18, .06); cel(34, 3.95, (100, 103), .09, .07); cel(35, 4., (96, 91), .3, .035); cel(36, 5.2, (84, 79, 76), .5, .03); mir(37, 2.2, 4.2, .11); mir(38, .0, 3., .08)
    cel(38, 1.2, (75, 82, 87), .5, .055); kl(38, 3.5, (62, 69), (.2, .5)); cel(39, 2.8, (75, 79, 82, 87, 91, 94), .34, .05); kl(39, 5.2, (67, 74), (.25, .9)); cel(40, .8, (82, 87), .4, .04); cel(40, 6.6, (84, 88, 91, 96), .2, .06)
    return m.out()
def lufs(p): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-vn', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; d = json.loads(r[r.rindex('{'):r.rindex('}')+1]); return float(d['input_i']), float(d['input_tp'])
def wav(p, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', p], input=x.astype('<f4').tobytes(), check=True)
def main(brielle, out):
    from film import DUR, RAW
    st = [0, *np.concatenate([[0], np.cumsum(DUR)])]; T = 271.; M, F = muzik(st, T), efekt(st, T, DUR, RAW)
    for n, x in (('muzik', M), ('efekt', F)): x *= .5/np.abs(x).max(); wav(f'{out}/{n}.wav', x)
    M *= 10**((-19.5-lufs(f'{out}/muzik.wav')[0])/20); F *= 10**((-21-lufs(f'{out}/efekt.wav')[0])/20)
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', brielle, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4'); g = 10**((-19.5-lufs(brielle)[0])/20)  # yalnız sabit kazanç
    V = np.zeros((int(T*SR), 2)); V[:len(v)] = v[:, None]*g; d = np.ones(int(T*SR)); d[:int(9.9*SR)] = .27; w = int(.9*SR); d = fftconvolve(np.pad(d, w, 'edge'), np.ones(w)/w, 'same')[w:-w]; e = np.minimum(1, (T-np.arange(int(T*SR))/SR)/3.5)[:, None]
    wav(f'{out}/ham.wav', V+(M+F)*d[:, None]*e); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{out}/ham.wav', '-af', 'alimiter=limit=.84:level=false', '-c:a', 'pcm_s24le', f'{out}/karisim.wav'], check=True); print('karisim', lufs(f'{out}/karisim.wav'), 'brielle kazanç dB', round(20*np.log10(g), 2))
if __name__ == '__main__': main(*sys.argv[1:3])
