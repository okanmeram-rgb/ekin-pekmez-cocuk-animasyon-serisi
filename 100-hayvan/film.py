"""Animasyon motoru (skia): parallaks dünya, ağ (mesh) ile esneyen karakterler, sese eşli hareket."""
import io, json, math, os, subprocess, sys
import numpy as np, skia
from plan import *
from cizim import yap, taban
W, H = 1920, 1080; ZE = np.load('zarf.npy'); O, T = plan(); NK = int(T*FPS); ZM = 812
sm = lambda x, a=0., b=1.: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a))))
def yay(x): x = max(0, x); return 1-math.exp(-7*x)*math.cos(11*x)
C = lambda h, a=1.: skia.Color(*[int(h[i:i+2], 16) for i in (0, 2, 4)], int(a*255))
def P(c, **k): p = skia.Paint(AntiAlias=True, Color=c); [getattr(p, 'set'+a)(v) for a, v in k.items()]; return p
TF = skia.Typeface.MakeFromFile("Baloo2-Bold.ttf")
F = lambda s: skia.Font(TF, s)
SAM = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear); _im = {}
def img(c):
    if c not in _im: a = np.asarray(yap(c)).copy(); _im[c] = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps() if hasattr(skia.Image, 'withDefaultMipmaps') else skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)
    return _im[c]
_kut = {}
def kutu(c):
    if c not in _kut: a = np.asarray(yap(c))[..., 3] > 40; y = np.where(a.any(1))[0]; x = np.where(a.any(0))[0]; _kut[c] = (x[0]/720, y[0]/720, (x[-1]+1)/720, (y[-1]+1)/720)
    return _kut[c]
NG = 14; GU, GV = np.meshgrid(np.linspace(0, 1, NG+1), np.linspace(0, 1, NG+1)); IX = [k for j in range(NG) for i in range(NG) for a in [j*(NG+1)+i] for k in (a, a+1, a+NG+1, a+1, a+NG+2, a+NG+1)]; TX = [skia.Point(float(u*720), float(v*720)) for u, v in zip(GU.ravel(), GV.ravel())]
def S_(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def hayvan(cv, ciz, x, y, boy, t, e=0., yuru=0., tip=None, ez=1., don=0., al=1.):
    """(x, y): ayak ortası. e: ses zarfı, yuru: yürüme şiddeti, ez: dikey ezilme."""
    u0, v0, u1, v1 = kutu(ciz); k = boy/max(u1-u0, v1-v0); um = (u0+u1)/2; U = (GU-u0)/(u1-u0); Vv = (GV-v0)/(v1-v0); X = (GU-um)*k; Y = (GV-v1)*k; h = (v1-v0)*k; yk = np.clip(1-Vv, 0, 1)
    ne = 1+.014*math.sin(t*2.6); sy = ez*ne*(1+.05*e); sx = (1/max(.5, ez))**.6*(1-.006*math.sin(t*2.6))*(1+.02*e); X = X*sx; Y = Y*sy; X = X+yk*h*(.022*math.sin(t*1.7)+.02*math.sin(t*9)*e)
    if tip in ('bas',): X = X+(Y+h*.4)*.07*math.sin(t*2.1+e); Y = Y-S_((.45-Vv)/.45)*(e*.035*h*(1+.4*math.sin(t*21))); Y = Y+S_((Vv-.62)/.3)*S_(1-np.abs(U-.5)*3.2)*e*.055*h   # çene açılır
    elif tip == 'uc': f = math.sin(t*(38 if boy < 480 else 9)); Y = Y+S_((.45-Vv)/.45)*f*.10*h+S_((U-.55)/.45)*f*.05*h
    else:
        kaf = S_((.46-U)/.40)*S_((.66-Vv)/.45); Y = Y-kaf*(e*.075*h*(1+.35*math.sin(t*19))+.012*h*math.sin(t*2.2)); X = X-kaf*(e*.05*h+.012*h*math.sin(t*1.3)); ku = S_((U-.72)/.28)*S_((.95-Vv)/.5); X = X+ku*.035*h*math.sin(t*4.3); Y = Y+ku*.03*h*math.sin(t*4.3+1)
        b = S_((Vv-.74)/.24); X = X+b*yuru*.05*h*np.where(U > .5, 1, -1)*math.sin(t*13); Y = Y-b*yuru*.03*h*np.clip(np.where(U > .5, 1, -1)*math.cos(t*13), 0, 1)
    if don: c, s = math.cos(don), math.sin(don); ym = Y+h*.5; X, Y = X*c-ym*s, X*s+ym*c-h*.5
    vt = skia.Vertices(skia.Vertices.kTriangles_VertexMode, [skia.Point(float(a), float(b)) for a, b in zip((X+x).ravel(), (Y+y).ravel())], TX, None, IX)
    p = skia.Paint(AntiAlias=True, Shader=img(ciz).makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, SAM)); p.setAlphaf(al); cv.drawVertices(vt, p)
