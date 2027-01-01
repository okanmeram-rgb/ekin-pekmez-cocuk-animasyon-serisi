import sys; from film import *; from PIL import Image
L = [o for o in O if o['tur'] == 'hayvan'][int(sys.argv[2])::2] if False else [o for o in O if o['tur'] == 'hayvan'][int(sys.argv[2]):int(sys.argv[3])]; im = Image.new('RGB', (6*330, 186*((len(L)+5)//6)))
for j, o in enumerate(L): i0 = int((o['t']+1.5)*FPS); n = i0+int(np.argmax(ZE[i0:i0+60])); im.paste(Image.fromarray(ciz(n)[..., 2::-1].copy()).resize((330, 186), 1), (j % 6*330, j//6*186))
im.save(sys.argv[1])
