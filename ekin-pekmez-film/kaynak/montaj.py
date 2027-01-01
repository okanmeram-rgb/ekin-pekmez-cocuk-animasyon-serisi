"""Kareleri 24 fps, 1920x1080 filme dönüştürür: ara kare, büyütme, ışıma, geçişler, jenerik, ses."""
import os, subprocess, sys
import numpy as np
import glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from film import DUR
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H, FPS = 1920, 1080, 24
def run(*a, **k): return subprocess.run([str(x) for x in a], check=True, **k)
def plan(n, hedef):
    """12 pozu hareket dengelemeyle 24 kareye çıkarır; ışıma, hafif keskinlik ve renk ekler."""
    N = round(DUR[n-1]*12); g = f'{KOK}/kareler/{n:02d}_%03d.png'
    assert all(os.path.exists(g % i) for i in range(N)), f'plan {n} eksik'
    # 1) yavaş geçişler: hareket dengelemeli ara kare  2) hızlı geçişler: kareler_ara içindeki gerçek çizim
    w, h = 960, 540; gercek = {int(os.path.basename(p)[3:6]): p for p in glob.glob(f'{KOK}/kareler_ara/{n:02d}_???.png')}
    oku = subprocess.Popen([*map(str, ('ffmpeg', '-v', 'error', '-framerate', 12, '-i', g, '-vf', f'tpad=stop_mode=clone:stop=3,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=umh:vsbmc=1:scd=none,trim=end_frame={2*N}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'))], stdout=subprocess.PIPE)
    f = (f"[0:v]scale={W}:{H}:flags=lanczos,unsharp=5:5:.45,format=gbrp,split[a][b];[b]scale=480:270,curves=all='0/0 .74/0 .9/.45 1/1',gblur=sigma=9,scale={W}:{H}:flags=bicubic[g];"
         f"[a][g]blend=all_mode=screen:all_opacity=.55,eq=saturation=1.08:contrast=1.02:gamma=1.05,vignette=PI/10,format=yuv420p[o]")
    yaz = subprocess.Popen([*map(str, ('ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', 24, '-i', '-', '-filter_complex', f, '-map', '[o]', '-frames:v', 2*N, '-c:v', 'libx264', '-preset', 'fast', '-crf', 12, '-threads', 1, hedef+'.yarim.mp4'))], stdin=subprocess.PIPE)
    for k in range(2*N):
        b = oku.stdout.read(w*h*3); assert len(b) == w*h*3, f'plan {n} kare {k}'
        if k % 2 == 0: b = np.asarray(Image.open(g % (k//2)).convert('RGB')).tobytes()
        elif k//2 in gercek: b = np.asarray(Image.open(gercek[k//2]).convert('RGB')).tobytes()
        yaz.stdin.write(b)
    yaz.stdin.close(); oku.stdout.close(); oku.wait(); assert yaz.wait() == 0; os.replace(hedef+'.yarim.mp4', hedef)
def yazi(metin, punto, renk, y, alt=None):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); F = f'{KOK}/kaynak/Baloo2.ttf'
    for m, p, r, yy in [(metin, punto, renk, y)]+([(alt, int(punto*.44), (255, 244, 220), y+punto*1.32)] if alt else []):
        f = ImageFont.truetype(F, p); f.set_variation_by_axes([700]); w = d.textlength(m, font=f); d.text(((W-w)/2, yy), m, font=f, fill=(*r, 255), stroke_width=max(2, p//22), stroke_fill=(40, 34, 84, 255))
    return np.asarray(im).astype(np.float32)
def film(cikti, ses, planlar=range(1, 41)):
    os.makedirs(f'{KOK}/ara', exist_ok=True); L = list(planlar)
    with ThreadPoolExecutor(4) as h: list(h.map(lambda n: os.path.exists(f'{KOK}/ara/{n:02d}.mp4') or plan(n, f'{KOK}/ara/{n:02d}.mp4'), L))
    T = sum(round(DUR[n-1]*24) for n in L); gir = ses and ['-i', ses] or []
    o = subprocess.Popen([str(x) for x in ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', FPS, '-i', '-', *gir, '-map', '0:v', *(['-map', '1:a', '-c:a', 'aac', '-b:a', '256k'] if ses else []), '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', 17, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', cikti]], stdin=subprocess.PIPE)
    t1 = yazi('Ekin ve Pekmez', 150, (255, 214, 92), 70, 'Gizemli Işıklı Yıldız'); t2 = yazi('Bir sonraki masalda görüşürüz!', 92, (255, 226, 130), 850); k = 0; kuyruk = None; X = 14  # 14 kare çapraz erime
    for n in L:
        N = round(DUR[n-1]*24); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{KOK}/ara/{n:02d}.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); erit = n in (3, 21, 33, 35)
        for i in range(N):
            a = np.frombuffer(p.stdout.read(W*H*3), np.uint8).reshape(H, W, 3)
            if erit and kuyruk is not None and i < X: q = (i+1)/(X+1); q = q*q*(3-2*q); a = (kuyruk*(1-q)+a*q).astype(np.uint8)
            s = k/24; son = T-k
            for t, al in ((t2 if n == 40 else None, min(1, (i-120)/24)*min(1, max(0, son-20)/16) if n == 40 else 0), (t1 if n == 34 else None, 0)):
                if t is not None and al > 0: m = t[..., 3:]/255*al; a = (a*(1-m)+t[..., :3]*m).astype(np.uint8)
            if n == 1 and TITLE and 14 < i < 104: m = t1[..., 3:]/255*min(1, (i-14)/14, (104-i)/16); a = (a*(1-m)+t1[..., :3]*m).astype(np.uint8)
            if k < 12: a = (a*((k+1)/12)).astype(np.uint8)
            if son <= 24 and len(L) == 40: a = (a*max(0, (son-1)/24)).astype(np.uint8)
            o.stdin.write(a.tobytes()); k += 1
        kuyruk = a; p.stdout.close(); p.wait()
    o.stdin.close(); assert o.wait() == 0; print('kare', k, 'beklenen', T)
TITLE = True
if __name__ == '__main__': film(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None, [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(1, 41))
