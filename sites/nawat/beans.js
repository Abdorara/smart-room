import * as T from 'three';
import { phone as touch, pace, lean } from './light.js';
const $ = i => document.getElementById(i), clamp = T.MathUtils.clamp, lerp = T.MathUtils.lerp, root = document.documentElement, calm = matchMedia('(prefers-reduced-motion:reduce)');

// A coffee bean: a flattened dome, a flat side and an S-shaped crease with rolled lips.
function beanGeometry(seed, nu, nv) {
  const ao = [], rnd = i => { const s = Math.sin(seed * 91.7 + i * 47.3) * 43758.5; return s - Math.floor(s); }, pos = [], col = [], uv = [], idx = [], W = nv + 1;
  for (let i = 0; i < nu; i++) for (let j = 0; j <= nv; j++) {
    const u = i / (nu - 1) * Math.PI, a = j / nv * 2 * Math.PI, v = a - .72 * Math.cos(a), cu = Math.cos(u), x = Math.sign(cu) * Math.abs(cu) ** .94, r = Math.sin(u) ** .84, z = r * Math.cos(v), y = r * Math.sin(v);
    const wob = 1 + .025 * Math.sin(3 * x + rnd(1) * 6) + .02 * Math.sin(5 * z + 2 * x + rnd(2) * 6), z0 = z * .72 * wob * (1 - .06 * x), d = Math.abs(z0), zz = z0 + (y < 0 ? .06 * Math.sin(x * 2.7 + .3) * Math.min(1, -y * 1.6) * r : 0);
    const fade = 1 - clamp((Math.abs(x) - .72) / .26, 0, 1) ** 2; let yy = y > 0 ? y * .56 * wob : y * .3;
    if (y <= 0) yy += (.3 * Math.exp(-((d / .034) ** 1.5)) + .15 * Math.exp(-((d / .15) ** 2))) * fade * clamp(-y * 3, 0, 1);
    yy += (.006 * Math.sin(zz * 34 + 3 * Math.sin(x * 3)) + .006 * Math.sin(x * 15 + zz * 9)) * r;
    const cr = y > 0 ? 0 : Math.exp(-((d / .012) ** 2)) * fade * 2.2; ao.push(y > 0 ? 1 : 1 - fade * (.8 * Math.exp(-((d / .036) ** 2)) + .16 * Math.exp(-((d / .2) ** 2)))); const m = 1 + .22 * Math.sin(x * 4.1 + rnd(3) * 6 + 2 * Math.sin(zz * 5)) * Math.sin(yy * 9 + zz * 3 + rnd(4) * 6);
    pos.push(x, yy, zz); col.push(m * (1 + cr), m * (1 + cr * .9), m * (1 + cr * .8)); uv.push(u / Math.PI * 3, j / nv * 4);
    if (i < nu - 1 && j < nv) { const p = i * W + j; idx.push(p, p + W, p + 1, p + 1, p + W, p + W + 1); }
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('shade', new T.Float32BufferAttribute(ao, 1)); g.setIndex(idx); g.computeVertexNormals();
  const n = g.attributes.normal, A = new T.Vector3(), B = new T.Vector3();
  for (let i = 0; i < nu; i++) { const p = i * W, q = p + nv; A.fromBufferAttribute(n, p); B.fromBufferAttribute(n, q); A.add(B).normalize(); n.setXYZ(p, A.x, A.y, A.z); n.setXYZ(q, A.x, A.y, A.z); }
  return g;
}
function skin() {
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'), im = x.createImageData(S, S), oct = [[24, .5], [56, .3], [128, .2]].map(([n, a]) => [n, a, Float32Array.from({ length: n * n }, (_, i) => { const s = Math.sin(i * 12.9898 + n) * 43758.5453; return s - Math.floor(s); })]);
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) { let v = 0; for (const [n, a, g] of oct) { const fx = i / S * n, fy = j / S * n, x0 = fx | 0, y0 = fy | 0, u = fx - x0, w = fy - y0, s = u * u * (3 - 2 * u), t = w * w * (3 - 2 * w), G = (p, q) => g[(q % n) * n + p % n]; v += a * lerp(lerp(G(x0, y0), G(x0 + 1, y0), s), lerp(G(x0, y0 + 1), G(x0 + 1, y0 + 1), s), t); } const k = (j * S + i) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = v * 255; im.data[k + 3] = 255; }
  x.putImageData(im, 0, 0); const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; return t;
}
function studio(gl) {
  const s = new T.Scene(), p = (w, h, i, x, y, z, c) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.add(new T.Mesh(new T.SphereGeometry(30, 16, 12), new T.MeshBasicMaterial({ color: new T.Color(.16, .14, .13), side: T.BackSide })));
  p(6, 5, 12, -5, 7, 5, '#fff'); p(2, 7, 9, 8, 1, 3, '#ffd9b5'); p(9, 3, 6, 0, 5, -8, '#dfe9ff'); p(12, 2, 1.4, 0, -7, 4, '#ffcf9f');
  const g = new T.PMREMGenerator(gl), r = g.fromScene(s, .03); g.dispose(); return r.texture;
}