def res(cv, c, x, y, boy, don=0., al=1.):
    i = img(c); cv.save(); cv.translate(x, y); cv.rotate(don); p = skia.Paint(AntiAlias=True); p.setAlphaf(al); cv.drawImageRect(i, skia.Rect.MakeXYWH(-boy/2, -boy, boy, boy), SAM, p); cv.restore()
def golge(cv, x, y, w, a=.2): cv.drawOval(skia.Rect.MakeXYWH(x-w/2, y-w*.055, w, w*.11), P(skia.Color(20, 40, 40, int(255*a)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
# --- bölüm dünyaları: gök (üst, alt), uzak, orta, zemin renkleri, dekorlar
D = {'ciftlik': ('5cc3f5 e4f7ff', '9fd8a0', '7cc66f', '6abf4b 3f9a3a', ['house', 'deciduous-tree', 'sheaf-of-rice', 'tractor', 'deciduous-tree'], ['sunflower', 'tulip', 'herb']),
 'orman': ('8fd6e8 eefbe6', '79b9a0', '4f9a70', '5aa653 2f7340', ['evergreen-tree', 'evergreen-tree', 'deciduous-tree', 'evergreen-tree', 'evergreen-tree'], ['mushroom', 'herb', 'brown-mushroom']),
 'bahce': ('7fd0ff fff3e4', 'b5e0a3', '8fd07a', '7fcf58 4aa544', ['house-with-garden', 'deciduous-tree', 'cherry-blossom', 'deciduous-tree'], ['tulip', 'rose', 'sunflower', 'blossom']),
 'gol': ('6fc9ef e9fbff', '96cfc0', '6bb58f', '7cc45f 3f9a5c', ['deciduous-tree', 'evergreen-tree', 'deciduous-tree'], ['herb', 'lotus', 'herb']),
 'savana': ('ffb75e fff0c4', 'e8b878', 'd99a52', 'e6b85a b9813a', ['palm-tree', 'cactus', 'rock', 'palm-tree'], ['cactus', 'rock', 'herb']),
 'tropik': ('63c7b2 eafcd8', '5fae86', '358c62', '4fa850 226b43', ['palm-tree', 'deciduous-tree', 'palm-tree', 'palm-tree'], ['hibiscus', 'herb', 'potted-plant']),
 'dag': ('6fb4ee f2f8ff', 'b6c9e2', '8fb39b', '86bf6c 4b8f58', ['evergreen-tree', 'rock', 'evergreen-tree'], ['blossom', 'rock', 'herb']),
 'deniz': ('78c6f2 f3fbff', 'c4e2f2', '9fcfe8', 'eef8ff b5dcf0', ['mountain', 'ice', 'mountain'], ['snowflake', 'ice', 'snowflake']),
 'gece': ('101a48 4a4f96', '2b3a72', '22305f', '2f5a63 173846', ['evergreen-tree', 'house', 'deciduous-tree', 'evergreen-tree'], ['mushroom', 'herb'])}
GW = 3840; _k = {}
def katman(w, h, f): s = skia.Surface(w, h); s.getCanvas().clear(0); f(s.getCanvas()); return s.makeImageSnapshot()
def tepe(rng, y0, g, fr):  # dikişsiz tepe yolu
    a = [(rng.uniform(.3, 1), rng.integers(1, fr), rng.uniform(0, 6.28)) for _ in range(4)]; p = skia.Path(); p.moveTo(0, H)
    for x in range(0, GW+20, 20): p.lineTo(x, y0-g*sum(q*math.sin(2*math.pi*n*x/GW+f) for q, n, f in a)/2)
    p.lineTo(GW, H); p.close(); return p
def dunya(b):
    if b in _k: return _k[b]
    g, uz, ort, zem, buy, kuc = D[b]; rng = np.random.default_rng(list(D).index(b)+11); g1, g2 = g.split(); z1, z2 = zem.split(); gr = lambda c1, c2, y1, y2: skia.GradientShader.MakeLinear([skia.Point(0, y1), skia.Point(0, y2)], [C(c1), C(c2)])
    def gok(c):
        c.drawPaint(P(0xFFFFFFFF, Shader=gr(g1, g2, 0, 760)))
        if b == 'gece':
            for _ in range(140): c.drawCircle(rng.uniform(0, W), rng.uniform(0, 620), rng.uniform(1, 3.2), P(skia.Color(255, 250, 220, int(rng.uniform(90, 220)))))
            c.drawCircle(1560, 210, 190, P(skia.Color(255, 240, 190, 60), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60))); res(c, 'full-moon', 1560, 310, 200)
        else: c.drawCircle(300, 190, 210, P(skia.Color(255, 246, 190, 130), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 70))); c.drawCircle(300, 190, 78, P(C('ffe27a')))
    def uzak(c):
        if b in ('dag', 'deniz'):
            for i in range(9 if b == 'dag' else 6): res(c, 'snow-capped-mountain' if b == 'dag' else 'mountain', 210+i*GW/(9 if b == 'dag' else 6), 800+rng.uniform(0, 60), rng.uniform(430, 640), al=.55)
        c.drawPath(tepe(rng, 640, 60, 5), P(0xFFFFFFFF, Shader=gr(uz, g2, 560, 980)))
    def orta(c):
        n = 18 if b in ('orman', 'tropik') else 9
        for i in range(n): res(c, buy[i % len(buy)], 90+i*(GW-180)/n+rng.uniform(-30, 30), 772+rng.uniform(-14, 12), rng.uniform(190, 330), al=.92)
        c.drawPath(tepe(rng, 745, 26, 6), P(0xFFFFFFFF, Shader=gr(ort, z1, 700, 960)))
    def zemin(c):
        y0 = 742; c.drawPath(tepe(rng, y0, 9, 5), P(0xFFFFFFFF, Shader=gr(z1, z2, y0, H)))
        for _ in range(260 if b != 'deniz' else 60): x, y = rng.uniform(20, GW-20), rng.uniform(770, 1070); s = (y-700)/300; c.drawLine(x, y, x+rng.uniform(-6, 6)*s, y-22*s, P(C(z2, .35), StrokeWidth=5*s, StrokeCap=skia.Paint.kRound_Cap))
        for i in range(8): x = (i+.5)*GW/8; x += (-1 if x % W > W/2 else 1)*-60; res(c, kuc[i % len(kuc)], x, 850+rng.uniform(-50, 30), rng.uniform(90, 140))
    def on(c):
        for i in range(12): x = 60+i*GW/12; c.drawOval(skia.Rect.MakeXYWH(x-210, 1012+rng.uniform(-8, 18), 420, 190), P(C(z2)))
        for i in range(14): res(c, kuc[(i+1) % len(kuc)], 80+i*GW/14+rng.uniform(-40, 40), 1092, rng.uniform(105, 165))
    _k[b] = [katman(W, H, gok)]+[katman(GW, H, f) for f in (uzak, orta, zemin, on)]; return _k[b]
def serit(cv, im, x): 
    x = -(x % GW); cv.drawImage(im, x, 0)
    if x+GW < W: cv.drawImage(im, x+GW, 0)
def zerre(cv, b, t, kx):
    r = np.random.default_rng(5)
    for i in range(16):
        x, y, v, f = r.uniform(0, W), r.uniform(60, 760), r.uniform(18, 60), r.uniform(0, 6.3)
        if b == 'deniz' or b == 'dag': X, Y = (x+40*math.sin(t*.7+f)-kx*.6) % (W+60)-30, (y+v*t*1.6) % (H+40)-20; cv.drawCircle(X, Y, 3+i % 4*1.6, P(skia.Color(255, 255, 255, 200)))
        elif b == 'gece': X, Y = (x+70*math.sin(t*.5+f)-kx*.8) % W, 420+y*.5+40*math.sin(t*.8+f*2); a = .5+.5*math.sin(t*1.8+f); cv.drawCircle(X, Y, 14, P(skia.Color(210, 255, 120, int(70*a)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7))); cv.drawCircle(X, Y, 4, P(skia.Color(240, 255, 170, int(230*a))))
        elif b in ('orman', 'tropik', 'savana') and i < 9: X, Y = (x-v*t-kx*.7) % (W+80)-40, (y+v*.8*t) % 900; res(cv, 'fallen-leaf' if b == 'savana' else 'leaf-fluttering-in-wind' if False else 'maple-leaf' if b == 'orman' else 'hibiscus', X, Y, 34, don=50*math.sin(t*1.5+f), al=.85)
        elif b in ('ciftlik', 'bahce', 'gol') and i < 3: X, Y = (x+v*t*1.2-kx*.8) % (W+160)-80, 330+y*.35+60*math.sin(t*1.4+f); cv.save(); cv.translate(X, Y); cv.scale(.35+.65*abs(math.sin(t*9+f)), 1); res(cv, 'butterfly', 0, 0, 58); cv.restore()
def bulut(cv, b, t, kx):
    if b == 'gece': al = .18
    else: al = .92
    for i, (x, y, s) in enumerate([(200, 210, 210), (800, 140, 150), (1320, 250, 240), (1900, 170, 180)]): res(cv, 'cloud', (x+t*(9+3*i)-kx*.06) % (W+320)-160, y+70, s, al=al)
def su(cv, x, t, on):  # karakterin önünü örten su
    y = 742; w = 620; p = skia.Path(); g = skia.GradientShader.MakeLinear([skia.Point(0, y), skia.Point(0, y+170)], [C('5cc4ea' if not on else '4fb9e6', .0 if False else 1), C('2b86c0')])
    if on: 
        p.moveTo(x-w, y+92)
        for i in range(41): a = i/40; p.lineTo(x-w+2*w*a, y+(92-(math.sin(math.pi*a)**.5)*58)+5*math.sin(a*34+t*3.2)*math.sin(math.pi*a))
        for i in range(41): a = 1-i/40; p.lineTo(x-w+2*w*a, y+92+78*math.sin(math.pi*a)**.5)
    else: p.addOval(skia.Rect.MakeXYWH(x-w, y+12, 2*w, 158))
    cv.drawPath(p, P(0xFFFFFFFF, Shader=g))
    if on:
        for i in range(5): a = (i*.23+t*.05) % 1; q = .9*math.sin(math.pi*a); cv.drawRoundRect(skia.Rect.MakeXYWH(x-w*.8+1.5*w*a, y+72+(i*37 % 60), 110*q, 6), 3, 3, P(skia.Color(255, 255, 255, int(120*q))))
def cali(cv, x, y, b, t):
    _, _, _, zem, _, kuc = D[b]; z1, z2 = zem.split(); s = math.sin(t*1.6)*4
    for dx, dy, r in [(-250, 34, 92), (250, 34, 92), (-130, 10, 112), (130, 10, 112), (0, 22, 122)]: cv.drawCircle(x+dx+s*(1+dx/500), y+dy, r, P(0xFFFFFFFF, Shader=skia.GradientShader.MakeLinear([skia.Point(0, y-90), skia.Point(0, y+130)], [C(z1), C(z2)])))
    for i, dx in enumerate((-215, 70, 225)): res(cv, kuc[i % len(kuc)], x+dx+s, y+62, 92, don=s)
def yazi(cv, m, x, y, s, t=9., renk='ffffff', kon='28476b', harf=.035):
    f = F(s); gen = [f.measureText(h) for h in m]; X = x-sum(gen)/2; st = P(C(kon), Style=skia.Paint.kStroke_Style, StrokeWidth=s*.17, StrokeJoin=skia.Paint.kRound_Join)
    L = [(h, X+sum(gen[:i]), yay((t-i*harf)*1.1) if t-i*harf > 0 else 0, gen[i]) for i, h in enumerate(m)]
    for pa in (st, P(C(renk))):
        for h, xx, o, w in L:
            if o > .01: cv.save(); cv.translate(xx+w/2, y); cv.scale(o, o); cv.drawString(h, -w/2, 0, f, pa); cv.restore()
def etiket(cv, o, t, e):
    a = yay(t-.9) if t > .9 else 0; c = 1-sm(t, SLOT-.35, SLOT-.05); w = max(330, F(118).measureText(o['ad'])+150)*min(1, a) if a > 0 else 0
    if w > 20 and c > .01: cv.save(); cv.translate(960, 985+(1-c)*190); cv.scale(1+.02*e, 1+.02*e); cv.drawRoundRect(skia.Rect.MakeXYWH(-w/2, -76+7, w, 142), 71, 71, P(skia.Color(20, 50, 70, 70))); cv.drawRoundRect(skia.Rect.MakeXYWH(-w/2, -76, w, 142), 71, 71, P(C('ffffff'))); cv.drawRoundRect(skia.Rect.MakeXYWH(-w/2+8, -68, w-16, 126), 63, 63, P(C(['ff8a3d', '2f9ee8', '45b649', 'e85a8b', '8a63d2'][o['n'] % 5]))); yazi(cv, o['ad'], 0, 38, 118, t-1., kon='00000000'[:6], harf=.03) if False else yazi(cv, o['ad'], 0, 36, 112, t-1., kon='3a3a52', harf=.03); cv.restore()
    s = 1+.18*math.sin(math.pi*sm(t, .9, 1.3)); n = max(1, o['n'] if t > .9 else o['n']-1); cv.save(); cv.translate(1765, 92); cv.scale(s, s); cv.drawRoundRect(skia.Rect.MakeXYWH(-112, -50, 224, 100), 50, 50, P(C('ffffff', .93))); f = F(60); m = f'{n} / {o["top"]}'; cv.drawString(m, -f.measureText(m)/2, 20, f, P(C('28476b'))); cv.restore()
def dalga(cv, x, y, t, e):
    for i in range(3):
        a = (t*1.5+i/3) % 1; al = e*(1-a)*.85
        if al > .03: cv.drawArc(skia.Rect.MakeXYWH(x-60-a*190, y-60-a*190, 120+a*380, 120+a*380), 145, 70, False, P(skia.Color(255, 255, 255, int(255*min(1, al))), Style=skia.Paint.kStroke_Style, StrokeWidth=13*(1-a*.5), StrokeCap=skia.Paint.kRound_Cap))
def sahne(cv, o, t, tg, e, sx):
    """Tek hayvan. t: slot içi zaman (negatif: henüz gelmedi), sx: ekrandaki x."""
    b, ad = o['b'], o['ad']; tp = V.get(ad); boy = KUCUK.get(ad, 600); bas = tp == 'bas'; boy = min(boy, 520) if bas else boy; var = sm(t, .0, .95); u0, v0, u1, v1 = kutu(o['ciz']); oran = (v1-v0)/max(u1-u0, v1-v0); h = boy*oran; zip_ = 0; ez = 1
    if t > 0: q = t-.95; ez = 1-.16*math.exp(-6*q)*math.cos(15*q) if q > 0 else 1+.05*math.sin(t*12)
    if e > .05: zip_ = abs(math.sin(tg*6.2))*26*min(1, e*1.3)
    if b == 'deniz' and tp != 'yuz' and tp != 'uc': p = skia.Path(); su(cv, sx, tg, 0); by = 800+5*math.sin(tg*1.5); cv.drawRoundRect(skia.Rect.MakeXYWH(sx-370, by-16, 740, 78), 36, 36, P(C('a9d4ea'))); cv.drawRoundRect(skia.Rect.MakeXYWH(sx-370, by-26, 740, 58), 28, 28, P(C('ffffff')))
    if bas: y = ZM+10+(1-yay(t*.9) if t > 0 else 1)*(h+60); cv.save(); cv.clipRect(skia.Rect.MakeXYWH(-3000, -500, 8000, ZM+560)); hayvan(cv, o['ciz'], sx, min(y, ZM+h+60)-zip_*.5-18, boy, tg, e, tip=tp, don=.05*math.sin(tg*3)*e) if t > 0 else None; cv.restore(); cali(cv, sx, ZM+24, b, tg); by = y-h*.55
    elif tp == 'uc': x = sx+(1-var)*900; y = ZM-150+45*math.sin(tg*2.1)-(1-var)*260-zip_; golge(cv, x, ZM+20, boy*.5, .13); hayvan(cv, o['ciz'], x+30*math.sin(tg*1.3), y, boy, tg, e, tip=tp, don=.08*math.sin(tg*2.1+1)); by = y-h*.6
    elif tp == 'yuz':
        su(cv, sx, tg, 0); zp = math.sin(math.pi*min(1, max(0, t/.95)))*120 if ad in ('Yunus', 'Katil balina') else 0; x = sx+(1-var)*420; y = ZM+52+8*math.sin(tg*2)+(1-var)*h*.9-zp-zip_*.5
        cv.save(); cv.clipRect(skia.Rect.MakeXYWH(-3000, -800, 8000, 800+868)); hayvan(cv, o['ciz'], x, y, boy, tg, e, tip=tp, don=.045*math.sin(tg*1.9)); cv.restore(); su(cv, sx, tg, 1); by = y-h*.62
        if ad == 'Balina' and e > .1: [cv.drawCircle(x-40+(i-3.5)*16*((tg*2+i*.13) % 1)*1.8, y-h-130*math.sin(math.pi*((tg*1.4+i*.13) % 1)), 11, P(C('dff4ff', .85))) for i in range(8)]
    else: x = sx+(1-var)*620; hp = abs(math.sin(t*10))*46*(1-var) if 0 < t < .95 else 0; y = ZM-hp-zip_-(12 if b == 'deniz' else 0); golge(cv, x, ZM+4, boy*.85*(1-.2*min(1, (hp+zip_)/60)), .22); hayvan(cv, o['ciz'], x, y, boy, tg, e, yuru=1-sm(t, .6, 1.0), tip=tp, ez=ez); by = y-h*.78
    if e > .04: dalga(cv, sx-boy*(.42 if not bas else .5), by, tg, min(1, e*1.3))
def perde(cv, a):  # a: 0..1 kapat, 1..2 aç
    for i, r in enumerate(['ffd45c', 'ff8a5c', '4fb6ee']):
        p = (sm(a, i*.12, .76+i*.12)-1)*(W+700) if a < 1 else sm(a-1, (2-i)*.12, .76+(2-i)*.12)*(W+700); cv.drawPath(skia.Path.Polygon([skia.Point(p-350, -5), skia.Point(p+W+350, -5), skia.Point(p+W+90, H+5), skia.Point(p-610+260, H+5)], True), P(C(r)))
def kare(cv, n):
    tg = n/FPS; i = next(j for j in range(len(O)-1, -1, -1) if tg >= O[j]['t']-1e-6); o = O[i]; t = tg-o['t']; b = o['b']; e = float(ZE[min(n, len(ZE)-1)]); ob = [q for q in O if q['b'] == b and q['tur'] != 'cikis']; k = o['k'] if o['tur'] != 'cikis' else ob[-1]['k']+1
    onc = i > 0 and O[i-1]['b'] == b and o['tur'] in ('hayvan', 'oyun', 'cikis'); km = (k-(1-sm(t, -.1, .95))) if onc else k; kx = km*W+(tg*6 if False else 0); z = 1.03+.018*math.sin(tg*.35); L = dunya(b); cv.save(); cv.translate(960, 620); cv.scale(z+.012, z+.012); cv.translate(-960, -620)
    cv.drawImage(L[0], 0, 0); bulut(cv, b, tg, kx); serit(cv, L[1], kx*.12); serit(cv, L[2], kx*.4); serit(cv, L[3], kx); zerre(cv, b, tg, kx)
    if o['tur'] == 'hayvan':
        if onc and O[i-1]['tur'] == 'hayvan' and t < 1: sahne(cv, O[i-1], SLOT+t, tg, 0, 960+(k-1-km)*W)
        sahne(cv, o, t, tg, e if t > 1.2 else 0, 960+(k-km)*W)
    elif o['tur'] == 'oyun':
        if t < 1 and onc: sahne(cv, O[i-1], SLOT+t, tg, 0, 960+(k-1-km)*W)
        for j, (ad, c) in enumerate(o['uc']):
            q = t-.5-j*.22
            if q < 0: continue
            dg = j == o['dogru']; ac = sm(t, 5.5, 6.0); x = 960+(j-1)*590+(k-km)*W; bo = 420*(1+.22*ac*dg-.3*ac*(not dg)); hp = abs(math.sin((t-5.5)*5.4))*60*ac if dg else 0; golge(cv, x, ZM+4, bo*.8)
            if dg and ac: cv.drawCircle(x, ZM-bo*.45, 330*ac, P(skia.Color(255, 238, 140, int(120*ac)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
            hayvan(cv, c, x, ZM-hp, bo*max(.05, yay(q)), tg+j, e*ac*dg, tip=V.get(ad) if V.get(ad) == 'bas' else None, don=0 if ac else .03*math.sin(tg*3+j))
            if dg and ac: [res(cv, 'glowing-star', x+360*ac*math.cos(a*1.05+t), ZM-210+290*ac*math.sin(a*1.05+t), 62, don=t*40) for a in range(6)]
    elif o['tur'] in ('giris', 'cikis'):
        G = [('cow', 560), ('rooster', 420), ('dog', 470), ('elephant', 640), ('penguin', 430)]
        for j, (c, bo) in enumerate(G): 
            q = t-.5-j*.3
            if q > 0: x = 230+j*365; hp = abs(math.sin(tg*4.2+j*.9))*34; golge(cv, x, ZM+64, bo*.6); hayvan(cv, c, x+(1-sm(q, 0, .8))*900, ZM+60-hp, bo*.78, tg+j, .35*abs(math.sin(tg*5+j)), yuru=1-sm(q, .5, 1))
    serit(cv, L[4], kx*1.18); cv.restore()
    if o['tur'] == 'hayvan': etiket(cv, o, t, e)
    if o['tur'] == 'kart': s = ob[0] if b != 'ciftlik' else o; yazi(cv, o['ad'], 960, 430, 210, t-.55, kon='28476b'); yazi(cv, f"{sum(q['tur'] == 'hayvan' for q in ob)} hayvan", 960, 560, 92, t-1.0, renk='ffe27a')
    if o['tur'] == 'giris': yazi(cv, '88 Hayvan', 960, 250, 230, t-.5, renk='ffe27a'); yazi(cv, 've Gerçek Sesleri', 960, 400, 130, t-1.1)
    if o['tur'] == 'cikis': yazi(cv, 'Hoşça kal!', 960, 260, 230, t-.6, renk='ffe27a'); yazi(cv, 'Bugün 88 hayvan dinledik', 960, 400, 100, t-1.3); yazi(cv, 'Ses kayıtları gerçektir. Kaynaklar açıklamadadır.', 960, 1035, 50, t-2, harf=.008)
    if o['tur'] == 'oyun':
        if t < 5.6: yazi(cv, 'Bu ses kimin?', 960, 190, 160, t-.6, renk='ffe27a')
        else: yazi(cv, o['uc'][o['dogru']][0]+'!', 960, 200, 190, t-5.6, renk='ffffff', kon='2f8f46')
        if 1.7 < t < 5.4: 
            r = 1-(t-1.7)/3.7; cv.drawCircle(1765, 130, 66, P(C('ffffff', .9))); cv.drawArc(skia.Rect.MakeXYWH(1713, 78, 104, 104), -90, 360*r, True, P(C('ff8a3d')))
            if e > .04: dalga(cv, 960, 330, tg, 0)
            for j in range(9): hh = 16+78*min(1, e)*abs(math.sin(tg*9+j*1.7)); cv.drawRoundRect(skia.Rect.MakeXYWH(960+(j-4)*34-10, 285-hh/2, 20, hh), 10, 10, P(C('ffffff', .95)))
    if i+1 < len(O) and O[i+1]['b'] != b or i+1 < len(O) and O[i+1]['tur'] == 'kart':
        if o['s']-t < .55: perde(cv, 1-(o['s']-t)/.55)
    if o['tur'] == 'kart' and t < .55: perde(cv, 1+t/.55)
    son = min(sm(tg, 0, .5), 1-sm(tg, T-.9, T-.08))
    if son < 1: cv.drawPaint(P(skia.Color(0, 0, 0, int(255*(1-son)))))
def ciz(n, s=[None]):
    if s[0] is None: s[0] = (a := np.zeros((H, W, 4), np.uint8), skia.Surface(a, colorType=skia.kBGRA_8888_ColorType) if False else skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), a))
    a, su_ = s[0]; cv = su_.getCanvas(); cv.restoreToCount(1); cv.clear(0xFF000000); kare(cv, n); return a
if __name__ == '__main__':
    if sys.argv[1] == 'bak':
        from PIL import Image; K = [float(x) for x in sys.argv[3:]]; o = Image.new('RGB', (4*480, 270*((len(K)+3)//4)))
        for j, t in enumerate(K): o.paste(Image.fromarray(ciz(int(t*FPS))[..., 2::-1].copy()).resize((480, 270), 1), (j % 4*480, j//4*270))
        o.save(sys.argv[2])
    else:
        a, b, cik = int(sys.argv[1]), min(int(sys.argv[2]), NK), sys.argv[3]; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', cik+'.yarim.mp4'], stdin=subprocess.PIPE)
        for n in range(a, b): p.stdin.write(ciz(n).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.rename(cik+'.yarim.mp4', cik)
