import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { phone, weak, pace, shadows } from './light.js';
// A bouquet in 3D made from photographs of real flowers: each photo is shaped into a dome, and the domes sit on a round cap inside folded paper.
const cv = document.getElementById('gl'), box = cv.parentElement, pick = document.getElementById('pick'), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = i => { const s = Math.sin(i * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, preserveDrawingBuffer: !!self.still }); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NoToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, .1, 60);
const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .5;
const sun = new THREE.DirectionalLight('#fff1dc', 1.5); sun.position.set(-3.2, 6.5, 6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.normalBias = .03; Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 18 }); scene.add(sun); const shade = phone ? shadows(THREE, R, sun, 1024) : null;
const fill = new THREE.DirectionalLight('#ffe3cf', .75); fill.position.set(5, -2.5, 6); scene.add(fill);
const world = new THREE.Group(), turn = new THREE.Group(); world.add(turn); scene.add(world); turn.rotation.order = 'XYZ';
const load = new THREE.TextureLoader(), tex = u => { const t = load.load(u, () => kick()); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = weak ? 2 : 8; return t; };

const SKIN = { pink: ['#0f4d3a', '#fff', '#f7b8c4', 1.04], garden: ['#0f4d3a', '#fff', '#ee7d6c', 1.08], orange: ['#5a1230', '#fff', '#f59a1c', .98], red: ['#f6b3c0', '#40071a', '#b3101c', 1.04], white: ['#1c5f8a', '#fff', '#f5f1e4', .98] };
const flowerGeo = (() => { const g = new THREE.PlaneGeometry(1, 1, 30, 30), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), r = Math.min(1.42, Math.hypot(x, y) * 2), a = Math.atan2(y, x); p.setZ(i, .34 * Math.cos(Math.min(r, 1.2) * 1.32) - .07 * Math.exp(-r * r * 26) + .022 * Math.sin(a * 5 + 1) * r * r); } g.computeVertexNormals(); return g; })();
const M = {}; for (const k in SKIN) M[k] = new THREE.MeshStandardMaterial({ map: tex(`f-${k}.webp`), alphaTest: .5, roughness: .82, side: THREE.DoubleSide, alphaToCoverage: true, color: { pink: '#f3e4e6', white: '#ebe7df', garden: '#fbf0ee' }[k] || '#fff' });

// green: eucalyptus photo, bent along its stem
const leafGeo = (() => { const g = new THREE.PlaneGeometry(1.9, 1.9 * .655, 22, 14); g.translate(-.95, .62, 0); g.rotateZ(-Math.PI * .31); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), x = p.getX(i); p.setZ(i, -.17 * y * y + .1 * x * x); } g.computeVertexNormals(); return g; })();
const leafMat = new THREE.MeshStandardMaterial({ map: tex('f-leaf.webp'), alphaTest: .45, roughness: .6, side: THREE.DoubleSide, alphaToCoverage: true }), leaves = [];
for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(leafGeo, leafMat); m.castShadow = m.receiveShadow = true; turn.add(m); leaves.push(m); }

