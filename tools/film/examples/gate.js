import { studio, sweep, ease, prog, mix } from '../studio.js';
const q = new URLSearchParams(location.search), W = +q.get('w') || 1080, H = +q.get('h') || 1350;
const cv = document.getElementById('c'); cv.width = W; cv.height = H;
const S = studio({ W, H, canvas: cv, shadow: +q.get('sh') || 2048, soft: +(q.get('soft') ?? 2.2) }), { THREE, scene, cam, st, env } = S;
const V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = i => { const s = Math.sin(i * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const PINK = '#f29db2', GREEN = '#0f5a41', SUN = '#ffcb2b';
const back = sweep(THREE, PINK, -3.4, 2.6); scene.add(back); st.bounceC = '#ff9fb6'; st.exposure = 1.12;
const box = new THREE.Group(); scene.add(box);
// ---- paper grain
const grain = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'), d = x.createImageData(512, 512); for (let i = 0; i < 512 * 512; i++) { const v = 128 + (Math.random() - .5) * 50; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; } x.putImageData(d, 0, 0); x.filter = 'blur(1px)'; x.drawImage(c, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t; })();
const board = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, side: THREE.DoubleSide, ...(q.get('grain') ? { bumpMap: grain, bumpScale: .5 } : {}), ...o });
// ---- box: arch outline
const A = .8, HS = 1.72, D = .62, T = .034; // half width, straight height, depth, board thickness
const arch = (a, h, y0 = 0) => { const s = new THREE.Shape(); s.moveTo(-a, y0); s.lineTo(a, y0); s.lineTo(a, h); s.absarc(0, h, a, 0, Math.PI, false); s.lineTo(-a, y0); return s; };
const ex = (s, d, bev = .006) => { const g = new THREE.ExtrudeGeometry(s, { depth: d - bev * 2, bevelEnabled: true, bevelSize: bev, bevelThickness: bev, bevelOffset: -bev, bevelSegments: 2, curveSegments: 64 }); g.translate(0, 0, bev); return g; };
const wall = arch(A, HS); wall.holes.push(arch(A - T, HS, T)); const wallM = new THREE.Mesh(ex(wall, D), [board(GREEN), board(SUN)]); wallM.position.z = -D; box.add(wallM);
const backM = new THREE.Mesh(ex(arch(A - .004, HS), .03), board(GREEN)); backM.position.z = -D - .005; box.add(backM);
// ---- door art (canvas text, no drawing)
const PX = 1400; // pixels per unit
function art(side, inside) { const c = document.createElement('canvas'), w = A, h = HS + A; c.width = w * PX; c.height = h * PX; const x = c.getContext('2d'); x.fillStyle = inside ? GREEN : SUN; x.fillRect(0, 0, c.width, c.height); x.textBaseline = 'alphabetic';
  if (!inside) { // name runs across the two leaves: draw it centred on the gap
    x.fillStyle = GREEN; x.textAlign = 'center'; const cx = side < 0 ? c.width : 0; x.font = `700 ${.53 * PX}px Lemonada`; x.fillText('Bab', cx, 1.17 * PX); x.font = `700 ${.4 * PX}px Lemonada`; x.fillText('Nouar', cx, 1.72 * PX); }
  else { x.textAlign = 'center'; const cx = c.width * (side < 0 ? .43 : .545); x.fillStyle = '#ffd34a'; x.font = `600 ${(side < 0 ? .19 : .178) * PX}px Lemonada`; x.fillText(side < 0 ? 'Bab' : 'Nouar', cx, 1.53 * PX); x.fillStyle = '#ffe9ee'; x.font = `500 ${.07 * PX}px "Readex Pro"`; x.fillText(side < 0 ? 'means door' : 'means flowers', cx, 1.675 * PX); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t; }
const doors = [];
function doorShape(side) { const g = .004, s = new THREE.Shape(); if (side < 0) { s.moveTo(0, 0); s.lineTo(A - g, 0); s.lineTo(A - g, HS + Math.sqrt(A * A - g * g)); s.absarc(A, HS, A, Math.PI / 2 + g / A, Math.PI, false); s.lineTo(0, 0); } else { s.moveTo(0, 0); s.lineTo(0, HS); s.absarc(-A, HS, A, 0, Math.PI / 2 - g / A, false); s.lineTo(-A + g, 0); s.lineTo(0, 0); } return s; }
const flat = (s, side) => { const g = new THREE.ShapeGeometry(s, 64), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, side < 0 ? p.getX(i) / A : (p.getX(i) + A) / A, p.getY(i) / (HS + A)); return g; };
const brass = new THREE.MeshStandardMaterial({ color: '#e0a53a', metalness: 1, roughness: .24, envMap: env, envMapIntensity: 1.5 });
for (const side of [-1, 1]) { const g = new THREE.Group(); g.position.set(side * A, 0, .002); box.add(g); const s = doorShape(side);
  const core = new THREE.Mesh(ex(s, T, .004), board(SUN)); g.add(core);
  const o = new THREE.Mesh(flat(s, side), board('#fff', { map: art(side, false), side: THREE.FrontSide })); o.position.z = T + .0012; g.add(o);
  const n = new THREE.Mesh(flat(s, side), board('#fff', { map: art(side, true), side: THREE.BackSide })); n.position.z = -.0012; { const u = n.geometry.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, 1 - u.getX(i)); } g.add(n);
  const kn = new THREE.Mesh(new THREE.SphereGeometry(.052, 40, 30), brass), ne = new THREE.Mesh(new THREE.CylinderGeometry(.02, .03, .05, 30), brass); kn.position.set(side < 0 ? A - .1 : -A + .1, .52, T + .075); ne.rotation.x = Math.PI / 2; ne.position.set(kn.position.x, kn.position.y, T + .02); g.add(kn, ne);
  doors.push({ g, side }); }
