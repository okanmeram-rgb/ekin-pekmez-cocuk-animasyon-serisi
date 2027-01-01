"""Yeni anlatıcı: en iyi denemeyi seçer, kırpar; sahne süresini sese uydurur (klip ara kareyle yavaşlatılır)."""
import json,glob,os,sys,re,difflib,subprocess,numpy as np,soundfile as sf,sherpa_onnx; from scipy.signal import resample_poly
Y='/opt/yz/'; sys.argv=['x']; src=open('/home/user/ekin-pekmez-cocuk-animasyon-serisi/kayip-sarki/plan.py').read(); exec(src[src.index('import json'):src.index("P=json.load")]); exec(src[src.index('def kirp'):src.index('V=[]; K=[]')])
d='/tmp/claude-0/s/041373465340/scratchpad/asr/sherpa-onnx-whisper-small'; r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'/small-encoder.onnx',decoder=d+'/small-decoder.onnx',tokens=d+'/small-tokens.txt',num_threads=4,language='tr'); sd=lambda s:' '.join(re.sub(r'[^a-zçğıöşü ]','',s.replace('I','ı').replace('İ','i').lower().replace('â','a')).split())
K=json.load(open(Y+'k_film.json')); os.makedirs(Y+'sesyt',exist_ok=True); t=0; kalan=[]
for c in K:
    if c['kisi']=='anlatici':
        B=[]
        for f in sorted(glob.glob(Y+f"sesy/{c['no']}_*.wav")):
            o=Y+'sesyt/'+os.path.basename(f); u=kirp(f,o); x,sr=sf.read(o); s=r.create_stream(); s.accept_waveform(16000,np.pad(resample_poly(x,2,3),(0,8000)).astype('f')); r.decode_stream(s); p=difflib.SequenceMatcher(None,sd(c['metin']),sd(s.result.text)).ratio(); B.append((round(p-.004*u,3),round(p,2),round(u,1),o,s.result.text))
        p=max(B); c['ses']=p[3]; ek=dict(hepsi=2.3).get(c['dogal'],.45); 
        if c['no']=='36': ek=2.4
        g=c['vb']+p[2]+ek; e=c['s']; c['s']=max(e,min(g,e*1.45)) if c['dogal']!='hepsi' else max(e,g); n=len(c['klipler']); print(c['no'],p[1],p[2],'sahne',round(e,1),'->',round(c['s'],1),'' if p[1]>.94 else p[4])
        if p[1]<.93: kalan.append(c['no'])
        for q in c['klipler']:
            q['e']=q['s']; q['s']=round(c['s']/n*24)/24
            if q['s']>q['e']+.02:
                a=q['f'].replace('/klip/','/klipy/'); os.makedirs(Y+'klipy',exist_ok=True); k=(q['s']+.2)/q['e']
                subprocess.run(['ffmpeg','-y','-v','error','-i',q['f'],'-vf',f"select='gte(n,4)',setpts=(N/24/TB)*{k:.4f},minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",'-c:v','libx264','-crf','8','-pix_fmt','yuv444p',a]); q['f']=a; q['yeni']=1
        c['s']=sum(q['s'] for q in c['klipler'])
    c['t']=round(t,4); t+=c['s']
json.dump(K,open(Y+'k_y.json','w'),ensure_ascii=False); print('film',round(t,1),'yeniden:',kalan)
