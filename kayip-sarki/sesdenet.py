"""Her repliği whisper ile yazıya çevirir, metinle kıyaslar; en iyi denemeyi seçer. Kalanlar için isler_ses2.json yazar."""
import json,glob,os,re,sys,difflib,numpy as np,sherpa_onnx,soundfile as sf; from scipy.signal import resample_poly
d='/tmp/claude-0/s/041373465340/scratchpad/asr/sherpa-onnx-whisper-small'; r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'/small-encoder.onnx',decoder=d+'/small-decoder.onnx',tokens=d+'/small-tokens.txt',num_threads=4,language='tr')
def sade(s): return re.sub(r'[^a-zçğıöşü ]','',s.replace('I','ı').replace('İ','i').lower().replace('â','a')).split()
J=json.load(open('isler_ses.json')); Ö=json.load(open('sespuan.json')) if os.path.exists('sespuan.json') else {}; kalan=[]
for j in J:
    n=j['ad'][4:6]; A=sorted(glob.glob(f'ses/{n}*.wav'))
    for f in A:
        if f in Ö: continue
        x,sr=sf.read(f); s=r.create_stream(); s.accept_waveform(16000,np.pad(resample_poly(x,2,3),(0,8000)).astype('f')); r.decode_stream(s); y=s.result.text; p=difflib.SequenceMatcher(None,' '.join(sade(j['m'])),' '.join(sade(y))).ratio(); sn=len(x)/sr; Ö[f]=[round(p,3),round(len(j['m'])/sn,1),round(sn,1),y]
    if A:
        e=max(A,key=lambda f:Ö[f][0]-(.1 if Ö[f][1]<9 else 0)); v=Ö[e]
        if v[0]<.93 or v[1]<9: kalan.append(dict(j,ad=f'ses/{n}_{len(A)}.wav',tohum=10+len(A))); print(n,v)
json.dump(Ö,open('sespuan.json','w'),ensure_ascii=False); json.dump(kalan,open('isler_ses2.json','w'),ensure_ascii=False); print('denenen',len(Ö),'yeniden',len(kalan))
