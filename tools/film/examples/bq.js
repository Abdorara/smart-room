// The site's own bouquet (sites/bab-nouar/bouquet.js), without its page wiring, so that it can stand in another 3D scene.
import * as THREE from 'three';
export function bouquet({ onLook, tex: loadTex }) {
const calm = false, V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = i => { const s = Math.sin(i * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const holder = new THREE.Group(), world = new THREE.Group(), turn = new THREE.Group(); world.add(turn); holder.add(world); turn.rotation.order = 'XYZ'; const tex = u => loadTex('../site/' + u);
const SKIN = { pink: ['#0f4d3a', '#fff', '#f7b8c4', 1.04], garden: ['#0f4d3a', '#fff', '#ee7d6c', 1.08], orange: ['#5a1230', '#fff', '#f59a1c', .98], red: ['#f6b3c0', '#40071a', '#b3101c', 1.04], white: ['#1c5f8a', '#fff', '#f5f1e4', .98] };
const flowerGeo = (() => { const g = new THREE.PlaneGeometry(1, 1, 30, 30), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), r = Math.min(1.42, Math.hypot(x, y) * 2), a = Math.atan2(y, x); p.setZ(i, .34 * Math.cos(Math.min(r, 1.2) * 1.32) - .07 * Math.exp(-r * r * 26) + .022 * Math.sin(a * 5 + 1) * r * r); } g.computeVertexNormals(); return g; })();
const M = {}; for (const k in SKIN) M[k] = new THREE.MeshLambertMaterial({ map: tex(`f-${k}.webp`), alphaTest: .5, side: THREE.DoubleSide, color: { pink: '#f3e4e6', white: '#ebe7df', garden: '#fbf0ee' }[k] || '#fff' });

// flowers stop at the wrapping paper: anything that would poke through the cone is left out
const inv = new THREE.Matrix4(), cone2 = new THREE.Vector2(1.2, 1.4), loose = {}; for (const k in M) { loose[k] = M[k].clone(); M[k].onBeforeCompile = s => { s.uniforms.uInv = { value: inv }; s.uniforms.uC = { value: cone2 };
  s.vertexShader = 'uniform mat4 uInv; varying vec3 vB;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vB = (uInv * modelMatrix * vec4(transformed, 1.)).xyz;');
  s.fragmentShader = 'uniform vec2 uC; varying vec3 vB;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n { float k = vB.y / uC.y; if (k < .97 && length(vB.xz) > .13 + (uC.x - .08) * pow(clamp(k, 0., 1.), .86) - .11) discard; }'); }; }

// green: eucalyptus photo, bent along its stem
const leafGeo = (() => { const g = new THREE.PlaneGeometry(1.9, 1.9 * .655, 22, 14); g.translate(-.95, .62, 0); g.rotateZ(-Math.PI * .31); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), x = p.getX(i); p.setZ(i, -.17 * y * y + .1 * x * x); } g.computeVertexNormals(); return g; })();
const leafMat = new THREE.MeshLambertMaterial({ map: tex('f-leaf.webp'), alphaTest: .45, side: THREE.DoubleSide }), leaves = [];
for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(leafGeo, leafMat); m.castShadow = m.receiveShadow = true; turn.add(m); leaves.push(m); }

