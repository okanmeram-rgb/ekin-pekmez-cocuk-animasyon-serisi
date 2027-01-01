import json, re
from plan import plan, SES
O, T = plan(); z = lambda t: f'{int(t//60):02d}:{int(t%60):02d}'
m = ['88 Hayvan ve Gerçek Sesleri | Çocuklar İçin Hayvan Sesleri Animasyonu', '', 'Çiftlikten denize, ormandan geceye: 88 hayvan ve gerçek sesleri! Her bölümün sonunda "Bu ses kimin?" oyunu var.', 'Hayvan sesleri gerçek kayıtlardır. Görüntüler animasyondur.', '', '00:00 Merhaba!']
m += [f"{z(o['t'])} {o['ad']}" for o in O if o['tur'] == 'kart']+[f"{z(O[-1]['t'])} Hoşça kalın", '', 'SES KAYNAKLARI (kayıtlar kısaltıldı, gürültüsü azaltıldı ve ses düzeyi ayarlandı)', 'Yalnız numara: inaturalist.org/observations/NUMARA. CC0 yazmayanlar CC BY 4.0.']
LA = {'cc-by': 'CC BY 4.0', 'cc0': 'CC0', 'cc-by-4.0': 'CC BY 4.0'}
for o in O:
    if o['tur'] == 'hayvan': s = SES[o['ad']]; k = re.sub(r'^\(c\)\s*|,\s*(some|no) rights reserved.*$|,\s*uploaded by.*$', '', s['kim']).strip() or 'belirtilmemiş'; k = k.split(',')[0][:34]; q = s['kay'].replace('inaturalist.org/observations/', ''); m.append(f"{o['ad']}: {k} {q}"+(' CC0' if s['lis'] == 'cc0' else ''))
m += ['', 'Lisans: creativecommons.org/licenses/by/4.0', 'Çizimler: Microsoft Fluent Emoji (MIT) üzerine uyarlama. Yazı tipi: Baloo 2 (OFL). Müzik: bu video için üretildi.']
open('YouTube_aciklamasi.txt', 'w').write('\n'.join(m)); print('\n'.join(m[:22])); print(len('\n'.join(m)), 'karakter', {s['lis'] for s in SES.values()})
