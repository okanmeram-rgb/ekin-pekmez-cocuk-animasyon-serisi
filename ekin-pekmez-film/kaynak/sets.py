"""Bahçe (gündüz/akşam), gökyüzü ve bebek odası setleri ile küçük nesneler."""
from chars import *

def lamp(kind, loc, e, size=.5, col=(1, 1, 1), at=(0, 0, 0)):
    L = bpy.data.lights.new('L', kind); L.energy = e; L.color = col
    if kind == 'AREA': L.size = size
    elif kind == 'SUN': L.angle = size
    else: L.shadow_soft_size = size
    o = link(bpy.data.objects.new('L', L)); o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def dome(name, low, mid, high, r=30):
    v, f = sphere(48, 32); z = v[:, 2]; c = np.where((z < .18)[:, None], lerp(low, mid, smooth(z, -.02, .18)[:, None]), lerp(mid, high, smooth(z, .18, .75)[:, None]))
    o = obj(name, v*r, f, M['sky'], c); o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False; return o
def puff(seed, s=1.):
    rng = np.random.default_rng(seed); cs = [(V3(x*.5, rng.normal()*.1, .10*rng.random()), .20+.16*rng.random()*(1-abs(x))) for x in np.linspace(-1, 1, 9)]
    def fn(p):
        F = Field(p)
        for c, r in cs: F.add(ell(p, c, (r, r*.8, r*.8)), V3(1, 1, 1), .06)
        F.d = np.maximum(F.d, -.07-p[..., 2]) + .012*noise(p, 16, seed); return F
    return sdf_mesh(fn, (-1, -.5, -.3), (1, .5, .6), .035)[:2]
def petals(n, r0, r1, w, z, col, tilt=0., base=0.):
    P = []; v, f = sphere(10, 6)
    for i in range(n):
        a = 2*math.pi*(i+base)/n; q = v*V3((r1-r0)/2, w, .006) + V3((r0+r1)/2, 0, 0); q[:, 2] += z + tilt*(q[:, 0]-r0); R = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]], np.float32)
        P.append((q@R, f, col*(1-.12*(i % 2))))
    return P
def flower(kind):
    """Merkez orijinde, yüzü +Z."""
    v, f = sphere(20, 10)
    if isinstance(kind, str): P = petals(18, .05, .125, .017, .0, srgb(255, 196, 40), .15) + petals(18, .05, .11, .016, .008, srgb(255, 176, 30), .3, .5); q = v*V3(.062, .062, .022)+V3(0, 0, .008); P.append((q, f, lerp(srgb(74, 44, 24), srgb(128, 80, 36), smooth(np.hypot(q[:, 0], q[:, 1]), .02, .06)[:, None])))
    else: P = petals(13, .008, .040, .0075, 0, kind, .1) + [(v*V3(.012, .012, .008)+V3(0, 0, .003), f, srgb(255, 200, 50))]
    return join(P)
def rotz(v, axis_to):
    R = np.array(Vector((0, 0, 1)).rotation_difference(Vector(axis_to)).to_matrix(), np.float32); return v@R.T