const heart = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 14, 0, 6.2832, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#16351f', roughness: 1 })); heart.receiveShadow = true; turn.add(heart);
// paper
const bump = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, 512, 512); x.filter = 'blur(3px)'; for (let i = 0; i < 95; i++) { const px = rnd(i) * 512, py = rnd(i + 200) * 512, a = rnd(i + 400) * 6.3, l = 40 + rnd(i + 600) * 190, q = x.createLinearGradient(px - Math.sin(a) * 13, py + Math.cos(a) * 13, px + Math.sin(a) * 13, py - Math.cos(a) * 13); const s = rnd(i + 800) > .5; q.addColorStop(0, '#80808000'); q.addColorStop(.48, s ? '#ffffff55' : '#00000055'); q.addColorStop(.52, s ? '#00000055' : '#ffffff55'); q.addColorStop(1, '#80808000'); x.strokeStyle = q; x.lineWidth = 26; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); } x.filter = 'none'; for (let i = 0; i < 7000; i++) { x.fillStyle = rnd(i + 3e3) > .5 ? '#ffffff12' : '#00000012'; x.fillRect(rnd(i + 5e3) * 512, rnd(i + 9e3) * 512, 2, 1); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 1); return t; })();
const paperMat = new THREE.MeshStandardMaterial({ color: '#c08d55', roughness: .82, side: THREE.DoubleSide, bumpMap: bump, bumpScale: 1.6 });
const NU = 150, NV = 26, sheets = [];
for (let s = 0; s < 3; s++) { const g = new THREE.PlaneGeometry(1, 1, NU, NV), m = new THREE.Mesh(g, paperMat); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; turn.add(m); sheets.push(m); }
const tri = x => { x = x - Math.floor(x); return x < .5 ? x * 2 : 2 - x * 2; };
function fold(rad, top) { // rad: radius of the flower cap at its edge, top: height of that edge above the tie
  sheets.forEach((m, s) => { const p = m.geometry.attributes.position, span = Math.PI * (s === 2 ? 1.16 : 1.52), mid = [Math.PI * 1.5, Math.PI * .92, Math.PI * .1][s], out = s * .035;
    for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) { const u = i / NU, v = j / NV, a = mid + (u - .5) * span, back = .5 - .5 * Math.sin(a), corner = Math.pow(tri(u * 3 + s * .37), 1.5);
      const len = top * (1.02 + .2 * back) + rad * (.2 + .42 * corner * (.45 + back * .75)), h = v * len, k = h / top, flare = Math.max(0, k - .82);
      const r = .13 + out + (rad + .05 - .13) * Math.pow(Math.min(k, 1.04), .86) + flare * rad * (.42 + .2 * corner) + (tri(a * 1.75 + s * .3) - .5) * .13 * Math.min(1, k * 1.5) * (1 - .55 * Math.max(0, k - .7)) + (tri(a * 4.1 + s) - .5) * .035 * Math.min(1, k * 2) + Math.sin(a * 5 + s) * .03 * k;
      const n = j * (NU + 1) + i; p.setXYZ(n, Math.cos(a) * r, h, -Math.sin(a) * r); }
    p.needsUpdate = true; m.geometry.computeVertexNormals(); });
}
// skirt under the ribbon, stems and ribbon
const skirt = (() => { const g = new THREE.CylinderGeometry(.135, .46, .95, 90, 10, true), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = p.getY(i), a = Math.atan2(z, x), k = (.475 - y) / .95, q = 1 + Math.sin(a * 9) * .13 * k + Math.sin(a * 4 + 1) * .1 * k; p.setX(i, x * q); p.setZ(i, z * q); if (k > .9) p.setY(i, y - tri(a / 6.283 * 5) * .16); } g.translate(0, -.47, 0); g.computeVertexNormals(); const m = new THREE.Mesh(g, paperMat); m.castShadow = m.receiveShadow = true; turn.add(m); return m; })();
{ const g = new THREE.ConeGeometry(.5, .8, 40, 1, true); g.rotateX(Math.PI); g.translate(0, .32, 0); const m = new THREE.Mesh(g, paperMat); turn.add(m); }
const silk = new THREE.MeshStandardMaterial({ color: '#fff3da', roughness: .32, side: THREE.DoubleSide }), band = new THREE.Mesh(new THREE.CylinderGeometry(.2, .19, .22, 48, 1, true), silk); band.castShadow = true; turn.add(band);
for (const s of [-1, 1]) { const g = new THREE.PlaneGeometry(.13, 1.15, 1, 30), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), k = (.575 - p.getY(i)); p.setXYZ(i, s * (.05 + k * .2) + x * Math.cos(k * 1.3), -k * .95, .2 + .16 * k + Math.sin(k * 5) * .05 + x * Math.sin(k * 1.3)); } g.computeVertexNormals(); const m = new THREE.Mesh(g, silk); m.castShadow = true; turn.add(m);
  const lg = new THREE.TorusGeometry(.17, .001, 2, 40), loop = new THREE.BufferGeometry(), vs = [], ix = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.283, x = s * (.2 - .2 * Math.cos(a)), y = .11 * Math.sin(a) * (1 + .3 * Math.cos(a)); vs.push(x, y, .2, x * 1.02, y * .9 + .01, .33); if (i < 40) { const b = i * 2; ix.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); } } loop.setAttribute('position', new THREE.Float32BufferAttribute(vs, 3)); loop.setIndex(ix); loop.computeVertexNormals(); const l = new THREE.Mesh(loop, silk); l.castShadow = true; turn.add(l); lg.dispose(); }

