"""Karakter kartlarında fazla (soldaki) kuyruğu siler: çokgen içini satır satır arka planla doldurur."""
from PIL import Image,ImageDraw,ImageFilter; import numpy as np
def sil(src,dst,P,X):
    im=Image.open(src).convert('RGB').resize((640,640),Image.LANCZOS); a=np.array(im).astype(float); m=Image.new('L',(640,640)); ImageDraw.Draw(m).polygon(P,fill=255); m=np.array(m.filter(ImageFilter.GaussianBlur(1.6)))[...,None]/255
    b=np.repeat(a[:,X-12:X].mean(1,keepdims=True),640,1); b=np.array(Image.fromarray(b.astype('uint8')).filter(ImageFilter.GaussianBlur(3))); b=b+np.random.default_rng(0).normal(size=b.shape)*.8
    Image.fromarray((a*(1-m)+b*m).clip(0,255).astype('uint8')).save(dst)
sil('kart2/misket13.png','kart/misket.png',[(70,190),(178,195),(182,232),(186,258),(205,284),(232,303),(230,330),(218,360),(208,395),(206,440),(212,495),(150,500),(80,400)],80)
sil('kart/citcit.png','kart/citcit_.png',[(50,70),(250,70),(232,95),(214,130),(205,180),(208,218),(232,232),(226,255),(208,275),(210,305),(232,330),(228,355),(214,385),(222,415),(238,430),(220,455),(204,490),(203,530),(130,530),(50,320)],60)