// ---- flowers: photographs shaped into domes
const load = new THREE.TextureLoader(), wait = [], tex = u => { const t = load.load(u, t => t.r(), undefined); wait.push(new Promise(r => t.r = r)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t; };
const fGeo = (() => { const g = new THREE.PlaneGeometry(1, 1, 36, 36), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), r = Math.min(1.42, Math.hypot(x, y) * 2), a = Math.atan2(y, x); p.setZ(i, .36 * Math.cos(Math.min(r, 1.25) * 1.34) - .08 * Math.exp(-r * r * 26) + .03 * Math.sin(a * 5 + 1) * r * r); } g.computeVertexNormals(); return g; })();
const M = {}; for (const [k, c] of Object.entries({ pink: '#f6dfe3', garden: '#ffeeec', orange: '#ffffff', red: '#ffffff', white: '#f1ece2' })) M[k] = new THREE.MeshLambertMaterial({ map: tex(`../site/f-${k}.webp`), alphaTest: .5, side: THREE.DoubleSide, color: c });
const leafGeo = (() => { const g = new THREE.PlaneGeometry(1.3, 1.3 * .698, 24, 16); g.translate(-.65, .42, 0); g.rotateZ(-Math.PI * .31); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), x = p.getX(i); p.setZ(i, .22 * y * y + .1 * x * x); } g.computeVertexNormals(); return g; })();
const leafMat = new THREE.MeshLambertMaterial({ map: tex('../site/f-leaf.webp'), alphaTest: .45, side: THREE.DoubleSide });
const foam = new THREE.Mesh(new THREE.ShapeGeometry(arch(A - T, HS, T), 40), new THREE.MeshLambertMaterial({ color: '#12351f' })); foam.position.z = -.34; box.add(foam);
const garden = new THREE.Group(); box.add(garden);
const fl = [], KIND = ['garden', 'pink', 'red', 'white', 'orange'];
// hexagonal packing inside the arch, bigger blooms towards the bottom, kinds spread so neighbours differ
const spots = []; { let y = .22, row = 0; while (y < HS + A - .16) { const half = y < HS ? A - .13 : Math.sqrt(Math.max(0, (A - .1) ** 2 - (y - HS) ** 2)), sp = .355, n = Math.max(1, Math.round(half * 2 / sp)) + (row % 2 ? 0 : 0), off = row % 2 ? .5 : 0; for (let i = 0; i < n + (row % 2 ? -0 : 1); i++) { const x = n ? -half + (i + off) * (half * 2 / n) : 0; if (Math.abs(x) <= half + .01) spots.push([x, y, ((i - (row - row % 2) / 2 - row) % 3 + 3) % 3]); } y += .3; row++; } }
const pick = []; spots.forEach(([x, y, c], i) => { const near = pick.map((p, j) => [Math.hypot(p.x - x, p.y - y), p.k]).filter(a => a[0] < .62).map(a => a[1]); const cnt = k => pick.filter(p => p.k === k).length; const best = KIND.map(k => [near.filter(n => n === k).length * 10 + cnt(k) * .5 + rnd(i * 5 + KIND.indexOf(k)) * 2, k]).sort((a, b) => a[0] - b[0])[0][1]; pick.push({ x: x + (rnd(i + 21) - .5) * .07, y: y + (rnd(i + 23) - .5) * .09, k: best, c }); });
pick.forEach((p, i) => { const m = new THREE.Mesh(fGeo, M[p.k]); m.castShadow = m.receiveShadow = true; const s = { pink: .52, garden: .54, orange: .47, red: .53, white: .47 }[p.k] * (.88 + rnd(i + 9) * .3), z = -.17 + p.c * .095 + rnd(i + 40) * .03 + (1 - Math.min(1, Math.hypot(p.x / A, (p.y - 1.1) / 1.4))) * .12; const n = V(p.x * .55 + (rnd(i + 3) - .5) * .35, (p.y - 1.1) * .22 + (rnd(i + 5) - .5) * .3, 1).normalize(), a = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), n), r = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), rnd(i + 70) * 6.283); garden.add(m); fl.push({ m, to: V(p.x, p.y, z), n, q: a.multiply(r), s, d: Math.hypot(p.x, p.y - 1.2) * .16 + rnd(i) * .12, i }); });
const leaves = []; [[-.6, 2.0, .95, .6], [-.3, 2.26, .42, .5], [.22, 2.3, -.3, .54], [.6, 2.02, -.92, .62], [0, 1.5, .4, .5], [.35, 1.0, -1.9, .42], [-.35, .9, 2.0, .42], [.05, .5, -.5, .42]].forEach(([x, y, a, s], i) => { const m = new THREE.Mesh(leafGeo, leafMat); m.castShadow = m.receiveShadow = true; garden.add(m); leaves.push({ m, x, y, a, s, z: i < 4 ? .0 : .05, i }); });
// loose blooms and petals on the floor
const floor = []; [['garden', -.62, .62, .5, .5], ['white', .98, .5, .42, 1.2], ['orange', .66, .92, .4, 2.6]].forEach(([k, x, z, s, r], i) => { const m = new THREE.Mesh(fGeo, M[k]); m.castShadow = m.receiveShadow = true; scene.add(m); floor.push({ m, x, z, s, r, i }); });
const petGeo = (() => { const g = new THREE.CircleGeometry(.062, 16), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, .5 + (u.getX(i) - .5) * .2, .17 + (u.getY(i) - .5) * .2); for (let i = 0; i < p.count; i++) { const x = p.getX(i) * (1 - p.getY(i) * 3.4), y = p.getY(i) * 1.25; p.setXYZ(i, x, y, (x * x * 1.6 + y * y) * 3.2); } g.computeVertexNormals(); return g; })();
const pets = []; for (let i = 0; i < 40; i++) { const k = ['pink', 'garden', 'red', 'orange', 'pink', 'garden'][i % 6], m = new THREE.Mesh(petGeo, M[k]); m.castShadow = m.receiveShadow = true; m.visible = false; scene.add(m); pets.push({ m, i }); }
const flightT = 2.3; // seconds until a petal rests
function petal(p, t) { // t: seconds since the doors opened
  const i = p.i, d = rnd(i + 300) * .55, u = t - d; p.m.visible = u > 0; if (u <= 0) return; const a = (rnd(i + 11) - .5) * 2.5, sp = .75 + rnd(i + 12) * 1.15, x0 = (rnd(i + 13) - .5) * 1.1, y0 = .7 + rnd(i + 14) * 1.5, vy = .5 + rnd(i + 15) * 1.1, fall = flightT * (.7 + rnd(i + 16) * .5), y = Math.max(0, y0 + vy * u - (y0 + vy * fall) / fall / fall * u * u), k = Math.min(1, u / fall), e = 1 - Math.pow(1 - k, 1.7);
  p.m.position.set(x0 + Math.sin(a) * sp * e * 1.25 + Math.sin(u * 3 + i) * .06 * (1 - k), y + .017, .12 + Math.cos(a) * sp * e * .95); const sp2 = (1 - k); p.m.rotation.set(Math.PI / 2 * k + sp2 * (u * 3 + i), sp2 * Math.sin(u * 4 + i) * 1.4, rnd(i + 17) * 6.28 + sp2 * u * 2); p.m.scale.setScalar((.72 + rnd(i + 18) * .6) * Math.min(1, u * 5)); }
