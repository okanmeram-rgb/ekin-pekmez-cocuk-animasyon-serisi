"""Klibin rengini/kontrastını çizilen ana resme eşler (sabit dönüşüm, titreme yapmaz) ve 1920x1080 ham kare verir."""
import numpy as np,imageio.v3 as iio
from PIL import Image
def egri(klip,resim):
    a=klip[4:20].reshape(-1,3).astype(float); b=np.array(resim.convert('RGB').resize((832,480),Image.LANCZOS)).reshape(-1,3).astype(float); q=np.linspace(0,100,33); L=[]
    for c in range(3):
        x,y=np.percentile(a[:,c],q),np.percentile(b[:,c],q); x=x+np.arange(33)*1e-3; t=np.interp(np.arange(256),x,y); i=np.arange(256); t=.9*t+.1*i; t=np.convolve(np.pad(t,10,mode='reflect',reflect_type='odd'),np.ones(21)/21,'valid'); L.append(np.maximum.accumulate(t))
    return np.stack(L,1).clip(0,255)
def uygula(k,L): return np.stack([L[k[...,c],c] for c in range(3)],-1).round().astype('uint8')