// card
const cc = document.createElement('canvas'); cc.width = 640; cc.height = 400; const cx = cc.getContext('2d'), ct = new THREE.CanvasTexture(cc); ct.colorSpace = THREE.SRGBColorSpace; ct.anisotropy = 8;
const card = new THREE.Mesh(new THREE.BoxGeometry(.96, .6, .012), [0, 0, 0, 0, 1, 0].map(f => new THREE.MeshStandardMaterial(f ? { map: ct, roughness: .7 } : { color: '#fffdf7', roughness: .7 }))); card.castShadow = card.receiveShadow = true; card.visible = false; turn.add(card);
function write(s) { cx.fillStyle = '#fffdf7'; cx.fillRect(0, 0, 640, 400); cx.fillStyle = '#10261d'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; const words = s.split(' '), rtl = /[\u0600-\u06ff]/.test(s); cx.direction = rtl ? 'rtl' : 'ltr'; let z = 84, L; for (; z > 34; z -= 4) { cx.font = `600 ${z}px Lemonada`; L = ['']; for (const w of words) { const t = (L.at(-1) + ' ' + w).trim(); if (cx.measureText(t).width > 540 && L.at(-1)) L.push(w); else L[L.length - 1] = t; } if (L.length <= 3 && L.every(l => cx.measureText(l).width <= 560) && L.length * z * 1.35 < 350) break; } L.forEach((l, i) => cx.fillText(l, 320, 200 + (i - (L.length - 1) / 2) * z * 1.35)); ct.needsUpdate = true; }

// petals that fall when a flower is added
const petGeo = (() => { const g = new THREE.CircleGeometry(.1, 16), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, .5 + (u.getX(i) - .5) * .2, .17 + (u.getY(i) - .5) * .2); for (let i = 0; i < p.count; i++) { const x = p.getX(i) * (1 - p.getY(i) * 1.6), y = p.getY(i) * 1.25; p.setXYZ(i, x, y, (x * x + y * y) * 2.6); } g.computeVertexNormals(); return g; })(), pets = [];
for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(petGeo, new THREE.MeshStandardMaterial({ roughness: .7, side: THREE.DoubleSide })); m.visible = false; m.castShadow = true; scene.add(m); pets.push({ m, v: V(0, 0, 0), life: 0, s: i }); }
let pi = 0; function burst(at, k, n) { if (calm) return; for (let i = 0; i < n; i++) { const p = pets[pi++ % pets.length], q = pi * 3.1; p.m.position.copy(at).add(V(rnd(q) - .5, rnd(q + 1) * .4, .3 + rnd(q + 2) * .4)); p.v.set((rnd(q + 3) - .5) * 1.7, .7 + rnd(q + 4), .5 + rnd(q + 5) * .7); p.life = 4.4; p.m.material.map = M[k].map; p.m.material.needsUpdate = true; p.m.visible = true; } }

