"""Ses süresine göre çekim uzunluğu (film 20 kare/sn) ve video iş listesi. python hareketisleri.py cikti.json [no no ...]"""
import json,sys,glob,soundfile as sf
P=json.load(open('sespuan.json')); O=[]
for j in json.load(open('isler_ses.json')):
    n=j['ad'][4:6]; A=[f for f in glob.glob(f'ses/{n}*.wav') if f in P]
    if not A or (sys.argv[2:] and n not in sys.argv[2:]): continue
    e=max(A,key=lambda f:P[f][0]-(.1 if P[f][1]<9 else 0)); s=sf.info(e).duration; k=min(129,max(49,-(-int((s+.75)*20-1)//4)*4+1)); O.append(dict(ad=f'klip/{n}.mp4',resim=f'resim/{n}.png',istem=n,kare=k,tohum=int(n),ses=e))
O.sort(key=lambda o:o['ad']); json.dump(O,open(sys.argv[1],'w')); print([(o['ad'][5:7],o['kare']) for o in O],sum(o['kare'] for o in O)/20)
