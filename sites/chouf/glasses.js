// The 3D glasses. One canvas stays behind the first two sections: it paints the town out of focus, and the lenses paint the same photo in focus.
import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { FRAMES } from './frames.js';
import { phone, pace, plain, lean } from './light.js';
const cv = document.getElementById('gl'), hero = document.getElementById('hero'), stage = document.getElementById('stage'), section = document.getElementById('frames'), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: !!self.still }); R.toneMapping = THREE.NoToneMapping; R.autoClear = false;
if (phone) lean(THREE); const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, 1, 400), DIST = 60, SEEN = 2 * DIST * Math.tan(12 * Math.PI / 180); cam.position.z = DIST; cam.updateMatrixWorld();
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;

// studio light for the polished frames
{ const s = new THREE.Scene(), panel = (x, y, z, w, h, k, c = '#fff') => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.background = new THREE.Color('#8fa3b5').multiplyScalar(.55); panel(0, 9, 4, 14, 3.4, 9); panel(-9, 2, 5, 1.6, 9, 7); panel(9, 1, 2, 2.4, 8, 5, '#fff2df'); panel(0, -8, 3, 12, 5, .7, '#9cc7ea'); panel(2, 3, -9, 10, 4, 3);
  const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(s, .012).texture; }
const sun = new THREE.DirectionalLight('#fff4e6', 1.5); sun.position.set(-6, 12, 14); scene.add(sun);

// the photo, sharp and out of focus, and the colour under it
const wide = () => innerWidth / innerHeight > .95; let set = '';
const U = { sharp: { value: null }, soft: { value: null }, res: { value: new THREE.Vector2(1, 1) }, img: { value: new THREE.Vector2(1, 1) }, heroH: { value: 1 }, scroll: { value: 0 }, clear: { value: 0 }, dpr: { value: 1 }, sh: { value: new THREE.Vector4(0, 0, 1, 0) } };
const load = u => { const t = new THREE.TextureLoader().load(u, t => { if (u.includes('town')) U.img.value.set(t.image.width, t.image.height); wake(); }); t.anisotropy = 4; return t; };
const photo = () => { const k = wide() ? 'l' : 'p'; if (k !== set) { set = k; U.sharp.value = load(`town-${k}.jpg`); U.soft.value = load(`soft-${k}.jpg`); } };
const TOWN = `uniform sampler2D sharp,soft;uniform vec2 res,img;uniform float heroH,scroll,clear,dpr;uniform vec4 sh;
vec2 at(vec2 p){p.y+=scroll;float s=max(res.x/img.x,heroH/img.y);vec2 q=(p-vec2(res.x*.5,heroH))/(img*s)+vec2(.5,1.);return vec2(q.x,1.-q.y);}
float below(vec2 p){return smoothstep(-.5,.5,p.y+scroll-heroH);}
vec3 under(vec2 p){vec2 d=(p-sh.xy)/vec2(sh.z,sh.z*.16);return vec3(.749,.886,.969)*(1.-sh.w*exp(-dot(d,d)*2.2));}`;
const back = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: U, depthTest: false, depthWrite: false, vertexShader: 'void main(){gl_Position=vec4(position.xy,1.,1.);}', fragmentShader: TOWN + `void main(){vec2 p=vec2(gl_FragCoord.x,res.y*dpr-gl_FragCoord.y)/dpr,u=at(p);vec3 c=mix(texture2D(soft,u).rgb,texture2D(sharp,u).rgb,clear);float low=smoothstep(.62,1.,(p.y+scroll)/heroH);c*=1.-.34*low;gl_FragColor=vec4(mix(c,under(p),below(p)),1.);}` })); back.frustumCulled = false; back.renderOrder = -1; scene.add(back);

