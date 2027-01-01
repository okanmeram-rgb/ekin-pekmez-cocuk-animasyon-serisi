"""Sesleri kırpar (iç boşluk en çok 0.38 sn), çekimleri kameralara böler: v_film.json (video işleri) + k_film.json (kurgu). 24 kare/sn"""
import json,os,numpy as np,soundfile as sf,sys; from scipy.ndimage import uniform_filter1d; from PIL import Image
sys.path.insert(0,'/home/user/ekin-pekmez-cocuk-animasyon-serisi/kayip-sarki'); from hikaye import C
Y='/opt/yz/'; P=json.load(open(Y+'sespuan.json')); os.makedirs(Y+'sest',exist_ok=True); os.makedirs(Y+'yakin',exist_ok=True)
# yakın plan merkezi (x,y oran) ve yakınlaştırma
YK={'01':(.62,.5,1.5),'02':(.58,.5,1.45),'03':(.62,.55,1.6),'06':(.5,.6,1.45),'08':(.5,.42,1.5),'10':(.5,.5,1.2),'12':(.5,.42,1.4),'14':(.36,.55,1.55),'15':(.5,.38,1.5),'16':(.5,.38,1.7),'17':(.5,.45,1.2),'18':(.55,.45,1.5),'19':(.62,.4,1.5),'20':(.48,.35,1.6),'21':(.62,.45,1.5),'23':(.68,.55,1.5),'25':(.5,.5,1.4),'30':(.5,.5,1.4),'31':(.5,.45,1.5),'33':(.5,.45,1.5),'35':(.5,.5,1.5)}
def kirp(f,o):
    x,sr=sf.read(f); e=np.sqrt(np.maximum(0,uniform_filter1d(x**2,720))); k=e>.012*max(1,e.max()/.25); w=np.flatnonzero(k); a,b=max(0,w[0]-900),min(len(x),w[-1]+2600); x,k=x[a:b],k[a:b]; O=[]; i=0; Q=np.flatnonzero(np.diff(np.r_[1,k.astype(int),1])); M=int(.38*sr)
    for s,t in zip(Q[::2],Q[1::2]):
        if t-s>M: O.append(x[i:s+M//2]); i=t-M//2
    O.append(x[i:]); y=O[0]
    for z in O[1:]: n=min(240,len(y),len(z)); g=np.linspace(0,1,n); y=np.r_[y[:-n],y[-n:]*(1-g)+z[:n]*g,z[n:]]
    sf.write(o,y,sr); return len(y)/sr
V=[]; K=[]; t=0
for c in C:
    n=c[0]; A=[f for f in P if f[4:6]==n and os.path.exists(Y+f)]; e=max(A,key=lambda f:P[f][0]-(.1 if P[f][1]<8.5 else 0)); d=kirp(Y+e,Y+f'sest/{n}.wav'); vb=1.0 if n=='01' else .3; s=vb+d+(1.1 if c[6] in('kedi','tilki','kurbaga','ayi') else 3.0 if n=='36' else 2.3 if c[6]=='hepsi' else .5); s=max(s,2.6); bol=s>4.0
    if s>4.0 and n not in YK: YK[n]=(.5,.45,1.35)
    kl=[]
    for i in range(2 if bol else 1):
        sn=round((s/2 if bol else s)*24)/24; r=f'resim/{n}.png'
        if i: 
            x,y,z=YK[n]; im=Image.open(Y+r); W,H=im.size; w,h=W/z,H/z; x0=min(max(0,x*W-w/2),W-w); y0=min(max(0,y*H-h/2),H-h); r=f'yakin/{n}.png'; im.crop((int(x0),int(y0),int(x0+w),int(y0+h))).resize((W,H),Image.LANCZOS).save(Y+r)
        k=max(49,-(-(round(sn*24)+4-1)//4)*4+1); ad=f'klip/{n}{"ab"[i]}.mp4'; V.append(dict(ad=ad,resim=r,istem=n,kare=k,tohum=int(n)*2+i)); kl.append(dict(f=Y+ad,s=sn,resim=Y+r))
    s=sum(q['s'] for q in kl); K.append(dict(no=n,t=round(t,4),s=s,vb=vb,ses=Y+f'sest/{n}.wav',kisi=c[1],dogal=c[6],magara='21'<=n<='30',klipler=kl,metin=c[2])); t+=s
json.dump(V,open(Y+'v_film.json','w')); json.dump(K,open(Y+'k_film.json','w'),ensure_ascii=False); print(len(V),'klip',sum(v['kare'] for v in V),'kare; film',round(t,1),'sn'); print([(k['no'],round(k['s'],1)) for k in K])
