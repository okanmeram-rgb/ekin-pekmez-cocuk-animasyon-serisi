"""Sesleri kırpar (iç boşluk en çok 0.38 sn), çekimleri kameralara böler: v_film.json (video işleri) + k_film.json (kurgu). 24 kare/sn"""
import json,os,numpy as np,soundfile as sf,sys; from scipy.ndimage import uniform_filter1d; from PIL import Image
sys.path.insert(0,'/home/user/ekin-pekmez-cocuk-animasyon-serisi/minicik-dunya'); from hikaye3 import C
Y='/opt/y3/'; P=json.load(open(Y+'sespuan.json')); os.makedirs(Y+'sest',exist_ok=True); os.makedirs(Y+'yakin',exist_ok=True)
# yakın plan merkezi (x,y oran) ve yakınlaştırma
YK={'17':(.5,.35,1.35),'41':(.5,.4,1.3),'57':(.5,.4,1.35),'59':(.5,.35,1.35)}
def kirp(f,o):
    x,sr=sf.read(f); e=np.sqrt(np.maximum(0,uniform_filter1d(x**2,720))); k=e>.012*max(1,e.max()/.25); w=np.flatnonzero(k); a,b=max(0,w[0]-900),min(len(x),w[-1]+2600); x,k=x[a:b],k[a:b]; O=[]; i=0; Q=np.flatnonzero(np.diff(np.r_[1,k.astype(int),1])); M=int(.38*sr)
    for s,t in zip(Q[::2],Q[1::2]):
        if t-s>M: O.append(x[i:s+M//2]); i=t-M//2
    O.append(x[i:]); y=O[0]
    for z in O[1:]: n=min(240,len(y),len(z)); g=np.linspace(0,1,n); y=np.r_[y[:-n],y[-n:]*(1-g)+z[:n]*g,z[n:]]
    sf.write(o,y,sr); return len(y)/sr
SEC={'03':'ses/03_6.wav','16':'ses/16_7.wav','27':'ses/27_6.wav','31':'ses/31_5.wav','39':'ses/39_7.wav','53':'ses/53_7.wav','57':'ses/57_5.wav','62':'ses/62_7.wav'}
V=[]; K=[]; t=0
for c in C:
    n=c[0]; A=[f for f in P if f[4:6]==n and os.path.exists(Y+f)]; e=max(A,key=lambda f:P[f][0]-(.1 if P[f][1]<7 else 0)); e=SEC.get(n,e); d=kirp(Y+e,Y+f'sest/{n}.wav'); vb=1.0 if n=='01' else .3; s=vb+d+(1.1 if c[6] in('kedi','tilki','kurbaga','ayi') else 3.0 if n=='66' else 2.3 if c[6]=='hepsi' else float(os.environ.get('BOS','.62'))); s=max(s,2.7); bol=s>4.0
    if s>4.0 and n not in YK: YK[n]=(.5,.45,1.35)
    kl=[]
    for i in range(2 if bol else 1):
        sn=round((s/2 if bol else s)*24)/24; r=f'resim/{n}.png'
        if i: 
            x,y,z=YK[n]; im=Image.open(Y+r); W,H=im.size; w,h=W/z,H/z; x0=min(max(0,x*W-w/2),W-w); y0=min(max(0,y*H-h/2),H-h); r=f'yakin/{n}.png'; im.crop((int(x0),int(y0),int(x0+w),int(y0+h))).resize((W,H),Image.LANCZOS).save(Y+r)
        k=max(49,-(-(round(sn*24)+4-1)//4)*4+1); ad=f'klip/{n}{"ab"[i]}.mp4'; V.append(dict(adim=2,ad=ad,resim=r,istem=n,kare=k,tohum=int(n)*2+i)); kl.append(dict(f=Y+ad,s=sn,resim=Y+r))
    s=sum(q['s'] for q in kl); K.append(dict(no=n,t=round(t,4),s=s,vb=vb,ses=Y+f'sest/{n}.wav',kisi=c[1],dogal=c[6],magara=False,klipler=kl,metin=c[2])); t+=s
json.dump(V,open(Y+'v_film.json','w')); json.dump(K,open(Y+'k_film.json','w'),ensure_ascii=False); print(len(V),'klip',sum(v['kare'] for v in V),'kare; film',round(t,1),'sn'); print([(k['no'],round(k['s'],1)) for k in K])
