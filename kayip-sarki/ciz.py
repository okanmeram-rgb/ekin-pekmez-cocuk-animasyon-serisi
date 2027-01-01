"""FLUX.2 klein ile resim: python ciz.py isler.json   iş: {ad,istem,g,y,tohum,ornek:[dosya]}"""
import torch, json, sys, time, gc, os
from diffusers import Flux2KleinPipeline
from PIL import Image
torch.set_num_threads(4); I = [j for j in json.load(open(sys.argv[1])) if not os.path.exists(j['ad'])]; A = '/opt/yz/flux'; t = time.time()
M = torch.load('/opt/yz/fluxmetin.pt')
p = Flux2KleinPipeline.from_pretrained(A, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); print('yük', round(time.time()-t), flush=True)
for j in I:
    t = time.time(); im = [Image.open(o).convert('RGB') for o in j.get('ornek', [])]
    r = p(prompt_embeds=M[j.get('m',j['ad'])], image=im or None, width=j.get('g', 1024), height=j.get('y', 576), num_inference_steps=j.get('adim', 4), guidance_scale=1.0, generator=torch.Generator().manual_seed(j.get('tohum', 1))).images[0]
    os.makedirs(os.path.dirname(j['ad']) or '.', exist_ok=True); r.save(j['ad']); print(j['ad'], round(time.time()-t, 1), 'sn', flush=True)
