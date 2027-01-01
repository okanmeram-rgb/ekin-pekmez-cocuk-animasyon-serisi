"""Ekin, Pekmez ve Yıldız. Her karakterin pose() işlevi tek bir kareyi kurar."""
from lib import *

class Face:
    """Başa oturan gözler, göz kapakları, kaşlar ve ağız (iki karakterde ortak)."""
    def build(s, tag, root, v, f, eyes, r, protr, iris, lid, pupil=.42, slit=1., lash=.0022):
        s.root, s.r = root, r; bvh = BVHTree.FromPolygons(v.tolist(), f.tolist())
        s.xs = np.arange(-.14, .1401, .004); s.zs = np.arange(-.14, .1401, .004); H = np.full((len(s.xs), len(s.zs)), np.nan)
        for i, x in enumerate(s.xs):
            for j, z in enumerate(s.zs):
                h = bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]
                if h: H[i, j] = h.y
        s.H = np.where(np.isnan(H), .05, H); s.eyes = []
        sv, sf = sphere(56, 64); q = sv[:, [0, 2, 1]] * V3(1, -1, 1); sf2 = sf  # kutup -Y'ye bakar
        ang = np.arccos(np.clip(-q[:, 1], -1, 1)); E = M['eye'];
        s.q, s.iris, s.pup0, s.slit, s.lastp = q, iris, pupil, slit, None; c = s.eyecol(1.)
        for sx, (x, z) in zip((-1, 1), ((-eyes[0], eyes[1]), (eyes[0], eyes[1]))):
            y = float(s.h(x, z)) + r - protr; base = empty(tag+'_eye', root); base.location = (x, y, z)
            e = obj(tag+'_ball', q * r, sf2, E, c, base)
            hl = [ball(tag+'_hl', (r*a, r*a*.5, r*a), M['hl'], V3(-.34*k, -.93, .36*k2)*r*1.0, base, n=12) for a, k, k2 in ((.15, 1, 1), (.075, -.9, -.8))]
            hv, hf = sphere(36, 24); hv = hv[:, [0, 1, 2]]; up = hv[hf][:, :, 2].min(1) > -.02
            lids = [obj(tag+'_lid', hv*(r*1.045), hf[up], M['skin'], lid[0], base), obj(tag+'_lid2', hv*(r*1.04)*V3(1, 1, -1), hf[up][:, ::-1], M['skin'], lid[1], base)]
            a = np.linspace(-1.25, 1.25, 20); lp = np.stack([np.sin(a), -np.cos(a), 0*a], 1) * r*1.055
            lv, lf = tube_geo(lp, lash * (1 - .6*np.abs(a/1.25)**3), 6); la = obj(tag+'_lash', lv, lf, M['lash'], None, lids[0])
            s.eyes.append((base, e, lids, sx, hl))
        for n in ('mouth', 'lip', 'browL', 'browR'): setattr(s, n, obj(tag+n, np.eye(3, dtype=np.float32), np.array([[0, 1, 2]]), M['mouth'] if n == 'mouth' else M['lip'] if n == 'lip' else M['brow'], V3(1, 1, 1)))
        for n in ('mouth', 'lip', 'browL', 'browR'): getattr(s, n).parent = root
    def h(s, x, z):
        i = np.clip((np.asarray(x) - s.xs[0]) / .004, 0, len(s.xs)-1.001); j = np.clip((np.asarray(z) - s.zs[0]) / .004, 0, len(s.zs)-1.001)
        a, b = i.astype(int), j.astype(int); u, w = i-a, j-b; H = s.H
        return (H[a, b]*(1-u) + H[a+1, b]*u)*(1-w) + (H[a, b+1]*(1-u) + H[a+1, b+1]*u)*w
    def on(s, x, z, off=.002): return np.stack([x, s.h(x, z) - off, z], -1)
    def look(s, gaze, lid, squint, pup=1., cross=0.):
        if s.lastp is None or abs(pup - s.lastp) > .01:
            c = s.eyecol(pup); c = np.concatenate([c, np.ones((len(c), 1), np.float32)], 1).ravel(); s.lastp = pup
            for x in s.eyes: x[1].data.attributes['Col'].data.foreach_set('color', c); x[1].data.update_tag()
        for base, e, lids, sx, hl in s.eyes:
            l = lid if np.isscalar(lid) else lid[0 if sx < 0 else 1]
            for q in hl: q.hide_render = l > .45
            e.matrix_basis = Matrix.Rotation(gaze[0] - sx*cross, 4, 'Z') @ Matrix.Rotation(-gaze[1], 4, 'X')
            lids[0].rotation_euler = (lerp(-.92, .55, l) - .12*gaze[1]*(1-l), -sx*.08*(1-l), 0); lids[1].rotation_euler = (lerp(.98, -.38, max(squint*.55, l*.55)), 0, 0)
    IA = .74
    def eyecol(s, pup):
        q, ia = s.q, s.IA; ang = np.arccos(np.clip(-q[:, 1], -1, 1)); pa = min(ia*.9, ia*s.pup0*pup); white, dark = srgb(250, 248, 244), srgb(12, 9, 9)
        az = np.arctan2(q[:, 0], q[:, 2]); pm = np.hypot(ang*np.sin(az)/s.slit, ang*np.cos(az))
        ic = lerp(s.iris[1], s.iris[0], np.clip(.25 + .75*smooth(q[:, 2], .25, -.5) + .10*np.sin(az*23), 0, 1)[:, None])
        c = np.where((ang < ia)[:, None], ic, white); c = lerp(c, dark, ((smooth(ang, ia-.13, ia-.02)*(1-smooth(ang, ia, ia+.05)))*.85)[:, None]); return lerp(c, dark, smooth(pm, pa+.03, pa-.03)[:, None]).astype(np.float32)
    def mouthset(s, x0, z0, w, op, smile, corner=.0, teeth=1., rim=.0028):
        """op: çene açıklığı (m), smile: köşe yükselmesi (m)."""
        n, m = 41, 15; u = np.linspace(-1, 1, n); base = z0 + smile*(np.abs(u)**1.8) - .25*smile
        env = np.sqrt(np.clip(1-np.abs(u)**2.6, 0, 1)); top = base + op*.16*env; bot = base - op*.84*env
        g = np.linspace(0, 1, m)[:, None]; X = np.tile(x0 + w*u, (m, 1)); Z = top*(1-g) + bot*g
        if op > .002:
            P = s.on(X, Z, .0016).reshape(-1, 3); i = np.arange((m-1)*n).reshape(m-1, n)[:, :-1].ravel()
            f = np.concatenate([np.stack([i, i+n, i+n+1], 1), np.stack([i, i+n+1, i+1], 1)])
            U, G = np.tile(u, (m, 1)).ravel(), np.tile(g, (1, n)).ravel()
            c = lerp(srgb(70, 12, 18), srgb(120, 24, 30), G[:, None]); tm = smooth(1 - ((U/.72)**2 + ((G-1.02)/.52)**2), 0, .18)[:, None]
            c = lerp(c, srgb(232, 110, 112), tm)
            if teeth: c = lerp(c, srgb(255, 250, 240), (smooth(G, .2, .12) * smooth(np.abs(U), .62, .5) * teeth)[:, None])
            set_mesh(s.mouth.data, P, f, c); s.mouth.hide_render = False
        else: s.mouth.hide_render = True
        if op > .002: loop = np.concatenate([np.stack([x0+w*u, top], 1), np.stack([x0+w*u, bot], 1)[::-1][1:]])
        else: loop = np.stack([x0+w*u, base], 1)
        lv, lf = tube_geo(s.on(loop[:, 0], loop[:, 1], .0012), rim, 7); set_mesh(s.lip.data, lv, lf, s.lipc)
    def brow(s, cx, cz, w, th, raise_, ang):
        for sx, o in ((-1, s.browL), (1, s.browR)):
            u = np.linspace(-1, 1, 12); x = sx*cx + sx*w*u; z = cz + raise_ + .22*w*(1-u*u) + ang*u*w
            v, f = tube_geo(s.on(x, z, .001), th*np.sqrt(np.clip(1-np.abs(u)**3, .02, 1)), 7); set_mesh(o.data, v, f, s.browc)

