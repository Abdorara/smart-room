// The bar of Hdida: a real-time barbell. Everything is turned on a lathe from profiles, the faces carry our own lettering.
import * as T from 'three';
export { T };
export const KG = { p20: 20, p25: 25, p15: 15, p10: 10, p5: 5 };
const THICK = { p2: .034, p25: .065, p20: .054, p15: .042, p10: .034, p5: .026 }, R0 = .225, X0 = .657;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }, mix = (a, b, t) => a+(b-a)*t;
export const edgeColor = { p2: '#141415', p20: '#1236a6', p25: '#b81512', p15: '#f2b500', p10: '#0b7a3c', p5: '#dcd9d0' };

/* ---------- shapes ---------- */
// profile: [x, r, fillet] points; corners with a fillet become small arcs, so every edge catches the light
function smooth(P, n = 5) {
  const o = []; P.forEach((p, i) => { const f = p[2] || 0, a = P[i-1], b = P[i+1]; if (!f || !a || !b) { o.push([p[0], p[1]]); return; }
    const u = [a[0]-p[0], a[1]-p[1]], v = [b[0]-p[0], b[1]-p[1]], lu = Math.hypot(...u), lv = Math.hypot(...v), k = Math.min(f, lu*.49, lv*.49);
    const A = [p[0]+u[0]/lu*k, p[1]+u[1]/lu*k], B = [p[0]+v[0]/lv*k, p[1]+v[1]/lv*k];
    for (let j = 0; j <= n; j++) { const t = j/n, q = (1-t)*(1-t), w = 2*t*(1-t), e = t*t; o.push([A[0]*q+p[0]*w+B[0]*e, A[1]*q+p[1]*w+B[1]*e]); } });
  return o;
}
function lathe(P, seg, { uv = 'flat', R = R0, rep = [1, 1], n = 5, crease = .55 } = {}) {
  P = smooth(P, n); const pos = [], nor = [], tex = [], idx = []; let len = 0; const N = P.length-1, no = [];
  for (let i = 0; i < N; i++) { const dx = P[i+1][0]-P[i][0], dr = P[i+1][1]-P[i][1], l = Math.hypot(dx, dr) || 1; no.push([-dr/l, dx/l]); } // points outwards when the profile runs so that the matter is on the right
  const at = (i, s) => { const a = no[s], b = no[s === i ? i-1 : i]; if (!b || a[0]*b[0]+a[1]*b[1] < crease) return a; const x = a[0]+b[0], y = a[1]+b[1], l = Math.hypot(x, y); return [x/l, y/l]; };
  for (let s = 0; s < N; s++) { const base = pos.length/3; for (const i of [s, s+1]) { const [x, r] = P[i], m = at(i, s); const L = len+(i > s ? Math.hypot(P[s+1][0]-P[s][0], P[s+1][1]-P[s][1]) : 0);
      for (let k = 0; k <= seg; k++) { const a = k/seg*Math.PI*2, c = Math.cos(a), z = Math.sin(a); pos.push(x, r*c, r*z); nor.push(m[0], m[1]*c, m[1]*z);
        if (uv === 'flat') tex.push(.5-(m[0] >= -.001 ? 1 : -1)*r*z/(2*R), .5+r*c/(2*R)); else tex.push(uv === 'x' ? x*rep[0] : L*rep[0], k/seg*rep[1]); } }
    len += Math.hypot(P[s+1][0]-P[s][0], P[s+1][1]-P[s][1]); const w = seg+1;
    for (let k = 0; k < seg; k++) { const a = base+k, b = base+k+w; idx.push(a, a+1, b, b, a+1, b+1); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(tex, 2)); g.setIndex(idx); return g;
}
const both = (half) => [...half.map(p => [-p[0], p[1], p[2]]), ...half.slice().reverse()]; // left face, tread, right face: outside is up
const flip = P => P.slice().reverse();

/* ---------- the light of the hall ---------- */
function studio(R, { dark = 0 } = {}) {
  const s = new T.Scene(), box = (w, h, d, x, y, z, k, c = '#fff') => { const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, .4, 0); s.add(m); };
  s.add(new T.Mesh(new T.SphereGeometry(12, 32, 16), new T.MeshBasicMaterial({ color: new T.Color(dark ? '#000' : '#adaeb0').multiplyScalar(dark ? 0 : .95), side: T.BackSide })));
  box(5, 2.2, .05, 1.5, 6, 1.5, 9);        // large soft light above
  box(1.0, 5, .05, 7, 2.6, 5.2, 8);        // tall strip at the side of the camera
  box(.8, 5, .05, 2.4, 2.4, -7, 11);       // strip behind: the bright line along the edges
  box(3, 1.6, .05, -7, 2.6, 2, 3.4);
  box(2.6, 1.5, .05, 7, 2.6, -4.6, 5);      // what the steel of the hub sees
  box(.5, 6, .05, 7, .5, -1.2, 5);
  if (!dark) { box(1.1, 7, .05, 6, 1, 1.4, .02); box(6, .5, .05, 3, 3.2, 7, .02); box(5, 1.3, .05, 1, .1, -6.4, .03); } // black cards: without them steel looks like plastic
  const f = new T.Mesh(new T.CircleGeometry(12, 32), new T.MeshBasicMaterial({ color: '#55585e' })); f.rotation.x = -Math.PI/2; f.position.y = -1.2; s.add(f);
  const p = new T.PMREMGenerator(R), e = p.fromScene(s, .018).texture; p.dispose(); return e;
}

