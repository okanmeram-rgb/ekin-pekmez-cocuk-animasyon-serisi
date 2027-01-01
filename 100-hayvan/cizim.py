"""Hayvan çizimleri: Microsoft Fluent Emoji (MIT) vektörleri; eksik türler renk eşleme ve ek çizimle türetilir."""
import io, json, os, sys
import numpy as np, resvg_py
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
Q = 720; I = None
def taban(n, s=Q):
    global I
    if I is None: I = json.load(open(os.environ.get('FLUENT', 'icons.json')))['icons']
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">{I[n]["body"]}</svg>'
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=s, height=s)))).convert('RGBA')
def hx(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)])/255.
def dene(im, duraklar, maske=None, koru=.16):
    """Parlaklığı yeni renk skalasına eşler. maske(x, y, rgb, parlaklik)->0..1; gözler (çok koyu küçük alan) korunur."""
    a = np.asarray(im).astype(float)/255; rgb = a[..., :3]; L = rgb@[.3, .59, .11]; op = a[..., 3] > .5; lo, hi = np.percentile(L[op], [4, 97]); t = np.clip((L-lo)/(hi-lo+1e-6), 0, 1)
    D = [hx(d) for d in duraklar]; x = np.linspace(0, 1, len(D)); y = np.stack([np.interp(t, x, [d[c] for d in D]) for c in range(3)], -1)
    Y, X = np.mgrid[0:Q, 0:Q]/Q; m = np.ones_like(L) if maske is None else gaussian_filter(np.asarray(maske(X, Y, rgb, L), float), 1.5); m = np.where(L < koru, 0, 1)*m
    o = rgb*(1-m[..., None])+y*m[..., None]; return Image.fromarray((np.dstack([o, a[..., 3]])*255).clip(0, 255).astype(np.uint8))
def hsv(rgb): mx, mn = rgb.max(-1), rgb.min(-1); d = mx-mn+1e-6; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; h = np.where(mx == r, ((g-b)/d) % 6, np.where(mx == g, (b-r)/d+2, (r-g)/d+4))/6; return h, d/(mx+1e-6), mx
def ciz(im, f):
    k = Image.new('RGBA', (Q*2, Q*2)); f(ImageDraw.Draw(k), 2*Q); im = im.copy(); im.alpha_composite(k.resize((Q, Q), Image.LANCZOS)); return im
def altta(im, f):
    k = Image.new('RGBA', (Q*2, Q*2)); f(ImageDraw.Draw(k), 2*Q); k = k.resize((Q, Q), Image.LANCZOS); k.alpha_composite(im); return k
E_ = lambda d, q, x, y, rx, ry, c: d.ellipse([(x-rx)*q, (y-ry)*q, (x+rx)*q, (y+ry)*q], fill=c)
P_ = lambda d, q, p, c: d.polygon([(x*q, y*q) for x, y in p], fill=c)
G = lambda x, a=0., b=.05: np.clip((x-a)/b, 0, 1)
kirmizi = lambda X, Y, r, L: ((hsv(r)[0] > .78) | (hsv(r)[0] < .035))*(hsv(r)[1] > .3)  # kuş gövdesi
KUS = {  # gövde skalası, karın, kanat, tepe silinsin mi, ek
 'serce': ('5a3a24 9c6b43 c99a6c', 'e9dcc8', '6b4429', '8a8580'), 'karga': ('14151c 2a2c38 4b4f63', None, None, None), 'saksagan': ('15161e 2b2e3d 4a5068', 'ffffff', '23508f', None),
 'sigircik': ('1c2433 35465e 5f7f86', None, '5a4a3c', None), 'alakarga': ('2456a8 4a8be0 93c0f7', 'f2f4f8', '1e3f86', None), 'guvercin': ('5f6b7c 8d9bb0 c0cbd9', None, '4b5566', '3f7f6d'),
 'agackakan': ('17181f 2f313d 565a6b', 'f4efe6', '17181f', 'e0262f'), 'guguk': ('64707f 93a0b0 c3ccd6', 'eef0f2', '56616e', None), 'yalicapkini': ('0f6c93 1fa3c9 7fdcee', 'ef8a3a', '0c5374', None),
 'kukabura': ('7a5233 b58a62 e3cdb0', 'f4ead9', '5b3d27', 'efe2cc'), 'marti': ('e4e8ee f6f8fa ffffff', 'ffffff', '8f9dae', None), 'bulbul': ('70452a a8714a d3a67e', 'eddcc6', '7c4a2c', None), 'sinekkusu': ('0d7a55 22b07b 86e6b6', 'e9f3ea', '0b5c52', None)}
