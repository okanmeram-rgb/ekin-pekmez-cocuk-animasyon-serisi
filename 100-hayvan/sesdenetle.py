import numpy as np; from scipy.io import wavfile; from sec import model; from plan import *
I, LB = model(); ix = I.get_input_details()[0]['index']; ox = I.get_output_details()[0]['index']; sr, y = wavfile.read('karisim.wav'); y = y[:, 0]/32768.; O, T = plan(); ins = [j for j, l in enumerate(LB) if l.startswith('Human')]; Z = np.load('zarf.npy'); ok = 0; kon = []
for o in O:
    if o['tur'] != 'hayvan': continue
    i = int((o['t']+SESB)*sr); q = y[i:i+3*sr].astype(np.float32); r = 20*np.log10(np.sqrt(np.mean(q**2))+1e-9); I.set_tensor(ix, q[None]/np.abs(q).max()*.8); I.invoke(); p = 1/(1+np.exp(-I.get_tensor(ox)[0])); z = Z[int((o['t']+SESB)*24):int((o['t']+SESB+3)*24)]; c = SES[o['ad']].get('tur', '').split()[0]; K = [j for j, l in enumerate(LB) if l.split()[0] == c]; ok += bool(K) and p[K].max() > .5
    if p[ins].max() > .25 or z.max() < .5 or (z > .15).mean() < .12: kon.append((o['ad'], 'insan %.2f' % p[ins].max(), 'zarf %.2f %.2f' % (z.max(), (z > .15).mean()), round(r, 1)))
print('tür modeliyle doğrulanan', ok); print(*kon, sep='\n')
