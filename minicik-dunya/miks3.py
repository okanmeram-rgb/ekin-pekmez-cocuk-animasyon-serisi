"""Konuşma + gerçek doğa/hayvan kayıtları + özgün müzik. python miks.py kurgu.json cikti.wav   kurgu: [{no,t,s,ses,kisi}]"""
import sys,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import uniform_filter1d
SR=48000; HD='../40-hayvan/ses_dosyalari/'; SX='/opt/yz/sfx/'
KAYIT=dict(kus=SX+'kus_3.mp3',kus2=SX+'kus_0.mp3',dere=SX+'dere_3.mp3',damla=SX+'damla_2.mp3',gece=SX+'gece_1.mp3',su=SX+'su_0.mp3',yagmur=SX+'yagmur_0.mp3',parilti=SX+'parilti_0.mp3',kedi=HD+'22_CAT.m4a',tilki=HD+'10_FOX.m4a',kurbaga=HD+'33_FROG.m4a',ayi=HD+'07_BEAR.m4a',baykus=HD+'29_OWL.m4a')
def oku(k): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',KAYIT[k],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'<f4').astype(float)
def duz(x,db):
    e=uniform_filter1d(x**2,4800); return x*10**(db/20)/np.sqrt(e[e>e.max()*.05].mean()+1e-12)
