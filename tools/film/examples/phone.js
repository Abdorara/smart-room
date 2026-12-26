import { studio, ease, prog, mix } from '../studio.js';
import { bouquet } from './bq.js';
const q = new URLSearchParams(location.search), W = 1080, H = 1920, cv = document.getElementById('c'); cv.width = W; cv.height = H;
const S = studio({ W, H, canvas: cv, wide: true, shadow: +q.get('sh') || 1024, soft: +(q.get('soft') ?? 2.5) }), { THREE, scene, cam, st, env } = S; const V = (x, y, z) => new THREE.Vector3(x, y, z);
Object.assign(st, { flat: true, radius: 7, exposure: 1.12, keyI: 2.3, skyI: 2.5, bounceI: .5, keySize: .2, keyC: '#fff9f0' }); st.target.set(0, 0, 0); st.keyDir.set(-.55, .34, 1);
const ui = await (await fetch('../ui/ui.json')).json(), P = ui.P, ST = Object.fromEntries(ui.st.map(s => [s.n, s]));
const img = u => new Promise(r => { const i = new Image(); i.onload = () => i.decode().then(() => r(i)); i.src = u; }), I = {}; await Promise.all([...ui.st.map(s => s.n)].map(async n => { I[n] = await createImageBitmap(await img(`../ui/${n}.png`)); })); const page = await img('../ui/page.jpg');
const waits = [], TL = new THREE.TextureLoader(), tex = u => { let r; waits.push(new Promise(k => r = k)); const t = TL.load(u, () => r()); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t; };
const lam = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, ...o });
// surface
const wall = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), lam('#fff')); wall.receiveShadow = true; scene.add(wall);
// phone: 1 unit is 100 px of the page
const phone = new THREE.Group(); scene.add(phone); const SW = 3.9, SH = 8.44, BZ = .1, TH = .34;
const rr = (w, h, r) => { const s = new THREE.Shape(), x = w / 2, y = h / 2; s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.absarc(x - r, -y + r, r, -Math.PI / 2, 0); s.lineTo(x, y - r); s.absarc(x - r, y - r, r, 0, Math.PI / 2); s.lineTo(-x + r, y); s.absarc(-x + r, y - r, r, Math.PI / 2, Math.PI); s.lineTo(-x, -y + r); s.absarc(-x + r, -y + r, r, Math.PI, Math.PI * 1.5); return s; };
const metal = new THREE.MeshStandardMaterial({ color: '#b9bec2', metalness: 1, roughness: .28, envMap: env, envMapIntensity: 1.25 }), black = new THREE.MeshStandardMaterial({ color: '#070808', roughness: .22, metalness: .1, envMap: env, envMapIntensity: .5 });
const bodyG = new THREE.ExtrudeGeometry(rr(SW + BZ * 2 + .06, SH + BZ * 2 + .06, .66), { depth: TH - .12, bevelEnabled: true, bevelSize: .06, bevelThickness: .06, bevelOffset: -.06, bevelSegments: 6, curveSegments: 24 }); bodyG.translate(0, 0, -TH + .06); const body = new THREE.Mesh(bodyG, metal); phone.add(body);
const bez = new THREE.Mesh(new THREE.ShapeGeometry(rr(SW + BZ * 2 - .02, SH + BZ * 2 - .02, .62), 24), black); bez.position.z = .004; phone.add(bez);
for (const [y, h] of [[1.9, .5], [1.1, .8]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(.05, h, .13), metal); b.position.set(SW / 2 + BZ + .035, y, -TH / 2); phone.add(b); }
const sc = document.createElement('canvas'); sc.width = 1170; sc.height = 2532; const x = sc.getContext('2d'), stex = new THREE.CanvasTexture(sc); stex.colorSpace = THREE.SRGBColorSpace; stex.anisotropy = 16; stex.generateMipmaps = true; stex.minFilter = THREE.LinearMipmapLinearFilter;
const scrG = new THREE.ShapeGeometry(rr(SW, SH, .52), 24); { const p = scrG.attributes.position, u = scrG.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / SW + .5, p.getY(i) / SH + .5); }
const screen = new THREE.Mesh(scrG, new THREE.MeshBasicMaterial({ map: stex })); screen.material.color.setScalar(1.12); screen.position.z = .008; phone.add(screen);
const sh = new THREE.Mesh(scrG, new THREE.ShadowMaterial({ opacity: .3, color: '#04140d' })); sh.position.z = .012; sh.receiveShadow = true; phone.add(sh);
body.castShadow = body.receiveShadow = true;
const SB = 38 * 3; // status bar
function paint({ bg, a, b, k = 1, scroll = null, touch = [] }) { x.globalAlpha = 1; x.fillStyle = bg; x.fillRect(0, 0, 1170, 2532);
  if (scroll != null) { x.fillStyle = '#fff'; x.fillRect(0, 0, 1170, 2532); x.drawImage(page, 0, (P.readyTop + scroll) * 3, 1170, 2532 - SB, 0, SB, 1170, 2532 - SB); x.fillStyle = '#fff'; x.fillRect(0, 0, 1170, SB); }
  else { x.drawImage(I[a], 0, SB); if (b && k > 0) { x.globalAlpha = k; x.drawImage(I[b], 0, SB); x.globalAlpha = 1; } }
  x.fillStyle = '#000'; x.beginPath(); x.arc(585, 58, 25, 0, 7); x.fill();
  for (const [tx, ty, r, al] of touch) { x.globalAlpha = al * .42; x.fillStyle = '#5b6b64'; x.beginPath(); x.arc(tx * 3, ty * 3 + SB, r * 3, 0, 7); x.fill(); x.globalAlpha = al * .9; x.lineWidth = 6; x.strokeStyle = '#fff'; x.stroke(); x.globalAlpha = 1; }
  stex.needsUpdate = true; }
