import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { SHAPE } from './site/pizzas.js';
// Two pizzas on one canvas. Every slice is a real mesh cut out of a photo; the cheese between two slices is one sheet that thins out into strings as they move apart.
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => (x = clamp(x), x * x * (3 - 2 * x)), hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
export const N = 24; // strings on each cut
const NR = 46, NA = 20, INNER = .062;
const DARK = new THREE.Color('#6d2c12'), WARM = new THREE.Color('#b06a35'), LIGHT = new THREE.Color('#ffffff');
const uni = { key: { value: V3(-.5, .95, .42).normalize() } };

// ---------- shape ----------
const outline = name => { const R = SHAPE[name].R, n = R.length; return a => { const t = ((a / TAU) % 1 + 1) % 1 * n, i = Math.floor(t), f = t - i; return R[i % n] * (1 - f) + R[(i + 1) % n] * f; }; };
const straight = n => Array.from({ length: n }, (_, i) => { const a = -Math.PI / 2 + i / n * TAU; return () => a; });
const photoCuts = name => SHAPE[name].cuts.map(c => rho => { let i = 0; while (i < c.length - 2 && rho > c[i + 1][0]) i++; const [r0, a0] = c[i], [r1, a1] = c[i + 1], k = clamp((rho - r0) / (r1 - r0)); return a0 + (a1 - a0) * k; });
const topY = rho => { const k = clamp((rho - .83) / .17), dome = Math.sin(Math.pow(k, .8) * Math.PI * .86); return INNER + .052 * dome; };
function sliceGeo(A, B, R, e, gap, dip) {
  // B is the next cut; both are functions of rho
  const pos = [], nor = [], uv = [], idx = [], K = 6, p = V3(), rows = NR + K;
  const pt = (rho, j) => { let a = A(rho), b = B(rho); while (b < a) b += TAU; const g = gap(rho) / Math.max(rho, .06); a += g; b -= g; if (b < a) a = b = (a + b) / 2; return a + (b - a) * j / NA; };
  for (let i = 0; i <= rows; i++) for (let j = 0; j <= NA; j++) {
    const rho = Math.min(1, Math.pow(i / NR, .9)), th = pt(rho, j), r = rho * R(th), d = Math.min(j, NA - j) / NA * rho; let y = topY(rho) - dip * Math.exp(-(d * d) / .0009), rr = r;
    if (i > NR) { const t = (i - NR) / K, y1 = topY(1); rr = r + Math.sin(t * Math.PI) * .022 - t * .03; y = y1 * (1 - t) + .002; }
    pos.push(rr * Math.cos(th), y, rr * Math.sin(th)); const ur = Math.min(r, i > NR ? r * (1 - (i - NR) / K * .03) : r); uv.push(.5 + ur * Math.cos(th) / (2 * e), .5 + ur * Math.sin(th) / (2 * e));
  }
  const w = NA + 1; for (let i = 0; i < rows; i++) for (let j = 0; j < NA; j++) { const a = i * w + j, b = a + 1, c = a + w, d = c + 1; idx.push(a, b, c, b, d, c); }
  const top = new THREE.BufferGeometry(); top.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); top.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); top.setIndex(idx); top.computeVertexNormals();
  // cut faces and base
  const P = [], U = [], I = [], add = (x, y, z, u, v) => { P.push(x, y, z); U.push(u, v); return P.length / 3 - 1; }, H = 6;
  for (const s of [0, 1]) { const st = P.length / 3; for (let i = 0; i <= rows; i++) for (let h = 0; h <= H; h++) { const q = (i * w + (s ? NA : 0)) * 3, x = pos[q], y = pos[q + 1], z = pos[q + 2], r = Math.hypot(x, z), v = h / H; const o = Math.sin(v * Math.PI) * .004; const nx = -z / (r || 1) * (s ? 1 : -1), nz = x / (r || 1) * (s ? 1 : -1), rho = Math.min(1, i / NR); const cr = sm((rho - .84) / .05); add(x + nx * o, y * v + .001, z + nz * o, r * .9 + s * .37, .75 + .25 * ((.03 + v * .95) * (1 - cr) + (.05 + v * .5) * cr)); }
    for (let i = 0; i < rows; i++) for (let h = 0; h < H; h++) { const a = st + i * (H + 1) + h, b = a + 1, c = a + H + 1, d = c + 1; s ? I.push(a, b, c, b, d, c) : I.push(a, c, b, b, c, d); } }
  { const st = P.length / 3; for (let i = 0; i <= NR; i += 2) for (let j = 0; j <= NA; j += 4) { const q = (Math.min(i, NR) * w + j) * 3; add(pos[q] * .985, .001, pos[q + 2] * .985, pos[q] * .178, .374 + .175 * pos[q + 2] * 2); } const nj = NA / 4 + 1, ni = NR / 2 + 1; for (let i = 0; i < ni - 1; i++) for (let j = 0; j < nj - 1; j++) { const a = st + i * nj + j, b = a + 1, c = a + nj, d = c + 1; I.push(a, c, b, b, c, d); } }
  const side = new THREE.BufferGeometry(); side.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); side.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); side.setIndex(I); side.computeVertexNormals();
  // points of both cuts at the height of the cheese
  const edge = s => Array.from({ length: 65 }, (_, i) => { const rho = .035 + (.86 - .035) * i / 64, th = pt(rho, s ? NA : 0), r = rho * R(th); return V3(r * Math.cos(th), topY(rho) - .02, r * Math.sin(th)); });
  let a = A(.6), b = B(.6); while (b < a) b += TAU; const mid = (a + b) / 2;
  return { top, side, edges: [edge(0), edge(1)], mid, a0: a, a1: b };
}
// ---------- bending: the point of a slice hangs down ----------
const BEND = `uniform vec4 uB; // axis x, axis z, amount, twist
vec3 bend(vec3 p){ float s=dot(p.xz,uB.xy); float k=clamp(.8-s,0.,1.); p.y-=uB.z*k*k; return p; }`;
const bendable = (m, b) => { m.onBeforeCompile = s => { s.uniforms.uB = b; s.vertexShader = BEND + '\n' + s.vertexShader.replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n{ float s0=dot(position.xz,uB.xy); float k0=clamp(.8-s0,0.,1.); float dy=2.*uB.z*k0; objectNormal=normalize(objectNormal-vec3(uB.x,0.,uB.y)*dy*objectNormal.y); }`).replace('#include <begin_vertex>', 'vec3 transformed=bend(position);'); }; m.customProgramCacheKey = () => 'bend' + m.type; return m; };

// ---------- cheese ----------
const FIELD = `
float h1(float n){return fract(sin(n*127.1+11.7)*43758.5453);}
uniform float uBr[${N}]; uniform float uL; uniform float uSeed;
// inverse square field of the strings around u, v; x value, y slope
float near_;
vec2 field(float u,float v,float L){ near_=9.; float c=u*${N}.,q=min(v,1.-v),bow=4.*v*(1.-v); vec2 F=vec2(0.); float id0=floor(c); float open=smoothstep(.02,.5,L);
 for(int j=-2;j<=2;j++){ float id=id0+float(j); if(id<0.||id>${N - 1}.) continue; float a=h1(id+uSeed),b=h1(id*1.7+3.+uSeed),d=h1(id*2.3+7.+uSeed);
  float ce=id+.5+(a-.5)*.7+(b-.5)*1.7*bow*open; float br=uBr[int(id)];
  float thick=mix(.10,.85,d*d*d*d); float wm=mix(.62,thick/(1.+1.3*L),smoothstep(0.,.10+.13*b,L));
  float s0=v*L,s1=(1.-v)*L; float fl=.62*(exp(-s0/(.022+.05*a*a))+exp(-s1/(.028+.075*b*b)));
  float e=mix(.52,.03+.09*b*b,sqrt(br)); float tail=br<=0.?1.:(1.-smoothstep(e*.55,e,q)); float blob=br<=0.?0.:.16*exp(-pow((q-e*.72)/.03,2.))*(1.-br*.6);
  float w=(wm+fl)*tail+blob*step(q,e); float x=c-ce; if(abs(x)<abs(near_)) near_=x; float k=w*w/(x*x+.0004); F.x+=k; F.y+=-2.*k*x/(x*x+.0004); } return F; }
float breakAt(float u){ float c=clamp(u*${N}.-.5,0.,${N - 1}.),i=floor(c); return mix(uBr[int(i)],uBr[int(min(i+1.,${N - 1}.))],c-i); }`;
const cheeseMat = () => new THREE.ShaderMaterial({ side: THREE.DoubleSide, alphaToCoverage: true, transparent: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, uniforms: { uBr: { value: new Array(N).fill(0) }, uL: { value: 0 }, uSeed: { value: 0 }, m0: { value: new THREE.Matrix4() }, m1: { value: new THREE.Matrix4() }, b0: { value: new THREE.Vector4() }, b1: { value: new THREE.Vector4() }, uLag: { value: V3() }, uKey: uni.key, uEye: { value: V3() } },
  vertexShader: `attribute vec3 tang; attribute vec3 uvs; uniform mat4 m0,m1; uniform vec4 b0,b1; uniform vec3 uLag; varying vec2 vU; varying float vL,vSp; varying vec3 vN,vS,vW; varying float vSide;
${FIELD}
vec3 bd(vec3 p,vec4 B){ float s=dot(p.xz,B.xy); float k=clamp(.8-s,0.,1.); p.y-=B.z*k*k; return p; }
void main(){ float u=uvs.x,v=uvs.y; vec3 P0=(m0*vec4(bd(position,b0),1.)).xyz,P1=(m1*vec4(bd(position,b1),1.)).xyz; vec3 d=P1-P0; float L=length(d);
 float n=h1(floor(u*${N}.)+uSeed+31.); float n2=mix(h1(floor(u*6.)+uSeed),h1(floor(u*6.)+1.+uSeed),smoothstep(0.,1.,fract(u*6.)));
 float br=breakAt(u); float sag=L*(.10+.16*n2)*(1.-.35*smoothstep(.5,1.3,L)); vec3 p=mix(P0,P1,v); float bow=4.*v*(1.-v);
 p.y-=sag*bow; p+=uLag*bow*(.5+n2); 
 if(br>0.){ p.y-=br*L*.30*bow; p.y=max(p.y,.02); }
 vec3 du=mix((m0*vec4(tang,0.)).xyz,(m1*vec4(tang,0.)).xyz,v); vec3 dv=d+vec3(0.,-sag*(4.-8.*v),0.)+uLag*(4.-8.*v); vec3 t=normalize(dv+1e-5); vec3 pe=du-t*dot(du,t); float sp=length(pe)+1e-5; vec3 S=pe/sp; vec3 Nn=normalize(cross(t,S));
 vec2 F=field(u,v,L); float h=F.x>1.?sqrt(1.-1./F.x):0.; float wl=sqrt(F.x/(F.x+1.)); // roundness
 float half_=h*min(max(sp,.34)/${N}.*.55,.03)*mix(1.,.8,smoothstep(0.,1.,L)); p+=Nn*uvs.z*half_;
 vU=vec2(u,v); vL=L; vSp=sp; vN=Nn; vS=S; vSide=uvs.z; vec4 W=modelMatrix*vec4(p,1.); vW=W.xyz; gl_Position=projectionMatrix*viewMatrix*W; }`,
  fragmentShader: `varying vec2 vU; varying float vL,vSp; varying vec3 vN,vS,vW; varying float vSide; uniform vec3 uKey,uEye;
${FIELD}
void main(){ vec2 F=field(vU.x,vU.y,vL); float al=clamp((1.-1./max(F.x,.01))/max(fwidth(1./max(F.x,.01)),1e-4)+.5,0.,1.); if(al<.02) discard; float r=sqrt(clamp(1./F.x,0.,1.)); float rib=clamp(abs(near_)*1.5,0.,.8)*smoothstep(.02,.12,vL); float sg=r>rib?sign(-F.y):sign(near_); float rr=max(r,rib); float nn=sqrt(1.-rr*rr); vec3 n=normalize(vS*sg*rr+vN*vSide*nn); vec3 e=normalize(uEye-vW); if(dot(n,e)<0.) n=-n*vec3(1.);
 float nl=dot(n,uKey); float wrap=clamp((nl+.55)/1.55,0.,1.); vec3 h=normalize(uKey+e); float sp=pow(max(dot(n,h),0.),90.)*1.3+pow(max(dot(n,h),0.),12.)*.20; float fr=pow(1.-max(dot(n,e),0.),3.);
 float q=min(vU.y,1.-vU.y)*vL; float body=smoothstep(.0,.16,q); vec3 thickC=vec3(.96,.70,.30),thin=vec3(1.,.87,.60); vec3 c=mix(thickC,thin,body*.8+.15);
 c*=mix(vec3(1.),vec3(1.,.90,.72),rib*rib); float d=clamp(.58+.60*wrap,0.,1.16); vec3 col=pow(c,vec3(1.+.55*(1.-min(d,1.))))*d+c*vec3(1.,.78,.45)*fr*.22+vec3(1.,.98,.93)*sp;
 gl_FragColor=vec4(col,al);
#include <colorspace_fragment>
}` });
function curtainGeo() { const U = 150, Vn = 34, uvs = [], idx = []; for (const s of [1, -1]) { const st = uvs.length / 3; for (let i = 0; i <= U; i++) for (let j = 0; j <= Vn; j++) { const t = j / Vn, v = t < .5 ? 2 * t * t * .6 + t * .4 : 1 - (2 * (1 - t) * (1 - t) * .6 + (1 - t) * .4); uvs.push(i / U, v, s); } for (let i = 0; i < U; i++) for (let j = 0; j < Vn; j++) { const a = st + i * (Vn + 1) + j, b = a + 1, c = a + Vn + 1, d = c + 1; idx.push(a, b, c, b, d, c); } } const n = uvs.length / 3, g = new THREE.BufferGeometry(); g.setAttribute('uvs', new THREE.Float32BufferAttribute(uvs, 3)); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('tang', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setIndex(idx); return g; }

// ---------- stage ----------
export function stage(canvas, { still = false, S = null } = {}) {
  const R = S ? S.R : new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: still }); if (!S) { R.shadowMap.enabled = true; R.autoClear = false; }
  const scene = S ? S.scene : new THREE.Scene(), cam = S ? S.cam : new THREE.PerspectiveCamera(30, 1, .1, 40), env = S ? S.env : new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture;
  const hemi = new THREE.HemisphereLight('#ffffff', '#e2bfa6', 1.34), key = new THREE.DirectionalLight('#fff4e4', 1.78), T = V3(0, 0, 0); key.position.copy(uni.key.value).multiplyScalar(5); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); Object.assign(key.shadow.camera, { left: -2.3, right: 2.3, top: 2.3, bottom: -2.3, near: .5, far: 10 }); key.shadow.bias = -.0006; key.shadow.normalBias = .012; key.shadow.radius = 5; if (!S) scene.add(hemi, key, key.target);
  const TL = new THREE.TextureLoader(), texs = {}, waits = [], tex = n => texs[n] || (texs[n] = (() => { let done; const p = new Promise(r => done = r); waits.push(p); const t = TL.load(`./site/${n}.webp`, () => done(), undefined, () => done()); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.ready = p; return t; })());
  const cut = tex('cut'); cut.wrapS = THREE.RepeatWrapping; cut.flipY = true;
  const depth = b => bendable(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), b);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 14).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ color: '#1b0838', opacity: .34 })); floor.receiveShadow = true; if (!S) scene.add(floor);
  const blob = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 60, 128, 128, 128); g.addColorStop(0, 'rgba(27,8,56,.62)'); g.addColorStop(.42, 'rgba(27,8,56,.5)'); g.addColorStop(.62, 'rgba(27,8,56,.16)'); g.addColorStop(1, 'rgba(27,8,56,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false })); m.position.y = .001; return m; });
  const pizzas = []; const ray = new THREE.Raycaster(), v2 = new THREE.Vector2(), tmp = V3(), tmp2 = V3(); let W = 1, H = 1;

  function pizza({ photo, flavours, elev = 48, dist = 3.9 }) {
    const G = new THREE.Group(); scene.add(G); const n = photo ? SHAPE[photo].cuts.length : flavours.length, cuts = photo ? photoCuts(photo) : straight(n); if (photo) cuts.sort((a, b) => ((a(.6) % TAU + TAU) % TAU) - ((b(.6) % TAU + TAU) % TAU));
    const shadow = blob(); shadow.scale.set(2.62, 1, 2.62); if (!S) G.add(shadow);
    const gap = photo ? rho => .0015 + .012 * sm((rho - .8) / .2) : rho => .0014; const cache = {};
    const geo = (i, fl) => cache[i + fl] || (cache[i + fl] = sliceGeo(cuts[i], cuts[(i + 1) % n], outline(fl), SHAPE[fl].e, gap, photo ? .016 : .007));
    const slices = Array.from({ length: n }, (_, i) => { const fl = photo || flavours[i], g = geo(i, fl), b = { value: new THREE.Vector4(Math.cos(g.mid), Math.sin(g.mid), 0, 0) }; const top = new THREE.Mesh(g.top, bendable(new THREE.MeshStandardMaterial({ map: tex(fl), bumpMap: tex(fl), bumpScale: 1.6, roughness: .5, envMap: env, envMapIntensity: .34 }), b)), side = new THREE.Mesh(g.side, bendable(new THREE.MeshStandardMaterial({ map: cut, roughness: .75, envMap: env, envMapIntensity: .3, side: THREE.DoubleSide }), b)); const o = new THREE.Group(); o.add(top, side); [top, side].forEach(m => { m.castShadow = m.receiveShadow = true; m.customDepthMaterial = depth(b); m.frustumCulled = false; }); G.add(o); return { i, fl, g, b, o, top, side, axis: V3(Math.cos(g.mid), 0, Math.sin(g.mid)), pos: V3(), vel: V3(), goal: V3(), tilt: 0, roll: 0, spin: 0, state: 'rest', t: 0, bend: 0 }; });
    // cheese
    const pool = Array.from({ length: 4 }, () => { const m = new THREE.Mesh(curtainGeo(), cheeseMat()); m.visible = false; m.frustumCulled = false; G.add(m); return { m, on: false, br: new Array(N).fill(0), at: [], s: null, nb: null, lag: V3(), lv: V3(), gone: 0 }; });
    let seed = 1;
    function tie(c, s, side) { const nb = slices[(s.i + (side ? 1 : n - 1)) % n]; if (nb === s || nb.state !== 'rest') return; const E = s.g.edges[side], p = c.m.geometry.attributes.position, tg = c.m.geometry.attributes.tang, u = c.m.geometry.attributes.uvs; const a = V3(), b = V3(); for (let i = 0; i < u.count; i++) { const f = u.getX(i) * 64, k = Math.min(63, Math.floor(f)); a.lerpVectors(E[k], E[k + 1], f - k); b.subVectors(E[k + 1], E[k]).multiplyScalar(64); p.setXYZ(i, a.x, a.y, a.z); tg.setXYZ(i, b.x, b.y, b.z); } p.needsUpdate = tg.needsUpdate = true;
      c.on = true; c.s = s; c.nb = nb; c.E = E; c.gone = 0; seed += 7; c.m.material.uniforms.uSeed.value = seed % 97; for (let i = 0; i < N; i++) { c.br[i] = 0; const thick = Math.pow(hash(i * 2.3 + 7 + seed % 97), 3); c.at[i] = .42 + .50 * hash(i * 5.1 + seed) + .62 * thick; } c.lag.set(0, 0, 0); c.lv.set(0, 0, 0); }
    const api = { tie: s => { let k = 0; for (const c of pool) if (!c.on && k < 2) { tie(c, s, k); k++; } }, pool, get still() { return !api.grabbed && api.pull < .001 && slices.every(s => (s.state === 'rest' || s.state === 'gone' && s.t > .7) && !s.q) && !pool.some(c => c.on); }, G, slices, n, pull: 0, elev, dist, cx: 0, cy: 0, w: 100, visible: true, grabbed: null, onTorn: null, spin: 0,
      set(i, fl) { const s = slices[i]; if (s.fl === fl) return; s.fl = fl; s.g = geo(i, fl); s.top.geometry = s.g.top; s.side.geometry = s.g.side; s.top.material.map = s.top.material.bumpMap = tex(fl); },
      swap(list, fl) { const at = api.want = (api.want || 0) + 1; for (const i of list) slices[i].next = at; tex(fl).ready.then(() => list.forEach((i, k) => { if (slices[i].next === at) slices[i].q = { fl, t: -k * .07 }; })); },
      pick(x, y) { api.aim(); v2.set(x / W * 2 - 1, 1 - y / H * 2); ray.setFromCamera(v2, cam); const k = (.07 - ray.ray.origin.y) / ray.ray.direction.y; tmp.copy(ray.ray.direction).multiplyScalar(k).add(ray.ray.origin); G.worldToLocal(tmp); const r = Math.hypot(tmp.x, tmp.z); if (r > 1.04) return null; const a = Math.atan2(tmp.z, tmp.x), rho = Math.min(1, r); for (const s of slices) { let p = cuts[s.i](rho), q = cuts[(s.i + 1) % n](rho); while (q < p) q += TAU; let t = a; while (t < p) t += TAU; while (t > p + TAU) t -= TAU; if (t < q) return s.state === 'rest' ? s : null; } return null; },
      grab(s, x, y) { api.grabbed = s; s.state = 'held'; s.off = null; s.x = x; s.y = y; let k = 0; for (const c of pool) if (!c.on && k < 2) { tie(c, s, k); k++; } },
      move(x, y) { const s = api.grabbed; if (s) { s.x = x; s.y = y; } },
      drop() { const s = api.grabbed; if (!s) return; api.grabbed = null; if (s.torn && !api.keep) { s.state = 'gone'; s.t = 0; s.from = s.pos.clone(); api.onTorn && api.onTorn(s); } else s.state = 'back'; },
      fresh() { slices.forEach(s => { s.state = 'rest'; s.torn = false; s.o.visible = true; s.pos.set(0, 0, 0); s.vel.set(0, 0, 0); s.tilt = s.bend = s.spin = 0; s.o.scale.setScalar(1); }); pool.forEach(c => { c.on = false; c.m.visible = false; }); },
      aim() { const f = api.w * api.dist / 2 / 1.0; cam.fov = 2 * Math.atan(H / 2 / f) * 180 / Math.PI; cam.aspect = W / H; const e = api.elev * Math.PI / 180; cam.position.set(0, Math.sin(e) * api.dist, Math.cos(e) * api.dist); cam.up.set(0, 1, 0); cam.lookAt(0, .04, 0); cam.setViewOffset(W, H, W / 2 - api.cx, H / 2 - api.cy, W, H); cam.updateMatrixWorld(); },
      step(dt) { let pull = 0; for (const s of slices) { s.t += dt;
          if (s.q) { s.q.t += dt; const k = clamp(s.q.t / .56); s.lift = Math.sin(k * Math.PI) * .40; s.roll = TAU * sm(k); if (k > .46 && s.fl !== s.q.fl) api.set(s.i, s.q.fl); if (k >= 1) { s.lift = s.roll = 0; s.q = null; } }
          if (s.state === 'held') { api.aim(); v2.set(s.x / W * 2 - 1, 1 - s.y / H * 2); ray.setFromCamera(v2, cam); let h = s.pos.y + .1; for (let q = 0; q < 6; q++) { const k = (h - ray.ray.origin.y) / ray.ray.direction.y; tmp.copy(ray.ray.direction).multiplyScalar(k).add(ray.ray.origin); G.worldToLocal(tmp); if (!s.off) s.off = tmp.clone().setY(0); tmp2.copy(tmp).sub(s.off).setY(0); const d = tmp2.length(); h = h * .5 + .5 * (.1 + .62 * sm(d / 1.1) + .05 * Math.min(1, d * 12)); } s.goal.copy(tmp2).setY(h - .1); let l = 0; for (const c of pool) if (c.on && c.s === s) l += 1 - c.br.filter(b => b > 0).length / N; const kS = 120 - 46 * Math.min(1, l / 2), damp = 17; s.vel.addScaledVector(tmp.copy(s.goal).sub(s.pos), kS * dt).multiplyScalar(Math.exp(-damp * dt)); s.pos.addScaledVector(s.vel, dt); }
          else if (s.state === 'script') { s.vel.copy(s.goal).sub(s.pos).divideScalar(Math.max(dt, 1e-4)); s.pos.copy(s.goal); }
          else if (s.state === 'back') { s.vel.addScaledVector(s.pos, -90 * dt).multiplyScalar(Math.exp(-13 * dt)); s.pos.addScaledVector(s.vel, dt); if (s.pos.length() < .004 && s.vel.length() < .02) { s.pos.set(0, 0, 0); s.vel.set(0, 0, 0); s.state = 'rest'; pool.forEach(c => { if (c.s === s) { c.on = false; c.m.visible = false; } }); } }
          else if (s.state === 'gone') { const k = sm(s.t / .62); if (s.to) { api.aim(); v2.set(s.to[0] / W * 2 - 1, 1 - s.to[1] / H * 2); ray.setFromCamera(v2, cam); tmp.copy(ray.ray.direction).multiplyScalar(api.dist * .62).add(ray.ray.origin); G.worldToLocal(tmp).addScaledVector(s.axis, -.08); s.pos.lerpVectors(s.from, tmp, k); s.pos.y += Math.sin(k * Math.PI) * .18; s.o.scale.setScalar(1 - k * .88); s.spin = k * 1.6; } if (s.t > .62 && s.o.visible) { s.o.visible = false; s.spin = 0; api.onLand && api.onLand(s); } }
          const lift = clamp(s.pos.y / .6), L = s.pos.length(); const bg = s.state === 'rest' ? 0 : .34 * lift, tg = s.state === 'rest' ? 0 : .30 * lift; s.bend += (bg - s.bend) * Math.min(1, dt * 12); s.tilt += (tg - s.tilt) * Math.min(1, dt * 10); if (s.state === 'held') pull = Math.max(pull, L);
          s.b.value.set(s.axis.x, s.axis.z, s.bend, 0); const o = s.o, pv = tmp.copy(s.axis).multiplyScalar(.62); o.matrixAutoUpdate = false; const q = new THREE.Quaternion().setFromAxisAngle(tmp2.set(-s.axis.z, 0, s.axis.x), -s.tilt).multiply(new THREE.Quaternion().setFromAxisAngle(s.axis, s.roll)).multiply(new THREE.Quaternion().setFromAxisAngle(tmp2.set(0, 1, 0), s.spin)); const sc = o.scale.x; const pp = V3().copy(pv).multiplyScalar(-1).multiplyScalar(sc).applyQuaternion(q).add(pv).add(s.pos); pp.y += (s.lift || 0); o.matrix.compose(pp, q, V3(sc, sc, sc)); }
        for (const s of slices) { const a = slices[(s.i + 1) % n], b = slices[(s.i + n - 1) % n], k = Math.max(s.pos.length() + (s.lift || 0), a.pos.length() + (a.lift || 0), b.pos.length() + (b.lift || 0), a.state === 'gone' || b.state === 'gone' ? 1 : 0); s.side.material.color.lerpColors(photo ? DARK : WARM, LIGHT, sm(k / .16)); }
        api.pull += ((api.grabbed ? clamp(pull / 1.05) : 0) - api.pull) * Math.min(1, dt * (api.grabbed ? 14 : 9));
        for (const c of pool) { if (!c.on) continue; const U = c.m.material.uniforms, s = c.s; U.m0.value.copy(c.nb.o.matrix); U.m1.value.copy(s.o.matrix); U.b0.value.copy(c.nb.b.value); U.b1.value.copy(s.b.value); let left = 0, mx = 0; const B = s.b.value; for (let i = 0; i < N; i++) { const p = c.E[Math.round((i + .5) / N * 64)]; tmp.copy(p); const k = clamp(.8 - (p.x * B.x + p.z * B.y)); tmp.y -= B.z * k * k; tmp.applyMatrix4(s.o.matrix); const l = tmp.distanceTo(p); mx = Math.max(mx, l); if (s.state === 'back') c.br[i] = Math.max(0, c.br[i] - dt * 5); else if (c.br[i] > 0) c.br[i] = Math.min(1, c.br[i] + dt * 3.4); else if (l > c.at[i] || s.state === 'gone') c.br[i] = .02; else left++; U.uBr.value[i] = c.br[i]; }
          // the middle of the strings swings behind the slice
          c.lv.addScaledVector(c.lag, -160 * dt).addScaledVector(s.vel, -9 * dt).multiplyScalar(Math.exp(-7 * dt)); c.lag.addScaledVector(c.lv, dt).clampLength(0, .22); U.uLag.value.copy(c.lag); c.m.visible = mx > .006; if (left === 0) { c.gone += dt; if (c.s.state === 'gone' && c.s.t > .3) c.fade = 1; if (c.gone > 1.4 || (s.state === 'gone' && s.t > .22)) { c.on = false; c.m.visible = false; } } }
        const g = api.grabbed; if (g) { const mine = pool.filter(c => c.on && c.s === g); g.torn = g.pos.length() > .78 || g.pos.length() > .6 && mine.every(c => c.br.every(b => b > 0)); } } };
    Object.defineProperty(api, 'seed', { set: v => { seed = v; } }); pizzas.push(api); return api;
  }
  const size = (w, h, dpr) => { W = w; H = h; R.setPixelRatio(dpr); R.setSize(w, h, false); };
  function render() { R.setRenderTarget(null); R.clear(); for (const p of pizzas) { pizzas.forEach(q => q.G.visible = q === p); if (!p.visible) continue; p.aim(); for (const m of p.G.children) if (m.material && m.material.uniforms && m.material.uniforms.uEye) m.material.uniforms.uEye.value.copy(cam.position); R.clearDepth(); R.render(scene, cam); } }
  return { R, scene, cam, key, hemi, floor, pizza, size, render, tex, ready: () => Promise.all(waits), pizzas };
}