def kus(v):
    sk, karin, kanat, tepe = KUS[v]; b = taban('bird'); a = np.asarray(b).astype(float)/255; km = kirmizi(None, None, a[..., :3], None); im = dene(b, sk.split(), lambda X, Y, r, L: km, koru=0)
    al = np.asarray(im).copy(); Y, X = np.mgrid[0:Q, 0:Q]/Q; gov = km & (a[..., 3] > .5); gol = (a[..., :3]@[.3, .59, .11]); gol = .72+.5*(gol-gol[gov].min())/(np.ptp(gol[gov])+1e-6)
    def boya(m, c): mm = gaussian_filter((m & gov).astype(float), 2)[..., None]*gov[..., None]; al[..., :3] = (al[..., :3]*(1-mm)+np.clip(hx(c)*gol[..., None]*255, 0, 255)*mm).astype(np.uint8)
    if karin: boya(((X-.24)/.27)**2+((Y-.72)/.27)**2 < 1, karin)
    if kanat: boya((((X-.66)*.93+(Y-.62)*.37)/.30)**2+((-(X-.66)*.37+(Y-.62)*.93)/.135)**2 < 1, kanat)
    if tepe: boya((Y < .20) if v == 'agackakan' else (Y > .34) & (Y < .42) if v == 'guvercin' else (Y < .33), tepe)
    if v == 'saksagan': boya((X > .72) & (Y > .60), '1d6f78')
    im = Image.fromarray(al)
    if v in ('agackakan', 'yalicapkini', 'kukabura', 'sinekkusu'):
        L = {'agackakan': .20, 'yalicapkini': .22, 'kukabura': .17, 'sinekkusu': .26}[v]; h = .012 if v == 'sinekkusu' else .034; c = {'kukabura': (74, 66, 62), 'yalicapkini': (44, 44, 54)}.get(v, (70, 74, 86))
        al = np.asarray(im).copy(); al[(X < .145) & (Y > .15) & (Y < .42), 3] = 0; im = Image.fromarray(al); k = .84; g = Image.new('RGBA', (Q, Q)); g.paste(im.resize((int(Q*k),)*2, Image.LANCZOS), (int(Q*(1-k)), int(Q*(1-k)))); x0 = (1-k)+.20*k; y0 = (1-k)+.285*k; im = altta(g, lambda d, q: P_(d, q, [(x0+.05, y0-h*1.3), (max(.004, x0-L), y0+.008), (x0+.05, y0+h*1.3)], (*c, 255)))
    if v == 'sigircik':
        rng = np.random.default_rng(3); im = ciz(im, lambda d, q: [E_(d, q, x, y, .008, .008, (232, 226, 200, 255)) for x, y in zip(rng.uniform(.14, .74, 60), rng.uniform(.34, .78, 60)) if gov[int(y*Q), int(x*Q)]])
    return im
def leopar(v):
    b = taban('leopard')
    if v in ('puma', 'vasak'):   # benekleri çevre renkle doldur
        a = np.asarray(b).astype(float); L = a[..., :3]@[.3, .59, .11]; Y, X = np.mgrid[0:Q, 0:Q]/Q; ben = (hsv(a[..., :3]/255)[2] < .78) & (a[..., 3] > 200) & (X > .24) & (Y < .72) & (X < .84); w = gaussian_filter(ben.astype(float), 2) > .08; w &= (a[..., 3] > 200)
        ag = (~w)*(a[..., 3] > 200); f = np.stack([gaussian_filter(a[..., c]*ag, 16) for c in range(3)], -1)/(gaussian_filter(ag.astype(float), 16)[..., None]+1e-4); a[..., :3] = np.where(w[..., None], f, a[..., :3]); b = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if v == 'cita': im = dene(b, ['3a2618', 'd99a3c', 'f7d27e']); return ciz(im, lambda d, q: d.line([(.205*q, .425*q), (.190*q, .465*q), (.175*q, .495*q)], fill=(40, 26, 22, 255), width=int(.014*q)))
    if v == 'puma': return dene(b, ['8a5a38', 'c48f5f', 'e9c79d'])
    if v == 'vasak': im = dene(b, ['6b5140', 'b39373', 'e6d5bb']); rng = np.random.default_rng(5); return ciz(im, lambda d, q: [P_(d, q, [(.265, .27), (.30, .165), (.335, .27)], (40, 30, 28, 255))]+[E_(d, q, x, y, .012, .009, (110, 80, 58, 210)) for x, y in zip(rng.uniform(.36, .80, 26), rng.uniform(.49, .64, 26))])
    im = dene(b, ['33251f', '8c735c', 'c9b294']); return ciz(im, lambda d, q: [P_(d, q, [(.36+i*.05, .475), (.385+i*.05, .395), (.42+i*.05, .475)], (52, 38, 32, 255)) for i in range(7)])
