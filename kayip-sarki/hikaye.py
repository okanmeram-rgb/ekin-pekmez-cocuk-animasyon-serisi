"""Ekin ve Sihirli Ormanın Kayıp Şarkısı: çekim planı. Her çekim: no, kişi, replik, karakterler, resim, hareket, doğal ses."""
import json
K = {
 'ekin': 'small brave orange and white tabby kitten with white muzzle and chest, big green eyes, pink nose, turquoise knitted scarf, one single tail',
 'pofuduk': 'small fluffy lavender-grey bunny with very long ears pink inside, white belly, big violet eyes, soft closed-lip muzzle with no fangs, tiny round cotton-ball tail, tiny yellow bow tie',
 'misket': 'small mischievous orange-red fox cub with pointed snout, dark brown paws and dark ear tips, white-tipped bushy tail, amber eyes, green leaf-shaped bandana around neck',
 'bobo': 'huge chubby gentle brown bear with cream belly and muzzle, small round ears, kind brown eyes, rosy cheeks, one little red flower behind his ear',
 'baykus': 'old round owl with grey-brown feathers, bushy white eyebrows, big golden eyes, small round golden glasses, purple vest',
 'citcit': 'tiny red squirrel with a giant fluffy curled tail, cream belly, bright black eyes, wearing an acorn cap as a hat, holding an acorn',
 'zipzip': 'small bright green frog with very wide mouth, big round yellow eyes, pale yellow belly, tiny blue bow tie',
}
AD = dict(ekin='the kitten', pofuduk='the bunny', misket='the fox cub', bobo='the bear', baykus='the owl', citcit='the squirrel', zipzip='the frog')
STIL = 'High quality 3D animated family movie still, adorable characters with detailed soft fur and big expressive eyes, cinematic lighting, shallow depth of field, rich vibrant colours, magical storybook mood, no text.'
BOS = 'High quality 3D animated family movie background, cinematic lighting, rich vibrant colours, magical storybook mood, highly detailed, no text.'
GUN = 'enchanted forest with giant mossy trees, ferns, colourful flowers, red mushrooms, golden sun rays'
SIS = 'quiet enchanted forest with giant mossy trees, ferns and flowers in soft pale blue morning mist'
MAG = 'sparkling magical crystal cave glowing turquoise and violet'
C = [  # no, kişi, replik, [karakter], resim, hareket, doğal ses
 ('01','anlatici','Bir varmış, bir yokmuş. Uzak mı uzak, yeşil mi yeşil, sihirli bir orman varmış.',[],f'Wide establishing view of an {GUN}, sparkling waterfall and turquoise pond at sunrise, colourful birds on branches, butterflies','The waterfall flows, butterflies and birds fly, leaves sway, slow camera push in.','kus dere'),
 ('02','anlatici','Bu ormanda Ekin adında, minik ama çok cesur bir kedi yaşarmış.',['ekin'],'sleeps curled up peacefully in a cosy round bed of green moss inside a hollow tree, warm morning light, flowers','The sleeping kitten breathes softly, opens its eyes, yawns and stretches.','kus'),
 ('03','anlatici','Her sabah, ormanın şarkısıyla uyanırmış. Ama o sabah bir tuhaflık varmış.',['ekin'],f'stands at the round door of a hollow tree house, listening with a puzzled face, {SIS}','The kitten listens, turns its head left and right, ears twitch, blinks, puzzled.',''),
 ('04','ekin','Aa! Kuşlar nerede? Neden hiç ses yok?',['ekin'],f'tight close-up portrait of face and shoulders only, tail hidden behind its body, surprised face with open mouth, looking up, {SIS}','The kitten talks with a surprised face, mouth opening and closing, looks around, blinks.',''),
 ('05','anlatici','Kuşlar gagalarını açmış, ama ses çıkmamış.',[],f'Two tiny round colourful birds on a mossy branch with beaks wide open singing, confused funny faces, {SIS}','The birds open and close their beaks, look at each other confused, flap their wings.',''),
 ('06','anlatici','Dere akmış, ama şırıldamamış. Rüzgâr esmiş, ama yapraklar hışırdamamış.',[],f'A clear stream flowing over round stones, leaves blowing in the wind, {SIS}','The stream flows, leaves fly in the wind, branches sway, camera glides slowly.',''),
 ('07','ekin','Ormanın şarkısı kaybolmuş! Onu ben bulacağım. Söz!',['ekin'],f'medium shot, brave determined smile, one paw on its chest, scarf fluttering, {GUN}','The kitten talks bravely, nods with determination, its scarf flutters.',''),
 ('08','pofuduk','Ekin! Zıplıyorum, zıplıyorum, ama hiç pat pat etmiyor!',['pofuduk'],f'jumping in the air above a flower meadow with worried funny face, mouth open, {GUN}','The bunny hops up and down, ears flopping, talking excitedly.',''),
 ('09','ekin','Benimle gelir misin?',['ekin','pofuduk'],f'stand face to face on a forest path, the kitten reaches out a paw, both smiling, {GUN}','The kitten talks to the bunny and holds out its paw, the bunny listens and nods.',''),
 ('10','pofuduk','Tabii ki gelirim! Hem de en önden gelirim!',['pofuduk'],f'close-up, very excited happy face with arms up, {GUN}','The bunny talks excitedly, bounces, ears flop, big smile.',''),
 ('11','ekin','Misket! Yoksa şarkıyı sen mi sakladın?',['ekin','misket'],f'the fox cub peeks out from behind a giant red mushroom with a cheeky grin, the kitten stands in front of it with paws on hips, {GUN}','The kitten talks to the fox cub, the fox cub grins and peeks out.',''),
 ('12','misket','Ben mi? Vallahi ben değilim! Ben sadece dünkü kurabiyeleri sakladım.',['misket'],f'medium close-up, innocent funny face with paws raised, cookies lying behind it beside a mushroom, {GUN}','The fox cub talks, shakes its head innocently, shrugs with its paws, tail wags.',''),
 ('13','zipzip','Vırak demek istedim, ağzımdan baloncuk çıktı!',['zipzip'],f'sits on a big lily pad in a blue forest pond, mouth wide open, soap bubbles floating out, water lilies, {GUN}','The frog talks with its big mouth, bubbles float out, it looks surprised, water ripples.',''),
 ('14','anlatici','Hepsi kahkahalarla gülmüş. Ama gülüşlerinin bile sesi yokmuş.',['ekin','pofuduk','misket'],f'all three laugh together with open mouths and closed eyes, holding their bellies, {GUN}','All three friends laugh hard, shaking, holding their bellies.',''),
 ('15','citcit','Durun durun, anlatacağım! Gece mavi bir ışık gördüm. Baykuş Dede’nin ağacına doğru uçtu!',['citcit'],f'stands on a mossy branch gesturing with one arm, talking, acorns around, {GUN}','The squirrel talks very fast, waves its arm, tail twitches.',''),
 ('16','baykus','Hımm. Ormanın şarkısı, Gümüş Mağara’daki kristalde yaşar. Galiba kristal uyuyakaldı.',['baykus'],'sits on a thick branch in a cosy ancient tree library full of old books and warm lanterns','The owl talks wisely, blinks slowly, raises one wing, lanterns flicker.',''),
 ('17','baykus','Onu tek kişi uyandıramaz. Sakın unutmayın! Ben az önce ne diyordum? Unuttum.',['baykus'],'close-up, funny confused face, glasses slipping down its beak, one eyebrow raised, warm lanterns and books behind','The owl talks, glasses slip, blinks confused, tilts its head.',''),
 ('18','anlatici','Gümüş Mağara, derenin karşısındaymış. Ama köprü kırılmış.',['ekin','pofuduk'],f'seen from behind, stand at the edge of a rushing river looking at a broken little wooden bridge, {GUN}','The river rushes, the kitten and the bunny look at the broken bridge, ears move.',''),
 ('19','bobo','Üzülmeyin, küçük dostlarım. Köprünüz ben olurum.',['bobo'],f'medium shot, warm kind smile, one big paw on his chest, river behind, {GUN}','The bear talks gently, smiles, nods slowly, blinks.',''),
 ('20','anlatici','Bobo, Ekin’i başının üstüne almış. Adım adım, herkesi karşıya geçirmiş.',['bobo','ekin'],f'the huge bear walks through a splashing river, the tiny kitten sits on top of his head, happy, {GUN}','The bear walks through the river, water splashes, the kitten holds on to his head.','su'),
 ('21','pofuduk','Ekin, burası biraz karanlık. Korkuyorum.',['ekin','pofuduk'],'walk close together holding paws into a dark cave with blue glowing crystals, slightly scared faces','The bunny talks nervously, both look around and step forward, crystals glow.','damla'),
 ('22','ekin','Ben de korkuyorum. Ama yan yanayız!',['ekin','pofuduk'],'the kitten hugs the bunny, tender brave smile, blue glowing crystal cave','The kitten talks softly to the bunny and hugs it, both smile.','damla'),
 ('23','anlatici','İşte oradaymış! Koca kristal, mışıl mışıl uyuyormuş.',['ekin'],f'small, seen from behind, looks up at one giant dim blue crystal shaped like a closed flower bud, {MAG}','The giant crystal glows faintly and dims like breathing, sparkles float, the kitten looks up.','damla'),
 ('24','ekin','Uyan lütfen! Miyav!',['ekin'],f'close-up, calling out with open mouth and paws around its mouth, {MAG}','The kitten calls out loudly, mouth opening wide, ears move.','kedi'),
 ('25','anlatici','Kristal azıcık parlamış, sonra yine sönmüş.',[],f'One giant blue crystal shaped like a closed flower bud, a small warm light inside, {MAG}','The crystal lights up brightly, then slowly dims again, sparkles float.','damla'),
 ('26','ekin','Buldum! Tek ses yetmiyor. Hep birlikte söylemeliyiz!',['ekin'],f'close-up, sudden idea, shining eyes, one paw raised, big smile, {MAG}','The kitten talks excitedly, raises its paw, eyes shining.',''),
 ('27','misket','Önce ben! Hav hav! Ay, yani tilki gibi!',['misket'],f'sings joyfully with head up and mouth open, tail up, colourful light beams, {MAG}','The fox cub sings with its mouth open, sways, tail wags, lights pulse.','tilki'),
 ('28','zipzip','Vırak! Aaa! Vırak geri geldi!',['zipzip'],f'jumps with joy on a shiny rock, mouth wide open, rainbow light, {MAG}','The frog jumps with joy and talks with its big mouth, lights pulse.','kurbaga'),
 ('29','bobo','Şimdi sıra bende. Kulaklarınızı tutun!',['bobo'],f'sings with both arms wide open, warm golden light, {MAG}','The bear talks and sings with open arms, sways left and right.','ayi'),
 ('30','anlatici','Bütün sesler birleşince, kristal kocaman bir çiçek gibi açılmış!',['ekin','pofuduk','misket'],'dance and sing together in front of a giant open crystal flower shining with rainbow light, sparkles everywhere, magical cave','The friends dance and sing joyfully, the crystal flower shines, sparkles fly.','hepsi'),
 ('31','anlatici','Kuşlar ötmüş, dere şırıldamış, yapraklar hışırdamış.',[],f'{GUN}, rainbow above a big waterfall, many colourful birds flying, golden ribbons of magical light between the trees','Golden ribbons of light flow between the trees, birds fly, the waterfall flows.','kus dere'),
 ('32','anlatici','Ormanın şarkısı geri dönmüş!',['ekin','bobo'],f'the kitten jumps with joy in front of the huge laughing bear, petals flying, {GUN}','The kitten jumps and cheers, the bear laughs and claps, petals fly.','kus'),
 ('33','baykus','Gördün mü Ekin? Şarkı hiç kaybolmamıştı. O, sizin içinizdeydi.',['baykus','ekin'],'sit side by side on a thick branch at golden sunset, the owl puts one wing around the kitten, tender moment, forest below','The owl talks warmly to the kitten, the kitten looks at him and smiles.','kus'),
 ('34','ekin','Demek ki, birlikteyken şarkı biziz!',['ekin'],'close-up, happy touched smile, sparkling eyes, golden sunset forest behind','The kitten talks happily, smiles, blinks, tilts its head.','kus'),
 ('35','anlatici','O günden sonra, orman hiç susmamış. Çünkü en güzel şarkı, dostlar birlikte olunca duyulurmuş.',['bobo','ekin'],'the kitten sleeps cuddled in the arms of the sitting huge bear under a starry night sky, moon, fireflies, peaceful forest','The bear gently hugs the sleeping kitten, both breathe softly, fireflies drift, stars twinkle.','gece'),
 ('36','anlatici','İyi geceler, küçük dostlar.',[],'Magical night forest with turquoise glowing waterfall, purple flowers, fireflies, big moon and stars','The waterfall flows, fireflies drift, stars twinkle, camera slowly rises.','gece'),
]
EX = dict(anlatici=.5, ekin=.7, pofuduk=.75, misket=.75, bobo=.5, baykus=.55, citcit=.7, zipzip=.7)
def resim_istemi(c):
    _,_,_,kim,res,_,_=c
    if c[0]=='05': return f'{res}. {STIL}'
    if not kim: return f'{res}. Landscape only, empty of characters. {BOS}'
    b=' '.join(f'{AD[k].capitalize()} from image {i+1} is a {K[k]}.' for i,k in enumerate(kim))
    o=' and '.join([', '.join(AD[k] for k in kim[:-1]),AD[kim[-1]]]) if len(kim)>1 else AD[kim[0]]
    return f'{b} New scene: {o}, {res}. Keep the exact same character design. {STIL}'