const GROUND = { v: 'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
  f: `varying vec3 w;uniform vec4 A,B;uniform float R1,K;
float cyl(vec4 s,vec2 p,float r){ float y=s.z, z=p.y-0., d=length(vec2(z,y)), al=asin(clamp(r/d,0.,1.)), t0=atan(z,y), a=clamp(t0-al,-1.5708,1.5708), b=clamp(t0+al,-1.5708,1.5708); float o=.5*(sin(b)-sin(a)); float g=max(d-r,0.)+abs(z)*.35+.004; float u=s.y-p.x, v=p.x-s.x; return o*clamp(.5*(u/sqrt(u*u+g*g)+v/sqrt(v*v+g*g)),0.,1.)*s.w; }
void main(){ float o=1.-(1.-cyl(A,w.xz,R1))*(1.-cyl(B,w.xz,R1)); o=pow(o,1.15); gl_FragColor=vec4(0.,0.,0.,o*K); }` };

export async function makeBar(canvas, { base = '', size = '', hi = false, seg = 96, aa = true, shadow = 2048, aniso = !matchMedia('(pointer:coarse)').matches, onLand = () => {}, onLift = () => {} } = {}) {
  const R = new T.WebGLRenderer({ canvas, alpha: true, antialias: aa, powerPreference: 'high-performance', preserveDrawingBuffer: !!self.still }); R.setClearColor(0, 0); R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1;
  R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(22, 1, .05, 30); const env = studio(R); scene.environment = env; scene.environmentIntensity = .50;
  const key = new T.DirectionalLight('#fff6ea', 2.5); key.castShadow = true; key.shadow.mapSize.set(shadow, shadow); key.shadow.bias = -.0004; key.shadow.normalBias = .0035; key.shadow.radius = 5; scene.add(key, key.target);
  const hemi = new T.HemisphereLight('#ffffff', '#ffcc00', .55); scene.add(hemi);
  const load = (n, srgb) => new Promise(r => new T.TextureLoader().load(base+n, t => { t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.name = n; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); r(t); }, undefined, () => r(null)));
  const ids = ['p2', 'p20', 'p25', 'p15', 'p10', 'p5'], maps = {}; const [cap, knurl, grain, puff] = await Promise.all([load('cap.webp', 1), load('knurl.webp'), load('grain.webp'), load('puff.webp')]);
  await Promise.all(ids.map(async k => { const [c, n, r] = await Promise.all([load(`${k}-c${size}.webp`, 1), load(`${k}-n${size}.webp`), load(`${k}-r${size}.webp`)]); maps[k] = { c, n, r }; }));
  for (const t of [knurl, grain]) if (t) t.wrapS = t.wrapT = T.RepeatWrapping;

  /* materials */
  const Metal = aniso ? T.MeshPhysicalMaterial : T.MeshStandardMaterial, steel = (o = {}) => new Metal({ color: '#c9ccd0', metalness: 1, roughness: .26, ...(aniso ? { anisotropy: .55, anisotropyRotation: Math.PI/2 } : {}), envMap: env, envMapIntensity: 1.15, ...o }); // brushed on the lathe
  const mSleeve = steel(aniso ? { color: '#b9bcc0', roughness: .15, anisotropy: .25 } : { color: '#d4d5d6', roughness: .33 }), mHub = steel({ color: '#d2d6da', roughness: .27 }), mGrip = new T.MeshStandardMaterial({ color: '#9a9da2', metalness: 1, roughness: .36, normalMap: knurl, normalScale: new T.Vector2(.9, .9), envMap: env, envMapIntensity: .9 }), mBolt = new T.MeshStandardMaterial({ color: '#2b2c2f', metalness: 1, roughness: .35 });
  const bend = { value: 0 }; mGrip.onBeforeCompile = s => { s.uniforms.uB = bend; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uB;').replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat bd=max(abs(transformed.x)-.2,0.); transformed.y -= uB*bd*bd;'); };

  /* the bar */
  const root = new T.Group(); scene.add(root); const mesh = (g, m, p, cast = true) => { const o = new T.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; p && p.add(o); return o; };
  const grip = mesh(lathe([[-.652, .0125], [-.65, .014, .001], [.65, .014, .001], [.652, .0125]], 40, { uv: 'x', rep: [120, 14] }), mGrip, root);
  { // more points along the grip so that it can bend
    const g = new T.CylinderGeometry(.014, .014, 1.3, 40, 60, true); g.rotateZ(Math.PI/2); const u = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, p.getX(i)*120, u.getX(i)*14); grip.geometry = g; }
  for (const x of [-.455, .455]) { const m = mesh(lathe([[-.004, .0139], [-.003, .0143, .0005], [.003, .0143, .0005], [.004, .0139]], 40), steel(), root); m.position.x = x; m.userData.ring = 1; }
  const ends = [1, -1].map(s => { const g = new T.Group(); root.add(g); g.userData.s = s; const i = new T.Group(); i.scale.x = s; g.add(i); // s mirrors the far side
    const parts = [[lathe([[.632, .014], [.632, .026, .002], [.640, .0375, .003], [.655, .0375, .0025], [.6555, .025]], seg), mSleeve], [lathe([[.655, .02495], [1.0665, .02495, .0012], [1.070, .0215, .0012], [1.070, .0186], [1.0672, .0184]], seg, { uv: 'len' }), mSleeve]];
    parts.forEach(([a, m]) => { const o = mesh(a, s > 0 ? m : m.clone(), i); if (s < 0) o.material.side = T.DoubleSide; }); 
    const c = mesh(new T.CircleGeometry(.0186, 48), new T.MeshStandardMaterial({ map: cap, roughness: .42, metalness: .1, side: T.DoubleSide }), i); c.rotation.y = Math.PI/2; c.position.x = 1.0675; return g; });

  /* the plates */
  function plate(k) {
    const g = new T.Group(), t = THICK[k]/2, s = k === 'p5', S = seg*(hi ? 2 : 1);
    const rub = s ? [[t-.0015, .0445], [t-.0004, .0535, .002], [t-.0052, .0585, .003], [t-.0052, .0975, .003], [t, .102, .002], [t, .114, .0075]] : [[t-.0015, .0735], [t-.0004, .098, .003], [t-Math.min(.008, t*.35), .1085, .005], [t-Math.min(.008, t*.35), .1845, .005], [t, .1945, .004], [t, .225, .0105]];
    const face = lathe(both(rub), S, { n: hi ? 9 : seg < 80 ? 3 : 5 });
    // the tread gets a picture of its own: faces first, then the outer band
    const m = new T.MeshStandardMaterial({ map: maps[k].c, normalMap: maps[k].n, roughnessMap: maps[k].r, roughness: 1, metalness: 0, normalScale: new T.Vector2(1, 1), envMapIntensity: 1 }); if (k === 'p2') m.envMapIntensity = 1.25;
    const e = new T.MeshStandardMaterial({ color: edgeColor[k], roughness: .62, normalMap: grain, normalScale: new T.Vector2(.35, .35) }), nb = { value: new T.Vector2(1, 0) }; g.userData.nb = nb;
    e.onBeforeCompile = o => { o.uniforms.uN = nb; o.uniforms.uT = { value: t }; o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nvarying float vX;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvX = position.x;'); // the thin dark line where two plates touch
      o.fragmentShader = o.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vX;uniform vec2 uN;uniform float uT;').replace('#include <aomap_fragment>', 'float sL=mix(1.,smoothstep(0.,.0085,uT+vX),uN.x)*mix(1.,smoothstep(0.,.0085,uT-vX),uN.y); sL=mix(.10,1.,sL); reflectedLight.directDiffuse*=sL; reflectedLight.indirectDiffuse*=sL; reflectedLight.directSpecular*=sL; reflectedLight.indirectSpecular*=sL;'); };
    // split by the radius: where the surface looks sideways the flat picture would be stretched
    const no = face.attributes.normal, ix = face.index.array, A = [], B = []; for (let i = 0; i < ix.length; i += 3) (Math.abs(no.getX(ix[i]))+Math.abs(no.getX(ix[i+1]))+Math.abs(no.getX(ix[i+2])) > .5 ? A : B).push(ix[i], ix[i+1], ix[i+2]);
    const f1 = face.clone(), f2 = face.clone(); f1.setIndex(A); f2.setIndex(B); { const p = f2.attributes.position, u = f2.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i)*26, (i%(S+1))/S*36); }
    mesh(f1, m, g); mesh(f2, e, g);
    const h = s ? .0445 : .0735; mesh(lathe(both([[t-.004, .0253], [t+.0002, .0268, .001], [t+.0002, h*.80, .0006], [t-.0008, h*.81, .0004], [t-.0008, h*.835, .0004], [t+.0002, h*.845, .0006], [t+.0002, h, .001], [t-.003, h+.0002]]), S), mHub, g); mesh(flipG(lathe([[-t, .0253], [t, .0253]], 48)), mHub, g, false);
    if (!s) { const P = [], N = [], X = []; for (const f of [1, -1]) for (let i = 0; i < 5; i++) { const a = i/5*Math.PI*2+.3, b = lathe([[0, .0052], [.0010, .0048, .0004], [.0010, .0030], [-.0010, .0028], [-.0010, .0001]], seg < 80 ? 10 : 18, { n: 2 }), p = b.attributes.position, n = b.attributes.normal, o = P.length/3;
        for (let j = 0; j < p.count; j++) { P.push(f*(p.getX(j)+t+.0002), p.getY(j)+Math.cos(a)*.0445, p.getZ(j)+Math.sin(a)*.0445); N.push(f*n.getX(j), n.getY(j), n.getZ(j)); } const q = b.index.array; for (let j = 0; j < q.length; j += 3) f > 0 ? X.push(o+q[j], o+q[j+1], o+q[j+2]) : X.push(o+q[j], o+q[j+2], o+q[j+1]); }
      const b = new T.BufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(P, 3)); b.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); b.setIndex(X); mesh(b, mBolt, g, false); }
    Object.assign(g.userData, { k, t }); return g;
  }
  function flipG(g) { const a = g.index.array; for (let i = 0; i < a.length; i += 3) { const q = a[i]; a[i] = a[i+1]; a[i+1] = q; } const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); return g; }
  const near = {}, far = {}; for (const k of ids) { near[k] = plate(k); far[k] = near[k].clone(); ends[0].add(near[k]); ends[1].add(far[k]); }

  /* the collar that closes the bar before a lift */
  const mAl = new T.MeshStandardMaterial({ color: '#17181a', metalness: .85, roughness: .38 }), mLev = new T.MeshStandardMaterial({ color: '#f2b500', roughness: .45 });
  const clampOf = () => { const g = new T.Group(); mesh(lathe(both([[.011, .0254], [.0135, .029, .001], [.0135, .0415, .001], [.0105, .0445, .002]]), seg), mAl, g); mesh(flipG(lathe([[-.0135, .0254], [.0135, .0254]], 48)), mAl, g, false); const l = mesh(new T.BoxGeometry(.017, .012, .062, 1, 1, 1), mLev, g); l.position.set(0, .0475, .008); l.rotation.x = .12; const q = mesh(new T.CylinderGeometry(.006, .006, .024, 20), mSleeve, g); q.rotation.z = Math.PI/2; q.position.set(0, .046, -.024); return g; };
  const lockN = clampOf(), lockF = lockN.clone(); ends[0].add(lockN); ends[1].add(lockF);

  /* the ground */
  const gm = new T.ShaderMaterial({ uniforms: { A: { value: new T.Vector4() }, B: { value: new T.Vector4() }, R1: { value: R0 }, K: { value: .62 } }, vertexShader: GROUND.v, fragmentShader: GROUND.f, transparent: true, depthWrite: false });
  const floor = new T.Mesh(new T.PlaneGeometry(9, 9), gm); floor.rotation.x = -Math.PI/2; floor.position.y = .0005; scene.add(floor);
  const sm = new T.ShadowMaterial({ opacity: .30 }), fl2 = new T.Mesh(new T.PlaneGeometry(9, 9), sm); fl2.rotation.x = -Math.PI/2; fl2.receiveShadow = true; scene.add(fl2);

  /* chalk dust */
  const ND = 240, dg = new T.BufferGeometry(), dp = new Float32Array(ND*3), da = new Float32Array(ND*4), D = []; dg.setAttribute('position', new T.BufferAttribute(dp, 3)); dg.setAttribute('q', new T.BufferAttribute(da, 4));
  const dm = new T.ShaderMaterial({ uniforms: { m: { value: puff }, H: { value: 900 }, C: { value: new T.Color('#fffdf8') } }, transparent: true, depthWrite: false, vertexShader: 'attribute vec4 q;uniform float H;varying vec4 v;void main(){v=q;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=q.x*H*projectionMatrix[1][1]*.5/-p.z;}',
    fragmentShader: 'uniform sampler2D m;uniform vec3 C;varying vec4 v;void main(){vec2 u=gl_PointCoord-.5;float c=cos(v.z),s=sin(v.z);u=vec2(c*u.x-s*u.y,s*u.x+c*u.y);if(dot(u,u)>.25)discard;float a=v.w<0.?smoothstep(.25,.05,dot(u,u)):texture2D(m,(u*.96+.5)*.5+vec2(mod(floor(v.w),2.),floor(v.w*.5))*.5).r;a*=v.y;gl_FragColor=vec4(C,a);\n#include <colorspace_fragment>\n}' });
  const dust = new T.Points(dg, dm); dust.frustumCulled = false; dust.renderOrder = 9; scene.add(dust); let seed = 1; const rnd = () => { seed = (seed*16807)%2147483647; return seed/2147483647; };
  function burst(x, power = 1, small = false, y0 = null) {
    for (let i = 0; i < 46; i++) { const a = rnd()*Math.PI*2, r = small ? .09+.03*rnd() : .16+.07*rnd(), big = i < 26, v = (big ? .25+.65*rnd() : .5+1.7*rnd())*power; D.push({ x: x+(rnd()-.5)*.03, y: root.position.y+Math.cos(a)*r, z: Math.sin(a)*r, vx: (rnd()-.35)*.5*power, vy: Math.cos(a)*v+.12, vz: Math.sin(a)*v, s: big ? .07+.08*rnd() : .003+.004*rnd(), g: big ? .20+.16*rnd() : 0, a: big ? .16+.14*rnd() : .85, r: rnd()*6, w: (rnd()-.5)*1.4, n: big ? Math.floor(rnd()*4) : -1, t: 0, l: big ? .9+1.3*rnd() : .5+.7*rnd() }); }
    if (y0 !== null) for (let i = 0; i < 30; i++) { const s = rnd() > .5 ? 1 : -1, v = (.5+1.4*rnd())*power; D.push({ x: x+(rnd()-.5)*.25, y: .02+.03*rnd(), z: s*.04, vx: (rnd()-.5)*.6, vy: .05+.25*rnd(), vz: s*v, s: .08+.07*rnd(), g: .3+.2*rnd(), a: .20+.12*rnd(), r: rnd()*6, w: (rnd()-.5), n: Math.floor(rnd()*4), t: 0, l: 1+1.2*rnd() }); }
    if (D.length > ND) D.splice(0, D.length-ND);
  }

  /* ---------- state ---------- */
  const S = { stack: [], lift: 0, lock: 0, bend: 0, bv: 0, shake: 0, sv: 0, az: 0, view: null, rack: {}, page: new T.Color('#111'), W: 1, H: 1, dpr: 1, tremble: 0, tw: 0, dust: 1, D };
  const pl = {}; for (const k of ids) pl[k] = { k, on: k === 'p2', tr: null, pos: new T.Vector3(), q: new T.Quaternion(), s: 1, spin: (rnd()-.5)*.5, fx: 0 };
  const kgOf = () => 20+S.stack.reduce((a, k) => a+2*KG[k], 0);
  const slot = (k, list = S.stack) => { let x = X0+THICK.p2; for (const j of list) { if (j === k) return x+THICK[k]/2; x += THICK[j]; } return x+THICK[k]/2; }, outer = (list = S.stack) => X0+THICK.p2+list.reduce((a, j) => a+THICK[j], 0);
  let clock = 0, free = 0; const jobs = [], events = []; const FLY = .34, IN = .15;
  const later = (t, f) => events.push({ t, f });
  function add(k, now) { if (S.stack.includes(k) || pl[k].tr) return; if (now) { S.stack.push(k); pl[k].on = true; pl[k].tr = null; onLand(k, 1, true); return; } jobs.push({ add: k }); }
  function remove(k) { jobs.push({ rem: k }); }
  function toggle(k) { const last = [...jobs].reverse().find(j => j.add === k || j.rem === k), on = last ? !!last.add : S.stack.includes(k); on ? remove(k) : add(k); return !on; }
  function start(j) {
    if (j.add) { const k = j.add; if (S.stack.includes(k)) return; S.stack.push(k); const p = pl[k]; p.spin = (rnd()-.5)*.5; p.tr = { kind: 'in', t0: clock }; free = clock+.17; later(clock+FLY+IN, () => { p.tr = null; p.on = true; land(k, k === 'p5' ? .6 : .7+KG[k]/50); onLand(k, 1); }); }
    else { const k = j.rem, i = S.stack.indexOf(k); if (i < 0) return; const outs = S.stack.slice(i+1), was = {}; for (const q of [k, ...outs]) was[q] = slot(q); S.stack.splice(i, 1); const off = 1.13-(was[k]-THICK[k]/2);
      pl[k].tr = { kind: 'out', t0: clock, x: was[k], off }; later(clock+.60, () => { pl[k].tr = null; pl[k].on = false; }); later(clock+.10, () => onLand(k, 0)); free = clock+.30;
      outs.forEach((q, n) => { pl[q].tr = { kind: 'step', t0: clock, x: was[q], off, to: slot(q), d: .30+n*.05 }; later(clock+.30+n*.05+.17, () => { pl[q].tr = null; land(q, .45); }); free = clock+.30+n*.05+.2; }); }
  }
  function land(k, p) { S.bv += p*.9; S.sv += p; S.hit = clock; S.last = p; if (S.dust) { burst(slot(k)-THICK[k]/2, .55+p*.5, k === 'p5'); burst(-(slot(k)-THICK[k]/2), .5+p*.4, k === 'p5'); } }
  function thud(p) { S.sv += 1.6*p; S.bv -= 3*p; S.hit = clock; if (S.dust) { burst(.8, .6*p, false, 1); burst(-.8, .6*p, false, 1); } }

  /* where a point of the page lies in the room */
  const v3 = new T.Vector3(), qF = new T.Quaternion(), mL = new T.Matrix4(), I = new T.Quaternion(), ax = new T.Vector3(1, 0, 0), qs = new T.Quaternion();
  function spotOf(k, out) { // the bar may bend, the rack stands still
     const r = S.rack[k]; if (!r) return null; const d = .9; v3.set(r.x/S.W*2-1, 1-r.y/S.H*2, .5).unproject(cam).sub(cam.position).normalize(); const f = cam.getWorldDirection(new T.Vector3()); v3.multiplyScalar(d/v3.dot(f)); ends[0].updateWorldMatrix(true, false); ends[0].worldToLocal(out.pos.copy(cam.position).add(v3)); const vis = 2*d*Math.tan(cam.fov*Math.PI/360)/S.H; out.s = r.d*vis/(2*(k === 'p5' ? .160 : R0)); // the disc looks at the viewer, a little from the side
    mL.lookAt(cam.position, new T.Vector3().copy(cam.position).add(v3), cam.up); out.q.setFromRotationMatrix(mL).multiply(qF.setFromAxisAngle(new T.Vector3(0, 1, 0), -Math.PI/2+.0)).multiply(qs.setFromAxisAngle(new T.Vector3(0, 1, 0), r.yaw ?? .42)).premultiply(ends[0].getWorldQuaternion(qs).invert()); return out; }
  const sp = { pos: new T.Vector3(), q: new T.Quaternion(), s: 1 }, P1 = new T.Vector3(), eIn = t => t*t*t, eOut = t => 1-Math.pow(1-t, 3), eIO = t => t < .5 ? 4*t*t*t : 1-Math.pow(-2*t+2, 3)/2;
  function placePlates() {
    for (const k of ids) { const p = pl[k], n = near[k], f = far[k], tr = p.tr; n.visible = f.visible = true; let fx = 0, fy = 0, fz = 0;
      const rest = k === 'p2' ? X0+THICK.p2/2 : S.stack.includes(k) ? slot(k) : 0;
      if (!tr && rest) { n.position.set(rest, 0, 0); n.quaternion.setFromAxisAngle(ax, p.spin); n.scale.setScalar(1); fx = -rest; }
      else { spotOf(k, sp); if (!tr) { n.position.copy(sp.pos); n.quaternion.copy(sp.q); n.scale.setScalar(sp.s); f.visible = false; n.visible = !!S.rack[k] && (S.rackShow ?? 1) > .01; }
        else { const t = clock-tr.t0; let u, x;
          if (tr.kind === 'in') { P1.set(1.20+THICK[k], 0, 0); u = eIO(cl(t/FLY)); const w = eIn(cl((t-FLY*.86)/(FLY*.14+IN))); x = mix(P1.x, rest, w); n.position.lerpVectors(sp.pos, P1, u); n.position.y += Math.sin(Math.PI*u)*.10; n.position.x = mix(sp.pos.x, x, u); n.quaternion.slerpQuaternions(sp.q, qs.setFromAxisAngle(ax, p.spin), u); n.scale.setScalar(mix(sp.s, 1, u)); fx = -x; fy = (1-u)*1.6; fz = (1-u)*-.3; }
          else if (tr.kind === 'out') { const a = eIO(cl(t/.24)); x = tr.x+tr.off*a+.02*a; u = eIO(cl((t-.20)/.40)); P1.set(x, 0, 0); n.position.lerpVectors(P1, sp.pos, u); n.position.y += Math.sin(Math.PI*u)*.10; n.quaternion.setFromAxisAngle(ax, p.spin).slerp(sp.q, u); n.scale.setScalar(mix(1, sp.s, u)); fx = -x; fy = u*1.8; fz = -u*.3; }
          else { const a = eIO(cl(t/.24)), b = eIn(cl((t-tr.d)/.17)); x = b > 0 ? mix(tr.x+tr.off+.02, tr.to, b) : tr.x+(tr.off+.02)*a; n.position.set(x, 0, 0); n.quaternion.setFromAxisAngle(ax, p.spin); n.scale.setScalar(1); fx = -x; } } }
      if (f.visible) { f.position.set(fx, fy, fz); f.quaternion.setFromAxisAngle(ax, p.spin+1); f.scale.setScalar(1); }
    }
    const seated = ['p2', ...S.stack.filter(k => !pl[k].tr)]; for (const k of ids) { const i = seated.indexOf(k); near[k].userData.nb.value.set(i > 0 ? 1 : 0, i >= 0 && i < seated.length-1 && !(seated[i+1] === 'p5') ? 1 : 0); }
    const o = outer(), c = eIO(cl(S.lock)), lx = mix(1.42, o+.0145, c); lockN.position.x = lx; lockF.position.x = -lx; lockN.visible = lockF.visible = c > .02;
  }
  const LIFT = 1.12;
  function pose() {
    const l = S.lift, e = l < .12 ? 0 : (l-.12)/.88, load = (kgOf()-20)/150, h = LIFT*(e < 1 ? ss(0, 1, e)*.55+e*.45 : 1); S.h = h;
    const B = S.bend*.05+(cl(l/.12)*(1-cl((l-.9)/.1)*.45))*(.010+.075*load); bend.value = B; const drop = B*.207, slope = B*.91;
    // the hands pull the middle up while the plates still stand on the floor
    root.position.y = R0+Math.max(h, drop*(l > 0 ? 1 : 0))+S.tw*.0012*(1+2*load)*(l > .1 ? 1 : 0); if (h > 0) root.position.y = R0+drop+h+S.tw*.0014*(.4+2*load);
    ends.forEach(g => { const s = g.userData.s; g.rotation.z = -s*slope; const px = s*.655; g.position.set(px-px*Math.cos(slope), -drop+px*Math.sin(s*slope), 0); });
    root.children.forEach(o => { if (o.userData.ring) o.position.y = -B*Math.pow(Math.max(Math.abs(o.position.x)-.2, 0), 2); });
  }
  /* ---------- camera ---------- */
  const VIEW = { // az: angle from the bar's own direction, el: height, d: distance, tx/ty: what stands in the middle of the picture, sx/sy: moved on the page
    phone: { az: 33, el: 9, d: 3.72, fov: 17, x: .84, y: .225, sx: .045, sy: .045 }, wide: { az: 40, el: 8, d: 3.9, fov: 17, x: .64, y: .225, sx: .10, sy: -.03 } };
  const UP = { phone: { az: 47, el: 1.5, d: 3.9, fov: 20, x: .70, y: .225, sx: .02, sy: .17 }, wide: { az: 66, el: 1, d: 4.9, fov: 20, x: .10, y: .225, sx: 0, sy: .24 } };
  function camera() {
    const name = S.W/S.H < .86 ? 'phone' : 'wide', a = S.fit ? { ...VIEW[name], ...S.fit } : VIEW[name], b = name === 'phone' ? { ...UP.phone, d: UP.phone.d*Math.min(1, Math.pow(.47/(S.W/S.H), .45)) } : UP.wide, l = cl((S.lift-.08)/.92), t = ss(0, 1, l), g = k => mix(a[k], b[k], t); let v = { az: g('az')+S.az, el: g('el'), d: g('d'), fov: g('fov'), x: g('x'), y: a.y+(S.h || 0), sx: g('sx'), sy: g('sy') }; if (S.view) v = { ...v, ...S.view };
    const A = v.az*Math.PI/180, E = v.el*Math.PI/180; cam.fov = v.fov; cam.aspect = S.W/S.H; const sh = S.shake*.004; cam.position.set(v.x+v.d*Math.cos(A)*Math.cos(E), v.y+v.d*Math.sin(E)+sh, v.d*Math.sin(A)*Math.cos(E)); cam.lookAt(v.x, v.y+sh*.4, 0); if (v.roll) cam.rotateZ(v.roll);
    cam.setViewOffset(S.W, S.H, -v.sx*S.W, v.sy*S.H, S.W, S.H); if (S.jit) cam.setViewOffset(S.W, S.H, -v.sx*S.W+S.jit[0], v.sy*S.H+S.jit[1], S.W, S.H); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); S.v = v;
    const kx = v.x > .5 ? .75 : v.x; key.target.position.set(kx, .2+(S.h || 0)*.8, 0); key.position.set(kx+1.5, 3.4+(S.h || 0)*.6, 1.9).addScaledVector(new T.Vector3(1, 0, 0), 0); const c = key.shadow.camera, w = v.sh || (name === 'phone' && l < .3 ? .75 : 1.5); if (c.right !== w) { c.left = -w; c.right = w; c.top = w; c.bottom = -w; c.near = .5; c.far = 7; c.updateProjectionMatrix(); }
  }
  function step(dt) { // the clock of the bar
    dt = Math.max(0, dt); clock += dt; if (jobs.length && clock >= free) start(jobs.shift()); events.sort((a, b) => a.t-b.t); while (events.length && events[0].t <= clock) events.shift().f();
    S.bv += (-S.bend*420-S.bv*9)*dt; S.bend += S.bv*dt; S.sv += (-S.shake*620-S.sv*13)*dt; S.shake += S.sv*dt*14; S.tw = S.tremble*(Math.sin(clock*61)+.6*Math.sin(clock*97+1));
    for (let i = D.length-1; i >= 0; i--) { const d = D[i]; d.t += dt; if (d.t > d.l) { D.splice(i, 1); continue; } const k = Math.exp(-(d.n < 0 ? 2.2 : 4.6)*dt); d.vx *= k; d.vy *= k; d.vz *= k; d.vy += (d.n < 0 ? -2.2 : .05)*dt; d.x += d.vx*dt; d.y = Math.max(.008, d.y+d.vy*dt); d.z += d.vz*dt; d.r += d.w*dt; d.s += d.g*dt*Math.exp(-d.t*1.6); }
    return S.live = jobs.length || events.length || D.length || Math.abs(S.sv)+Math.abs(S.bv) > .02 || S.tremble > .01 ? 2 : 0;
  }
  function place() { pose(); camera(); placePlates();
    const o = outer(), up = root.position.y; gm.uniforms.A.value.set(X0, o, up, 1); gm.uniforms.B.value.set(-o, -X0, up, 1); const fl = (S.floor ?? 1)*(1-.75*ss(.25, 1, S.lift)); gm.uniforms.K.value = .70*fl; sm.opacity = .26*fl; hemi.groundColor.copy(S.page); 
    D.forEach((d, i) => { dp[i*3] = d.x; dp[i*3+1] = d.y; dp[i*3+2] = d.z; const u = d.t/d.l; da[i*4] = d.s; da[i*4+1] = d.a*Math.min(1, d.t*22+.35)*Math.pow(1-u, 1.4); da[i*4+2] = d.r; da[i*4+3] = d.n < 0 ? -1 : d.n+.5; }); dg.setDrawRange(0, D.length); dg.attributes.position.needsUpdate = dg.attributes.q.needsUpdate = true; dust.visible = D.length > 0; }
  function draw() { place(); R.render(scene, cam); }
  function size_(w, h, dpr) { S.W = w; S.H = h; S.dpr = dpr; R.setPixelRatio(dpr); R.setSize(w, h, false); dm.uniforms.H.value = h*dpr; }
  // for films: the mean of several pictures, each with another point of the light and of the lens
  return { R, T, scene, cam, key, hemi, env, studio, S, root, near, far, lockN, lockF, ends, pl, mats: { mSleeve, mHub, mGrip, sm, gm, dm }, add, remove, toggle, thud, burst, step, place, draw, size: size_, kg: kgOf, slot, outer, spotOf, get clock() { return clock; }, busy: () => jobs.length > 0 || Object.values(pl).some(p => p.tr), project(x, y, z) { v3.set(x, y, z).project(cam); return [(v3.x+1)/2*S.W, (1-v3.y)/2*S.H]; } };
}
