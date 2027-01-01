"""Son dosya denetimi: kimlik, siyah/donuk kare, ses düzeyi, her hayvanın son karışımda tanınması. python3 denetle.py VİDEO PARÇA(0-3)"""
import sys, subprocess, numpy as np, re
V, k = sys.argv[1], int(sys.argv[2]); R = lambda c: (lambda p: p.stdout+p.stderr)(subprocess.run(c, shell=True, capture_output=True, text=True))
if k == 0:
    print(R(f'ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,pix_fmt,channels -show_entries format=duration,size,bit_rate -of default=nw=1 "{V}"'))
    print('\n'.join(q for q in R(f'ffmpeg -hide_banner -nostats -i "{V}" -vn -af ebur128=peak=true:framelog=quiet -f null -').split('\n')[-14:] if re.search('I:|Peak:|LRA:', q)))
elif k == 1: print('SİYAH/DONUK:', re.findall(r'black_start\S+ \S+|freeze_start: \S+|freeze_duration: \S+|[Ee]rror.*', R(f'ffmpeg -hide_banner -nostats -i "{V}" -an -vf "scale=480:-2,blackdetect=d=0.2:pix_th=0.08,freezedetect=n=0.0003:d=0.5" -f null -')))
else:
    from etiketle import tani, KOTU; from plan import plan, SB; from sestemiz import oku; from scipy.signal import resample_poly
    for o in [o for o in plan()[0] if o['tur'] == 'hayvan'][k-2::2]:
        r = tani(resample_poly(oku(V, o['t']+SB, 2.8), 1, 3).astype(np.float32)); print(f"{o['no']:02d} {o['en']:<10}", 'konuşma %.2f' % max(v for a, v in r.items() if 'peech' in a), [f'{a[:24]} {v:.2f}' for a, v in sorted(r.items(), key=lambda t: -t[1])[:4]])
