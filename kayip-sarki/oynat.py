"""Wan2.2-TI2V-5B (FastWan) ile resimden video. python oynat.py isler.json  iş:{ad,resim,istem,g,y,kare,tohum,adim}"""
import sys; sys.path.insert(0,'/opt/yz/tae')
from taehv import TAEHV
import torch,json,sys,time,os,gc,numpy as np,imageio
from diffusers import WanTransformer3DModel,AutoencoderKLWan,UniPCMultistepScheduler,FlowMatchEulerDiscreteScheduler
from PIL import Image,ImageOps
torch.set_num_threads(4); torch.set_grad_enabled(False); W='/opt/yz/wan'; M=torch.load(W+'metin.pt'); t=time.time()
tr=WanTransformer3DModel.from_pretrained(W+'/transformer',torch_dtype=torch.bfloat16); vae=AutoencoderKLWan.from_pretrained(W+'/vae',torch_dtype=torch.bfloat16); print('yük',round(time.time()-t),flush=True)
mu=torch.tensor(vae.config.latents_mean).view(1,-1,1,1,1); sd=torch.tensor(vae.config.latents_std).view(1,-1,1,1,1)
tae=TAEHV('/opt/yz/tae/taew2_2.pth').to(torch.bfloat16); del vae.decoder; gc.collect()
for j in json.load(open(sys.argv[1])):
    if os.path.exists(j['ad']): continue
    g,y,k=j.get('g',832),j.get('y',480),j.get('kare',49); t=time.time(); im=ImageOps.fit(Image.open(j['resim']).convert('RGB'),(g,y),Image.LANCZOS)
    x=torch.from_numpy(np.array(im)).permute(2,0,1)[None,:,None].to(torch.bfloat16)/127.5-1; z0=(vae.encode(x).latent_dist.mode().float()-mu)/sd
    G=torch.Generator().manual_seed(j.get('tohum',1)); L=(k-1)//4+1; z=torch.randn(1,z0.shape[1],L,y//16,g//16,generator=G); S=[1000,757,522] if j.get('adim',3)==3 else [1000,640]; mask=torch.ones(1,1,L,y//16,g//16); mask[:,:,0]=0; e=M[j['istem']].to(torch.bfloat16)
    for i,s in enumerate(S):  # DMD: x0 tahmini + yeniden gürültüleme
        z=(1-mask)*z0+mask*z; ts=(mask[0,0][:,::2,::2]*s).flatten()[None]; v=tr(hidden_states=z.to(torch.bfloat16),timestep=ts,encoder_hidden_states=e,return_dict=False)[0].float(); a=s/1000; x0=z-a*v
        if i+1<len(S): b=S[i+1]/1000; z=(1-b)*x0+b*torch.randn(z.shape,generator=G)
        print(' adım',i,round(time.time()-t),flush=True)
    z=(1-mask)*z0+mask*x0; torch.save(z.half(),j['ad']+'.pt'); o=tae.decode_video(z.transpose(1,2).to(torch.bfloat16),parallel=False,show_progress_bar=False)[0].float().clamp(0,1); o=(o.permute(0,2,3,1)*255).round().byte().numpy()
    imageio.mimwrite(j['ad'],o,fps=24,quality=9,macro_block_size=1); print(j['ad'],o.shape,round(time.time()-t),'sn',flush=True); gc.collect()