// materials
const shell = (() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d'); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; const g = x.createLinearGradient(0, 0, 1024, 512); g.addColorStop(0, '#c77a26'); g.addColorStop(.5, '#a85a18'); g.addColorStop(1, '#c4731f'); x.fillStyle = g; x.fillRect(0, 0, 1024, 512);
  const blob = (n, col, a, b, f) => { x.filter = `blur(${f}px)`; x.fillStyle = col; for (let i = 0; i < n; i++) { const px = r() * 1024, py = r() * 512, w = a + r() * (b - a), q = r() * 3.1; for (const o of [-1024, 0, 1024]) { x.beginPath(); for (let k = 0; k <= 14; k++) { const t = k / 14 * 6.283, rr = w * (.62 + .38 * Math.sin(t * 2 + q) + .16 * Math.sin(t * 5 + q * 3)); x.lineTo(px + o + Math.cos(t + q) * rr * 1.5, py + Math.sin(t + q) * rr); } x.fill(); } } };
  blob(46, '#e8a94a99', 12, 34, 9); blob(74, '#4a1f08d9', 16, 44, 7); blob(60, '#1d0a03', 9, 30, 3.5); x.filter = 'none'; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; return t; })();
const gloss = o => new THREE.MeshPhysicalMaterial({ roughness: .32, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: .62, side: 2, ...o });
const PLAIN = gloss({ color: '#17181b' }), SHELL = gloss({ map: shell, color: '#fff' }), METAL = new THREE.MeshStandardMaterial({ color: '#d9b76a', metalness: 1, roughness: .25, envMapIntensity: 1.1 });
const HUE = { black: '#0d0e10', cherry: '#8d0b22', sea: '#123f7c', ivory: '#e9dcc0' };
const L = { ...U, tint: { value: new THREE.Color(1, 1, 1) }, solid: { value: 1 }, dark: { value: 0 }, glint: { value: 0 } };
const LENS = side => new THREE.ShaderMaterial({ uniforms: { ...L, mid: { value: new THREE.Vector2() }, side: { value: side } }, transparent: true, side: 2, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  vertexShader: 'attribute float e;varying float v;varying vec3 n,q;void main(){v=e;q=position;n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: TOWN + `uniform vec2 mid;uniform float solid,dark,glint,side;varying float v;varying vec3 n,q;
void main(){vec2 p=vec2(gl_FragCoord.x,res.y*dpr-gl_FragCoord.y)/dpr;vec2 d=p-mid;float e=pow(v,7.);vec2 g=p-d*(.05+.11*e);
 vec3 c=vec3(texture2D(sharp,at(g-d*.007*e)).r,texture2D(sharp,at(g)).g,texture2D(sharp,at(g+d*.007*e)).b);c=mix(c,smoothstep(0.,1.,c),.22);c=mix(c,under(g),below(g));
 vec3 sunny=c*mix(vec3(1.),vec3(.34,.25,.19),dark);
 float s=q.x*.8+q.y*.95+glint*9.;float bar=smoothstep(1.1,1.25,s)*smoothstep(2.35,2.2,s)+.6*smoothstep(2.65,2.75,s)*smoothstep(3.25,3.15,s);
 float rim=1.-abs(normalize(n).z);vec3 sheen=vec3(.62,.72,1.)*(.10*bar+.30*rim*rim)*(1.-.3*dark);
 sunny*=1.-.42*smoothstep(.93,1.,v);
 float a=mix(mix(.07,.84,dark),1.,solid);vec3 thin=mix(vec3(.86,.94,1.)*.07,vec3(.10,.065,.045)*.84,dark);
 gl_FragColor=vec4(mix(thin,sunny,solid)+sheen,min(1.,a+.12*bar));}` });

// geometry: outlines in centimetres, extruded, polished and bent like a real front
const flat = x => Math.sign(x) * Math.max(0, Math.abs(x) - 1.7), bend = (x, z) => z - .019 * flat(x) ** 2;
const build = k => { const F = FRAMES[k], g = new THREE.Group(), sh = new THREE.Shape(F.f.map(p => new THREE.Vector2(...p)));
  sh.holes = [new THREE.Path(F.l.map(p => new THREE.Vector2(...p))), new THREE.Path([...F.l].reverse().map(([x, y]) => new THREE.Vector2(-x, y)))];
  const raw = new THREE.ExtrudeGeometry(sh, { depth: .16, bevelThickness: .15, bevelSize: .15, bevelOffset: -.15, bevelSegments: 7, curveSegments: 1 }); raw.deleteAttribute('uv'); raw.deleteAttribute('normal');
  raw.groups.forEach((q, i) => { // group 0: flat front and back, group 1: the rounded edge
    let e = new THREE.BufferGeometry(); e.setAttribute('position', new THREE.BufferAttribute(raw.attributes.position.array.slice(q.start * 3, (q.start + q.count) * 3), 3)); e = mergeVertices(e, 2e-3);
    const p = e.attributes.position, uv = new Float32Array(p.count * 2), up = Array.from({ length: p.count }, (_, k) => Math.sign(p.getZ(k) - .08)); for (let k = 0; k < p.count; k++) { p.setZ(k, bend(p.getX(k), p.getZ(k) - .08)); uv[k * 2] = p.getX(k) / 15 + .5; uv[k * 2 + 1] = p.getY(k) / 7.5 + .5; }
    e.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); e.computeVertexNormals(); if (!i) { const n = e.attributes.normal; for (let k = 0; k < p.count; k++) { const nx = .038 * flat(p.getX(k)), l = Math.hypot(nx, 1); n.setXYZ(k, up[k] * nx / l, 0, up[k] / l); } } g.add(new THREE.Mesh(e, PLAIN)); });

  for (const s of [-1, 1]) { // arms
    const N = 60, M = 20, vs = [], us = [], ix = [], path = u => { const v = clamp((u - .66) / .34); return [s * (6.82 - .1 * u - .55 * Math.sin(u * 2.4) * u), F.y - 3.5 * v * v * (1.25 - .25 * v) - .1 * u, -.72 - 13.2 * u + 1.1 * v * v]; };
    for (let i = 0; i <= N; i++) { const u = i / N, c = path(u), d = path(Math.min(1, u + .01)), b = path(Math.max(0, u - .01)), ty = d[1] - b[1], tz = d[2] - b[2], l = Math.hypot(ty, tz), ny = -tz / l, nz = ty / l, cap = Math.pow(1 - Math.pow(clamp((u - .965) / .035), 2), .5) * Math.pow(1 - Math.pow(clamp((.012 - u) / .012), 2) * .5, .5), h = (mix(.4, .2, Math.pow(u, .55)) + .1 * Math.exp(-Math.pow((u - .9) / .09, 2))) * cap, w = mix(.17, .15, u) * cap;
      for (let j = 0; j <= M; j++) { const a = j / M * 6.2832, ca = Math.cos(a), sa = Math.sin(a), q = 2 / 3.4, hx = Math.sign(ca) * Math.pow(Math.abs(ca), q) * w, hy = Math.sign(sa) * Math.pow(Math.abs(sa), q) * h; vs.push(c[0] + hx, c[1] + hy * ny, c[2] + hy * nz); us.push(u * 1.1 + (s > 0 ? .3 : 0), .5 + hy * .13 + hx * .1); if (i < N && j < M) { const o = i * (M + 1) + j; ix.push(o, o + 1, o + M + 1, o + 1, o + M + 2, o + M + 1); } } }
    const a = new THREE.BufferGeometry(); a.setAttribute('position', new THREE.Float32BufferAttribute(vs, 3)); a.setAttribute('uv', new THREE.Float32BufferAttribute(us, 2)); a.setIndex(ix); a.computeVertexNormals(); g.add(new THREE.Mesh(a, PLAIN));
    const hinge = new THREE.Mesh(new THREE.BoxGeometry(.16, .34, .5), METAL); hinge.position.set(s * 6.62, F.y, bend(6.7, -.42)); g.add(hinge);
    for (const o of [0, .27]) { const pin = new THREE.Mesh(new THREE.SphereGeometry(.075, 16, 10), METAL); pin.scale.z = .5; pin.position.set(s * (6.78 - o), F.y, bend(6.7, .235)); g.add(pin); }
    const pad = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), PLAIN); pad.scale.set(.16, .52, .3); pad.position.set(s * .82, -.5, bend(.8, -.3)); pad.rotation.z = s * .3; g.add(pad);
    // lens: rings from the centre to the rim, slightly domed
    const C = F.l.map(([x, y]) => [s * x, y]), cx = C.reduce((t, c) => t + c[0], 0) / C.length, cy = C.reduce((t, c) => t + c[1], 0) / C.length, lv = [], le = [], li = [], K = 10, W = C.length; for (let r = 0; r <= K; r++) for (let j = 0; j < W; j++) { const f = Math.max(r / K, 1e-4), x = cx + (C[j][0] - cx) * f * 1.02, y = cy + (C[j][1] - cy) * f * 1.02; lv.push(x, y, bend(x, .04 + .16 * (1 - f * f))); le.push(f); if (r < K) { const o = r * W + j, o2 = r * W + (j + 1) % W; li.push(o, o2, o + W, o2, o2 + W, o + W); } }
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(lv, 3)); lg.setAttribute('e', new THREE.Float32BufferAttribute(le, 1)); lg.setIndex(li); lg.computeVertexNormals(); const lm = new THREE.Mesh(lg, LENS(s)); lm.userData.mid = new THREE.Vector3(cx, cy, 0); lm.renderOrder = 2; g.add(lm); }
  g.visible = false; body.add(g); return g; };
const world = new THREE.Group(), body = new THREE.Group(); world.add(body); scene.add(world); body.position.z = 0;
const MODEL = {}; for (const k in FRAMES) MODEL[k] = build(k);
let now = MODEL.round, W = 1, H = 1, S = { shape: 'round', colour: 'tortoise', lenses: 'clear' }, pop = 0, t = 0, seen = true, ticking = false;
const g = { x: .5, y: .42, tx: .5, ty: .42, vx: 0, free: true, wear: 0, wearTo: 0, spin: .5, vs: 0, dark: 0, touch: false };
addEventListener('frame', ({ detail: d }) => { const fresh = d.shape !== S.shape || d.colour !== S.colour; S = d; for (const k in MODEL) MODEL[k].visible = k === d.shape; now = MODEL[d.shape]; const m = d.colour === 'tortoise' ? SHELL : PLAIN; if (HUE[d.colour]) PLAIN.color.set(HUE[d.colour]); now.traverse(o => { if (o.material === PLAIN || o.material === SHELL) o.material = m; }); if (fresh && (d.what === 'shape' || d.what === 'colour')) pop = 1; g.wearTo = d.worn ? 1 : 0; wake(); });

// moving them
const go = e => { const r = hero.getBoundingClientRect(); g.tx = clamp(e.clientX / W, .06, .94); g.ty = clamp((e.clientY - Math.max(0, r.top)) / H, .1, .84); g.free = false; };
hero.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; g.touch = true; go(e); try { hero.setPointerCapture(e.pointerId); } catch {} });
hero.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || g.touch) go(e); });
for (const n of ['pointerup', 'pointercancel']) hero.addEventListener(n, () => g.touch = false);
let px = null; stage.addEventListener('pointerdown', e => { px = e.clientX; try { stage.setPointerCapture(e.pointerId); } catch {} }); stage.addEventListener('pointermove', e => { if (px === null) return; g.vs = (e.clientX - px) * .011; g.spin += g.vs; px = e.clientX; }); for (const n of ['pointerup', 'pointercancel']) stage.addEventListener(n, () => px = null);
addEventListener('scroll', () => { if (g.wearTo && scrollY > H * .25) dispatchEvent(new Event('takeoff')); wake(); }, { passive: true });

const beat = phone ? pace(d => { R.setPixelRatio(d); R.setSize(W, H, false); U.dpr.value = d; }) : null; let was = '', busy = 0;
function size() { W = document.documentElement.clientWidth; H = phone ? cv.clientHeight : innerHeight; const d = self.still ? self.still : beat ? beat.dpr : Math.min(devicePixelRatio || 1, 2); if (was !== W+'x'+H+d) { was = W+'x'+H+d; R.setPixelRatio(d); R.setSize(W, H, false); } cam.aspect = W / H; cam.updateProjectionMatrix(); U.res.value.set(W, H); U.dpr.value = d; U.heroH.value = hero.offsetHeight; photo(); wake(); }
const v3 = new THREE.Vector3();
function step(dt) { t += dt; const ease = 1 - Math.exp(-dt * 7);
  if (g.free && !calm) { g.tx = .5 + .2 * Math.sin(t * .62) * (W < 700 ? .5 : 1); g.ty = (W < 700 ? .4 : .42) + .13 * Math.sin(t * .93 + .6); }
  const ox = g.x; g.x += (g.tx - g.x) * ease; g.y += (g.ty - g.y) * ease; g.vx += ((g.x - ox) / Math.max(dt, .001) - g.vx) * Math.min(1, dt * 8);
  g.wear += clamp(g.wearTo - g.wear, -dt / 1.5, dt / 1.5); g.dark += ((S.lenses === 'sun' ? 1 : 0) - g.dark) * ease; if (px === null) { g.vs *= Math.exp(-dt * 2.4); g.spin += g.vs * dt * 40; if (!calm) g.spin += (.42 * Math.cos(t * .7)) * dt * (Math.abs(g.vs) < .002 ? 1 : 0); } pop *= Math.exp(-dt * 6); }
function place() { const y = scrollY, r = stage.getBoundingClientRect(), k = smooth(y / (H * .92)), cm = SEEN / H, hw = Math.min(W * .93, 760, H * .95) , sw = Math.min(r.width * 1.06, r.height * 2.1, 780), w = g.wear < .5 ? 4 * g.wear ** 3 : 1 - Math.pow(-2 * g.wear + 2, 3) / 2;
  let X = mix(g.x * W, r.left + r.width / 2, k), Y = mix(g.y * H, r.top + r.height * .47, k), Z = mix(hw, sw, k) / 14.2 * (1 - .1 * pop); // px per centimetre
  const big = Math.max(W / 4.3, H / 3.7) * 1.5, one = now.children.find(c => c.userData.mid && c.userData.mid.x > 0).userData.mid; const Z2 = Math.exp(mix(Math.log(Z), Math.log(big), w)); X = mix(X, W / 2 - one.x * Z2, w); Y = mix(Y, H / 2 + one.y * Z2, w); Z = Z2;
  world.position.set((X - W / 2) * cm, (H / 2 - Y) * cm, 0); world.scale.setScalar(Z * cm);
  body.rotation.set(mix(.05 + (g.ty - g.y) * .9, .16, k) * (1 - w), mix(clamp(g.vx * .55, -.5, .5) + .08 * Math.sin(t * .8), Math.sin(g.spin) * .72 + pop * 1.1, k) * (1 - w), mix(-.05 + clamp(g.vx * -.12, -.16, .16), -.02, k) * (1 - w));
  U.scroll.value = y; U.clear.value = smooth((g.wear - .86) / .14); L.solid.value = 1 - smooth((k - .55) / .35); L.dark.value = g.dark * mix(.86, 1, k); L.glint.value = body.rotation.y * .55 + body.rotation.x * .3; U.sh.value.set(r.left + r.width / 2, r.top + r.height * .93, sw * .5, .24 * k);
  world.updateMatrixWorld(true); now.children.forEach(c => { if (!c.userData.mid) return; v3.copy(c.userData.mid).applyMatrix4(c.matrixWorld).project(cam); c.material.uniforms.mid.value.set((v3.x + 1) / 2 * W, (1 - v3.y) / 2 * H); }); }
if (phone) plain(scene); function paint() { place(); R.clear(); R.render(scene, cam); }
let last = 0; function loop(ts) { ticking = false; seen = section.getBoundingClientRect().bottom > 0 && !document.hidden; if (!seen) return; const dt = Math.min(.05, (ts - last) / 1000 || .016); last = ts; step(dt); if (scrollY !== loop.y || g.touch || px !== null || pop > .02 || Math.abs(g.wearTo - g.wear) > .001) { loop.y = scrollY; busy = ts; } if (!beat || beat.draw(ts, ts - busy < 500 ? 2 : 1)) paint(); wake(); }
function wake() { if (self.still || ticking) return; ticking = true; requestAnimationFrame(loop); }
document.addEventListener('visibilitychange', wake); new ResizeObserver(size).observe(document.body); addEventListener('resize', size); size(); dispatchEvent(new Event('ask'));
if (self.still) self.chouf = { g, U, THREE, quiet() { pop = 0; }, step, paint, size, set(o) { Object.assign(g, o); }, get img() { return U.soft.value.image; }, get sharp() { return U.sharp.value.image; } };
