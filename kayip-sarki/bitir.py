"""Klipleri renk eşle + büyüt + parça mp4. python bitir.py kurgu.json FPS  (var olan parçalar atlanır)"""
import sys,json,os,subprocess,time,numpy as np,imageio.v3 as iio,torch; sys.path.insert(0,'/opt/yz'); import renk,buyut; from PIL import Image
K=json.load(open(sys.argv[1])); FPS=sys.argv[2]; torch.set_num_threads(4); m=buyut.yukle('x4v3'); os.makedirs('parca',exist_ok=True)
for c in K:
    for p in c['klipler']:
        o='parca/'+os.path.basename(p['f']); n=round(p['s']*int(FPS))
        if os.path.exists(o): continue
        t=time.time(); k=iio.imread(p['f'])[4:]; r=Image.open(p['resim']); k=renk.uygula(k,renk.egri(k,r))[:n]
        if len(k)<n: k=np.concatenate([k,k[-1:].repeat(n-len(k),0)])
        h=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','_g.mp4'],stdin=subprocess.PIPE)
        for i in range(0,n,2): h.stdin.write(buyut.buyut(m,k[i:i+2],.85).tobytes())
        h.stdin.close(); h.wait(); os.rename('_g.mp4',o); print(o,n,round(time.time()-t),'sn',flush=True)
