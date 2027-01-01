import json, subprocess, time, urllib.parse
from indir import J
Q = {'Ayı':'bear growl','Fare':'mouse squeak','Timsah':'alligator bellow','Deve':'camel sound','Gergedan':'rhinoceros sound','Goril':'gorilla','Orangutan':'orangutan','Tukan':'toucan','Lemur':'lemur','Lama':'llama alpaca','Mors':'walrus','Penguen':'penguin','Kutup ayısı':'polar bear'}
O = {}
for ad, q in Q.items():
    u = 'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=10&prop=imageinfo&iiprop=url|size|extmetadata&iiextmetadatafilter=LicenseShortName|Artist&gsrsearch='+urllib.parse.quote(q+' filetype:audio')
    j = J(u); L = []
    for p in (j.get('query') or {}).get('pages', {}).values():
        i = p['imageinfo'][0]; m = i.get('extmetadata', {}); L.append(dict(ad=p['title'], url=i['url'], boy=i['size'], lis=m.get('LicenseShortName', {}).get('value', '?'), kim=m.get('Artist', {}).get('value', '')[:160]))
    O[ad] = L; print(ad, [(x['ad'][5:60], x['lis'], x['boy']//1000) for x in L], flush=True); time.sleep(2)
json.dump(O, open('commons.json', 'w'), ensure_ascii=False, indent=0)