// bouquet
let bg = '#0f4d3a', bgFrom = '#0f4d3a', bgAt = -9, now = 0; const bq = bouquet({ tex, onLook(b) { bgFrom = curBg(); bg = b; bgAt = now; } }); scene.add(bq.holder);
const c1 = new THREE.Color(), c2 = new THREE.Color(); const curBg = () => { const k = ease.s(prog(now, bgAt, bgAt + .7)); return '#' + c1.set(bgFrom).lerp(c2.set(bg), k).getHexString(); };
bq.holder.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); bq.sheets.forEach(m => m.castShadow = false); bq.leafMat.shadowSide = THREE.FrontSide; Object.values(bq.M).forEach(m => m.shadowSide = THREE.FrontSide); bq.pets.forEach(p => p.m.material.shadowSide = THREE.FrontSide);
const slotY = (SH / 2) - (38 + 366) / 100; // centre of the bouquet on the page
// loose flowers and leaves on the surface
const props = new THREE.Group(); scene.add(props); const prop = [];
for (let i = 0; i < 9; i++) { const k = ['garden', 'orange', 'pink', 'white', 'red', 'garden', 'orange', 'white', 'pink'][i], m = new THREE.Mesh(bq.flowerGeo, bq.loose[k]); m.castShadow = m.receiveShadow = true; props.add(m); prop.push(m); }
const lv = []; for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(bq.leafGeo, bq.leafMat); m.castShadow = m.receiveShadow = true; props.add(m); lv.push(m); }
self.scatter = (list, leaves = []) => { prop.forEach((m, i) => { const p = list[i]; m.visible = !!p; if (p) { m.position.set(p[0], p[1], -TH + .06 + p[2] * .02); m.scale.setScalar(p[2]); m.rotation.set(.12, -.1, p[3] || i); if (p[4]) m.material = bq.loose[p[4]]; } }); lv.forEach((m, i) => { const p = leaves[i]; m.visible = !!p; if (p) { m.position.set(p[0], p[1], -TH + .12); m.scale.setScalar(p[2]); m.rotation.set(.06, .06, p[3]); } }); };
wall.position.z = -TH;
// the written order
const oc = document.createElement('canvas'); oc.width = 1200; oc.height = 1100; { const o = oc.getContext('2d'); o.fillStyle = '#fff'; o.fillRect(0, 0, 1200, 1100); const L = ST['m-end'].order.split('\n'); await Promise.all(['500 60px "Readex Pro"', '600 60px "Readex Pro"', '600 60px Lemonada', '700 60px Lemonada', '500 30px "Readex Pro"'].map(f => document.fonts.load(f))); let y = 122; L.forEach((l, i) => { o.fillStyle = '#10261d'; const last = i === L.length - 1; if (last) { y += 26; o.fillStyle = '#0f4d3a'; } o.font = last ? '600 74px Lemonada' : i === 0 ? '600 60px "Readex Pro"' : '500 58px "Readex Pro"'; o.fillText(i === 0 ? l : l, 84, y); y += i === 0 ? 124 : 100; }); }
const ot = new THREE.CanvasTexture(oc); ot.colorSpace = THREE.SRGBColorSpace; ot.anisotropy = 16; const OW = 3.9, OH = 3.9 * 1100 / 1200, osh = rr(OW, OH, .34); osh.lineTo; const oG = new THREE.ExtrudeGeometry(osh, { depth: .05, bevelEnabled: true, bevelSize: .012, bevelThickness: .012, bevelOffset: -.012, curveSegments: 20 }), oF = new THREE.ShapeGeometry(rr(OW - .03, OH - .03, .33), 20); { const p = oF.attributes.position, u = oF.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / OW + .5, p.getY(i) / OH + .5); }
const order = new THREE.Group(); { const a = new THREE.Mesh(oG, lam('#fff')), b = new THREE.Mesh(oF, lam('#fff', { map: ot })); a.castShadow = true; b.position.z = .064; b.receiveShadow = true; order.add(a, b); } order.visible = false; scene.add(order);
self.S = S; self.look = (px, py, pz, tx, ty, tz, fov = 30, roll = 0) => { cam.fov = fov; cam.up.set(Math.sin(roll), Math.cos(roll), 0); cam.position.set(px, py, pz); cam.lookAt(tx, ty, tz); cam.updateProjectionMatrix(); };
self.K = { bq, wall, phone, order, paint, curBg, I, ST, P, slotY, props, SH, SW, set now(v) { now = v; }, resetBg(c) { bg = bgFrom = c; bgAt = -9; } };
self.U = { ease, prog, mix };
await Promise.all(waits);
