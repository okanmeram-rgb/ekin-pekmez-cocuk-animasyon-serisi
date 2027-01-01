"""İçerik listesi ve ses künyeleri -> ICERIK_LISTESI.md, ACIKLAMA.txt, sesler klasörüne m4a kopya"""
import glob, os, re, subprocess
from plan import plan, L
from sec40 import SEC, kunye
K = kunye(); O, T = plan(); TR = 'Aslan Kaplan Fil Zürafa Maymun Zebra Ayı Panda Kurt Tilki Tavşan Sincap Kirpi Geyik At İnek Koyun Keçi Domuz Eşek Köpek Kedi Tavuk Horoz Ördek Kaz Hindi Papağan Baykuş Kartal Penguen Flamingo Kurbağa Yılan Timsah Yunus Balina Köpekbalığı Arı Kelebek'.split()
def kisa(c):
    k = re.sub(r'^\(c\) ', '', c.get('kim') or ''); k = re.sub(r', (some|no) rights reserved.*|no rights reserved', '', k).strip(); l = c['lis']
    l = 'CC0' if 'zero' in l or l.lower() in ('cc0', 'cc-0') else 'CC BY '+l.split('/')[-1] if 'licenses/by' in l else ('CC BY' if 'freesound' in c['kay'] else 'CC BY 4.0') if l.lower() in ('cc-by', 'cc by') else l; return k or 'anonymous', l
m = ['# 40 Amazing Animal Sounds – içerik listesi', '', '| # | Süre | Ekrandaki ad | Türkçe | Ses kaydı | Lisans |', '|---|---|---|---|---|---|']; A = []
for o in O:
    if o['tur'] != 'hayvan': continue
    d = SEC[o['ad']][0][0][0]; c = K.get(d) or {'kim': 'L. Chaparro Elias et al. (EMBIMOS, ICM-CSIC)', 'lis': 'CC BY 4.0', 'kay': 'zenodo.org/records/15657432'}; k, l = kisa(c); z = f"{int(o['t'])//60}:{int(o['t'])%60:02d}"; kay = re.sub('^https?://(www.)?', '', c['kay']).rstrip('/'); m.append(f"| {o['no']} | {z} | {o['en']} | {TR[o['no']-1]} | {k} – {kay} | {l} |"); A.append((z, o['en'].title(), k, l, kay))
open('ICERIK_LISTESI.md', 'w').write('\n'.join(m)+'\n')
B = ['40 Amazing Animal Sounds – 3D animation for kids with REAL animal recordings!', '', 'Sharks and butterflies are quiet animals, so you hear real ocean waves and a real garden there.', '', '0:00 Intro']+[f'{z} {e}' for z, e, *_ in A]+[f"{int(O[-1]['t'])//60}:{int(O[-1]['t'])%60:02d} Bye-bye", '', 'Sound credits (trimmed, cleaned and level-adjusted):']+[f'{e}: {k}, {l}, {re.sub("^www.", "", s)}' for z, e, k, l, s in A]+['', 'Emoji: Fluent Emoji (MIT). Font: Baloo 2 (OFL). Characters, animation and music: original.']
t = '\n'.join(B); open('ACIKLAMA.txt', 'w').write(t); print(len(t)); os.makedirs('ses_dosyalari', exist_ok=True)
for f in sorted(glob.glob('sesler/*.wav')): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-c:a', 'aac', '-b:a', '192k', 'ses_dosyalari/'+os.path.basename(f)[:-4]+'.m4a'])