Object.values(M).forEach(m => m.shadowSide = THREE.FrontSide); leafMat.shadowSide = THREE.FrontSide;
box.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
self.pose = ({ open = 1, bloom = 1, petals = 9, floorOn = 1, sway = 0, ang = 2.32 }) => { doors.forEach(({ g, side }) => { g.rotation.y = side * open * ang * 1; }); // left leaf turns out on its hinge
  fl.forEach(f => { const k = ease.back(prog(bloom, f.d, f.d + .55), 1.9), k2 = ease.o(prog(bloom, f.d, f.d + .5)); f.m.position.copy(f.to); f.m.position.x *= mix(.84, 1, k2); f.m.position.y = mix(1.1 + (f.to.y - 1.1) * .9, f.to.y, k2); f.m.position.z = mix(-.3, f.to.z, k); f.m.quaternion.copy(f.q).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), (1 - k2) * -1.1 + Math.sin(sway * 1.3 + f.i) * .012)); f.m.scale.setScalar(f.s * Math.max(.001, mix(.62, 1, k))); });
  leaves.forEach(l => { const k = ease.back(prog(bloom, .25 + l.i * .02, .85 + l.i * .02), 1.3); l.m.position.set(l.x * mix(.7, 1, k), mix(l.y - .25, l.y, k), mix(-.3, l.z, k)); l.m.rotation.set(0, 0, l.a + Math.sin(sway + l.i) * .02); l.m.rotateX(.12 + k * .1); l.m.visible = bloom > .2; l.m.scale.setScalar(l.s * Math.max(.001, mix(.3, 1, k))); });
  floor.forEach(f => { f.m.visible = floorOn > 0; f.m.position.set(f.x, .02 + f.s * .06, f.z); f.m.rotation.set(-Math.PI / 2 + .32, 0, 0); f.m.rotateZ(f.r); f.m.scale.setScalar(f.s * Math.max(.001, floorOn)); }); pets.forEach(p => petal(p, petals)); };
self.S = S; self.look = (px, py, pz, tx, ty, tz, fov = 26) => { cam.fov = fov; cam.position.set(px, py, pz); cam.lookAt(tx, ty, tz); cam.updateProjectionMatrix(); };
self.U = { ease, prog, mix, back };
Promise.all([...wait, document.fonts.load('700 80px Lemonada'), document.fonts.load('600 80px Lemonada'), document.fonts.load('500 40px "Readex Pro"')]).then(() => self.ready = true);
