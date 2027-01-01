import os; os.environ['HF_HUB_OFFLINE']='1'
import torch,json,sys,time,os,soundfile as sf,warnings; warnings.filterwarnings('ignore')
_l=torch.load; from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
torch.set_num_threads(4); m=C.from_local('/opt/yz/cb','cpu'); son=None
for j in json.load(open(sys.argv[1])):
    if os.path.exists(j['ad']): continue
    t=time.time(); torch.manual_seed(j.get('tohum',1))
    w=m.generate(j['m'],language_id='tr',audio_prompt_path=None if j['k']==son else f"/opt/yz/ref/{j['k']}.wav",exaggeration=j.get('ex',.55),cfg_weight=j.get('cfg',.5),temperature=j.get('sic',.7)); son=j['k']
    sf.write(j['ad'],w.squeeze().numpy(),m.sr); print(j['ad'],round(w.shape[-1]/m.sr,1),'sn ses',round(time.time()-t),'sn',flush=True)
