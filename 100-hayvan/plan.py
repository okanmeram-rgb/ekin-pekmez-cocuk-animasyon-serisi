"""Zaman çizelgesi: görüntü ve ses aynı plandan üretilir."""
import json, random
from liste import B
FPS = 24; SES = {s['ad']: s for s in json.load(open('secim3.json'))}
V = {}
def tip(t, ads): 
    for a in ads.split(','): V[a] = t
tip('bas', 'Tilki,Kurt,Rakun,Yaban domuzu,Tavuk,Aslan,Şempanze,Panda,Kızıl panda,Koala,Pika,Mus geyiği,Kır kurdu,Kurbağa,Kara kurbağası,Goril')
tip('uc', 'Bal arısı,Kartal,Akbaba,Yarasa,Sinek kuşu')
tip('yuz', 'Yeşilbaş ördek,Kuğu,Su aygırı,Su samuru,Balina,Yunus,Katil balina,Deniz gergedanı')
KUCUK = {'Civciv': 400, 'Serçe': 430, 'Bal arısı': 430, 'Çekirge': 470, 'Cırcır böceği': 470, 'Sinek kuşu': 440, 'Bülbül': 450, 'Yalıçapkını': 470, 'Kirpi': 480, 'Sincap': 520, 'Pika': 470, 'Kurbağa': 480, 'Kara kurbağası': 480, 'Yarasa': 560, 'Fil': 640, 'Zürafa': 640, 'Balina': 720, 'Su aygırı': 680}
SLOT, OYUN, KART = 6.4, 9.0, 3.2; GIRIS, CIKIS = 7.0, 9.0
def plan():
    rng = random.Random(7); t = 0; O = [dict(tur='giris', t=0, s=GIRIS, b='ciftlik', k=0)]; t = GIRIS; n = 0
    top = sum(h[0] in SES for _, L in B.values() for h in L)
    for b, (ad, L) in B.items():
        L = [h for h in L if h[0] in SES]; O.append(dict(tur='kart', t=t, s=KART, b=b, ad=ad, k=0)); t += KART
        for i, h in enumerate(L): n += 1; O.append(dict(tur='hayvan', t=t, s=SLOT, b=b, ad=h[0], ciz=h[2], k=i+1, n=n, top=top)); t += SLOT
        u = rng.sample([h for h in L if V.get(h[0]) != 'uc'], 3); O.append(dict(tur='oyun', t=t, s=OYUN, b=b, uc=[(h[0], h[2]) for h in u], dogru=rng.randrange(3), k=len(L)+1)); t += OYUN
    O.append(dict(tur='cikis', t=t, s=CIKIS, b='gece', k=99)); return O, t+CIKIS
SESB = 1.45  # hayvan sesinin slot içindeki başlangıcı
if __name__ == '__main__': O, T = plan(); print(len(O), T, f'{int(T//60)}:{T%60:04.1f}', sum(o['tur'] == 'hayvan' for o in O))