def yap(c):
    n, _, v = c.partition(':')
    if not v: return taban(n)
    if n == 'bird': return kus(v)
    if n == 'leopard': return leopar(v)
    b = taban(n); S = lambda *d, m=None, k=.16: dene(b, d, m, k); yesil = lambda X, Y, r, L: (hsv(r)[0] > .2)*(hsv(r)[0] < .5)*(hsv(r)[1] > .2)
    if c == 'duck:beyaz': return dene(b, ['cfd3e0', 'f4f4fa', 'ffffff'], lambda X, Y, r, L: ~((hsv(r)[0] > .05) & (hsv(r)[0] < .17) & (hsv(r)[1] > .5) & (Y < .4)), .1)
    if c == 'goose:gri': return dene(b, ['8d8f9c', 'c9ccd6', 'f6f7fa'], lambda X, Y, r, L: (hsv(r)[1] < .62) | (hsv(r)[0] > .95), .1)
    if c == 'chipmunk:kizil': return S('5e2412', 'c2582a', 'f0a468')
    if c == 'hedgehog:oklu':
        rng = np.random.default_rng(2); a = np.pi*rng.uniform(.02, .80, 150); r0 = rng.uniform(.10, .25, 150); return altta(S('1f1815', '5b4638', 'b59c86'), lambda d, q: [d.line([((.62+.25*np.cos(t))*q, (.56-.28*np.sin(t))*q), ((.62+(.25+r)*np.cos(t))*q, (.56-(.28+r*.8)*np.sin(t))*q)], fill=(240, 232, 214, 255) if k % 3 else (60, 46, 40, 255), width=int(.007*q)) for k, (t, r) in enumerate(zip(a, r0))])
    if c == 'frog:kara': im = dene(b, ['5b4326', '9a7a46', 'd9c187'], lambda X, Y, r, L: (Y > .30) | (hsv(r)[0] > .25), .17); rng = np.random.default_rng(4); return ciz(im, lambda d, q: [E_(d, q, x, y, .016, .012, (104, 76, 42, 190)) for x, y in zip(rng.uniform(.14, .86, 30), rng.uniform(.36, .62, 30))])
    if c == 'flamingo:turna': return S('5d6470', 'a9b2bf', 'e3e8ee')
    if c == 'flamingo:leylek': im = dene(b, ['d5d8e2', 'f5f6fa', 'ffffff'], lambda X, Y, r, L: (Y < .62), .0); im = dene(im, ['b3261c', 'e2452f', 'f47a55'], lambda X, Y, r, L: (Y > .66) | ((X < .22) & (Y < .22)), 0); return ciz(im, lambda d, q: [P_(d, q, [(.02, .165), (.19, .08), (.20, .135)], (226, 69, 47, 255)), E_(d, q, .225, .085, .012, .014, (30, 30, 36, 255)), P_(d, q, [(.58, .50), (.83, .42), (.86, .60), (.66, .60)], (34, 34, 42, 255))])
    if c == 'deer:antilop': return S('5f3a20', 'c98b52', 'f1cfa0')
    if n == 'monkey': yuz = lambda X, Y, r, L: ~((hsv(r)[0] > .88) & (hsv(r)[1] > .3) & (L > .52)) & ~((hsv(r)[2] > .8) & (Y < .4)); return dene(b, {'babun': ['4f4630', '8f8260', 'cfc39c'], 'gibon': ['6e5538', 'd0ab74', 'f3dcae'], 'uluyan': ['17130f', '3a2c22', '6d5442']}[v], yuz, .12)
    if c == 'otter:mirket': return S('6b5138', 'c9a477', 'f3dfbd')
    if c == 'eagle:akbaba': im = S('2e2522', '6f5a4c', 'c5b19c', m=lambda X, Y, r, L: X > .24); return dene(im, ['a2604f', 'd99a86', 'f2c9ba'], lambda X, Y, r, L: (X > .10) & (X < .25) & (hsv(r)[1] < .3), .25)
    if c == 'raccoon:kizil': return dene(b, ['3c1510', 'c6512a', 'fff3e2'])
    if c == 'goat:dag': im = S('4a3b30', '8d7763', 'c9b8a3'); return im
    if c == 'beaver:marmot': return S('4f3a28', 'a98558', 'e8cf9f')
    if c == 'hamster:pika': return S('7b6a58', 'b7a48c', 'e6dac6')
    if c == 'dolphin:orka':
        im = dene(b, ['12141d', '1f2331', '3b4256']); Y, X = np.mgrid[0:Q, 0:Q]/Q; bey = (((X-.20)/.20)**2+((Y-.345)/.045)**2 < 1) | (((X-.40)/.085)**2+((Y-.60)/.15)**2 < 1) | (((X-.33)/.05)**2+((Y-.16)/.026)**2 < 1)
        a = np.asarray(im).astype(float); w = gaussian_filter(bey.astype(float), 2)[..., None]; a[..., :3] = a[..., :3]*(1-w)+np.array([246, 248, 252])*w; return Image.fromarray(a.astype(np.uint8))
    if c == 'whale:nargil': im = dene(b, ['6d7b8c', 'a8b6c5', 'e6edf3']); g = Image.new('RGBA', (Q, Q)); k = im.resize((int(Q*.8),)*2, Image.LANCZOS); g.paste(k, (int(Q*.2), int(Q*.18))); rng = np.random.default_rng(1); return ciz(g, lambda d, q: [P_(d, q, [(.30, .46), (.005, .30), (.27, .53)], (244, 232, 204, 255))]+[E_(d, q, x, y, .012, .009, (90, 104, 120, 170)) for x, y in zip(rng.uniform(.30, .72, 24), rng.uniform(.46, .62, 24))])
    if c == 'seal:aslan': return S('4a2c1c', '9a6540', 'd4a277')
    if c == 'penguin:papagan': im = dene(b, ['101117', '23252f', 'ffffff'], lambda X, Y, r, L: (hsv(r)[0] > .6) | (hsv(r)[1] < .2), .0); return ciz(im, lambda d, q: [E_(d, q, .40, .275, .085, .075, (248, 248, 250, 255)), E_(d, q, .60, .275, .085, .075, (248, 248, 250, 255)), E_(d, q, .415, .265, .018, .026, (28, 28, 34, 255)), E_(d, q, .585, .265, .018, .026, (28, 28, 34, 255)), P_(d, q, [(.42, .31), (.58, .31), (.50, .46)], (240, 104, 38, 255)), P_(d, q, [(.42, .31), (.58, .31), (.555, .355), (.445, .355)], (60, 84, 120, 255)), P_(d, q, [(.449, .36), (.551, .36), (.54, .378), (.46, .378)], (250, 212, 96, 255))])
    if c == 'owl:peceli': im = dene(b, ['8a5a2c', 'd59a55', 'f6ddb0'], lambda X, Y, r, L: ~((hsv(r)[0] > .11) & (hsv(r)[1] > .7)), .12); return im
    if c == 'cricket:kahve': return S('3a2416', '7d5533', 'c0925f')
    if c == 'wolf:kir': return dene(b, ['6a5038', 'b79468', 'f0e2c8'])
    raise KeyError(c)
if __name__ == '__main__':
    from liste import H
    L = [h for h in H if ':' in h[3]]; o = Image.new('RGB', (9*200, 220*((len(L)+8)//9)), (205, 228, 236)); D = ImageDraw.Draw(o)
    for i, h in enumerate(L):
        try: im = yap(h[3]).resize((190, 190), Image.LANCZOS); o.paste(im, (i % 9*200, i//9*220), im)
        except Exception as e: print(h[3], repr(e))
        D.text((i % 9*200+5, i//9*220+200), h[3], fill=(0, 0, 0))
    o.save(sys.argv[1])