M = {}
def materials():
    M.update(eye=mat('eye', None, .08, coat=1., spec=.5), black=mat('pupil', srgb(8, 6, 7), .08, coat=1.), hl=emat('hl', (1, 1, 1), 2.2),
        skin=mat('skin', None, .52, bump=(210, .0016), cloth=True, sheen=.12, spec=.3), mouth=mat('mouth', None, .35), lip=mat('lip', None, .45), brow=mat('brow', None, .7),
        lash=mat('lash', srgb(40, 24, 20), .6), hair=mat('hair', None, .42, spec=.45), fur=mat('fur', None, .62, spec=.25), wood=mat('dugme', srgb(120, 72, 38), .4, coat=.3),
        vc=mat('vc', None, .65, sheen=.1), star=mat('yildiz', None, .5, emit=.9), glow=emat('toz', srgb(255, 205, 95), 5.), key=mat('anahtar', srgb(150, 190, 255), .25, emit=.55, coat=.6))

SKIN, BLUSH, CREAM = srgb(246, 192, 160), srgb(238, 126, 106), srgb(240, 230, 212)
BLOND = [srgb(238, 198, 134), srgb(250, 220, 166), srgb(212, 164, 102)]
class Ekin(Face):
    PRONE = dict(pel=(0, .33, .080), che=(0, .10, .118), nek=(0, .02, .180), head=(0, -.055, .285), hL=(-.15, -.17, .012), hR=(.15, -.17, .012), fL=(-.07, .60, .05), fR=(.07, .60, .05), po=(1, .3, -.7), pk=(.6, 0, -.5))
    SUPINE = dict(pel=(0, -.24, .08), che=(0, -.03, .085), nek=(0, .07, .09), head=(0, .17, .135), hL=(-.19, .02, .12), hR=(.19, .02, .12), fL=(-.09, -.42, .13), fR=(.09, -.42, .13), po=(1, .2, .2), pk=(.5, 0, 1))
    def __init__(s):
        s.coll = new_coll('EKIN'); s.rng = np.random.default_rng(5); s.root = empty('ekin_bas')
        def head(p):
            F = Field(p); F.add(ell(p, (0, .018, .028), (.146, .15, .14)), SKIN)
            F.add(ell(p, (0, -.03, -.05), (.108, .108, .082)), SKIN, .05)
            for x in (-1, 1): F.add(ell(p, (x*.064, -.072, -.05), (.064, .056, .053)), SKIN, .045)
            F.add(ell(p, (0, -.092, -.092), (.046, .042, .034)), SKIN, .04); F.add(ell(p, (0, -.147, -.026), (.0175, .018, .015)), SKIN, .016)
            for x in (-1, 1):
                F.add(ell(p, (x*.0125, -.143, -.031), (.009, .010, .0085)), SKIN, .008)
                F.add(ell(p, (x*.151, .02, -.018), (.017, .030, .040)), SKIN, .012); F.sub(ell(p, (x*.166, .008, -.016), (.011, .017, .026)), .008)
            q = p; b = sum(np.exp(-(((q[..., 0]-x*.078)/.034)**2 + ((q[..., 2]+.048)/.028)**2)) for x in (-1, 1)) * (q[..., 1] < -.02)
            b = b*.75 + .5*np.exp(-((q[..., 0]/.014)**2 + ((q[..., 2]+.027)/.012)**2)) * (q[..., 1] < -.14) + .5*(np.abs(q[..., 0]) > .148)
            F.c[..., :3] = lerp(F.c[..., :3], BLUSH, np.clip(b, 0, .8)[..., None]); return F
        v, f, c = sdf_mesh(head, (-.19, -.18, -.15), (.19, .19, .19), .0055); sc = s.scalp(v); c[:, :3] = lerp(c[:, :3], BLOND[2]*.8, smooth(sc, .0, .012)[:, None])
        obj('ekin_kafa', v, f, M['skin'], c, s.root); s.lipc, s.browc = srgb(232, 142, 130), srgb(186, 138, 84)
        s.build('ek', s.root, v, f, (.0545, .006), .0395, .0125, (srgb(178, 118, 58), srgb(84, 50, 26)), (SKIN*.97, SKIN*.97)); s.hair(v, f)
        s.body = obj('ekin_govde', v[:3], np.array([[0, 1, 2]]), M['skin'], c[:3]); s.hands = {}
        for kind, curl in (('dur', .25), ('ac', .05)):
            for sx in (-1, 1): s.hands[kind, sx] = s.hand(kind, sx, curl)
        s.btn = [ball('dugme', (.0105, .0045, .0105), M['wood'], n=16) for _ in range(2)]
        s.patch = s.bear()
    def scalp(s, p):
        """>0: saçlı bölge."""
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; front = .082 - .012*np.cos(x*22) ; side = -.01
        line = lerp(front, side, smooth(y, -.09, -.02)); line = lerp(line, -.075, smooth(y, .03, .09)); return z - line - .9*smooth(np.abs(x), .145, .17)*.05
    def hair(s, v, f):
        n = 15000; rng = s.rng; P, N = scatter(v, f, n, rng, lambda c: (s.scalp(c) > .002) & (np.abs(c[:, 0]) < .15)); crown = V3(.015, .075, .165)
        cl = P[rng.integers(0, n, 420)]; k = np.argmin(((P[:, None] - cl[None])**2).sum(-1), 1); cr = rng.normal(size=(420, 3))
        away = P - crown; away -= N*(away*N).sum(1, keepdims=True); away = nrm(away); fr = smooth(P[:, 1], .0, -.10)
        sweep = nrm(away + cr[k]*.30 + V3(1.0, 0, .15)*fr[:, None]); L = (.040 + .012*rng.random(n) + .007*cr[k, 0])*lerp(1, .55, smooth(P[:, 2], .03, -.05))
        t = np.linspace(0, 1, 6)[None, :, None]; lift = .30 + .22*np.abs(cr[k, 1])
        Q = P[:, None] - N[:, None]*.001 + N[:, None]*(lift[:, None, None]*t*(1-.62*t))*L[:, None, None] + sweep[:, None]*t*L[:, None, None] + V3(0, 0, -1)*(t**2)*L[:, None, None]*.32
        ct = np.stack([Q[:, -1][k == i].mean(0) if (k == i).any() else cl[i] for i in range(420)]); Q += (ct[k] - Q[:, -1])[:, None]*(t**1.5)*.38
        r = np.linalg.norm((Q - V3(0, .018, .028))/V3(.150, .154, .144), axis=-1, keepdims=True); Q = np.where(r < 1, V3(0, .018, .028) + (Q-V3(0, .018, .028))/np.maximum(r, .5), Q)
        w = np.clip(.5 + .28*cr[k, 2] + .22*rng.normal(size=n), 0, 1)[:, None]; C = np.where(w < .5, lerp(BLOND[2], BLOND[0], w*2), lerp(BLOND[0], BLOND[1], w*2-1))
        strands('ekin_sac', Q, C, [.00085, .00085, .0008, .0007, .0005, .0001], M['hair'], s.root)
    def hand(s, kind, sx, curl):
        """Bilek orijinde, parmaklar -Y, avuç -Z."""
        def fn(p):
            F = Field(p); F.add(ell(p, (0, -.022, 0), (.025, .028, .0155)), SKIN); F.add(caps(p, (0, .02, 0), (0, -.01, 0), .019, .019), SKIN, .015)
            for i in range(4):
                x = (i-1.5)*.0135; a = (x, -.040-.003*(1.5-abs(i-1.5)), .001); d = (x*1.5, a[1]-.017, .001-curl*.016); e = (x*1.7, d[1]-.012, d[2]-curl*.035); F.add(np.minimum(caps(p, a, d, .0078, .0074), caps(p, d, e, .0074, .0066)), SKIN, .005)
            F.add(caps(p, (-sx*.018, -.012, -.002), (-sx*.037, -.030, -.006), .0095, .0072), SKIN, .008)
            F.c[..., :3] = lerp(F.c[..., :3], BLUSH, (.30*smooth(p[..., 1], -.035, -.072))[..., None]); return F
        v, f, c = sdf_mesh(fn, (-.055, -.095, -.04), (.055, .045, .03), .0035); return obj(f'ekin_el_{kind}', v, f, M['skin'], c)
    def bear(s):
        v, f = sphere(20, 10); B, D, T = srgb(168, 110, 62), srgb(30, 20, 16), srgb(226, 190, 145); P = []
        for c, r, k in (((0, 0, 0), .019, B), ((-.014, 0, .015), .0075, B), ((.014, 0, .015), .0075, B), ((0, -.003, -.006), .009, T), ((-.007, -.004, .005), .0024, D), ((.007, -.004, .005), .0024, D), ((0, -.006, -.003), .003, D)):
            P.append((v*V3(r, .0045, r*.92) + V3(*c), f, k))
        return obj('ayicik', *join(P)[:2], M['vc'], join(P)[2])
    def pose(s, J, root=None, head=(0, 0, 0), gaze=(0, 0), lid=0., squint=0., smile=.5, op=.3, brow=0., ang=0., wide=1., hands=('dur', 'dur'), hrot=((0, 0, 0), (0, 0, 0)), pup=1., tongue=0):
        """smile/op 0..1. hrot: el için (yaw,pitch,roll)."""
        root = root or Matrix(); J = {k: np.asarray(v, np.float32) for k, v in J.items()}; c, n, pl = J['che'], J['nek'], J['pel']
        up = nrm(n - pl); sh = [c + V3(x*.082, 0, 0) + up*.035 for x in (-1, 1)]; hp = [pl + V3(x*.052, 0, 0) for x in (-1, 1)]; arm = []; leg = []
        for i, x in enumerate((-1, 1)):
            e, w = ik(sh[i], J['hL' if i == 0 else 'hR'], .118, .108, J['po']*V3(x, 1, 1)); arm.append((sh[i], e, w))
            k, a = ik(hp[i], J['fL' if i == 0 else 'fR'], .135, .125, J['pk']*V3(x, 1, 1)); leg.append((hp[i], k, a))
        cr = np.append(CREAM, 1.); sk = np.append(SKIN, 0.)
        def body(p):
            F = Field(p); F.add(caps(p, pl, c, .098, .092), cr); F.add(caps(p, c, lerp(c, n, .6), .088, .062), cr, .03)
            for sh_, e, w in arm:
                F.add(caps(p, sh_, e, .046, .040), cr, .03); m = lerp(e, w, .45); F.add(caps(p, e, m, .041, .042), cr, .012); F.add(caps(p, m, w, .030, .024), sk, .004)
            for h, k, a in leg: F.add(caps(p, h, k, .060, .050), cr, .035); F.add(caps(p, k, a, .049, .036), cr, .015); F.add(ell(p, a + V3(0, 0, .004), (.036, .046, .036)), cr, .02)
            F.add(caps(p, lerp(c, n, .55), J['head'], .046, .05), sk, .012); wr = np.sin(p[..., 1]*95 + 3*np.sin(p[..., 0]*30))*.0022; F.d = F.d + wr*F.c[..., 3]; return F
        pts = np.stack([pl, c, n, *[q for l in arm+leg for q in l]]); lo, hi = pts.min(0) - .125, pts.max(0) + .125
        v, f, col = sdf_mesh(body, lo, hi, .0125); set_mesh(s.body.data, v, f, col); s.body.matrix_world = root
        HM = root @ xform(J['head'], *head); s.root.matrix_world = HM
        for (kind, x), o in s.hands.items():
            i = 0 if x < 0 else 1; o.hide_render = kind != hands[i]
            if not o.hide_render:
                d = arm[i][2] - arm[i][1]; yaw = math.atan2(d[0], -d[1]); pit = math.atan2(d[2], math.hypot(d[0], d[1])); r = hrot[i]
                o.matrix_world = root @ xform(arm[i][2], yaw*.5 + r[0], (pit if kind == 'ac' else 0) + r[1], r[2])
        bv = BVHTree.FromPolygons(v.tolist(), f.tolist()); nn = -nrm(np.cross(up, V3(1, 0, 0))); nn = nrm(nn + V3(0, -1.5, 0)*(up[1] < 0))
        for o, (x, h) in zip([*s.btn, s.patch], ((-.004, .012), (-.004, -.030), (.046, -.012))):
            a = Vector((c + V3(x, 0, 0) + up*h + nn*.4).tolist()); hit, no, *_ = bv.ray_cast(a, Vector((-nn).tolist()))
            o.hide_render = hit is None
            if hit: o.matrix_world = root @ Matrix.Translation(hit) @ no.to_track_quat('-Y', 'Z').to_matrix().to_4x4()
        s.look(gaze, lid, max(squint, .55*smile*op), pup); s.mouthset(0, -.066, lerp(.022, .043, max(0, smile))*wide, .050*op, .020*smile, teeth=.0, rim=.0021)
        s.brow(.056, .060, .024, .0042, .010*brow, .25*ang); return HM

