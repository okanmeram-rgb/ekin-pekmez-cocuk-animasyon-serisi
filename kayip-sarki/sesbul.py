import sys,json,html,os,subprocess; sys.path.insert(0,'../40-hayvan'); import fs
from concurrent.futures import ThreadPoolExecutor
A={'kus':'forest birds morning','dere':'small stream water','damla':'cave drip','gece':'night crickets calm','su':'water splash walk river','hisirti':'leaves wind rustle','baloncuk':'bubbles pop','miyav':'kitten meow','gulme':'sparkle magic chime'}
R=[fs.ara(k) for k in A.items()]; L=[]
for a,O in R:
    for i,(l,d) in enumerate([x for x in O if x[0]=='CC0'][:4]): L.append(dict(ad=a,dosya=f'/opt/yz/sfx/{a}_{i}.mp3',url=d.get('mp3',''),lis=l,tur=html.unescape(d.get('title','')),kay='https://freesound.org/s/'+d.get('sound-id','')))
with ThreadPoolExecutor(3) as p: list(p.map(lambda c: fs.g(c['url'],c['dosya']),L))
json.dump(L,open('ses_kaynaklari.json','w'),ensure_ascii=False,indent=0)
for c in L: print(c['ad'],c['dosya'][-5],c['tur'][:50],os.path.exists(c['dosya']) and os.path.getsize(c['dosya']))