SPOT = V3(1.15, 1.20, .30)  # yıldızın saklandığı yer
class Garden:
    def __init__(s):
        s.coll = new_coll('BAHCE'); rng = np.random.default_rng(3); n = 70; x = np.linspace(-9, 9, n); X, Y = np.meshgrid(x, x+6, indexing='ij'); gz = lambda x, y: .05*np.sin(x*.9)*np.sin(y*.7)*smooth(np.hypot(x, y), 1.3, 3) + .05*np.maximum(0, y-3)
        v = np.stack([X, Y, gz(X, Y)-.012], -1).reshape(-1, 3); i = (np.arange(n-1)[:, None]*n+np.arange(n-1)).ravel(); obj('cim', v, np.stack([i, i+n, i+n+1, i+1], 1), M['vc'], lerp(srgb(86, 138, 58), srgb(120, 168, 70), (.5+.5*noise(v, 1.5))[:, None]))
        N = 52000; p = np.stack([rng.uniform(-3.2, 3.4, N), -1.6+5.2*rng.random(N)**1.15, np.zeros(N)], 1); keep = (np.abs(p[:, 0]) > .98) | (np.abs(p[:, 1]-.12) > .72); p = p[keep]; p[:, 2] = gz(p[:, 0], p[:, 1])-.01; N = len(p)
        L = (.05+.06*rng.random(N))*(1+.25*noise(p, 3)); d = rng.normal(size=(N, 3))*.30; d[:, 2] = 1; t = V3(0, .4, .75, 1)[None, :, None]; b = rng.normal(size=(N, 3))*V3(1, 1, 0)*.5; Q = p[:, None]+d[:, None]*t*L[:, None, None]+b[:, None]*t*t*L[:, None, None]
        strands('cimen', Q, lerp(srgb(74, 130, 46), srgb(158, 200, 88), rng.random((N, 1)))*lerp(.8, 1.15, .5+.5*noise(p, 1.2))[:, None], [.0042, .0038, .0026, .0004], M['fur'])
        # yama işi örtü
        nx, ny = 112, 84; X, Y = np.meshgrid(np.linspace(-.98, .98, nx), np.linspace(-.60, .84, ny), indexing='ij'); a, b = (X+.98)/.245, (Y+.6)/.24; e = np.minimum(np.abs(a-np.round(a)), np.abs(b-np.round(b))); Z = .022*smooth(e, 0, .18)+.006+.004*noise(np.stack([X, Y, 0*X], -1), 6); edge = np.maximum(np.abs(X)/.98, np.abs(Y-.12)/.72); Z -= .03*smooth(edge, .97, 1)
        pal = np.stack([srgb(*c) for c in ((244, 214, 190), (180, 212, 214), (246, 232, 200), (222, 184, 190), (190, 206, 176), (250, 242, 228))]); c = pal[((np.floor(a)*2+np.floor(b)*3+(np.floor(a)*np.floor(b)) % 2).astype(int)) % 6]
        v = np.stack([X, Y, Z], -1).reshape(-1, 3); i = (np.arange(nx-1)[:, None]*ny+np.arange(ny-1)).ravel(); obj('ortu', v, np.stack([i, i+ny, i+ny+1, i+1], 1), M['quilt'], c.reshape(-1, 3))
        P, ST = [], srgb(92, 142, 60); av, af, ac = flower('ay'); lv, lf = sphere(12, 6)
        for k, (x, y, h, sx) in enumerate([(.72, 1.55, .80, -.2), (.98, 1.75, .98, 0), (1.32, 1.62, .86, .1), (1.62, 1.80, 1.02, .1), (1.90, 1.5, .76, .3), (1.50, 1.38, .58, .2), (.86, 1.34, .55, -.25), (2.2, 1.8, .92, .2), (-1.9, 2.1, .9, 0), (-1.5, 2.3, .8, .1)]):
            tp = np.linspace(0, 1, 8)[:, None]; st = V3(x, y, 0)+tp*V3(sx*.15, -.06, h)*V3(1, 1, 1)+V3(.03, 0, 0)*np.sin(tp*5); P.append((*tube_geo(st, .012, 7), ST)); P.append((rotz(av*1.15, nrm(V3(sx*.5-.12, -1, .28)))+st[-1]+V3(0, -.02, 0), af, ac))
            for j, s_ in ((3, 1), (4, -1), (2, -1), (5, 1)): q = lv*V3(.085, .045, .006); q[:, 2] -= q[:, 0]**2*3; P.append((q@np.array(Matrix.Rotation(-.5*s_+k, 3, 'Z'), np.float32)+st[j]+V3(.08*s_, -.03, .01), lf, ST*(.9+.3*(j % 2))))
        for c in range(70):
            x, y = rng.uniform(-3, 3.2), rng.uniform(-.9, 3.6)
            if abs(x) < 1.1 and y < 1.: continue
            k = [srgb(255, 255, 250), srgb(255, 190, 205), srgb(214, 190, 255), srgb(255, 236, 150)][c % 4]; dv, df, dc = flower(k); h = .07+.09*rng.random(); P.append((*tube_geo(np.array([[x, y, 0], [x, y-.01, h]]), .003, 5), ST)); P.append((rotz(dv*1.1, nrm(V3(rng.normal()*.3, -.7, 1)))+V3(x, y-.01, h), df, dc))
        for x, y, r, col in ((-1.45, .9, .16, srgb(206, 120, 82)), (-1.78, 1.15, .12, srgb(226, 152, 108)), (2.15, .75, .13, srgb(140, 172, 190))):
            hh = np.linspace(0, 1, 9); prof = [(r*(.68+.32*h), h*r*1.5) for h in hh]+[(r*1.1, r*1.5), (r*1.1, r*1.72), (r*.95, r*1.72), (r*.9, r*1.5)]; m = 28; an = np.linspace(0, 2*np.pi, m, endpoint=False); pv = np.array([(x+q*math.cos(a), y+q*math.sin(a), z) for q, z in prof for a in an]); pf = np.array([(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(len(prof)-1) for j in range(m)]); P.append((pv, np.concatenate([pf[:, :3], pf[:, [0, 2, 3]]]), col)); q = lv*V3(r*.95, r*.95, r*.5)+V3(x, y, r*1.55); P.append((q, lf, srgb(84, 58, 40)))
            for j in range(16): a = rng.random()*6.28; rr = r*.7*rng.random(); dv, df, dc = flower([srgb(255, 150, 170), srgb(255, 250, 245)][j % 2]); P.append((rotz(dv*.95, nrm(V3(math.cos(a)*.5, math.sin(a)*.5-.4, 1)))+V3(x+rr*math.cos(a), y+rr*math.sin(a), r*1.95+.06*rng.random()), df, dc)); q = lv*V3(.05, .03, .02)+V3(x+rr*1.2*math.sin(a), y+rr*1.2*math.cos(a), r*1.85); P.append((q, lf, ST))
        obj('cicekler', *[(a, b) for a, b, _ in [join(P)]][0], M['vc'], join(P)[2])
        for i in range(34): x = -5.2+i*.33; (box('cit', (.20, .03, .78), M['white'], (x, 4.1, .55), bevel=.02))
        for z in (.38, .72): box('cit2', (11.6, .03, .07), M['white'], (.3, 4.13, z), bevel=.01)
        def bush(seed, r):
            r1 = np.random.default_rng(seed); cs = [(r1.normal(size=3)*V3(.5, .35, .32)*r, r*(.45+.3*r1.random())) for _ in range(9)]
            def fn(p):
                F = Field(p)
                for c, q in cs: F.add(ell(p, c, (q, q, q*.9)), V3(1, 1, 1), .12*r)
                F.d += .05*r*noise(p, 9/r, seed) + .025*r*noise(p, 23/r, seed+1); return F
            return sdf_mesh(fn, V3(-2, -1.6, -1.5)*r, V3(2, 1.6, 1.6)*r, .085*r)[:2]
        for k, (x, y, z, r) in enumerate([(-4.2, 5.6, .7, .9), (-2.2, 5.9, .6, .8), (-.3, 6.3, .7, .9), (1.8, 5.9, .6, .8), (3.8, 5.6, .8, 1.), (-3.3, 7.6, 2.3, 1.5), (3.1, 7.9, 2.5, 1.6), (.3, 9.2, 2.1, 1.5), (5.8, 7.2, 2.0, 1.4)]):
            v, f = bush(k, r); c = lerp(srgb(70, 120, 58), srgb(140, 184, 86), (.5+.5*noise(v, 9/r, k))[:, None])*lerp(.75, 1.1, smooth(v[:, 2], -r, r))[:, None]; obj('cali', v, f, M['vc'], c, None, (x, y, z))
            if r > 1.2: obj('govde', *tube_geo(np.array([[x, y, -.1], [x+.05, y, 1.], [x, y, z]]), [.2, .16, .13], 10), M['vc'], srgb(120, 86, 62))
        sv, sf = sphere(24, 12); obj('tas', sv*V3(.16, .13, .04), sf, M['vc'], srgb(186, 182, 172), None, (.95, .86, .0))
        box('ev', (2.6, .2, 3.2), M['wall'], (-3.7, 3.2, 1.55), rot=(0, 0, .5)); s.win = box('evcam', (.62, .03, .72), M['porch'], (-3.28, 3.28, 1.25), rot=(0, 0, .5)); box('evcerceve', (.76, .05, .86), M['white'], (-3.285, 3.29, 1.25), rot=(0, 0, .5), bevel=.02)
        s.day = new_coll('GUNDUZ'); dome('gok', srgb(226, 240, 240), srgb(178, 220, 240), srgb(96, 168, 226)); lamp('SUN', (-4, -5, 6.5), 2.7, .09, (1, .90, .74)); lamp('AREA', (1.5, 2.6, 2.2), 30, 1.8, (1, .86, .62), (0, 0, .2))
        for k, (x, z, w) in enumerate([(-9, 8.6, 4), (4, 10, 5), (13, 7.4, 3.6), (-2, 13, 3)]): v, f = puff(k); o = obj('bulut', v*w, f, M['cloud'], None, None, (x, 24, z)); o.visible_shadow = False
        s.dusk = new_coll('AKSAM'); dome('gok2', srgb(246, 176, 160), srgb(170, 132, 186), srgb(50, 58, 128)); lamp('AREA', (2.5, 3.0, 3.2), 70, 2.2, (.55, .62, 1), (0, 0, .2)); lamp('AREA', (-2.6, -1.8, 2.4), 24, 1.8, (.80, .72, 1), (0, 0, .2)); lamp('AREA', (-3.0, 2.6, 1.3), 28, .6, (1, .68, .36), (0, 0, .1)); starfield(40, 2, .55, hole=True)
def starfield(n, seed, zmin=.1, hole=False, r=28):
    rng = np.random.default_rng(seed); P = []; v, f = sphere(8, 6)
    for i in range(n): a = rng.uniform(-1.0, 1.0); z = rng.uniform(zmin, .95); d = nrm(V3(math.sin(a), math.cos(a), z)); P.append((v*(.035+.06*rng.random()**2)+d*r, f, V3(1, 1, 1)))
    o = obj('yildizlar', join(P)[0], join(P)[1], M['starpt']); o.visible_shadow = False; return o
def crescent(r, t, mt, loc=(0, 0, 0), parent=None):
    def fn(p): F = Field(p); F.add(ell(p, (0, 0, 0), (r, t, r)), V3(1, 1, 1)); F.sub(caps(p, (r*.48, -1, r*.18), (r*.48, 1, r*.18), r*.78, r*.78), .03*r); return F
    v, f, c = sdf_mesh(fn, (-r*1.1, -t*1.2, -r*1.1), (r*1.1, t*1.2, r*1.1), r/22); return obj('hilal', v, f, mt, lerp(srgb(150, 190, 255), srgb(214, 230, 255), smooth(v[:, 2], -r, r)[:, None]), parent, loc)
class Sky:
    def __init__(s):
        s.coll = new_coll('GOK'); dome('gok3', srgb(150, 120, 178), srgb(84, 84, 158), srgb(24, 32, 86)); starfield(170, 5, -.1); rng = np.random.default_rng(4); s.fr = []; src = bpy.data.objects['yildiz_m'].data
        cat = [(-1.15, .62), (-.95, 1.02), (-.62, .72), (-.20, .74), (.12, 1.02), (.28, .60), (.22, .10), (-.42, -.18), (-1.08, .08)]  # kedi başı biçimli takımyıldız
        for i, (x, z) in enumerate(cat): o = link(bpy.data.objects.new('dost', src)); o.location = (x*1.5, 2.2, z*1.5+.3); s.fr.append((o, .55+.25*rng.random(), rng.random()*6))
        for k, (x, y, z, w) in enumerate([(-2.1, 1.6, -1.25, 1.5), (1.9, 2.0, -1.15, 1.7), (0, 1.0, -1.35, 1.6), (3.6, 4, -.6, 2), (-4, 4.5, -.5, 2)]): v, f = puff(k+5); obj('bulut2', v*w, f, M['cloud'], None, None, (x, y, z))
        lamp('AREA', (-2, -2.5, 2.5), 60, 2, (.6, .66, 1), (0, 1, 0)); crescent(.42, .12, M['moon'], (2.5, 5.5, 2.1))
CRIB = V3(-.62, .62, .34)
class Room:
    def __init__(s):
        s.coll = new_coll('ODA'); W, D, H = 1.9, 1.7, 2.3; wx, wz, ww, wh = .42, 1.12, .88, .96
        v = np.array([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)]); obj('zemin', v, np.array([[0, 1, 2, 3]]), M['floor']); wl = M['rwall']
        for c, z in (((-2.01+wx-ww/2)/1, 0), ): pass
        box('d1', (wx-ww/2+2.4, .1, H+.4), wl, ((-2.4+wx-ww/2)/2, D+.05, H/2+.1), bevel=0); box('d2', (2.4-wx-ww/2, .1, H+.4), wl, ((2.4+wx+ww/2)/2, D+.05, H/2+.1), bevel=0); box('d3', (ww, .1, wz-wh/2), wl, (wx, D+.05, (wz-wh/2)/2), bevel=0); box('d4', (ww, .1, H+.3-wz-wh/2), wl, (wx, D+.05, (H+.3+wz+wh/2)/2), bevel=0)
        box('yan1', (.1, 6, H+.4), wl, (-W-.05, 0, H/2), bevel=0); box('yan2', (.1, 6, H+.4), wl, (W+.05, 0, H/2), bevel=0); box('supur', (4, .03, .10), M['white'], (0, D-.01, .05), bevel=.01)
        for dx, dz, sx, sz in ((0, wh/2, ww+.14, .07), (0, -wh/2, ww+.2, .08), (-ww/2, 0, .07, wh), (ww/2, 0, .07, wh), (0, 0, .035, wh), (0, .08, ww, .035)): box('pen', (sx, .09, sz), M['white'], (wx+dx, D, wz+dz), bevel=.012)
        for sg in (-1, 1):
            a = np.linspace(0, 1, 40); z = np.linspace(0, 1, 14); A, Z = np.meshgrid(a, z, indexing='ij'); wd = .36-.10*np.exp(-((Z-.42)/.16)**2); X = wx+sg*(ww/2+.20-A*wd); v = np.stack([X, D-.10+.028*np.sin(A*38)*(1-.3*Z), .42+Z*1.38], -1).reshape(-1, 3); i = (np.arange(39)[:, None]*14+np.arange(13)).ravel(); obj('perde', v, np.stack([i, i+14, i+15, i+1], 1), M['curtain'])
        obj('korn', *tube_geo(np.array([[wx-.85, D-.1, 1.83], [wx+.85, D-.1, 1.83]]), .014), M['wood']); c = CRIB
        box('yatak', (1.12, .56, .09), M['mat'], (c[0], c[1], c[2]-.045), bevel=.03)
        for y in (-.31, .31):
            for z in (c[2]-.12, c[2]+(.10 if y < 0 else .36)): box('ray', (1.24, .035, .04), M['crib'], (c[0], c[1]+y, z), bevel=.012)
            for k in range(13): h = .22 if y < 0 else .48; box('cubuk', (.018, .018, h), M['crib'], (c[0]-.57+k*.095, c[1]+y, c[2]-.12+h/2), bevel=.006)
        for x in (-.62, .62): box('bas', (.045, .66, .80), M['crib'], (c[0]+x, c[1], .40), bevel=.03)
        def disc(name, r, h, loc, mt, col, hole=0):
            def fn(p): F = Field(p); q = np.hypot(np.hypot(p[..., 0], p[..., 1])-(r if hole else 0), 0); F.add((np.sqrt((np.hypot(p[..., 0], p[..., 1])-r)**2+p[..., 2]**2)-h) if hole else ell(p, (0, 0, 0), (r, r, h)), col); return F
            v, f, k = sdf_mesh(fn, (-r-h*1.3, -r-h*1.3, -h*1.3), (r+h*1.3, r+h*1.3, h*1.3), .014); return obj(name, v, f, mt, k, None, loc)
        m = 64; a = np.linspace(0, 2*np.pi, m, endpoint=False); rr = np.array([0, .2, .205, .42, .425, .64, .645, .86]); pc = [srgb(250, 238, 220), srgb(250, 238, 220), srgb(178, 200, 204), srgb(178, 200, 204), srgb(246, 218, 196), srgb(246, 218, 196), srgb(250, 238, 220), srgb(250, 238, 220)]
        v = np.array([(r*math.cos(x), r*math.sin(x), .012*(r < .86)) for r in rr for x in a])+V3(.55, .02, 0); i = (np.arange(7)[:, None]*m+np.arange(m)).ravel(); j = (np.arange(7)[:, None]*m+(np.arange(m)+1) % m).ravel(); obj('hali', v, np.stack([i, i+m, j+m, j], 1), M['quilt'], np.repeat(np.stack(pc), m, 0))
        s.bed = V3(.62, .22, .05); disc('minder', .20, .045, s.bed+V3(0, 0, -.015), M['quilt'], srgb(246, 232, 214)); disc('minder2', .225, .055, s.bed+V3(0, 0, .01), M['quilt'], srgb(150, 178, 190), 1)
        box('komod', (.44, .36, .56), M['crib'], (1.42, 1.44, .28), bevel=.02); obj('lamba', *tube_geo(np.array([[1.42, 1.42, .56], [1.42, 1.42, .74]]), [.05, .018], 14), M['white']); m = 28; a = np.linspace(0, 2*np.pi, m, endpoint=False); v = np.array([(1.42+r*math.cos(x), 1.42+r*math.sin(x), z) for r, z in ((.15, .72), (.10, .92)) for x in a]); obj('abajur', v, np.array([(j, (j+1) % m, m+(j+1) % m, m+j) for j in range(m)]), M['shade']); lamp('POINT', (1.42, 1.36, .80), 9, .08, (1, .68, .38))
        box('raf', (.72, .18, .03), M['crib'], (-1.05, 1.60, 1.46), bevel=.008); cs = [srgb(226, 140, 120), srgb(140, 176, 190), srgb(240, 206, 140), srgb(168, 190, 150)]
        for k in range(6): box('kitap', (.035, .13, .15+.02*(k % 3)), mat('k', cs[k % 4], .7), (-1.33+k*.042, 1.61, 1.55+.01*(k % 3)), bevel=.004)
        P = []; v, f = sphere(20, 12); B = srgb(190, 136, 86)
        for c_, r, k in (((0, 0, .08), (.075, .065, .08), B), ((0, -.01, .19), (.062, .058, .056), B), ((-.045, 0, .24), (.022, .014, .022), B), ((.045, 0, .24), (.022, .014, .022), B), ((0, -.058, .178), (.026, .018, .020), srgb(236, 208, 170)), ((-.022, -.060, .205), (.006, .004, .006), BLK*.3), ((.022, -.060, .205), (.006, .004, .006), BLK*.3), ((0, -.075, .186), (.008, .005, .006), BLK*.3), ((-.05, -.06, .03), (.03, .045, .03), B), ((.05, -.06, .03), (.03, .045, .03), B)): P.append((v*V3(*r)+V3(*c_), f, k))
        q = join(P); obj('ayi', q[0]*1.1+V3(-.88, 1.58, 1.475), q[1], M['vc'], q[2])
        box('cerceve', (.36, .025, .42), M['crib'], (-.38, 1.685, 1.52), bevel=.01); box('resim', (.30, .027, .36), M['white'], (-.38, 1.68, 1.52), bevel=.002); st = link(bpy.data.objects.new('resimyildiz', bpy.data.objects['yildiz_m'].data)); st.location = (-.38, 1.655, 1.58); st.scale = (.8, .12, .8); P = [(v*V3(.05, .004, .04)+V3(-.42, 1.663, 1.43), f, srgb(246, 214, 190)), (v*V3(.045, .004, .036)+V3(-.335, 1.663, 1.43), f, srgb(70, 50, 44))]; obj('resim2', *join(P)[:2], M['vc'], join(P)[2])
        dome('gok4', srgb(96, 92, 160), srgb(52, 62, 130), srgb(18, 26, 74)); starfield(150, 11, -.05, r=26); s.moon = crescent(.36, .08, M['moon'], (.30, 9, 1.98)); ball('kapi', (.035, .01, .055), M['wood'], (.10, 8.9, 1.90)); s.lucky = link(bpy.data.objects.new('penyildiz', bpy.data.objects['yildiz_m'].data)); s.lucky.location = (1.22, 7, 1.62); s.lucky.scale = (1.7,)*3
        lamp('AREA', (.9, 2.6, 2.1), 46, .9, (.50, .62, 1), (-.1, .1, .1)); lamp('AREA', (-.3, -2.4, 2.2), 15, 2, (.62, .62, .95), (0, .4, .3)); lamp('AREA', (1.5, -.8, 1.5), 9, 1, (1, .78, .54), (0, .5, .2))

