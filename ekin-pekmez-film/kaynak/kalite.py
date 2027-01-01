"""Bitmiş filmi ölçer: süre, biçim, donma, siyahlık, parlama, ses düzeyi, Brielle bütünlüğü, temas sayfaları."""
import json, re, subprocess, sys
import numpy as np
from film import DUR
from ses import lufs
def ff(*a, **k): return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *map(str, a)], capture_output=True, **k)
def main(mp4, brielle, kar, out):
    R = {}; p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_streams', '-show_format', '-of', 'json', mp4], capture_output=True, text=True).stdout); v, a = [next(s for s in p['streams'] if s['codec_type'] == t) for t in ('video', 'audio')]
    R['bicim'] = dict(cozunurluk=f"{v['width']}x{v['height']}", fps=v['r_frame_rate'], kare=int(v['nb_read_packets']), video_sn=float(v['duration']), ses_sn=float(a['duration']), ses_baslangic=float(a['start_time']), codec=v['codec_name']+'/'+a['codec_name'])
    r = ff('-v', 'error', '-i', mp4, '-f', 'null', '-', text=True); R['cozme_hatasi'] = r.stderr[:500]
    g = np.frombuffer(ff('-v', 'error', '-i', mp4, '-vf', 'scale=96:54,format=gray', '-f', 'rawvideo', '-').stdout, np.uint8).reshape(-1, 54, 96).astype(float)
    d = np.abs(np.diff(g, axis=0)).mean((1, 2)); L = g.mean((1, 2)); kes = np.cumsum([round(x*24) for x in DUR])[:-1]; ic = np.ones(len(d), bool); ic[[k-1 for k in kes if k-1 < len(d)]] = False
    don, s = 0, 0
    for x in d: s = s+1 if x < .02 else 0; don = max(don, s)
    R['hareket'] = dict(ortalama=round(d.mean(), 3), en_uzun_donma_kare=don, plan_ici_en_buyuk_sicrama=round(d[ic].max(), 2), sicrama_sn=round(int(np.argmax(np.where(ic, d, 0)))/24, 2))
    R['siyah_sn'] = [round(i/24, 2) for i in np.flatnonzero(L < 6)][:60]
    w = np.diff(L); R['parlama'] = max(int((np.abs(w[i:i+24])*ic[i:i+24] > 20).sum()) for i in range(0, len(w), 12))
    R['ses'] = dict(zip(('LUFS', 'tepe_dBTP'), lufs(mp4)))
    o = lambda f, *x: np.frombuffer(ff('-v', 'error', '-i', f, '-vn', *x, '-ar', 16000, '-ac', 1, '-f', 'f32le', '-').stdout, '<f4'); b, m = o(brielle), o(mp4)
    n = len(b); k = np.fft.irfft(np.fft.rfft(m[:n+8000], 2**19)*np.conj(np.fft.rfft(b, 2**19))); i = int(np.argmax(np.abs(k))); i = i-2**19 if i > 2**18 else i; q = m[max(0, i):max(0, i)+n]; R['brielle'] = dict(kayma_ms=round(i/16, 1), korelasyon=round(float(np.corrcoef(b[:len(q)], q)[0, 1]), 3))
    sess = [i for i in range(int(len(m)/16000)) if np.sqrt((m[i*16000:(i+1)*16000]**2).mean()) < 1e-3]; R['sessiz_saniyeler'] = sess
    for j in range(5): ff('-v', 'error', '-y', '-ss', j*54.2, '-t', 54.2, '-i', mp4, '-vf', 'fps=36/54.2,scale=480:-1,tile=6x6', '-frames:v', 1, f'{out}/sayfa_{j+1}.png')
    json.dump(R, open(f'{out}/kalite.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=1))
if __name__ == '__main__': main(*sys.argv[1:5])