// layout
const hs = V(.5, .3, .5), cp = V(0, 1, 1), cq = new THREE.Quaternion(), mx = new THREE.Matrix4();
let list = [], rad = 1.2, edge = 1, gr = 1.2, gt = 1.4, paper = new THREE.Color('#c08d55'), centre = 1.2, view = 1;
const Y = V(0, 1, 0), Z = V(0, 0, 1), up = new THREE.Vector3(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion();
function cap(n) { const t = Math.min(1.28, .62 + n * .034), s2 = n * .4; return { t, R: Math.sqrt(s2 / (2 * Math.PI * (1 - Math.cos(t)))) }; }
function arrange() {
  const n = list.length, { t, R: B } = cap(n); rad = B * Math.sin(t) + .3; edge = 1.05 + rad * .62; const cy = edge - B * Math.cos(t) + .04; hs.set(rad - .34, Math.max(.12, B * (1 - Math.cos(t)) - .1), rad - .34);
  list.forEach((f, i) => { const th = t * Math.sqrt((i + .32) / n), a = i * 2.39996 + 1.1; up.set(Math.sin(th) * Math.cos(a), Math.cos(th), Math.sin(th) * Math.sin(a)); f.to.copy(up).multiplyScalar(B + (rnd(f.id) - .5) * .13).add(V(0, cy, 0)); q0.setFromUnitVectors(Z, up.clone().add(V(0, .12, 0)).normalize()); q1.setFromAxisAngle(Z, rnd(f.id + 50) * 6.283); f.q.copy(q0).multiply(q1); f.s = SKIN[f.k][3] * (.97 + rnd(f.id + 90) * .14) * (1 + Math.max(0, 14 - n) * .016); });
  up.set(-.46, .7, .62).normalize(); cp.copy(up).multiplyScalar(B + .6).add(V(0, cy, 0)); mx.lookAt(up, V(0, 0, 0), Y); cq.setFromRotationMatrix(mx);
  leaves.forEach((m, i) => { if (i > 10) { const j = i - 11, th = t * (.38 + .5 * (j % 3) / 2), a = j * 2.39996 + 2.6; up.set(Math.sin(th) * Math.cos(a), Math.cos(th), Math.sin(th) * Math.sin(a)); m.userData = { p: up.clone().multiplyScalar(B - .52).add(V(0, cy, 0)), a, lean: th * .8, s: .5 }; return; } const a = i / 11 * 6.283 + rnd(i) * .5, lean = .62 + rnd(i + 5) * .3, r = rad * .62; m.userData = { p: V(Math.cos(a) * r, edge - .42 + rnd(i + 9) * .2, Math.sin(a) * r), a, lean, s: .84 + rnd(i + 20) * .3 }; });
  centre = edge * .62 + B * .2; view = Math.max(edge + B * 1.05 + 1.5, rad * 2.75);
}
let id = 0; const make = k => { const m = new THREE.Mesh(flowerGeo, M[k]); m.castShadow = m.receiveShadow = true; m.scale.setScalar(.001); turn.add(m); return { k, m, id: ++id, to: V(0, 0, 0), q: new THREE.Quaternion(), v: V(0, 0, 0), s: 1, sc: .001, sv: 0, out: false }; };
let gone = [], first = true, look = '';
addEventListener('bouquet', e => { const d = e.detail, want = [...d.stems], next = [], pool = [...list];
  for (const k of want) { const i = pool.findIndex(f => f.k === k); if (i > -1) next.push(pool.splice(i, 1)[0]); else next.push(make(k)); }
  pool.forEach(f => { f.out = true; gone.push(f); }); list = next; arrange();
  list.forEach((f, i) => { if (f.m.scale.x < .01 && !f.born) { f.born = 1; f.wait = first ? .15 + i * .075 : 0; const s = f.to.clone().normalize(); f.m.position.copy(f.to).add(first ? V(s.x * 4, 3 + rnd(i) * 2, s.z * 4 + 1) : V((rnd(f.id) - .5) * 2, 2.6, 2.4)); f.m.quaternion.set(rnd(i), rnd(i + 1), rnd(i + 2), 1).normalize(); } });
  if (d.what === 'add') { const f = list.at(-1); f.pop = true; }
  paper.set(d.colour); const best = Object.keys(SKIN).map(k => [want.filter(s => s === k).length, k]).sort((a, b) => b[0] - a[0])[0][1];
  const hot = d.what === 'add' ? (want.filter(s => s === want.at(-1)).length * 1.25 >= want.filter(s => s === best).length ? want.at(-1) : best) : best;
  if (hot !== look) { look = hot; box.style.setProperty('--bg', SKIN[hot][0]); box.style.setProperty('--fg', SKIN[hot][1]); }
  card.visible = !!d.msg; if (d.msg) write(d.msg); kick();
});

// view
let W = 0, H = 0, ry = -.25, rx = 0, vy = 0, drag = null, seen = true, auto = 0;
const beat = phone ? pace(d => { R.setPixelRatio(d); R.setSize(W, H, false); }) : null; let busy = 0;
function size() { const r = box.getBoundingClientRect(); W = r.width; H = r.height; R.setPixelRatio(beat ? beat.dpr : Math.min(devicePixelRatio, 2)); R.setSize(W, H, false); cam.aspect = W / H; kick(); }
function frame() { const wide = W >= 900, rtl = document.documentElement.dir === 'rtl', ph = pick.offsetHeight, topPad = wide ? 40 : document.querySelector('.say').getBoundingClientRect().bottom - box.getBoundingClientRect().top - 14; const pw = wide ? pick.offsetWidth : 0, aw = W - pw, ah = wide ? H - 60 : H - ph - topPad, cxp = wide ? (rtl ? aw / 2 : pw + aw / 2) : W / 2, cyp = wide ? H / 2 + 6 : topPad + ah / 2;
  const px = Math.min(ah * (wide ? .86 : 1.02), aw * (wide ? 1.1 : 1.2)), f = Math.tan(cam.fov * Math.PI / 360), dist = view * H / (2 * f * px); cam.position.set(0, 0, dist); cam.setViewOffset(W, H, W / 2 - cxp, H / 2 - cyp, W, H); cam.updateProjectionMatrix(); }
cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY }; cv.setPointerCapture(e.pointerId); kick(); });
cv.addEventListener('pointermove', e => { if (!drag) return; vy = (e.clientX - drag.x) * .0085; ry += vy; if (e.pointerType === 'mouse') rx = Math.max(-.4, Math.min(.4, rx + (e.clientY - drag.y) * .004)); drag = { x: e.clientX, y: e.clientY }; auto = 0; });
for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, () => drag = null);
cv.tabIndex = 0; cv.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') vy -= .09; else if (e.key === 'ArrowRight') vy += .09; else return; e.preventDefault(); kick(); });