const canvas = $('gl'); let gl; try { gl = new T.WebGLRenderer({ canvas, alpha: true, antialias: true }); } catch { canvas.remove(); }
if (gl) {
  if (touch) lean(T);
  gl.toneMapping = T.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05; gl.setClearColor(0, 0);
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, .1, 60), D = 12; cam.position.z = D; scene.environment = studio(gl);
  const bump = skin(), phone = innerWidth < 760, mat = o => {
    const m = new T.MeshPhysicalMaterial({ vertexColors: true, bumpMap: bump, bumpScale: 1.6, roughness: .42, clearcoat: touch ? 0 : .2, clearcoatRoughness: .3, ...o });
    // the crease sits in its own shadow
    m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float shade; varying float vShade;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvShade = shade;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vShade;').replace('#include <opaque_fragment>', 'outgoingLight *= pow(vShade, 1.5);\n#include <opaque_fragment>'); };
    return m;
  };
  const small = [1, 2].map(s => beanGeometry(s, 56, 72)), dark = mat({ color: '#2e150b' }), rain = new T.Group(); scene.add(rain);
  const big = new T.Mesh(beanGeometry(5, 150, 190), mat({ color: '#8d9460', bumpScale: 2.2 })); big.rotation.order = 'YXZ'; scene.add(big);
  let W = 1, H = 1, beans = [], seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  // Beans keep clear of the headline and the cup.
  self.placeBeans = () => {
    seed = 7; for (const b of beans) rain.remove(b.m); beans = []; const tall = W < H, side = root.dir === 'rtl' ? 1 : -1, n = phone ? 13 : 24;
    for (let guard = 0; beans.length < n && guard < 900; guard++) {
      const x = rnd() * 2.2 - 1.1, y = 1.15 - rnd() * 3.1, z = -5 + rnd() * 7.5;
      if (y > -1 && (tall ? (y < .05 || (Math.abs(x) < .62 && y < .55)) : (x * side > .02 && y < .62 && y > -.72) || (x * side < -.05 && x * side > -.72 && y > -.75 && y < .62))) continue;
      const m = new T.Mesh(small[beans.length % 2], dark), s = (tall ? .24 : .34) + rnd() * .16; m.scale.setScalar(s); m.rotation.set(rnd() * 6, rnd() * 6, rnd() * 6); rain.add(m);
      beans.push({ m, x, y, z, v: .75 + (z + 5) * .11, a: rnd() * 6, w: .15 + rnd() * .35, r: m.rotation.clone() });
    }
  };
  const RAMP = [[0, '#7f8650', .78, 0, '#cfd3a0'], [.22, '#a4682f', .62, .05, '#e6b671'], [.5, '#5a2c12', .5, .12, '#c98b52'], [.8, '#2c130a', .4, .3, '#5c2c17'], [1, '#150a07', .27, .65, '#3d180d']].map(r => [r[0], new T.Color(r[1]), r[2], r[3], new T.Color(r[4])]);
  const bg = new T.Color(), spinEl = $('spin'); let yaw = .5, yawTo = .5, tilt = 0, tiltTo = 0, px = null, py = 0, deg = 0, last = 0, running = false, mx = 0, mxTo = 0;
  spinEl.addEventListener('pointerdown', e => { px = e.clientX; py = e.clientY; spinEl.setPointerCapture(e.pointerId); });
  spinEl.addEventListener('pointermove', e => { if (px === null) return; yawTo += (e.clientX - px) * .01; tiltTo = clamp(tiltTo + (e.clientY - py) * .006, -.7, .7); px = e.clientX; py = e.clientY; wake(); });
  for (const n of ['pointerup', 'pointercancel']) spinEl.addEventListener(n, () => px = null);
  addEventListener('pointermove', e => { if (e.pointerType === 'mouse') mxTo = e.clientX / W * 2 - 1; }, { passive: true });

  function render(now, dt) {
    const y = self.softY ?? scrollY, half = Math.tan(T.MathUtils.degToRad(15)), t = calm.matches ? 0 : now / 1000, hero = y < H * 2.6; rain.visible = hero;
    mx = lerp(mx, mxTo, 1 - Math.exp(-dt * 3));
    if (hero) for (const b of beans) { const hh = half * (D - b.z), up = y / H * 2 * b.v; b.m.position.set((b.x - mx * .02 * (b.z + 6)) * hh * cam.aspect, (b.y + up + Math.sin(t * .6 + b.a) * .02) * hh, b.z); b.m.rotation.set(b.r.x + t * b.w + up * 1.4, b.r.y + t * b.w * .7, b.r.z + up); }
    const r = spinEl.getBoundingClientRect(), seen = r.bottom > -H * .4 && r.top < H * 1.4; big.visible = seen;
    if (seen) {
      deg = calm.matches ? self.roast.deg / 100 : lerp(deg, self.roast.deg / 100, 1 - Math.exp(-dt * 7)); let i = 0; while (i < RAMP.length - 2 && deg > RAMP[i + 1][0]) i++; const a = RAMP[i], b = RAMP[i + 1], f = clamp((deg - a[0]) / (b[0] - a[0]), 0, 1), k = 1 - Math.exp(-dt * 8);
      big.material.color.lerpColors(a[1], b[1], f); big.material.roughness = lerp(a[2], b[2], f); if (!touch) big.material.clearcoat = lerp(a[3], b[3], f); bg.lerpColors(a[4], b[4], f);
      root.style.setProperty('--rb', '#' + bg.getHexString()); self.roastDark = bg.r * .3 + bg.g * .59 + bg.b * .11 < .17; root.style.setProperty('--ri', self.roastDark ? '#fff' : '#1d0f0a');
      yaw = lerp(yaw, yawTo, k); tilt = lerp(tilt, tiltTo, k);
      const u = half * D * 2 / H, s = Math.min(r.height * 1.5, W * (W < H ? .56 : .72)) * u / 2 * lerp(.88, 1.06, deg); big.scale.setScalar(s);
      big.position.set((r.left + r.width / 2 - W / 2) * u, (H / 2 - r.top - r.height * (W < H ? .52 : .46)) * u, 0); big.rotation.set(-Math.PI / 2 + .34 + tilt, 0, 0); big.rotateY(0); big.rotation.y = 0; big.rotation.z = yaw - .9 + (calm.matches ? 0 : Math.sin(t * .5) * .06) + deg * 1.1; big.rotation.x += Math.sin(yaw * .9) * .5;
    }
    gl.render(scene, cam); return (hero && !calm.matches) || (seen && !calm.matches);
  }
  const beat = touch ? pace(d => { gl.setPixelRatio(d); gl.setSize(W, H, false); }) : null; let lastY = -1, busy = 0, owed = 0;
  function frame(now) { const dt = Math.max(0, Math.min(.05, (now - last) / 1000)); last = now; owed += dt; const y = self.softY ?? scrollY; if (y !== lastY || px !== null || Math.abs(yawTo - yaw) > .004 || Math.abs(deg - self.roast.deg/100) > .003) { lastY = y; busy = now; }
    if (beat && !beat.draw(now, now - busy < 250 ? 2 : 1)) { requestAnimationFrame(frame); return; } const k = Math.min(.06, owed); owed = 0; if (render(now, beat ? k : dt) && !document.hidden) requestAnimationFrame(frame); else running = false; }
  function wake() { if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); } } self.wakeBeans = wake;
  function size() { W = innerWidth; H = touch ? canvas.clientHeight : innerHeight; gl.setPixelRatio(beat ? beat.dpr : Math.min(devicePixelRatio, W < 760 ? 1.7 : 1.8)); gl.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); self.placeBeans(); wake(); }
  let lw = 0; addEventListener('resize', () => { if (innerWidth !== lw || !touch && Math.abs(innerHeight - H) > 120) { lw = innerWidth; size(); } }); document.addEventListener('visibilitychange', () => document.hidden || wake()); lw = innerWidth; size();
}