def suz(x,t,f,n=2): return sosfilt(butter(n,f,t,fs=SR,output='sos'),x)
kk=lambda q: np.sqrt(np.maximum(q,0))
hz=lambda m:440*2**((m-69)/12)
def nota(m,d,c):
    n=int((d+(.5 if c in('yayli','flut') else 1.2))*SR); t=np.arange(n)/SR; f=hz(m)
    if c=='celesta': y=(np.sin(2*np.pi*f*t)+.3*np.sin(8*np.pi*f*t)*np.exp(-t*7)+.15*np.sin(4*np.pi*f*t))*np.exp(-t*2.6)
    elif c=='arp': y=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.8+k*1.2))/k**1.6 for k in range(1,7))*.75
    elif c=='pizz': y=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+k*3))/k**1.3 for k in range(1,6))
    elif c=='marimba': y=np.sin(2*np.pi*f*t)*np.exp(-t*6)+.25*np.sin(2*np.pi*f*3.9*t)*np.exp(-t*18)
    elif c=='flut':
        v=1+.0045*np.sin(2*np.pi*5.1*t)*np.clip(t*3,0,1); p=2*np.pi*np.cumsum(f*v)/SR; y=(np.sin(p)+.28*np.sin(2*p)+.09*np.sin(3*p))*.7; y*=np.clip(t/.07,0,1)*np.clip((d+.25-t)/.25,0,1)**1.5
    elif c=='yayli':
        y=0
        for q in(-.06,.0,.07): y=y+sum(np.sin(2*np.pi*hz(m+q)*k*t+k*q*9)/k**1.7 for k in range(1,9))
        y=y*.3*np.clip(t/.35,0,1)*np.clip((d+.45-t)/.45,0,1)
    y[:120]*=np.linspace(0,1,120); k=min(2400,n//3); y[-k:]*=np.linspace(1,0,k); return y
TEMA=[(67,1),(72,1),(76,1),(74,1.5),(72,.5),(69,1),(72,1),(76,1),(79,1),(74,2),(71,1),(77,1),(76,1),(74,1),(76,1.5),(74,.5),(72,1),(69,1),(71,1),(74,1),(72,3)]
AKOR=[(0,4,7),(5,9,12),(0,4,7),(7,11,14),(2,5,9),(9,12,16),(7,11,14),(0,4,7)]; MINOR=[(9,12,16),(5,9,12),(9,12,16),(4,8,11),(2,5,9),(9,12,16),(4,7,11),(9,12,16)]
RUH=[('sicak',1,6,96),('gizem',7,12,80),('oyun',13,18,116),('oyun',19,27,124),('gizem',28,33,92),('sarki',34,37,112),('sicak',38,42,92),('sarki',43,47,116),('gizem',48,53,76),('sicak',54,58,92),('zafer',59,62,104),('sicak',63,65,84),('ninni',66,99,72)]
PAN=dict(celesta=.35,arp=-.4,pizz=-.2,marimba=.25,flut=.1,yayli=-.05)
def muzik(C,T):
    N=int(T*SR); M=np.zeros((N+4*SR,2))
    def ek(t,m,d,c,g):
        y=nota(m,d,c)*g; i=int(t*SR); y=y[:max(0,len(M)-i)]; p=PAN[c]; M[i:i+len(y),0]+=y*np.sqrt((1-p)/2)*1.41; M[i:i+len(y),1]+=y*np.sqrt((1+p)/2)*1.41
    for ad,a,b,bpm in RUH:
        S=[c for c in C if a<=int(c['no'])<=b]
        if not S: continue
        t0,t1=S[0]['t'],S[-1]['t']+S[-1]['s']; v=60/bpm; bar=3*v; L=max(1,round((t1-t0)/bar)); v=(t1-t0)/L/3; bar=3*v; A=MINOR if ad in('gizem','magara') else AKOR
        for k in range(L):
            t=t0+k*bar; q=A[k%8]; kat=(t-t0)/(t1-t0)
            if ad in('sicak','gizem','magara','zafer','ninni','bilge') or (ad=='sarki' and kat>.45):
                for n in q: ek(t,48+n+(12 if n<5 else 0),bar,'yayli',dict(gizem=.07,magara=.08,zafer=.12,sarki=.10).get(ad,.07))
            if ad in('sicak','zafer','ninni'):
                for j,n in enumerate([q[0],q[1],q[2],q[0]+12,q[2],q[1]]): ek(t+j*v/2,60+n,v,'arp',.10)
            if ad in('oyun','bilge','yol','sarki'):
                ek(t,36+q[0]%12,v,'pizz',.34)
                for j in(1,2):
                    for n in q: ek(t+j*v,60+n,v*.5,'pizz',.085)
                if ad in('yol','sarki'):
                    for j in range(6): ek(t+j*v/2,48+q[j%3],v*.4,'marimba',.09)
            if ad in('zafer','ninni','sicak'): ek(t,36+q[0]%12,bar,'yayli',.10)
        ez,g,ok=dict(sicak=('flut',.13,0),gizem=('celesta',.13,0),oyun=('marimba',.19,0),bilge=('flut',.12,-12),yol=('flut',.12,0),magara=('celesta',.13,0),sarki=('celesta',.15,12),zafer=('flut',.15,0),ninni=('celesta',.15,0))[ad]
        t=t0; i=0; tur=0
        while t<t1-v:
            m,d=TEMA[i%len(TEMA)]; br=int((t-t0)/bar+.01); cal=True
            if ad in('gizem','magara'): cal=br%4<(1 if ad=='gizem' else 2); m-=(3 if m in(67,72) else 0)*0
            if cal:
                ek(t,m+ok,d*v,ez,g)
                if ad=='zafer': ek(t,m+12,d*v,'celesta',.09); ek(t,m-12,d*v,'yayli',.06)
                if ad=='sarki' and (t-t0)/(t1-t0)>.55: ek(t,m,d*v,'flut',.11)
            t+=d*v; i+=1
    r=np.random.default_rng(1); n=int(1.6*SR); W=[fftconvolve(M[:,c],(lambda h:h/np.sqrt((h**2).sum()))(suz(r.normal(size=n),'low',5200)*np.exp(-np.arange(n)/SR*4.2)))[:len(M)] for c in(0,1)]
    M=M+.22*np.stack(W,1); M=M[:N]; M[-int(2.5*SR):]*=np.linspace(1,0,int(2.5*SR))[:,None]; return M/np.sqrt((M**2).mean())*10**(-24/20)
if __name__=='__main__':
    C=json.load(open(sys.argv[1])); T=C[-1]['t']+C[-1]['s']; N=int(T*SR); V=np.zeros(N); E=np.zeros(N); H=np.zeros(N)
    def koy(D,x,t,g=1.):
        i=int(t*SR); x=x[:max(0,N-i)]; D[i:i+len(x)]+=x*g
    for c in C:
        if c.get('ses'):
            x,sr=sf.read(c['ses']); x=suz(resample_poly(x,2,1),'high',75); k=uniform_filter1d(np.abs(x),960)>.012; w=np.flatnonzero(k); x=x[max(0,w[0]-1500):w[-1]+4000]; x[-1500:]*=np.linspace(1,0,1500); x=duz(x,-17.5); x=np.tanh(x/.75)*.75
            if c.get('magara'): d=int(.09*SR); y=np.r_[x,np.zeros(3*d)]; [y.__setitem__(slice(q*d,q*d+len(x)),y[q*d:q*d+len(x)]+suz(x,'low',2600)*g) for q,g in((1,.14),(2,.07))]; x=y
            koy(V,x,c['t']+c.get('vb',.3)); c['son']=c['t']+c.get('vb',.3)+len(x)/SR
    onb={}
    for i,c in enumerate(C):
        for s in c.get('dogal','').split()+(['kus2'] if False else []):
            if s=='parilti': x=oku(s); koy(H,x/np.abs(x).max()*.13,c['t']+.1)
            elif s in('kus','kus2','dere','damla','gece','su','yagmur'):
                x=onb.setdefault(s,duz(oku(s),dict(kus=-31,kus2=-30,dere=-36,damla=-33,gece=-37,su=-30,yagmur=-33)[s])); b=int(c['t']*7%3*SR); n=int((c['s']+.4)*SR); x=np.tile(x,1+(b+n)//len(x))[b:b+n].copy(); f=min(19200,n//3); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); koy(E,x,max(0,c['t']-.2))
            else:
                L=['tilki','kurbaga','kedi'] if s=='hepsi' else [s]; 
                for j,a in enumerate(L):
                    x=duz(oku(a),-23); w=np.flatnonzero(uniform_filter1d(np.abs(x),2400)>.02); x=x[w[0]:][:int((1.22 if s!='hepsi' else 1.0)*SR)].copy(); x[-4800:]*=np.linspace(1,0,4800); koy(H,x,c.get('son',c['t']+.4)+.08+j*.75)
    M=muzik(C,T); z=kk(uniform_filter1d(V**2,9600)); k=uniform_filter1d(np.clip(z/.03,0,1),12000); h=uniform_filter1d(np.clip(kk(uniform_filter1d(H**2,9600))/.02,0,1),12000)
    M*=(1-.58*k)[:,None]*(1-.4*h)[:,None]; E*=1-.78*k; A=V>0; ak=z>.03
    print('konuşma-müzik farkı dB',round(20*np.log10(np.sqrt((V[ak]**2).mean())/np.sqrt((M[ak]**2).mean())),1),'| konuşma-doğa',round(20*np.log10(np.sqrt((V[ak]**2).mean())/(np.sqrt((E[ak]**2).mean())+1e-6)),1),'| konuşma üstünde hayvan sesi sn',round(float(((np.abs(H)>.02)&ak).sum()/SR),2))
    d=int(.012*SR); X=np.stack([V+E+H,V+H+np.r_[np.zeros(d),E[:-d]]],1)+M; X[-SR:]*=np.linspace(1,0,SR)[:,None]; X=np.tanh(X/.85)*.85; sf.write(sys.argv[2],X,SR,subtype='PCM_16'); json.dump(C,open(sys.argv[1],'w'))
    print('süre',round(T,1),'tepe',round(float(np.abs(X).max()),2))
