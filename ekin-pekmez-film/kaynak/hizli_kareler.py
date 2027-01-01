"""Ara kare yazılımının bozacağı kadar hızlı geçişleri bulur: film.py --ara bunları gerçekten çizer."""
import glob,json,os,sys,numpy as np
from PIL import Image
from multiprocessing import Pool
KOK=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));K=KOK+'/kareler/';ESIK=45
def g(f): return np.asarray(Image.open(f).convert('L').resize((240,136),Image.BOX)).astype(np.float32)
def pair(a,b):
    # genel kamera kayması çıkarıldıktan sonra blok bazında kalan fark
    F=np.fft.fft2(a-a.mean());G=np.fft.fft2(b-b.mean());r=np.abs(np.fft.ifft2(F*np.conj(G)/(np.abs(F*G)+1e-3)));y,x=np.unravel_index(r.argmax(),r.shape)
    y=y-136 if y>68 else y;x=x-240 if x>120 else x
    b2=np.roll(b,(y,x),(0,1)) if abs(x)<12 and abs(y)<12 else b
    d=np.minimum(np.abs(a-b),np.abs(a-b2)).reshape(17,8,30,8).mean((1,3))
    return float(np.sort(d.ravel())[-15:].mean())
def plan(n):
    f=sorted(glob.glob(f'{K}{n:02d}_???.png'));a=[g(x) for x in f];return n,[round(pair(p,q),1) for p,q in zip(a,a[1:])]
with Pool(2) as p: R=dict(p.map(plan,range(1,41)))
L=[[n,i] for n,r in R.items() for i,x in enumerate(r) if x>ESIK]
json.dump(L,open(KOK+'/kaynak/hizli.json','w'));print(len(L),'ara kare')
