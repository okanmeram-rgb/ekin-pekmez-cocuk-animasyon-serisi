// Karakter: kemikli ağ + kabuk tüy + parlak gözler + göz kapakları
import * as T from 'three';
const SH = 12;
const GLSL = `
float h31(vec3 p){p=fract(p*.3183099+vec3(.1,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
`;
export function malzeme(h, o = {}) { // h: kabuk yüksekliği 0..1 (0: deri)
  const m = h > 0 ? new T.MeshLambertMaterial({ vertexColors: true, transparent: true, depthWrite: false }) : new T.MeshStandardMaterial({ vertexColors: true, roughness: .82, metalness: 0 }); // kabuklar: Lambert + gök/yer ortam ışığı, tek örnekli gölge
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uH: { value: h }, uBoy: { value: o.boy ?? .1 }, uT: o.zaman, uIslak: { value: o.islak ?? 0 }, uKenar: o.kenar, uUst: o.ust || { value: new T.Color(.4, .5, .6) }, uAlt: o.alt || { value: new T.Color(.3, .3, .2) }, uSik: { value: o.sik ?? 62 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute float aF; attribute float aG; varying float vF; varying float vG; varying vec3 vR; uniform float uH,uBoy; uniform float uT;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
vF=aF; vG=aG; vR=position; float fl=aF*uBoy*uH; transformed+=normal*fl; transformed+=vec3(.0,-.35,-.25)*fl*uH*.8; transformed.x+=sin(uT*2.3+position.y*4.+position.z*3.)*fl*uH*.12;`);
    if (h > 0) s.fragmentShader = '#undef SHADOWMAP_TYPE_PCF_SOFT\n' + s.fragmentShader.replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\nirradiance+=mix(uAlt,uUst,smoothstep(-1.,1.,inverseTransformDirection(normal,viewMatrix).y));');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform vec3 uUst,uAlt;
varying float vF; varying float vG; varying vec3 vR; uniform float uH,uIslak,uSik; uniform vec3 uKenar;` + GLSL)
      .replace('#include <color_fragment>', `#include <color_fragment>
float al=1.;
if(uH>0.){ if(vF<.04) discard; vec3 q=vR*uSik; vec3 c=floor(q); float bl=9.; float bh=0.;
 for(int i=0;i<2;i++){ vec3 cc=c+vec3(i==1?(fract(q.x)>.5?1.:-1.):0.,0.,0.); float r=h31(cc); vec3 pt=cc+.5+.3*(vec3(h31(cc+7.),h31(cc+13.),h31(cc+29.))-.5); float d=length(q-pt); if(d<bl){bl=d;bh=r;} }
 float ht=.35+.65*bh; if(uH>ht) discard; float w=.82*(1.-.75*uH/ht); al=1.-smoothstep(w*.65,w,bl); if(al<.04) discard; diffuseColor.rgb*=(.62+.55*uH)*(.9+.22*bh); }
else diffuseColor.rgb*=1.-.3*min(1.,vF*1.4);
diffuseColor.a*=al;`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor=mix(mix(.86,.34,uIslak),.22,clamp(vG,0.,1.));`)
      .replace('#include <opaque_fragment>', `float nv=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.); outgoingLight+=uKenar*pow(nv,3.)*(.35+diffuseColor.rgb*1.4)*(.4+.6*clamp(normal.y*.5+.6,0.,1.));
#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => (h > 0 ? 'k' : 'd'); return m;
}
function gozDoku(iris) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512; const g = c.getContext('2d'); const a = d => d / 180 * 512; // v: kutuptan açı
  g.fillStyle = '#fffdf8'; g.fillRect(0, 0, 512, 512); const col = new T.Color('#' + iris), k = f => '#' + col.clone().multiplyScalar(f).getHexString();
  const gr = g.createLinearGradient(0, a(20), 0, a(47)); gr.addColorStop(0, k(.55)); gr.addColorStop(.75, k(1.5)); gr.addColorStop(1, k(.3)); g.fillStyle = gr; g.fillRect(0, 0, 512, a(46));
  for (let i = 0; i < 90; i++) { g.strokeStyle = i % 2 ? 'rgba(255,235,190,.22)' : 'rgba(0,0,0,.18)'; g.lineWidth = 2; const x = Math.random() * 512; g.beginPath(); g.moveTo(x, a(26)); g.lineTo(x + 6, a(44)); g.stroke(); }
  g.fillStyle = '#0b0809'; g.fillRect(0, 0, 512, a(29)); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.flipY = true; return t;
}
export class Karakter {
  static async yukle(ad, ort, kok = '/m/') {
    const j = await (await fetch(kok + ad + '.json')).json(), b = await (await fetch(kok + ad + '.bin')).arrayBuffer(); const k = new Karakter(); k.j = j; k.ad = ad; k.kok = new T.Group(); k.K = {}; k.P0 = {}; const Ks = [];
    for (const [n, p, u] of j.kemik) { const B = new T.Bone(); B.name = n; const v = new T.Vector3(...p), pu = u ? k.P0[u] : new T.Vector3(); B.position.copy(v).sub(pu); k.P0[n] = v; k.K[n] = B; B.userData.p = B.position.clone(); Ks.push(B); if (u) k.K[u].add(B); }
    k.kok.add(k.K.kok); k.kok.updateMatrixWorld(true); const A = (n, C) => new C(b, ...j.ofs[n]); const geo = (b, j) => { const A = (n, C) => new C(b, ...j.ofs[n]), g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(A('p', Float32Array), 3)); g.setAttribute('normal', new T.BufferAttribute(A('n', Float32Array), 3)); g.setAttribute('color', new T.BufferAttribute(A('c', Float32Array), 3)); g.setAttribute('skinIndex', new T.Uint8BufferAttribute(A('si', Uint8Array), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(A('sw', Float32Array), 4)); g.setAttribute('aF', new T.BufferAttribute(A('f', Float32Array), 1)); g.setAttribute('aG', new T.BufferAttribute(A('g', Float32Array), 1)); g.setIndex(new T.BufferAttribute(A('i', Uint32Array), 1)); return g; }; const g = geo(b, j);
    const sk = new T.Skeleton(Ks), tuylu = A('f', Float32Array).some(x => x > .05); const O = { zaman: ort.zaman, kenar: ort.kenar, ust: ort.ust, alt: ort.alt, islak: j.islak || 0, boy: .085 * (j.tuyb || 1), sik: 58 };
    let gk = g; if (tuylu) { const q = '/mk/' + ad, jk = await (await fetch(q + '.json')).json(); gk = geo(await (await fetch(q + '.bin')).arrayBuffer(), jk); const F = gk.attributes.aF.array, I = gk.index.array, N = []; for (let i = 0; i < I.length; i += 3) if (F[I[i]] > .03 || F[I[i + 1]] > .03 || F[I[i + 2]] > .03) N.push(I[i], I[i + 1], I[i + 2]); gk.setIndex(N); } // kürk katmanları: daha seyrek ağ, tüysüz üçgenler atılır
    for (let i = 0; i <= (tuylu ? SH : 0); i++) { const m = new T.SkinnedMesh(i ? gk : g, malzeme(i / SH, O)); m.bind(sk, new T.Matrix4()); m.frustumCulled = false; m.castShadow = i === 0; m.receiveShadow = true; m.renderOrder = i; k.kok.add(m); }
    k.kapak = []; k.gozler = [];
    for (const e of j.goz) for (const s of [1, -1]) {
      const pv = new T.Group(), c = new T.Vector3(e.c[0] * s, e.c[1], e.c[2]); pv.position.copy(c).sub(k.P0[e.k]); pv.lookAt; const y = new T.Vector3(e.yon[0] * s, e.yon[1], e.yon[2]).normalize(); pv.quaternion.setFromUnitVectors(new T.Vector3(0, 0, 1), y); k.K[e.k].add(pv);
      const sp = new T.SphereGeometry(e.r, 40, 32); sp.rotateX(Math.PI / 2); const gm = new T.Mesh(sp, new T.MeshPhysicalMaterial({ map: gozDoku(e.iris), roughness: .12, clearcoat: 1, clearcoatRoughness: .04 })); pv.add(gm); k.gozler.push(gm);
      const pr = (x, y, r) => { const q = new T.Mesh(new T.SphereGeometry(e.r * r, 12, 10), new T.MeshBasicMaterial({ color: '#ffffff' })); q.position.set(x, y, Math.sqrt(1 - x * x - y * y)).multiplyScalar(e.r * .985); q.scale.z = .3; pv.add(q); }; pr(.26, .36, .17); pr(-.24, -.2, .08);
      const kp = new T.Mesh(new T.SphereGeometry(e.r * 1.1, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), new T.MeshStandardMaterial({ color: new T.Color('#' + e.kapak).multiplyScalar(.82), roughness: .75, side: T.DoubleSide })); pv.add(kp); k.kapak.push(kp); gm.castShadow = false;
    }
    k.boy = j.hi[1] - j.lo[1]; if (j.tip === 'ari' || j.tip === 'kelebek') k.kanatYap(j.tip); k.kirp(0); return k;
  }
  kirp(a, kizgin = 0) { for (const q of this.kapak) q.rotation.x = -.95 + a * 2.45 + kizgin; }
  bak(x, y) { for (const q of this.gozler) q.rotation.set(-y, x, 0); }
  kanatYap(t) {
    this.knt = []; const sekil = (P) => { const s = new T.Shape(); s.moveTo(0, 0); for (const q of P) s.bezierCurveTo(...q); return new T.ShapeGeometry(s, 24); };
    const doku = t === 'kelebek' ? (() => { const c = document.createElement('canvas'); c.width = c.height = 512; return c; })() : null;
    for (const s of [1, -1]) for (const u of [0, 1]) {
      const pv = new T.Group(); let m;
      if (t === 'ari') { const g = sekil(u ? [[.15, .25, .5, .3, .55, .1], [.55, -.08, .2, -.12, 0, 0]] : [[.1, .5, .6, .75, .85, .5], [.95, .2, .4, -.05, 0, 0]]); m = new T.Mesh(g, new T.MeshPhysicalMaterial({ color: '#e8f6ff', transparent: true, opacity: .72, roughness: .15, side: T.DoubleSide, iridescence: .6 })); pv.position.set(.16 * s, .3, u ? -.12 : .05); m.rotation.set(-.5, 0, .3); }
      else {
        const P = u ? [[.2, .05, .85, -.05, .8, -.45], [.75, -.95, .35, -1.0, .2, -.7], [.1, -.5, 0, -.2, 0, 0]] : [[.1, .5, .6, 1.15, 1.15, 1.05], [1.45, .95, 1.1, .2, .75, .02], [.5, -.1, .2, -.05, 0, 0]]; const g = sekil(P), p = g.attributes.position, c = []; const R = (x, y) => Math.hypot(x, y);
        const g2 = new T.ShapeGeometry(g.parameters.shapes, 24); m = new T.Mesh(g, new T.MeshStandardMaterial({ map: kelebekDoku(u, P), roughness: .5, side: T.DoubleSide, emissive: '#ffffff', emissiveIntensity: .12 })); m.material.emissiveMap = m.material.map; pv.position.set(.06 * s, -.05, -.04);
      }
      if (s < 0) pv.scale.x = -1; pv.add(m); m.castShadow = true; this.K.govde.add(pv); this.knt.push([pv, s, u]);
    }
  }
}
function kelebekDoku(u, P) { // ShapeGeometry uv = xy; doku sarma ile [-.0..1.5] aralığına ölçeklenir
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'), X = x => x / 1.5 * 1024, Y = y => (1 - (y + (u ? 1.05 : .15)) / 1.5) * 1024; g.fillStyle = '#2a1838'; g.fillRect(0, 0, 1024, 1024);
  const yol = (k, ox, oy) => { g.beginPath(); const f = (x, y) => [X(ox + (x - ox) * k), Y(oy + (y - oy) * k)]; g.moveTo(...f(0, 0)); for (const q of P) g.bezierCurveTo(...f(q[0], q[1]), ...f(q[2], q[3]), ...f(q[4], q[5])); g.fill(); }; const o = u ? [.42, -.45] : [.62, .5];
  const gr = g.createRadialGradient(X(.05), Y(0), 20, X(.05), Y(0), 800); (u ? ['#ffe27a', '#ff9a4a', '#e0488a'] : ['#8fe6ff', '#3f9cf0', '#6a4ae0']).forEach((q, i) => gr.addColorStop(i / 2, q)); g.fillStyle = gr; yol(.84, ...o);
  g.strokeStyle = 'rgba(42,24,56,.75)'; g.lineWidth = 9; for (let i = 0; i < 6; i++) { const a = (u ? -1.45 : .12) + i * .25; g.beginPath(); g.moveTo(X(0), Y(0)); g.lineTo(X(Math.cos(a) * 1.5), Y(Math.sin(a) * 1.5)); g.stroke(); }
  g.fillStyle = '#fff6d0'; for (const [x, y, r] of u ? [[.66, -.62, 26], [.5, -.8, 20], [.72, -.42, 20]] : [[1.12, .88, 30], [1.05, .62, 26], [.92, .38, 22], [.9, .98, 20]]) { g.beginPath(); g.arc(X(x), Y(y), r, 0, 7); g.fill(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.repeat.set(1 / 1.5, 1 / 1.5); t.offset.set(0, (u ? 1.05 : .15) / 1.5); t.wrapS = t.wrapT = T.ClampToEdgeWrapping; return t;
}