class Props:
    def __init__(s):
        s.coll = new_coll('NESNE'); s.orb = ball('isik_topu', .016, M['glow'], n=16); L = bpy.data.lights.new('ol', 'POINT'); L.color = (1, .68, .28); L.shadow_soft_size = .03; s.ol = link(bpy.data.objects.new('ol', L), s.orb); s.ol.location = (0, -.03, .05)
        v, f, c = flower(srgb(255, 255, 250)); s.daisy = obj('papatya', v*1.9, f, M['vc'], c); wv, wf = sphere(14, 8); s.wing = []
        for x in (-1, 1): q = join([(wv*V3(.034, .027, .0015)+V3(x*.032, -.014, 0), wf, srgb(255, 158, 90)), (wv*V3(.024, .022, .0015)+V3(x*.024, .022, 0), wf, srgb(255, 190, 120)), (wv*V3(.008, .008, .003)+V3(x*.040, -.018, 0), wf, srgb(255, 244, 190))]); s.wing.append(obj('kanat', q[0], q[1], M['vc'], q[2]))
        s.bb = ball('kbody', (.005, .026, .005), M['vc'], col=BLK); P = []; t = np.linspace(0, 1, 60); a = t*4.6*np.pi; r = .012+.040*t; sh = np.stack([0*a+.012*(1-t), np.cos(a)*r, np.sin(a)*r+.062], 1); P.append((*tube_geo(sh, .006+.015*t, 10), srgb(222, 150, 110))); q = wv*V3(.022, .085, .016)+V3(0, -.018, .014); q[:, 2] += .05*smooth(-q[:, 1], .05, .10); B = srgb(226, 206, 160); P.append((q, wf, B))
        for x in (-1, 1): e = V3(x*.014, -.112, .118); P += [(*tube_geo(np.array([[x*.006, -.095, .066], e]), .0042, 7), B), (wv*.0105+e, wf, V3(1, 1, 1)), (wv*.0058+e+V3(0, -.0072, 0), wf, BLK*.2)]
        P.append((*tube_geo(np.array([[-.009, -.1085, .060], [0, -.112, .056], [.009, -.1085, .060]]), .0015, 5), BLK)); q = join(P); s.snail = obj('salyangoz', *q[:2], M['vc'], q[2]); s.key = empty('anahtar'); cr = crescent(.034, .011, M['key'], (0, 0, .045), s.key); k = []; C = srgb(170, 205, 255)
        k.append((*tube_geo(np.array([[0, 0, .012], [0, 0, -.060]]), .0052, 10), C)); k += [(wv*V3(.012, .005, .005)+V3(.010, 0, -.056), wf, C), (wv*V3(.010, .005, .005)+V3(.009, 0, -.042), wf, C), (wv*V3(.0095, .006, .0085)+V3(0, 0, .010), wf, C)]; q = join(k); obj('anahtar2', *q[:2], M['key'], q[2], s.key)
        L = bpy.data.lights.new('kl', 'POINT'); L.color = (.45, .64, 1); L.shadow_soft_size = .04; s.kl = link(bpy.data.objects.new('kl', L), s.key); s.kl.location = (0, -.05, .03); s.hide()
    def hide(s):
        for o in (s.orb, s.ol, s.daisy, *s.wing, s.bb, s.snail, s.kl, *s.key.children): o.hide_render = True
    def orbat(s, p, g=1.): s.orb.hide_render = s.ol.hide_render = False; s.orb.location = [float(x) for x in p]; s.ol.data.energy = .9*g; s.orb.scale = (max(.01, g),)*3
    def butterfly(s, p, t, yaw=0.):
        for o, x in zip(s.wing, (-1, 1)): o.hide_render = False; o.matrix_world = xform(p, yaw, .35) @ Matrix.Rotation(-x*(.35+.75*math.sin(t*15)), 4, 'Y')
        s.bb.hide_render = False; s.bb.matrix_world = xform(p, yaw, .35)
    def keyat(s, p, rot, g=1.):
        for o in (*s.key.children,): o.hide_render = False
        s.key.matrix_world = xform(p, *rot); s.kl.data.energy = .55*g

def set_materials():
    M.update(sky=mat('sky', None), cloud=mat('bulut', srgb(255, 250, 250), 1., emit=.25), quilt=mat('ortu', None, .9, bump=(130, .002), sheen=.3), white=mat('beyaz', srgb(246, 242, 234), .55), wall=mat('duvar', srgb(246, 226, 200), .9), porch=emat('pencere', srgb(255, 196, 110), 1.4),
        starpt=emat('yildizlar', (1., .95, .82), 3.), moon=emat('ay', srgb(255, 244, 214), 1.5), floor=mat('parke', srgb(196, 150, 108), .5, bump=(14, .004)), rwall=mat('odaduvar', srgb(170, 190, 204), .92), curtain=mat('perde', srgb(246, 236, 220), .95, sheen=.3), mat=mat('carsaf', srgb(250, 246, 238), .95), crib=mat('ahsap', srgb(226, 190, 146), .5), shade=emat('abajur', srgb(255, 206, 140), 1.6))
    N, L = M['sky'].node_tree.nodes, M['sky'].node_tree.links; a = next(n for n in N if n.type == 'ATTRIBUTE'); e = N.new('ShaderNodeEmission'); L.new(a.outputs['Color'], e.inputs[0]); L.new(e.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs[0])
