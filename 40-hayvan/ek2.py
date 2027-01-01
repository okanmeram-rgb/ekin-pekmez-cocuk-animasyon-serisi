import json, subprocess, time, urllib.parse, re, sys
def q(s):
    u = 'https://commons.wikimedia.org/w/api.php?action=query&format=json&maxlag=5&generator=search&gsrnamespace=6&gsrlimit=30&prop=imageinfo&iiprop=url|size|extmetadata&iiextmetadatafilter=LicenseShortName|Artist&gsrsearch='+urllib.parse.quote('filetype:audio '+s)
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-m', '15', '-A', 'kids-video/1.0 (generic audio search)', u], capture_output=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(5)
    print('sınır', s); return {}
O = []
for a, s in [('donkey', 'donkey'), ('zebra', 'zebra'), ('elephant', 'elephant'), ('bear', 'bear growl'), ('horse', 'horse neigh'), ('donkey', 'Esel'), ('dolphin', 'dolphin')]:
    for p in (q(s).get('query') or {}).get('pages', {}).values():
        i = p['imageinfo'][0]; m = i.get('extmetadata', {}); l = m.get('LicenseShortName', {}).get('value', '?'); t = p['title'][5:]
        if re.match(r'LL-Q|[A-Z][a-z](-[a-z]+)?-', t): continue
        O.append(dict(h=a, url=i['url'], lis=l, kim=re.sub('<.*?>', '', m.get('Artist', {}).get('value', ''))[:80], kay='commons.wikimedia.org/wiki/'+p['title'].replace(' ', '_'), tur=t)); print(a, '|', t[:75], '|', l, i['size']//1000, flush=True)
    time.sleep(1.5)
json.dump(O, open('adaylar3.json', 'w'), ensure_ascii=False, indent=0)
