"""Ortak 3D yardımcıları: SDF modelleme, malzeme, saç/kürk, çizgi ve dekal."""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from skimage.measure import marching_cubes

V3 = lambda *a: np.array(a, np.float32)
def srgb(r, g, b):
    c = np.array([r, g, b], np.float32) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
def lerp(a, b, t): return a + (b - a) * t
def smooth(x, a=0., b=1.):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def nrm(v): return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def noise(p, s=1., seed=0):
    """Ucuz, yumuşak, tekrarlanabilir gürültü (-1..1)."""
    q = p * s + seed * 7.13
    return (np.sin(q[..., 0]*1.7 + 2*np.sin(q[..., 1]*1.1 + seed)) + np.sin(q[..., 1]*2.1 + 2*np.sin(q[..., 2]*1.3)) + np.sin(q[..., 2]*1.9 + 2*np.sin(q[..., 0]*.9))) / 3

# ---------- SDF ----------
def ell(p, c, r):
    r = np.asarray(r, np.float32); q = p - np.asarray(c, np.float32)
    a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1)
    return a * (a - 1) / np.maximum(b, 1e-6)
def caps(p, a, b, ra, rb):
    a = np.asarray(a, np.float32); ba = np.asarray(b, np.float32) - a; q = p - a
    h = np.clip(q @ ba / max(1e-9, float(ba @ ba)), 0, 1)
    return np.linalg.norm(q - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)
class Field:
    def __init__(s, p): s.p = p; s.d = np.full(p.shape[:-1], 9., np.float32); s.c = np.zeros(p.shape[:-1] + (4,), np.float32)
    def add(s, d, col, k=.02):
        col = np.asarray(col, np.float32)
        if col.shape[-1] == 3: col = np.concatenate([col, np.zeros(col.shape[:-1] + (1,), np.float32)], -1)
        h = np.clip(.5 + .5 * (s.d - d) / k, 0, 1)
        s.d = s.d * (1 - h) + d * h - k * h * (1 - h)
        hc = smooth(h, .25, .75)[..., None]; s.c = s.c * (1 - hc) + col * hc
    def sub(s, d, k=.01):
        h = np.clip(.5 - .5 * (s.d + d) / k, 0, 1); s.d = s.d * (1 - h) - d * h + k * h * (1 - h)
def sdf_mesh(fn, lo, hi, vox):
    lo = np.asarray(lo, np.float32); n = np.ceil((np.asarray(hi) - lo) / vox).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i], dtype=np.float32) * vox for i in range(3)], indexing='ij'), -1)
    v, f, _, _ = marching_cubes(fn(g).d, 0., gradient_direction='ascent')
    v = (v * vox + lo).astype(np.float32)
    return v, f[:, ::-1], fn(v).c

# ---------- mesh / nesne ----------
def set_mesh(me, v, f, col=None):
    """Aynı mesh verisini yeni geometriyle doldurur (kare başına çağrılır)."""
    me.clear_geometry(); f = np.asarray(f)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    k = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32))
    me.update(calc_edges=True); me.shade_smooth()
    if col is not None:
        col = np.asarray(col, np.float32)
        if col.ndim == 1: col = np.tile(col, (len(v), 1))
        if col.shape[1] == 3: col = np.concatenate([col, np.zeros((len(v), 1), np.float32)], 1)
        a = me.attributes.get('Col') or me.attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', col.ravel())
def link(o, parent=None, coll=None):
    (coll or CUR[0]).objects.link(o)
    if parent: o.parent = parent
    return o
CUR = [None]
def new_coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); CUR[0] = c; return c
def obj(name, v, f, mat, col=None, parent=None, loc=None):
    me = bpy.data.meshes.new(name); set_mesh(me, v, f, col); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); link(o, parent)
    if loc is not None: o.location = loc
    return o
def empty(name, parent=None): return link(bpy.data.objects.new(name, None), parent)

def sphere(nu=24, nv=12):
    v = [(0, 0, 1)]; f = []
    for i in range(1, nv):
        a = math.pi * i / nv
        v += [(math.sin(a)*math.cos(2*math.pi*j/nu), math.sin(a)*math.sin(2*math.pi*j/nu), math.cos(a)) for j in range(nu)]
    v.append((0, 0, -1)); L = len(v) - 1
    for j in range(nu):
        k = (j + 1) % nu; f += [(0, 1+j, 1+k), (L, L-nu+k, L-nu+j)]
        for i in range(nv - 2):
            a, b, c, d = 1+i*nu+j, 1+i*nu+k, 1+(i+1)*nu+k, 1+(i+1)*nu+j; f += [(a, d, c), (a, c, b)]
    return np.array(v, np.float32), np.array(f)
def ball(name, r, mat, loc=(0, 0, 0), parent=None, col=None, n=24):
    v, f = sphere(n, n // 2); return obj(name, v * np.asarray(r, np.float32), f, mat, col, parent, loc)
def box(name, size, mat, loc=(0, 0, 0), parent=None, bevel=.01, rot=None, col=None):
    s = np.asarray(size, np.float32) / 2
    v = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], np.float32) * s
    f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = obj(name, v, f, mat, col, parent, loc); o.data.shade_flat()
    if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3; o.data.shade_smooth(); o.modifiers.new('n', 'WEIGHTED_NORMAL')
    if rot: o.rotation_euler = rot
    return o
