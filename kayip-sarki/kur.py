"""Klipleri film kurgusuna çevirir: python kur.py isler.json kurgu.json"""
import json,sys; sys.path.insert(0,'/home/user/ekin-pekmez-cocuk-animasyon-serisi/kayip-sarki')
from hikaye import C
D={c[0]:c for c in C}; t=0; O=[]
for j in json.load(open(sys.argv[1])):
    n=j['ad'][5:7]; s=j.get('goster',j['kare'])/20; O.append(dict(no=n,t=round(t,3),s=s,ses='/opt/yz/'+j['ses'] if j.get('ses') else '',kisi=D[n][1],dogal=D[n][6],magara='21'<=n<='30',klip='/opt/yz/'+j['ad'],metin=D[n][2])); t+=s
json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False); print('toplam',t)