const heart = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 14, 0, 6.2832, 0, Math.PI / 2), new THREE.MeshLambertMaterial({ color: '#16351f' })); heart.receiveShadow = true; turn.add(heart);
// paper
const bump = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, 512, 512); x.filter = 'blur(3px)'; for (let i = 0; i < 95; i++) { const px = rnd(i) * 512, py = rnd(i + 200) * 512, a = rnd(i + 400) * 6.3, l = 40 + rnd(i + 600) * 190, q = x.createLinearGradient(px - Math.sin(a) * 13, py + Math.cos(a) * 13, px + Math.sin(a) * 13, py - Math.cos(a) * 13); const s = rnd(i + 800) > .5; q.addColorStop(0, '#80808000'); q.addColorStop(.48, s ? '#ffffff55' : '#00000055'); q.addColorStop(.52, s ? '#00000055' : '#ffffff55'); q.addColorStop(1, '#80808000'); x.strokeStyle = q; x.lineWidth = 26; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); } x.filter = 'none'; for (let i = 0; i < 7000; i++) { x.fillStyle = rnd(i + 3e3) > .5 ? '#ffffff12' : '#00000012'; x.fillRect(rnd(i + 5e3) * 512, rnd(i + 9e3) * 512, 2, 1); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 1); return t; })();
const paperMat = new THREE.MeshLambertMaterial({ color: '#c08d55', side: THREE.DoubleSide, bumpMap: bump, bumpScale: 2.2 });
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
const silk = new THREE.MeshLambertMaterial({ color: '#fff3da', side: THREE.DoubleSide }), band = new THREE.Mesh(new THREE.CylinderGeometry(.2, .19, .22, 48, 1, true), silk); band.castShadow = true; turn.add(band);
for (const s of [-1, 1]) { const g = new THREE.PlaneGeometry(.13, 1.15, 1, 30), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), k = (.575 - p.getY(i)); p.setXYZ(i, s * (.05 + k * .2) + x * Math.cos(k * 1.3), -k * .95, .2 + .16 * k + Math.sin(k * 5) * .05 + x * Math.sin(k * 1.3)); } g.computeVertexNormals(); const m = new THREE.Mesh(g, silk); m.castShadow = true; turn.add(m);
  const lg = new THREE.TorusGeometry(.17, .001, 2, 40), loop = new THREE.BufferGeometry(), vs = [], ix = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.283, x = s * (.2 - .2 * Math.cos(a)), y = .11 * Math.sin(a) * (1 + .3 * Math.cos(a)); vs.push(x, y, .2, x * 1.02, y * .9 + .01, .33); if (i < 40) { const b = i * 2; ix.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); } } loop.setAttribute('position', new THREE.Float32BufferAttribute(vs, 3)); loop.setIndex(ix); loop.computeVertexNormals(); const l = new THREE.Mesh(loop, silk); l.castShadow = true; turn.add(l); lg.dispose(); }

// card
const cc = document.createElement('canvas'); cc.width = 640; cc.height = 400; const cx = cc.getContext('2d'), ct = new THREE.CanvasTexture(cc); ct.colorSpace = THREE.SRGBColorSpace; ct.anisotropy = 8;
const card = new THREE.Mesh(new THREE.BoxGeometry(.96, .6, .012), [0, 0, 0, 0, 1, 0].map(f => new THREE.MeshLambertMaterial(f ? { map: ct } : { color: '#fffdf7' }))); card.castShadow = card.receiveShadow = true; card.visible = false; turn.add(card);
function write(s) { cx.fillStyle = '#fffdf7'; cx.fillRect(0, 0, 640, 400); cx.fillStyle = '#10261d'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; const words = s.split(' '), rtl = /[\u0600-\u06ff]/.test(s); cx.direction = rtl ? 'rtl' : 'ltr'; let z = 84, L; for (; z > 34; z -= 4) { cx.font = `600 ${z}px Lemonada`; L = ['']; for (const w of words) { const t = (L.at(-1) + ' ' + w).trim(); if (cx.measureText(t).width > 540 && L.at(-1)) L.push(w); else L[L.length - 1] = t; } if (L.length <= 3 && L.every(l => cx.measureText(l).width <= 560) && L.length * z * 1.35 < 350) break; } L.forEach((l, i) => cx.fillText(l, 320, 200 + (i - (L.length - 1) / 2) * z * 1.35)); ct.needsUpdate = true; }

// petals that fall when a flower is added
const petGeo = (() => { const g = new THREE.CircleGeometry(.1, 16), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, .5 + (u.getX(i) - .5) * .2, .17 + (u.getY(i) - .5) * .2); for (let i = 0; i < p.count; i++) { const x = p.getX(i) * (1 - p.getY(i) * 1.6), y = p.getY(i) * 1.25; p.setXYZ(i, x, y, (x * x + y * y) * 2.6); } g.computeVertexNormals(); return g; })(), pets = [];
for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(petGeo, new THREE.MeshLambertMaterial({ side: THREE.DoubleSide })); m.visible = false; m.castShadow = true; holder.add(m); pets.push({ m, v: V(0, 0, 0), life: 0, s: i }); }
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
function change(d) { const  want = [...d.stems], next = [], pool = [...list];
  for (const k of want) { const i = pool.findIndex(f => f.k === k); if (i > -1) next.push(pool.splice(i, 1)[0]); else next.push(make(k)); }
  pool.forEach(f => { f.out = true; gone.push(f); }); list = next; arrange();
  list.forEach((f, i) => { if (f.m.scale.x < .01 && !f.born) { f.born = 1; f.wait = first ? .15 + i * .075 : 0; const s = f.to.clone().normalize(); f.m.position.copy(f.to).add(first ? V(s.x * 4, 3 + rnd(i) * 2, s.z * 4 + 1) : V(s.x * 2.2 + (rnd(f.id) - .5) * .6, 2.9, s.z * 1.6)); f.m.quaternion.set(rnd(i), rnd(i + 1), rnd(i + 2), 1).normalize(); } });
  if (d.what === 'add') { const f = list.at(-1); f.pop = true; }
  paper.set(d.colour); const best = Object.keys(SKIN).map(k => [want.filter(s => s === k).length, k]).sort((a, b) => b[0] - a[0])[0][1];
  const hot = d.what === 'add' ? (want.filter(s => s === want.at(-1)).length * 1.25 >= want.filter(s => s === best).length ? want.at(-1) : best) : best;
  if (hot !== look) { look = hot; onLook(SKIN[hot][0], SKIN[hot][1]); }
  card.visible = !!d.msg; if (d.msg) write(d.msg);
}