def tube_geo(p, r, n=8):
    """Nokta dizisi boyunca boru; r sayı ya da nokta başına yarıçap."""
    p = np.asarray(p, np.float32); m = len(p); r = np.broadcast_to(np.asarray(r, np.float32), (m,))
    t = nrm(np.gradient(p, axis=0)); ref = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0])
    u = nrm(np.cross(t[0], ref)); V = []
    for i in range(m):
        u = nrm(u - t[i] * (u @ t[i])); w = np.cross(t[i], u); a = np.linspace(0, 2*np.pi, n, endpoint=False)
        V.append(p[i] + r[i] * (np.cos(a)[:, None]*u + np.sin(a)[:, None]*w))
    V = np.concatenate(V + [p[:1], p[-1:]]); i = np.arange(m-1)[:, None]*n; j = np.arange(n); k = (j+1) % n
    f = [np.stack([i+j, i+k, i+n+k], -1).reshape(-1, 3), np.stack([i+j, i+n+k, i+n+j], -1).reshape(-1, 3),
         np.stack([np.full(n, m*n), k, j], -1), np.stack([np.full(n, m*n+1), (m-1)*n+j, (m-1)*n+k], -1)]
    return V.astype(np.float32), np.concatenate(f)
def join(parts):
    V, Fc, C, n = [], [], [], 0
    for v, f, c in parts:
        V.append(v); Fc.append(np.asarray(f) + n); n += len(v)
        c = np.asarray(c, np.float32); C.append(np.tile(c, (len(v), 1)) if c.ndim == 1 else c)
    return np.concatenate(V), np.concatenate(Fc), np.concatenate(C)

# ---------- malzeme ----------
def mat(name, col=None, rough=.6, emit=0., bump=None, sheen=0., coat=0., spec=.35, cloth=False, wood=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Coat Weight'].default_value = coat
    if col is None:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; src = a.outputs['Color']
        L.new(src, b.inputs['Base Color'])
        if emit: L.new(src, b.inputs['Emission Color'])
    else:
        c = (*[float(x) for x in col], 1); b.inputs['Base Color'].default_value = c; b.inputs['Emission Color'].default_value = c
    b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 2
        co = N.new('ShaderNodeTexCoord'); L.new(co.outputs['Object'], t.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = bump[1]; L.new(t.outputs[0], bp.inputs['Height'])
        if cloth: L.new(a.outputs['Alpha'], bp.inputs['Strength'])
        L.new(bp.outputs[0], b.inputs['Normal'])
    return m
def emat(name, col, s=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*[float(x) for x in col], 1); e.inputs[1].default_value = s
    L.new(e.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs[0]); return m

# ---------- saç / kürk ----------
def strands(name, P, C, R, mat, parent=None):
    """P: (n,k,3) noktalar, C: (n,3) renk, R: (k,) yarıçap."""
    n, k = P.shape[:2]; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n)
    c.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel())
    c.attributes.new('radius', 'FLOAT', 'POINT').data.foreach_set('value', np.broadcast_to(np.asarray(R, np.float32), (n, k)).ravel())
    col = np.concatenate([C, np.ones((n, 1))], 1).astype(np.float32)
    c.attributes.new('Col', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', col.ravel())
    c.materials.append(mat); o = bpy.data.objects.new(name, c); return link(o, parent)
def move_strands(o, P):
    o.data.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); o.data.update_tag()
def scatter(v, f, n, rng, weight=None):
    """Üçgen yüzeye eşit dağılımlı nokta ve normal."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; cr = np.cross(b-a, c-a); ar = np.linalg.norm(cr, axis=1)
    if weight is not None: ar = ar * weight((a+b+c)/3)
    i = rng.choice(len(f), n, p=ar/ar.sum()); u, w = rng.random((2, n)); s = u + w > 1; u[s], w[s] = 1-u[s], 1-w[s]
    return a[i] + u[:, None]*(b-a)[i] + w[:, None]*(c-a)[i], nrm(cr[i])

def xform(loc=(0, 0, 0), yaw=0., pitch=0., roll=0.):
    """Karakter yönü -Y. yaw>0: +X'e döner, pitch>0: yukarı bakar."""
    return Matrix.Translation(Vector([float(x) for x in loc])) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y')
def ik(a, c, l1, l2, pole):
    a, c, pole = (np.asarray(x, np.float32) for x in (a, c, pole)); d = c - a; L = float(np.linalg.norm(d)); m = min(L, (l1+l2)*.999)
    u = d / max(L, 1e-6); x = (l1*l1 - l2*l2 + m*m) / (2*m); h = math.sqrt(max(0, l1*l1 - x*x))
    w = pole - u * (pole @ u); return a + u*x + nrm(w)*h, a + u*m