BLK, BRN, WHT = srgb(40, 31, 30), srgb(196, 140, 88), srgb(255, 252, 247)
def calico(p, seed=0, s=1.):
    n = noise(p, 17*s, seed) + .45*noise(p, 41*s, seed+2); return lerp(lerp(BLK, srgb(70, 48, 38), smooth(noise(p, 60, 4), 0, 1)[..., None]), BRN, smooth(n, .16, .42)[..., None])
class Pekmez(Face):
    T = lambda **k: k
    STAND = T(che=(0, -.11, .185), hip=(0, .12, .185), head=(0, -.215, .30), fl=(-.05, -.13, .018), fr=(.05, -.13, .018), bl=(-.055, .15, .018), br=(.055, .15, .018), tail=(1.15, .10, 0))
    SIT = T(che=(0, -.02, .20), hip=(0, .10, .105), head=(0, -.075, .345), fl=(-.042, -.10, .018), fr=(.042, -.10, .018), bl=(-.10, .0, .018), br=(.10, .0, .018), tail=(1.1, .12, .0))
    LOAF = T(che=(0, -.05, .115), hip=(0, .15, .11), head=(0, -.11, .265), fl=(-.05, -.20, .022), fr=(.05, -.20, .022), bl=(-.11, .08, .02), br=(.11, .08, .02), tail=(1.9, .05, .5))
    CROUCH = T(che=(0, -.12, .105), hip=(0, .12, .17), head=(0, -.225, .175), fl=(-.06, -.21, .018), fr=(.06, -.21, .018), bl=(-.07, .13, .018), br=(.07, .13, .018), tail=(.75, .12, 0))
    CURL = T(che=(-.05, -.02, .085), hip=(.09, .05, .09), head=(-.07, -.13, .125), fl=(-.02, -.16, .02), fr=(.05, -.14, .02), bl=(.02, -.13, .02), br=(.13, -.13, .02), tail=(-.25, .0, -2.2))
    def __init__(s):
        s.coll = new_coll('PEKMEZ'); rng = s.rng = np.random.default_rng(9); s.root = empty('pek_bas')
        def col(p):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]; c = calico(p, 3)
            br = np.maximum(smooth(x, .004, .014)*smooth(x, .052, .036)*smooth(z, .028, .045), smooth(np.abs(x + .008), .066, .088)*smooth(z, .055, .01)*.9)
            c = lerp(lerp(BLK, srgb(64, 44, 36), smooth(noise(p, 55), 0, 1)[..., None]), BRN, np.clip(br, 0, 1)[..., None])
            bl = smooth(.0075 + .012*smooth(z, .05, -.01) - np.abs(x+.002), -.004, .004)*smooth(z, .085, .065); mz = smooth(.058 - np.hypot(x*.95, (z+.052)*1.25), -.007, .007)
            return lerp(c, WHT, (np.maximum(bl, np.maximum(mz, smooth(z, -.052, -.066)))*smooth(y, .0, -.03))[..., None])
        def head(p):
            F = Field(p); c = col(p); F.add(ell(p, (0, .0, .008), (.102, .092, .088)), c)
            for x in (-1, 1):
                F.add(ell(p, (x*.055, -.035, -.032), (.048, .045, .042)), c, .03); F.add(ell(p, (x*.0185, -.088, -.036), (.0235, .020, .0175)), c, .014)
                q = p - V3(x*.066, .004, .072); a = nrm(V3(x*.36, 0, .93)); o = V3(a[2], 0, -a[0]); h = q @ a; w = q @ o
                R = .040*np.clip(1 - h/.088, 0, 1)**.75 + .003; e = np.maximum(np.sqrt(w*w + (q[..., 1]*2.3)**2) - R, h-.088)*.7; F.add(np.maximum(e, -h-.03), c, .008)
                inn = np.sqrt(w*w + ((q[..., 1]+.024)*1.15)**2) - (R-.009); pk = smooth(inn, .003, -.004)*(h > -.004); F.sub(np.maximum(inn, -h-.0)*.7, .004)
                F.c[..., :3] = lerp(F.c[..., :3], srgb(236, 168, 156), (pk*(q[..., 1] < .008))[..., None])
            F.add(ell(p, (0, -.078, -.058), (.022, .019, .014)), c, .014); return F
        v, f, c = sdf_mesh(head, (-.13, -.13, -.1), (.13, .12, .19), .0045); obj('pek_kafa', v, f, M['skin'], c, s.root)
        nv, nf = sphere(20, 12); nv = nv*V3(.0105, .008, .0075); nv[:, 0] *= 1 + .35*np.clip(nv[:, 2]/.0075, -1, 1)
        s.lipc, s.browc = srgb(120, 70, 66), BLK; s.build('pk', s.root, v, f, (.043, .003), .0365, .0095, (srgb(206, 206, 104), srgb(112, 130, 54)), (srgb(58, 44, 40), srgb(150, 130, 118)), pupil=.56, slit=.86, lash=.0030)
        for o in (s.browL, s.browR): o.hide_render = True
        obj('pek_burun', nv, nf, M['lip'], srgb(238, 138, 138), s.root, (0, float(s.h(0., -.026))-.003, -.024))
        s.philt = obj('pek_w', v[:3], np.array([[0, 1, 2]]), M['lip'], c[:3], s.root); u = np.linspace(0, 1, 9); W = []
        for x in (-1, 1): W.append((*tube_geo(s.on(x*.021*u, -.034 - .0125*np.sin(u*2.6)**.9, .0005), .0011, 6), srgb(130, 84, 78)))
        set_mesh(s.philt.data, *join(W)); s.furhead(v, f, col, rng)
        W = []
        for x in (-1, 1):
            for k in range(6):
                a = V3(x*(.020+.004*(k % 3)), 0, -.032-.006*(k//2)); a[1] = s.h(a[0], a[2]); d = nrm(V3(x, -.12-.1*(k % 2), .22-.11*k)); t = np.linspace(0, 1, 6)[:, None]; W.append(a + d*t*(.10+.012*(k % 3)) + V3(0, .02, -.028)*t*t)
        W = np.stack(W); strands('biyik', W, np.tile(srgb(255, 252, 246), (len(W), 1)), [.0008, .0008, .0007, .0006, .0004, .0001], M['hair'], s.root)
        s.body = obj('pek_govde', v[:3], np.array([[0, 1, 2]]), M['skin'], c[:3]); s.setup(rng)
    def furhead(s, v, f, col, rng):
        n = 26000
        def w(c):
            x, y, z = c[:, 0], c[:, 1], c[:, 2]; e = np.minimum.reduce([np.hypot(np.abs(x)-.043, z-.003)]); return ((e > .0285) | (y > -.02))*(1. - .8*((z > .10) & (y < .0)))*((np.hypot(x, z+.024) > .011) | (y > 0))
        P, N = scatter(v, f, n, rng, w); C = col(P)*(.82+.36*rng.random((n, 1))); x, y, z = P.T; ear = smooth(z, .082, .105)
        side = smooth(np.abs(x), .045, .085)*(1-ear); L = .010 + .030*side + .012*smooth(z, .04, .08)*(1-ear) + .020*smooth(z, -.045, -.075) + .012*smooth(y, -.02, .05); L *= lerp(1, .55, smooth(np.hypot(x, z+.035), .045, .02)*(y < -.05)); L = lerp(L, .007, ear)*(.75+.5*rng.random(n))
        flow = nrm(np.stack([x*7, .35+0*x, (z-.0)*4 - .5*side], 1)); flow -= N*(flow*N).sum(1, keepdims=True)*.7; d = nrm(N*.45 + flow*.8 + rng.normal(size=(n, 3))*.14); t = np.linspace(0, 1, 4)[None, :, None]
        Q = P[:, None] + d[:, None]*t*L[:, None, None] + V3(0, .1, -1)*(t**2)*(L[:, None, None])*.28; strands('pek_kafa_kurk', Q, C, [.00085, .0008, .0006, .0001], M['fur'], s.root)
        lv, lf = sphere(36, 24); lv = lv*(s.r*1.045)
        for base, _, lids, sx, _h in s.eyes:  # göz kapağı tüyleri kapakla birlikte döner
            a, nn = scatter(lv, lf, 900, rng, lambda c: c[:, 2] > .0015); k = a@np.array(Matrix.Rotation(.55, 3, 'X'), np.float32).T + V3(*base.location); kc = col(k)*(.85+.3*rng.random((900, 1))); dd = nrm(nn*.35+V3(sx*.35, .15, -.1)-nn*((nn@V3(sx*.35, .15, -.1))[:, None])+rng.normal(size=(900, 3))*.12); tt = np.linspace(0, 1, 4)[None, :, None]
            strands('kapak_tuyu', a[:, None]+dd[:, None]*tt*.0085, kc, [.0008, .0007, .0005, .0001], M['fur'], lids[0])
        m = 260; X = np.repeat([-1, 1], m//2); a = np.stack([X*(.050+.022*rng.random(m)), -.016+0*X, .078+.03*rng.random(m)], 1); d = nrm(np.stack([X*.45+.3*rng.normal(size=m), -.5+0*X, 1+0*X], 1)); Q = a[:, None] + d[:, None]*t*(.026+.014*rng.random(m))[:, None, None]
        strands('kulak_tuyu', Q, np.tile(srgb(244, 226, 210), (m, 1)), [.0007, .0007, .0005, .0001], M['fur'], s.root)
    PARTS = [('govde', 13000, .050), ('gogus', 6500, .056), ('fl', 2000, .020), ('fr', 2000, .020), ('bl', 2600, .028), ('br', 2600, .028), ('pfl', 1100, .011), ('pfr', 1100, .011), ('pbl', 1100, .011), ('pbr', 1100, .011), ('kuyruk', 12000, .082)]
    def setup(s, rng):
        s.seed, C = {}, []
        for name, n, L in s.PARTS:
            h = rng.random(n); a = rng.random(n)*2*np.pi; rnd = rng.random(n); jit = rng.normal(size=(n, 3))
            if name in ('govde', 'kuyruk'): q = np.stack([np.cos(a)*.09, np.sin(a)*.09, h*.34 + (.9 if name == 'kuyruk' else 0)], 1); c = calico(q, 5, .8)
            elif name == 'gogus': c = np.tile(WHT, (n, 1))
            elif name[0] == 'p': c = np.tile(WHT, (n, 1))
            else: q = np.stack([np.cos(a)*.05, np.sin(a)*.05, h*.12 + ord(name[1])], 1); c = lerp(calico(q, 6, .9), WHT, smooth(h, .50, .66)[:, None])
            if name == 'kuyruk': c = lerp(c, BLK*1.3, (.55*smooth(h, .5, .8))[:, None])
            if name == 'govde': a_up = np.sin(a); c = lerp(c, WHT, (smooth(-a_up, .55, .85))[:, None])
            s.seed[name] = (h, a, L*(.65+.6*rnd), jit); C.append(c*(.80+.4*rng.random((n, 1))))
        n = sum(x[1] for x in s.PARTS); s.fur = strands('pek_kurk', np.zeros((n, 4, 3)), np.concatenate(C), [.0011, .0010, .0008, .0001], M['fur'])
    def tailpts(s, hip, che, tail, wave=0.):
        a0, da, yaw = tail; back = nrm((hip-che)*V3(1, 1, .0)+V3(0, 1e-5, 0)); p = hip + back*.075 + V3(0, 0, .01); P = [p]; ang, y = a0*.55, 0.
        for i in range(9):
            ang += da + (a0*.45/4 if i < 4 else 0); y += yaw/9 + wave*math.cos(i*.55); d = V3(back[0]*math.cos(y)-back[1]*math.sin(y), back[0]*math.sin(y)+back[1]*math.cos(y), 0)*math.cos(ang) + V3(0, 0, math.sin(ang)); p = p + d*.036; p = np.maximum(p, V3(-9, -9, .03)); P.append(p)
        return np.array(P, np.float32)
    def pose(s, J, root=None, head=(0, 0, 0), gaze=(0, 0), lid=0., squint=0., smile=.35, op=0., puff=0., pup=1., cross=0., wave=0., ear=0.):
        root = root or Matrix(); J = {k: np.asarray(v, np.float32) for k, v in J.items()}; c, h = J['che'], J['hip']; tl = s.tailpts(h, c, J['tail'], wave); leg = {}
        for n, o, x, up, l in (('fl', c, -1, (.0, .8, 0), (.085, .10)), ('fr', c, 1, (.0, .8, 0), (.085, .10)), ('bl', h, -1, (.5, -1, .2), (.095, .10)), ('br', h, 1, (.5, -1, .2), (.095, .10))):
            a = o + V3(x*(.046 if n[0] == 'f' else .055), 0, -.025); k, w = ik(a, J[n], *l, V3(x*up[0], up[1], up[2])); leg[n] = (a, k, w)
        nk = lerp(c, J['head'], .55)
        def body(p):
            F = Field(p); B = srgb(58, 42, 36); W = WHT*.92; F.add(caps(p, c, h, .078, .090), B); F.add(caps(p, c + V3(0, -.012, -.01), nk, .066, .056), W, .03); F.add(caps(p, c+V3(0, .02, .02), J['head'], .06, .06), B, .02)
            for n, (a, k, w) in leg.items():
                F.add(caps(p, a, k, .040 if n[0] == 'f' else .056, .030), B, .025); F.add(caps(p, k, w, .027, .023), W, .012); F.add(ell(p, w + V3(0, -.012, .002), (.029, .036, .022)), W, .012)
            for i in range(len(tl)-1): F.add(caps(p, tl[i], tl[i+1], .024, .024), B, .012)
            return F
        pts = np.concatenate([np.stack([c, h, J['head'], *[q for l in leg.values() for q in l]]), tl]); v, f, col = sdf_mesh(body, pts.min(0)-.11, pts.max(0)+.11, .0125); set_mesh(s.body.data, v, f, col); s.body.matrix_world = root
        seg = {'govde': (c, h, .078, .090), 'gogus': (c + V3(0, -.022, -.045), nk + V3(0, -.012, 0), .060, .058)}
        for n, (a, k, w) in leg.items(): seg[n] = (a, k, w); seg['p'+n] = w
        out = []; G = V3(0, 0, -1)
        for name, n, _ in s.PARTS:
            H, A, L, jit = s.seed[name]; L = L*(1+.45*puff)
            if name == 'kuyruk': P = tl; i = np.minimum((H*9).astype(int), 8); u = H*9 - i; o = P[i] + (P[i+1]-P[i])*u[:, None]; ax = nrm(np.gradient(P, axis=0))[i]; rr = np.full(n, .022); L = L*(.55+.75*np.sin(np.clip(H*1.15+.12, 0, 1)*math.pi)**.6)
            elif name[0] == 'p': o = np.tile(seg[name] + V3(0, -.012, .002), (n, 1)); ax = np.tile(V3(0, -1, 0), (n, 1)); rr = np.full(n, .024)
            else:
                sg = seg[name]
                if len(sg) == 3:
                    a, k, w = sg; lo = H < .5; o = np.where(lo[:, None], a+(k-a)*(H*2)[:, None], k+(w-k)*(H*2-1)[:, None]); ax = np.where(lo[:, None], nrm(k-a), nrm(w-k)); r0 = .040 if name[0] == 'f' else .056; rr = np.where(lo, lerp(r0, .030, H*2), lerp(.028, .024, H*2-1))
                else: a, b, r1, r2 = sg; o = a + (b-a)*H[:, None]; ax = np.tile(nrm(b-a), (n, 1)); rr = lerp(r1, r2, H)
            ref = V3(1, 0, 0) if name != 'kuyruk' else V3(.94, .33, .05); e1 = nrm(ref - ax*(ax@ref)[:, None]); e2 = np.cross(e1, ax); e2 *= np.where(name == 'govde' and e2[:, 2:].mean() < 0, -1, 1)
            if name[0] == 'p': nn = nrm(np.cos(A)[:, None]*e1 + np.sin(A)[:, None]*e2 + ax*((H*2-.7)[:, None])); o = o + nn*V3(.027, .034, .020)
            else:
                nn = np.cos(A)[:, None]*e1 + np.sin(A)[:, None]*e2
                if name == 'kuyruk': cap = np.clip((H-.9)/.1, 0, 1)[:, None]; nn = nrm(nn*(1-.9*cap**2)+ax*cap*1.2)
                if name in ('govde',): cap = np.clip((H-.86)/.14, 0, 1)[:, None]; nn = nrm(nn*(1-.8*cap**2)+ax*cap); 
                o = o + nn*(rr*.94)[:, None]
            fl = {'govde': ax*.9, 'gogus': -ax*.75, 'kuyruk': ax*.62}.get(name, ax*.9 if name[0] != 'p' else ax*.6); up = (.5+.6*puff) if name != 'kuyruk' else .85+.3*puff; d = nrm(nn*up + fl + jit*.16)
            t = V3(0, .36, .70, 1)[None, :, None]; g = {'kuyruk': .12, 'gogus': .35}.get(name, .30); Q = o[:, None] + d[:, None]*t*L[:, None, None] + G*(t**2)*L[:, None, None]*g; Q[..., 2] = np.maximum(Q[..., 2], .003); out.append(Q)
        move_strands(s.fur, np.concatenate(out)); s.fur.matrix_world = root; HM = root @ xform(J['head'], *head); s.root.matrix_world = HM
        s.look(gaze, lid, squint, pup, cross); s.mouthset(0, -.053, lerp(.012, .020, smile), .026*op, .006*smile, teeth=0, rim=.0012); s.lip.hide_render = op < .04; return HM

class Star(Face):
    def __init__(s):
        s.coll = new_coll('YILDIZ'); s.root = empty('yildiz'); R = .085; Y = srgb(255, 200, 70)
        def fn(p):
            a = np.arctan2(p[..., 0], p[..., 2]); r = np.hypot(p[..., 0], p[..., 2]); k = 2*np.pi/5; a = np.abs((a + k/2) % k - k/2); x, y = r*np.sin(a), r*np.cos(a)
            A, B = np.array([0, R]), np.array([math.sin(k/2), math.cos(k/2)])*R*.56; e = B-A; n = np.array([-e[1], e[0]])/np.hypot(*e); d2 = (x-A[0])*n[0] + (y-A[1])*n[1]; d2 = d2*(1 if (0-A[0])*n[0]+(0-A[1])*n[1] < 0 else -1)
            F = Field(p); w = np.maximum(d2+.018, -.03); q = np.abs(p[..., 1])*1.0; dd = np.sqrt(np.maximum(w, 0)**2 + q**2) - .018*1.0 - .012*smooth(r, .07, 0); F.add(dd, Y); return F
        v, f, c = sdf_mesh(fn, (-.1, -.045, -.09), (.1, .045, .1), .0035); rr = np.hypot(v[:, 0], v[:, 2]); c[:, :3] = lerp(srgb(255, 216, 92), srgb(255, 168, 34), smooth(rr, .01, .08)[:, None])
        ch = sum(np.exp(-(((v[:, 0]-x*.031)/.0085)**2+((v[:, 2]+.009)/.006)**2)) for x in (-1, 1))*(v[:, 1] < 0); c[:, :3] = lerp(c[:, :3], srgb(255, 130, 90), (.7*np.clip(ch, 0, 1))[:, None])
        s.me = obj('yildiz_m', v, f, M['star'], c, s.root); s.bsdf = next(n for n in M['star'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bvh = BVHTree.FromPolygons(v.tolist(), f.tolist()); s.xs = s.zs = np.arange(-.14, .1401, .004); s.H = np.array([[(lambda h: h.y if h else .0)(bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]) for z in s.zs] for x in s.xs])
        s.ey = [ball('y_goz', (.0062, .003, .0085), M['black'], s.on(np.float32(x*.0175), np.float32(.004), .001), s.root, n=16) for x in (-1, 1)]; s.hl = [ball('y_hl', (.002, .001, .0022), M['hl'], (-.0015, -.0032, .003), e, n=10) for e in s.ey]
        s.mo = obj('y_agiz', v[:3], np.array([[0, 1, 2]]), M['lip'], c[:3], s.root); s.cl = [obj('y_kapali', v[:3], np.array([[0, 1, 2]]), M['lip'], c[:3], s.root) for _ in range(2)]
        L = bpy.data.lights.new('yildiz_isik', 'POINT'); L.shadow_soft_size = .07; L.color = (1, .66, .26); s.light = link(bpy.data.objects.new('yildiz_isik', L), s.root); s.light.location = (0, -.10, 0)
        v, f = sphere(8, 6); s.dustm = (v, f); s.dust = obj('toz', v, f, M['glow'])
    def pose(s, loc, rot=(0, 0, 0), glow=1., smile=.6, lid=(0, 0), sc=1., light=9., op=0.):
        s.root.matrix_world = xform(loc, *rot) @ Matrix.Scale(sc, 4); s.bsdf.inputs['Emission Strength'].default_value = lerp(.06, .62, glow); s.light.data.energy = light*glow**1.6*sc; D = srgb(70, 36, 22)
        for i, x in enumerate((-1, 1)):
            l = lid[i]; s.ey[i].hide_render = s.hl[i].hide_render = l > .75; s.ey[i].scale = (1, 1, max(.1, 1-l)); s.cl[i].hide_render = l <= .75; u = np.linspace(-1, 1, 9)
            set_mesh(s.cl[i].data, *tube_geo(s.on(x*.0175+.0068*u, .002+.0045*(1-u*u), .001), .0013, 6), D)
        u = np.linspace(-1, 1, 13); set_mesh(s.mo.data, *tube_geo(s.on(.0115*u, -.0115+.0068*smile*(u*u-.5), .001), .0015+.003*op*(1-u*u), 6), D)
    def particles(s, P, r):
        v, f = s.dustm
        if len(P) == 0: s.dust.hide_render = True; return
        s.dust.hide_render = False; n, m = len(P), len(v); set_mesh(s.dust.data, (P[:, None]+v[None]*np.asarray(r)[:, None, None]).reshape(-1, 3), (f[None]+np.arange(n)[:, None, None]*m).reshape(-1, 3))
