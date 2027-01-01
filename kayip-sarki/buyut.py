"""Real-ESRGAN compact (BSD-3) ile 832x480 -> 1920x1080"""
import torch,torch.nn as nn,torch.nn.functional as F,numpy as np
class Ag(nn.Module):
    def __init__(s,n):
        super().__init__(); L=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
        for _ in range(n): L+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
        s.body=nn.ModuleList(L+[nn.Conv2d(64,48,3,1,1)]); s.up=nn.PixelShuffle(4)
    def forward(s,x):
        y=x
        for l in s.body: y=l(y)
        return s.up(y)+F.interpolate(x,scale_factor=4,mode='nearest')
def yukle(ad='anime'):
    m=Ag(16 if ad=='anime' else 32); m.load_state_dict(torch.load(f'/opt/yz/d/{ad}.pth',map_location='cpu')['params' if ad=='anime' else 'params']); return m.eval().to(torch.bfloat16).to(memory_format=torch.channels_last)
@torch.inference_mode()
def buyut(m,k,karis=1.):
    x=torch.from_numpy(k.copy()).permute(0,3,1,2).float().div(255); u=F.interpolate(x,size=(1108,1920),mode='bicubic',antialias=True)
    y=F.interpolate(m(x.to(torch.bfloat16).to(memory_format=torch.channels_last)).float(),size=(1108,1920),mode='area'); y=y*karis+u*(1-karis); return (y[:,:,14:1094].clamp(0,1)*255).round().byte().permute(0,2,3,1).numpy()
if __name__=='__main__':
    import time,imageio.v3 as iio; from PIL import Image
    k=iio.imread('/opt/yz/klip/02.mp4')[60:61]; O=[np.array(Image.fromarray(k[0]).resize((1920,1108),3))[300:860,500:1140]]
    for a in('anime','x4v3'):
        m=yukle(a); buyut(m,k); t=time.time(); y=buyut(m,k); print(a,round(time.time()-t,2)); O.append(y[0][286:846,500:1140])
    Image.fromarray(np.hstack(O)).save('/opt/yz/d/bt.jpg')