let ry = -.25, rx = 0, vy = 0, drag = null, auto = 0;
sheets.forEach(m => m.castShadow = false); const cone = new THREE.Mesh(new THREE.CylinderGeometry(1, .1, 1, 40, 1, true).translate(0, .5, 0), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide })); turn.add(cone);
const tmp = V(0, 0, 0); let time = 0, fr = 0, ft = 0;
function step(dt) {
  time += dt; auto += dt; if (!drag) { ry += vy; vy *= Math.pow(.05, dt); }
  const sway = calm ? 0 : Math.sin(time * .55) * .2 * Math.min(1, auto * .6);
  gr += (rad - gr) * Math.min(1, dt * 7); gt += (edge - gt) * Math.min(1, dt * 7); if (Math.abs(gr - fr) + Math.abs(gt - ft) > .0015) { fold(gr, gt); fr = gr; ft = gt; } paperMat.color.lerp(paper, Math.min(1, dt * 6)); heart.scale.lerp(hs, Math.min(1, dt * 6)); heart.position.y += (edge - .06 - heart.position.y) * Math.min(1, dt * 6);
  cone.scale.set(gr * .82, gt * .92, gr * .82);
  for (const f of list) { if (f.wait > 0) { f.wait -= dt; continue; } const m = f.m, k = 62, c = 10.5; tmp.copy(f.to).sub(m.position).multiplyScalar(k).addScaledVector(f.v, -c); f.v.addScaledVector(tmp, dt); m.position.addScaledVector(f.v, dt); m.quaternion.slerp(f.q, Math.min(1, dt * 6)); f.sv += ((f.s - f.sc) * 120 - f.sv * 13) * dt; f.sc = Math.max(.001, f.sc + f.sv * dt); m.scale.setScalar(f.sc); if (f.pop && m.position.distanceTo(f.to) < .25) { f.pop = false; m.getWorldPosition(tmp); holder.worldToLocal(tmp); burst(tmp.clone(), f.k, 6); } }
  gone = gone.filter(f => { f.v.add(V(0, -7 * dt, 3 * dt)); f.m.position.addScaledVector(f.v, dt); f.m.rotateZ(dt * 2); f.sc *= Math.pow(.02, dt); f.m.scale.setScalar(f.sc); if (f.sc < .03) { turn.remove(f.m); return false; } return true; });
  leaves.forEach((m, i) => { const u = m.userData; if (!u.p) return; m.position.lerp(u.p, Math.min(1, dt * 5)); const b = calm ? 0 : Math.sin(time * 1.1 + i) * .015; m.rotation.set(0, 0, 0); m.rotateY(-u.a + Math.PI / 2); m.rotateX(u.lean + b); m.scale.setScalar(u.s); });
  card.position.lerp(cp, Math.min(1, dt * 5)); card.quaternion.slerp(cq, Math.min(1, dt * 5));
  for (const p of pets) if (p.life > 0) { p.life -= dt; p.v.y -= 2.1 * dt; p.v.multiplyScalar(Math.pow(.55, dt)); p.m.position.addScaledVector(p.v, dt); p.m.position.x += Math.sin(time * 2.4 + p.s) * .5 * dt; p.m.rotation.set(time * 1.6 + p.s, time * 1.1 + p.s * 2, p.s); p.m.scale.setScalar(Math.min(1, p.life) * (1 + p.s % 3 * .25)); if (p.life <= 0) p.m.visible = false; }
  turn.rotation.y = ry + sway; turn.position.y = -centre; world.rotation.x = .74 + rx + (calm ? 0 : Math.sin(time * .7) * .015); world.position.y = -.02;
}

return { holder, pets, sheets, M, loose, sync() { turn.updateWorldMatrix(true, false); inv.copy(turn.matrixWorld).invert(); cone2.set(gr, gt); }, SKIN, flowerGeo, leafGeo, leafMat, card, change(d, f = false) { first = f; change(d); first = false; }, step, spin(a) { ry = a; auto = 0; turn.rotation.y = a; }, tilt(a) { rx = a; }, paper: paperMat };
}
