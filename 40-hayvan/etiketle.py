"""Her adayın en belirgin pencerelerini AudioSet modeliyle (CED, 527 sınıf) tartar; konuşma/müzik/motor duyulanı eler."""
import glob, json, os, subprocess, sys
import numpy as np
from multiprocessing import Pool
import sherpa_onnx
D = os.environ['CED']; SR = 16000; W = 3.0
H = {'lion': 'Roaring cats (lions, tigers)|Roar|Growling', 'tiger': 'Roaring cats (lions, tigers)|Roar|Growling', 'elephant': 'Roar|Wild animals|Trumpet|Animal|Moo', 'giraffe': 'Animal|Wild animals|Moo|Hum', 'monkey': 'Wild animals|Animal|Whimper (dog)|Screaming', 'zebra': 'Animal|Wild animals|Bark|Horse|Neigh, whinny', 'bear': 'Growling|Roar|Roaring cats (lions, tigers)|Animal', 'panda': 'Animal|Goat|Bleat|Sheep|Growling', 'wolf': 'Howl|Canidae, dogs, wolves', 'fox': 'Canidae, dogs, wolves|Bark|Yip|Wild animals|Animal', 'rabbit': 'Animal|Squeak|Mouse|Rodents, rats, mice|Growling', 'squirrel': 'Rodents, rats, mice|Mouse|Animal|Chirp, tweet|Squeak|Wild animals', 'hedgehog': 'Animal|Rodents, rats, mice|Snort|Pig|Growling', 'deer': 'Roar|Animal|Wild animals|Moo|Growling', 'horse': 'Neigh, whinny|Horse', 'cow': 'Moo|Cattle, bovinae', 'sheep': 'Bleat|Sheep', 'goat': 'Bleat|Goat', 'pig': 'Oink|Pig', 'donkey': 'Horse|Neigh, whinny|Livestock, farm animals, working animals|Animal|Donkey, ass', 'dog': 'Bark|Dog', 'cat': 'Meow|Cat', 'hen': 'Cluck|Chicken, rooster', 'rooster': 'Crowing, cock-a-doodle-doo', 'duck': 'Quack|Duck', 'goose': 'Honk|Goose', 'turkey': 'Gobble|Turkey', 'parrot': 'Squawk|Bird|Bird vocalization, bird call, bird song', 'owl': 'Owl|Hoot', 'eagle': 'Bird vocalization, bird call, bird song|Squawk|Bird', 'penguin': 'Animal|Goose|Honk|Bird|Wild animals|Squawk', 'flamingo': 'Goose|Honk|Bird|Animal', 'frog': 'Frog|Croak', 'snake': 'Rattle|Hiss|Snake|Cricket|Insect', 'crocodile': 'Roar|Growling|Animal|Wild animals', 'dolphin': 'Whale vocalization|Animal|Wild animals|Squeak', 'whale': 'Whale vocalization', 'shark': 'Water|Ocean|Waves, surf|Stream|Underwater|Splash, splatter', 'bee': 'Bee, wasp, etc.|Insect|Buzz|Fly, housefly', 'butterfly': 'Bird flight, flapping wings|Chirp, tweet|Bird'}
KOTU = ('Speech', 'Male speech', 'Female speech', 'Child speech', 'Conversation', 'Narration', 'Laughter', 'Singing', 'Baby laughter', 'Giggle', 'Chuckle', 'Whispering', 'Children', 'Music', 'Vehicle', 'Engine', 'Car', 'Breathing', 'Cough', 'Human', 'Walk', 'Radio', 'Camera', 'Gunshot')
def oku(f, sr=SR, b=0, t=90): return np.nan_to_num(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(b), '-t', str(t), '-i', f, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4'))
T = None
def tani(x):
    global T
    if T is None: T = sherpa_onnx.AudioTagging(sherpa_onnx.AudioTaggingConfig(model=sherpa_onnx.AudioTaggingModelConfig(ced=D+'/model.int8.onnx', num_threads=1), labels=D+'/class_labels_indices.csv', top_k=527))
    s = T.create_stream(); s.accept_waveform(SR, x/(np.abs(x).max()+1e-6)*.6); return {e.name: e.prob for e in T.compute(s)}
def bir(c):
    if not os.path.exists(c['dosya']): return []
    x = oku(c['dosya']).astype(np.float32)
    if len(x) < .4*SR: return []
    n = 800; e = 10*np.log10((x[:len(x)//n*n].reshape(-1, n)**2).mean(1)+1e-11); tb = np.percentile(e, 10); m = int(W*20); P = sorted(((np.percentile(e[s:s+m], 85)-tb, s) for s in range(0, max(1, len(e)-m+1), 10)), reverse=True); sec = []
    for p, s in P:
        if all(abs(s-q) >= 25 for _, q in sec): sec.append((p, s))
        if len(sec) >= 5: break
    O = []; A = H[c['h']].split('|')
    for p, s in sec:
        r = tani(x[s*n:s*n+int(W*SR)]); k = max(v for a, v in r.items() if any(a.startswith(q) for q in KOTU)); h = max([r.get(a, 0) for a in A[:2]]+[.7*r.get(a, 0) for a in A[2:]]); O.append(dict(c, bas=s*.05, hedef=round(h, 3), kotu=round(k, 3), bel=round(float(p), 1), ust=[f'{a} {v:.2f}' for a, v in sorted(r.items(), key=lambda t: -t[1])[:4]]))
    return O
if __name__ == '__main__':
    C = json.load(open(sys.argv[1]))
    with Pool(4) as p: R = [o for l in p.imap_unordered(bir, C, chunksize=2) for o in l]
    json.dump(R, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
    for a in H:
        L = sorted([r for r in R if r['h'] == a], key=lambda r: -(r['hedef']-1.5*r['kotu']+min(r['bel'], 30)/100)); print(f'## {a} ({len(L)})'); [print('  ', r['dosya'][8:], r['bas'], r['hedef'], r['kotu'], r['bel'], r['tur'], r['ust']) for r in L[:3]]