KISA=dict(ekin='The kitten always wears its turquoise knitted scarf.',pofuduk='The lavender bunny wears a yellow bow tie.',misket='The fox cub wears a green bandana.',bobo='The big bear has a red flower at his ear.',baykus='The owl wears golden glasses and a purple vest.',citcit='The squirrel wears a brown cap.',zipzip='The green frog wears a blue bow tie.')
def hareket_istemi(c):
    return f"High quality 3D animated family movie. {c[5]} {' '.join(KISA[k] for k in c[3])} {'Big friendly open eyes, smooth gentle natural character animation, the characters and scenery stay the same' if c[3] else 'Smooth gentle natural motion'}, soft natural light and colours."
if __name__=='__main__':
    Y='/opt/yz/'
    kart=[dict(ad=f'kart/{k}.png',istem=f'Character design portrait: full body of one single {v}, standing upright facing the camera, friendly smile, plain soft light grey studio background. {STIL}',g=640,y=640,tohum=5) for k,v in K.items()]
    json.dump(kart+[dict(ad=f'resim/{c[0]}.png',istem=resim_istemi(c),g=832,y=480,tohum=int(c[0]),ornek=[f'kart/{k}.png' for k in c[3]]) for c in C],open(Y+'isler_resim.json','w'))
    json.dump({c[0]:hareket_istemi(c) for c in C},open(Y+'wanistem.json','w'))
    json.dump(sorted([dict(ad=f'ses/{c[0]}.wav',k=c[1],m=c[2],ex=EX[c[1]]) for c in C],key=lambda j:j['k']),open(Y+'isler_ses.json','w')); print(len(C),sum(len(c[2]) for c in C))
