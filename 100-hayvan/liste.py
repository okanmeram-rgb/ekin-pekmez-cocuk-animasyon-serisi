"""100 hayvan: bölüm, ad, bilimsel ad, çizim, kayıt (i=iNaturalist gözlemi, z=Zenodo, f=figshare; boşsa aranır)."""
B = {}
def b(k, ad, t): B[k] = (ad, [tuple(x.strip() for x in l.split('|')) for l in t.strip().split('\n')])
b('ciftlik', 'Çiftlik', '''İnek|Bos taurus|cow|i364182468
Koyun|Ovis aries|ewe|
Keçi|Capra hircus|goat|
At|Equus caballus|horse|
Eşek|Equus asinus|donkey|
Domuz|Sus domesticus|pig|
Horoz|Gallus gallus|rooster|
Tavuk|Gallus gallus|chicken|
Civciv|Gallus gallus|baby-chick|z6655837
Ördek|Anas platyrhynchos|duck:beyaz|i143790162
Kaz|Anser anser|goose:gri|
Hindi|Meleagris gallopavo|turkey|i268833566''')
b('orman', 'Orman', '''Ayı|Ursus arctos|bear|
Kurt|Canis lupus|wolf|
Tilki|Vulpes vulpes|fox|i374451863
Geyik|Cervus elaphus|deer|i138361274
Sincap|Sciurus vulgaris|chipmunk:kizil|i313495387
Rakun|Procyon lotor|raccoon|i43169951
Yaban domuzu|Sus scrofa|boar|i421194802
Vaşak|Lynx lynx|leopard:vasak|i70611896
Oklu kirpi|Erethizon dorsatum|hedgehog:oklu|i10674531
Ağaçkakan|Picoides|bird:agackakan|i109054490
Guguk kuşu|Cuculus canorus|bird:guguk|''')
b('bahce', 'Bahçe', '''Köpek|Canis familiaris|dog|
Kedi|Felis catus|cat|
Serçe|Passer domesticus|bird:serce|i294598634
Karga|Corvus|bird:karga|i407135551
Saksağan|Pica pica|bird:saksagan|i112972294
Sığırcık|Sturnus vulgaris|bird:sigircik|i269169812
Mavi alakarga|Cyanocitta cristata|bird:alakarga|i403279990
Sinek kuşu|Trochilidae|bird:sinekkusu|i268016114
Bal arısı|Apis mellifera|honeybee|i199373584
Çekirge|Orthoptera|cricket|i232314606
Güvercin|Columba livia|bird:guvercin|
Fare|Mus musculus|mouse|''')
b('gol', 'Göl', '''Kurbağa|Pelophylax|frog|i165352099
Kara kurbağası|Bufonidae|frog:kara|i153947064
Yeşilbaş ördek|Anas platyrhynchos|duck|i185026410
Turna|Grus|flamingo:turna|i391288481
Leylek|Ciconia ciconia|flamingo:leylek|
Yalıçapkını|Alcedinidae|bird:yalicapkini|i64785851
Flamingo|Phoenicopterus|flamingo|i397710350
Kunduz|Castor|beaver|i102896015
Su samuru|Lutrinae|otter|i334674995
Manda|Bubalus bubalis|water-buffalo|i249871642
Su aygırı|Hippopotamus amphibius|hippopotamus|i47189274
Kuğu|Cygnus|swan|n1329989
Timsah|Crocodylia|crocodile|''')
b('savana', 'Savana ve çöl', '''Aslan|Panthera leo|lion|
Fil|Loxodonta|elephant|f17070701
Zürafa|Giraffa|giraffe|f5771502
Zebra|Equus quagga|zebra|
Sırtlan|Crocuta crocuta|leopard:sirtlan|i414855903
Antilop|Aepyceros melampus|deer:antilop|i391056098
Babun|Papio|monkey:babun|i337826872
Çita|Acinonyx jubatus|leopard:cita|f3915636
Mirket|Suricata suricatta|otter:mirket|z7831997
Deve|Camelus dromedarius|camel|
Gergedan|Rhinocerotidae|rhinoceros|
Akbaba|Gyps|eagle:akbaba|z20928812
Leopar|Panthera pardus|leopard|''')
b('tropik', 'Sık ormanlar', '''Kaplan|Panthera tigris|tiger|f4738078
Şempanze|Pan troglodytes|monkey-face|
Goril|Gorilla|gorilla|
Orangutan|Pongo|orangutan|
Gibon|Hylobatidae|monkey:gibon|i268522943
Uluyan maymun|Alouatta|monkey:uluyan|i21203517
Papağan|Psittacidae|parrot|i257717037
Tavus kuşu|Pavo cristatus|peacock|i326637676
Kukabura|Dacelo novaeguineae|bird:kukabura|i66284585
Tukan|Ramphastidae|bird:tukan|
Panda|Ailuropoda melanoleuca|panda|f11226710
Kızıl panda|Ailurus fulgens|raccoon:kizil|f3145855
Koala|Phascolarctos cinereus|koala|f136520
Tembel hayvan|Bradypus|sloth|
Lemur|Lemuridae|raccoon:lemur|''')
b('dag', 'Dağ', '''Dağ keçisi|Capra ibex|goat:dag|i229027580
Dağ sıçanı|Marmota|beaver:marmot|i297856977
Pika|Ochotona|hamster:pika|i194318054
Kartal|Haliaeetus leucocephalus|eagle|i132349138
Mus geyiği|Alces alces|moose|i242675165
Puma|Puma concolor|leopard:puma|
Lama|Lama glama|llama|
Bizon|Bison bison|bison|''')
b('deniz', 'Deniz ve buz', '''Balina|Megaptera novaeangliae|whale|
Yunus|Tursiops truncatus|dolphin|
Katil balina|Orcinus orca|dolphin:orka|
Deniz gergedanı|Monodon monoceros|whale:nargil|f16526918
Fok|Phocidae|seal|i130967429
Deniz aslanı|Zalophus|seal:aslan|i145868221
Mors|Odobenus rosmarus|seal:mors|
Penguen|Spheniscidae|penguin|
Deniz papağanı|Fratercula arctica|penguin:papagan|i167903634
Martı|Laridae|bird:marti|i406608215
Kutup ayısı|Ursus maritimus|polar-bear|''')
b('gece', 'Gece', '''Baykuş|Strix|owl|i338259278
Peçeli baykuş|Tyto|owl:peceli|i79285224
Bülbül|Luscinia|bird:bulbul|i378367077
Cırcır böceği|Gryllidae|cricket:kahve|i363115396
Kır kurdu|Canis latrans|wolf:kir|i212919176
Yarasa|Chiroptera|bat|
Kirpi|Erinaceus|hedgehog|''')
H = [(k, *h) for k, (_, L) in B.items() for h in L]
if __name__ == '__main__': print(len(H), {k: len(v[1]) for k, v in B.items()}, 'kaynaksız', sum(not h[4] for h in H))