const tmp = V(0, 0, 0); let time = 0, fr = 0, ft = 0;
function step(dt) {
  time += dt; auto += dt; if (!drag) { ry += vy; vy *= Math.pow(.05, dt); }
  const sway = calm ? 0 : Math.sin(time * .55) * .2 * Math.min(1, auto * .6);
  gr += (rad - gr) * Math.min(1, dt * 7); gt += (edge - gt) * Math.min(1, dt * 7); if (Math.abs(gr - fr) + Math.abs(gt - ft) > .0015) { fold(gr, gt); fr = gr; ft = gt; } paperMat.color.lerp(paper, Math.min(1, dt * 6)); heart.scale.lerp(hs, Math.min(1, dt * 6)); heart.position.y += (edge - .06 - heart.position.y) * Math.min(1, dt * 6);
  for (const f of list) { if (f.wait > 0) { f.wait -= dt; continue; } const m = f.m, k = 62, c = 10.5; tmp.copy(f.to).sub(m.position).multiplyScalar(k).addScaledVector(f.v, -c); f.v.addScaledVector(tmp, dt); m.position.addScaledVector(f.v, dt); m.quaternion.slerp(f.q, Math.min(1, dt * 6)); f.sv += ((f.s - f.sc) * 120 - f.sv * 13) * dt; f.sc = Math.max(.001, f.sc + f.sv * dt); m.scale.setScalar(f.sc); if (f.pop && m.position.distanceTo(f.to) < .25) { f.pop = false; m.getWorldPosition(tmp); burst(tmp.clone(), f.k, 6); } }
  gone = gone.filter(f => { f.v.add(V(0, -7 * dt, 3 * dt)); f.m.position.addScaledVector(f.v, dt); f.m.rotateZ(dt * 2); f.sc *= Math.pow(.02, dt); f.m.scale.setScalar(f.sc); if (f.sc < .03) { turn.remove(f.m); return false; } return true; });
  leaves.forEach((m, i) => { const u = m.userData; if (!u.p) return; m.position.lerp(u.p, Math.min(1, dt * 5)); const b = calm ? 0 : Math.sin(time * 1.1 + i) * .015; m.rotation.set(0, 0, 0); m.rotateY(-u.a + Math.PI / 2); m.rotateX(u.lean + b); m.scale.setScalar(u.s); });
  card.position.lerp(cp, Math.min(1, dt * 5)); card.quaternion.slerp(cq, Math.min(1, dt * 5));
  for (const p of pets) if (p.life > 0) { p.life -= dt; p.v.y -= 2.1 * dt; p.v.multiplyScalar(Math.pow(.55, dt)); p.m.position.addScaledVector(p.v, dt); p.m.position.x += Math.sin(time * 2.4 + p.s) * .5 * dt; p.m.rotation.set(time * 1.6 + p.s, time * 1.1 + p.s * 2, p.s); p.m.scale.setScalar(Math.min(1, p.life) * (1 + p.s % 3 * .25)); if (p.life <= 0) p.m.visible = false; }
  turn.rotation.y = ry + sway; turn.position.y = -centre; world.rotation.x = .74 + rx + (calm ? 0 : Math.sin(time * .7) * .015); world.position.y = -.02;
}
let last = 0, on = false; function loop(t) { if (!on) return; const dt = Math.max(.001, Math.min(.033, (t - last) / 1000 || .016)); last = t; step(dt); if (drag || Math.abs(vy) > .003 || gone.length || Math.abs(rad-gr) > .004 || list.some(f => f.wait > 0 || Math.abs(f.sv) > .02)) busy = t; const live = t - busy < 400 ? 2 : 1; if (!beat || beat.draw(t, live)) { if (shade) shade.look(scene, live > 1 ? 2 : 3); frame(); R.render(scene, cam); } if (seen && !self.still) requestAnimationFrame(loop); else on = false; }
function kick() { if (!on && seen && !self.still) { on = true; last = performance.now(); requestAnimationFrame(loop); } }
new IntersectionObserver(e => { seen = e[0].isIntersecting; kick(); }).observe(box); new ResizeObserver(size).observe(box); size();
document.fonts.load('600 80px Lemonada').catch(() => {}).then(() => { first = true; self.shopState(); first = false; });
if (self.still) self.nouar = { run(s, dt = 1 / 30) { for (let i = 0; i < s / dt; i++) step(dt); frame(); R.render(scene, cam); }, spin(a) { ry = a; auto = 0; }, tilt(a) { rx = a; } };
