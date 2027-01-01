import wave
from piper import PiperVoice
import subprocess,sys
B=sys.argv[1]; T='Merhaba çocuklar! Bugün ormanda çok güzel bir gün. Güneş ağaçların arasından gülümsüyor, çiçekler sabah rüzgârıyla sallanıyor. Hadi gelin, birlikte kocaman bir maceraya çıkalım. Hazır mısınız?'
W={}
for n in('dfki','fahrettin','fettah'):
    v=PiperVoice.load(f'{B}/vits-piper-tr_TR-{n}-medium/tr_TR-{n}-medium.onnx')
    with wave.open(f'ref/_{n}.wav','wb') as f: v.synthesize_wav(T,f)
    W[n]=v.config.sample_rate
for k,n,p in[('anlatici','fettah',1.06),('ekin','fettah',1.5),('pofuduk','fettah',1.72),('misket','fettah',1.34),('bobo','fahrettin',.82),('baykus','dfki',1.0),('citcit','fettah',1.9),('zipzip','dfki',1.7)]:
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'ref/_{n}.wav','-af',f'asetrate={int(W[n]*p)},aresample=24000,atempo={1/p**.8:.3f}',f'ref/{k}.wav'])
