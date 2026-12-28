import * as T from 'three'; import { makeBox } from './sniwa/box-film.js'; import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
const $ = q => document.querySelector(q), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }, mix = (a, b, k) => a+(b-a)*k, io = x => (x = cl(x), x < .5 ? 4*x*x*x : 1-Math.pow(-2*x+2, 3)/2), out = x => 1-Math.pow(1-cl(x), 3), V = (...a) => new T.Vector3(...a);
const LEN = 16, OPEN = 9, PULL = 10.7, o = { yaw: 0, loose: 6.2, fit: 1.05, big: 1 }, S = { baklawa: { ...o, yaw: .5, loose: .35, fit: 1.06, mat: { clearcoat: .45, clearcoatRoughness: .22 } }, makroud: { ...o, yaw: .62, loose: .2, fit: .94, mat: { clearcoat: .85, clearcoatRoughness: .12 } }, tcharek: { ...o, fit: 1.12, mat: { envMapIntensity: .8 } }, mkhabez: { ...o, mat: { clearcoat: .7, clearcoatRoughness: .1 } }, dziriette: { ...o, fit: 1.02, mat: { clearcoat: .25, clearcoatRoughness: .25 } }, ghribia: { ...o, fit: 1.08, mat: { envMapIntensity: .85 } } };
await document.fonts.load('80px Rakkas'); await document.fonts.load('800 40px Zain');
const A = $('#a'), box = makeBox(T, A, S, { still: 1 }); await Promise.all(Object.keys(S).map(k => box.load(k)));
const FW = 1080, FH = 1920, PH = 2337; box.size(FW, PH, 1, { fov: 24, lift: 1.22, big: 1.72, hand: [0, 8, -60], word: [0, -14, 20.6, 10.5], box: [0, 0, 3.7], lid: [2, 46, -14], word2: [4.2, -14.2, 18.5, 9], a: box.orbit([0, 0, 1.4], 58, 0, 108), b: box.orbit([-.9, 0, 10.8], 50, -20, 131) });
['baklawa','tcharek','mkhabez','makroud','dziriette','ghribia','baklawa','tcharek','mkhabez','dziriette','makroud','ghribia'].forEach((k, j) => box.put(j, k, true)); box.name('You', 'Sniwa'); box.word('Sniwa', '#e4a02a', [0, 3.7], 2);
// ---------- light in the dark: a torch, and gold light that comes out of the box
const sc = box.scene, sun = sc.children.find(l => l.isDirectionalLight), root = sc.children.find(g => g.isGroup && g.children.length > 1), LID = root.children[1], DARK = new T.Color('#2b0710'), GOLD = new T.Color('#e4a02a');
const torch = new T.SpotLight('#ffd294', 0, 0, .17, 1, 2); torch.castShadow = true; torch.shadow.mapSize.set(1024, 1024); torch.shadow.camera.near = 5; torch.shadow.camera.far = 90; torch.shadow.radius = 4; torch.shadow.bias = -.0006; sc.add(torch, torch.target);
const rim = new T.SpotLight('#ff7a5a', 0, 0, .5, 1, 2); sc.add(rim, rim.target); rim.position.set(-34, 16, -30); rim.target.position.set(0, 2, 3.7);
const inner = new T.PointLight('#ffc35e', 0, 0, 2); inner.castShadow = true; inner.shadow.mapSize.set(1024, 1024); inner.shadow.camera.near = .2; inner.shadow.camera.far = 60; inner.shadow.radius = 3; inner.shadow.bias = -.002; inner.position.set(0, 2.9, 3.7); sc.add(inner);
// a curtain of light behind the crack: bright, and nobody sees what is inside
const curtain = new T.Mesh(new T.CylinderGeometry(1, 1, 2.6, 4, 1, true).rotateY(Math.PI/4).scale(7.7*Math.SQRT2, 1, 10.2*Math.SQRT2), new T.MeshBasicMaterial({ color: new T.Color('#ffc766').multiplyScalar(2.6), side: T.DoubleSide, toneMapped: false })); curtain.position.set(0, 3.9, 3.7); curtain.visible = false; sc.add(curtain);
const HOT = new T.Color('#ffe6a6'), leak = [[13.5, 3.2, 8], [13.5, 3.2, -4], [4.5, 3.2, 20], [-6, 3.2, 20]].map(p => { const l = new T.PointLight('#ffc06a', 0, 0, 2); l.position.set(...p); sc.add(l); return l; });
const site = V(), siteQ = new T.Quaternion(), eye = V(), at = V(), q = new T.Quaternion(), M = new T.Matrix4();
// camera keys for the dark part: [second, eye, target, field of view]; two keys for each shot
const shots = [
  [0, 2, [[5.2, 33, 16], [1.75, 3.8, 1.0], 24], [[3.4, 28.5, 13], [1.75, 3.8, .75], 24]],
  [2, 4, [[17.5, 10.6, 1.5], [6.5, 4.3, -3.4], 24], [[16.6, 9.6, -5.2], [6.4, 4.3, -1.6], 24]],
  [4, 6, [[-15.5, 12.0, 25], [-3.7, 6.9, 7.4], 24], [[-8.6, 11.0, 28], [-3.9, 7.0, 7.6], 24]],
  [6, 9, [[21, 9.5, 39], [-.6, 6.6, 4], 42], [[15, 6.2, 33.5], [-.2, 6.0, 5], 42]],
  [9, 10.6, [[9, 15, 23], [.6, 1.6, 4.6], 24], [[1.5, 27, 21], [0, 1.2, 3.8], 24]] ];
const st = { }; const set = (s, u) => { eye.set(...s[2][0]).lerp(V(...s[3][0]), u); at.set(...s[2][1]).lerp(V(...s[3][1]), u); M.lookAt(eye, at, V(0, 1, 0)); q.setFromRotationMatrix(M); return mix(s[2][2], s[3][2], u); };
// ---------- the state of the box at a moment
let clock = 0; const STEP = 1/60;
const lidAt = t => t < 6.6 ? 2 : t < 7.5 ? 2-.999*io((t-6.6)/.9) : t < OPEN ? 1 : t < PULL ? .72*(1-out((t-OPEN)/.5)) : t < PULL+1 ? ss(0, 1, t-PULL)*.999 : t < PULL+2.05 ? 1+(t-PULL-1)/1.05 : 2;
let sugar = false; function advance(t) { while (clock < t-1e-6) { clock += STEP; if (!sugar && clock >= OPEN+.02) { sugar = true; box.word('Sniwa ', '#e4a02a', [0, 3.7], 2); } box.snap(cl(lidAt(clock), 0, 2)); box.tick(STEP); } }
function dark(t) { // 1 in the dark, 0 with the light of the shop
  return t < OPEN ? 1 : t < 15 ? 1-ss(OPEN, OPEN+.22, t) : ss(15, 15.85, t); }
function paintBox(t, full) {
  const D = dark(t), u = box.U, cam = box.cam; sc.environmentIntensity = mix(.72, .085, D); sun.intensity = 3.1*(1-D); if (t < OPEN) { u.a1.value = 0; u.a0.value = 0; u.uB.value.copy(DARK); u.uA.value.copy(DARK); u.uF.value = 260; }
  else { u.uA.value.copy(DARK); u.uB.value.copy(GOLD); if (t < OPEN+1.2) u.uF.value = 90*Math.pow(cl((t-OPEN)/.9), 1.2)-2; else u.uF.value = 260; if (t > 15) { u.uA.value.copy(GOLD); u.uB.value.lerpColors(GOLD, DARK, D); u.a1.value *= 1-D; } }
  // torch: goes over the gold once in every shot
  const L = t%LEN; let k = 0, p = [0, 30, 10], a = [0, 3.7, 2];
  if (L < 2) { k = 1; const s = ss(-.5, 1.9, L); p = [mix(-9, 13, s), 27, -10]; a = [mix(-1.5, 3.8, s), 3.8, .1]; }
  else if (L < 4) { const s = (L-2)/2; p = [-13, 13, mix(10, -17, s)]; a = [7.1, 3.8, mix(3, -7, s)]; k = 1.15; }
  else if (L < 6) { const s = (L-4)/2; p = [mix(-22, 6, s), 17, -10]; a = [-3.6, 4.4, 7.8]; k = .8; }
  else if (L < 9) { p = [26, 20, 6]; a = [2, 3, 6]; k = .8*(1-ss(7.0, 8.3, L)); }
  else if (L > 15) { k = ss(15, 15.9, L); const s = ss(-.5, 1.9, 0); p = [mix(-9, 13, s), 27, -10]; a = [mix(-1.5, 3.8, s), 3.8, .1]; }
  torch.position.set(...p); torch.target.position.set(...a); torch.intensity = 1450*k*(L > OPEN && L < 15 ? 0 : 1); rim.intensity = 900*D;
  if (t > 7.4 && t < OPEN) { const h = 2.42*io((t-7.45)/.62)+.62*Math.pow(cl((t-8.0)/1), 1.6), w = ss(7.7, 8.9, t); LID.position.y = 3.37+h+.035*w*Math.sin(t*41); LID.rotation.z = .012*w*Math.sin(t*33); LID.rotation.x = -.02*w+.010*w*Math.sin(t*27+1); }
  const crack = t < OPEN ? ss(7.95, 8.9, t)*(1+.07*Math.sin(t*37)) : 1-ss(OPEN, OPEN+.7, t); inner.intensity = t >= OPEN && t < OPEN+.8 ? 380*crack : 0; curtain.visible = t > 7.5 && t < OPEN; curtain.material.color.set('#ffb638').lerp(HOT, .85*crack).multiplyScalar(.35+.75*Math.min(1, crack*1.6)); leak.forEach((l, i) => l.intensity = t < OPEN ? 150*crack*(1+.12*Math.sin(t*29+i*2)) : 0); inner.castShadow = inner.intensity > 0;
  sc.environmentRotation.set(0, D > .5 ? L*.9 : 0, 0);
  // camera: my keys, then exactly the camera of the website
  site.copy(cam.position); siteQ.copy(cam.quaternion); let f = 24; const s = shots.find(s => L >= s[0] && L < s[1]);
  if (s) { const x = (L-s[0])/(s[1]-s[0]); f = set(s, s[0] === 9 ? io(x*.96+.02) : x); if (s[0] === 9) { const j = Math.exp(-(L-9)*8)*.07; eye.y += j*Math.sin(L*52); } cam.position.copy(eye); cam.quaternion.copy(q); }
  if (t >= 10.2 && t < PULL+.25) { f = set(shots[4], io(cl((Math.min(L, 10.6)-9)/1.6)*.96+.02)); const m = io((t-10.2)/(PULL+.05-10.2)); cam.position.copy(eye).lerp(site, m); cam.quaternion.copy(q).slerp(siteQ, m); }
  if (t > 14.9) { const m = io((t-14.9)/1.1); f = set(shots[0], 0); cam.position.lerpVectors(site, eye, m); cam.quaternion.copy(siteQ).slerp(q, m); }
  cam.fov = f; if (full) { if (A.height !== PH) box.gl.setSize(FW, PH, false); cam.clearViewOffset(); cam.aspect = FW/PH; } else { if (A.height !== FH) box.gl.setSize(FW, FH, false); cam.aspect = FW/PH; cam.setViewOffset(FW, PH, 0, (PH-FH)/2, FW, FH); }
  cam.updateProjectionMatrix(); box.gl.render(sc, cam); cam.position.copy(site); cam.quaternion.copy(siteQ);
}
// ---------- the phone on a dark table
RectAreaLightUniformsLib.init(); const B = $('#b'), g2 = new T.WebGLRenderer({ canvas: B, antialias: true, preserveDrawingBuffer: true }); g2.setSize(FW, FH, false); g2.shadowMap.enabled = true; g2.shadowMap.type = T.PCFSoftShadowMap; g2.toneMapping = T.NoToneMapping;
const r2 = new T.Scene(), c2 = new T.PerspectiveCamera(26, FW/FH, .1, 200), SW = 3.9, SH = 3.9*PH/FW, BZ = .12, TH = .36; r2.background = new T.Color('#070304');
const rr = (w, h, r) => { const s = new T.Shape(), x = w/2, y = h/2; s.moveTo(-x+r, -y); s.lineTo(x-r, -y); s.absarc(x-r, -y+r, r, -Math.PI/2, 0); s.lineTo(x, y-r); s.absarc(x-r, y-r, r, 0, Math.PI/2); s.lineTo(-x+r, y); s.absarc(-x+r, y-r, r, Math.PI/2, Math.PI); s.lineTo(-x, -y+r); s.absarc(-x+r, -y+r, r, Math.PI, Math.PI*1.5); return s; };
{ const e = new T.Scene(), add = (w, h, x, y, z, c, k) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); }; e.add(new T.Mesh(new T.SphereGeometry(60, 24, 16), new T.MeshBasicMaterial({ color: '#120a08', side: T.BackSide }))); add(8, 40, -30, 14, 6, '#ffd9a8', 3.2); add(5, 40, 32, 10, -4, '#ff9a6a', 2.2); add(30, 4, 0, 34, -10, '#ffe6c8', 2); const p = new T.PMREMGenerator(g2); r2.environment = p.fromScene(e, .03).texture; }
const tc = document.createElement('canvas'); tc.width = FW; tc.height = PH; const tx = tc.getContext('2d'), tex = new T.CanvasTexture(tc); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
const phone = new T.Group(); r2.add(phone); const metal = new T.MeshStandardMaterial({ color: '#c9c2bc', metalness: 1, roughness: .24, envMapIntensity: 2.4 }), black = new T.MeshStandardMaterial({ color: '#050505', roughness: .2, envMapIntensity: .6 });
const bg = new T.ExtrudeGeometry(rr(SW+BZ*2+.08, SH+BZ*2+.08, .70), { depth: TH-.12, bevelEnabled: true, bevelSize: .06, bevelThickness: .06, bevelOffset: -.06, bevelSegments: 6, curveSegments: 24 }); bg.translate(0, 0, -TH+.06); const body = new T.Mesh(bg, metal); body.castShadow = true; phone.add(body);
const bez = new T.Mesh(new T.ShapeGeometry(rr(SW+BZ*2, SH+BZ*2, .65), 24), black); bez.position.z = .004; phone.add(bez); for (const [y, h] of [[1.9, .5], [1.1, .8]]) { const b = new T.Mesh(new T.BoxGeometry(.05, h, .13), metal); b.position.set(SW/2+BZ+.05, y, -TH/2); phone.add(b); }
const sg = new T.ShapeGeometry(rr(SW, SH, .54), 24); { const p = sg.attributes.position, u = sg.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i)/SW+.5, p.getY(i)/SH+.5); } const scr = new T.Mesh(sg, new T.MeshBasicMaterial({ map: tex })); scr.position.z = .008; phone.add(scr);
const FLOOR = -SH/2-BZ-.06; const stone = (() => { const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), d = x.createImageData(n, n); let s = 9; const r = () => (s = s*16807%2147483647)/2147483647; const grid = k => { const g = Array.from({ length: k*k }, r); return (u, v) => { u *= k; v *= k; const i = u|0, j = v|0, f = u-i, h = v-j, a = f*f*(3-2*f), b = h*h*(3-2*h), G = (p, q) => g[(q%k)*k+p%k]; return mix(mix(G(i, j), G(i+1, j), a), mix(G(i, j+1), G(i+1, j+1), a), b); }; }, o1 = grid(6), o2 = grid(23), o3 = grid(90); for (let y = 0; y < n; y++) for (let x0 = 0; x0 < n; x0++) { const v = 90+90*(o1(x0/n, y/n)*.4+o2(x0/n, y/n)*.35+o3(x0/n, y/n)*.25)+14*(r()-.5), i = (y*n+x0)*4; d.data[i] = d.data[i+1] = d.data[i+2] = v; d.data[i+3] = 255; } x.putImageData(d, 0, 0); const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(9, 9); t.anisotropy = 8; return t; })();
const table = new T.Mesh(new T.PlaneGeometry(120, 60).rotateX(-Math.PI/2), new T.MeshStandardMaterial({ color: '#1b100e', roughness: 1, roughnessMap: stone, metalness: .15, envMapIntensity: .5 })); table.position.set(0, FLOOR, 12); table.receiveShadow = true; r2.add(table);
const area = new T.RectAreaLight('#fff', 5, SW, SH); area.position.set(0, 0, .05); area.rotation.y = Math.PI; phone.add(area);
// blurred mirror picture of the screen in the table
const mir = new T.Mesh(new T.PlaneGeometry(SW+1.4, SH), new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: { value: tex }, k: { value: .30 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `uniform sampler2D t;uniform float k;varying vec2 v;void main(){float d=1.-v.y;vec2 u=vec2((v.x-.5)*${((SW+1.4)/SW).toFixed(4)}+.5,d);vec3 c=vec3(0.);float w=0.;float r=.012+.10*d;for(int i=-4;i<=4;i++)for(int j=-3;j<=3;j++){vec2 o=vec2(float(i)*.26*r*2.,float(j)*.2*r);vec2 p=u+o;float g=exp(-float(i*i)*.10-float(j*j)*.14);if(p.x>0.&&p.x<1.&&p.y>0.&&p.y<1.)c+=texture2D(t,p).rgb*g;w+=g;}gl_FragColor=vec4(c/w*k*exp(-d*3.4)*smoothstep(0.,.03,d+.02),1.);}` })); mir.position.set(0, FLOOR-SH/2-.05, .02); mir.renderOrder = 3; mir.material.depthTest = false; r2.add(mir);
// lamps far behind, out of focus
const bk = new T.Group(); r2.add(bk); { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 62); g.addColorStop(0, 'rgba(255,255,255,.62)'); g.addColorStop(.82, 'rgba(255,255,255,.80)'); g.addColorStop(.95, 'rgba(255,255,255,.25)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); const t = new T.CanvasTexture(c); let s = 21; const r = () => (s = s*16807%2147483647)/2147483647;
  for (let i = 0; i < 15; i++) { const m = new T.Sprite(new T.SpriteMaterial({ map: t, color: new T.Color(['#ffb25e', '#ff8a3c', '#ffd9a0'][i%3]), transparent: true, opacity: .10+.30*r(), blending: T.AdditiveBlending, depthWrite: false })); m.position.set(-17+i*2.4+r()*1.4, 5.5+Math.sin(i*.8)*2.2+r()*4, -26); m.scale.setScalar(1.0+r()*1.1); bk.add(m); } }
// two real sweets on the table, lit by the screen
const plate = []; for (const [k, x, z, s, y] of [['mkhabez', -2.95, 1.25, .36, 0], ['baklawa', 2.9, 1.0, .37, .7]]) { const m = box.cell.find(c => c && c.k === k).mesh, n = new T.Mesh(m.geometry.clone(), m.material.clone()); n.material.envMapIntensity = .5; n.scale.setScalar(s); n.position.set(x, FLOOR+.02, z); n.rotation.y = y; n.castShadow = true; r2.add(n); plate.push(n); }
const wallC = document.createElement('canvas'); wallC.width = wallC.height = 256; { const x = wallC.getContext('2d'), g = x.createRadialGradient(128, 150, 0, 128, 150, 128); g.addColorStop(0, '#4a2214'); g.addColorStop(.45, '#241009'); g.addColorStop(1, '#070304'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); } const wt = new T.CanvasTexture(wallC); wt.colorSpace = T.SRGBColorSpace; const back = new T.Mesh(new T.PlaneGeometry(46, 46), new T.MeshBasicMaterial({ map: wt })); back.position.set(0, 1, -28); r2.add(back);
const edge = new T.DirectionalLight('#ffc78a', 2.2); edge.position.set(9, 5, -4); r2.add(edge); const edge2 = new T.DirectionalLight('#ff9a5c', 1.4); edge2.position.set(-9, 3, -3); r2.add(edge2);
const front = new T.DirectionalLight('#ffd9b0', .9); front.position.set(3, 5, 10); r2.add(front);
const spot = new T.SpotLight('#ffcf9a', 1100, 0, .5, 1, 2); spot.position.set(-9, 11, 9); spot.target.position.set(0, FLOOR, 1); spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); spot.shadow.radius = 8; spot.shadow.bias = -.0005; r2.add(spot, spot.target);
const ui = new Image(); ui.src = 'ui.png'; await ui.decode();
const fill = SW/2/Math.tan(13*Math.PI/180)/(FW/FH); // the distance at which the screen fills the picture from side to side
const outOf = t => t < PULL+.1 ? 0 : t < 14.55 ? io((t-PULL-.1)/1.4) : 1-io((t-14.55)/.95);
function paintPhone(t) {
  const k = outOf(t); paintBox(t, true); tx.globalAlpha = 1; tx.drawImage(A, 0, 0); tx.globalAlpha = ss(PULL+.25, PULL+1.1, t)*(1-ss(14.6, 15.2, t)); tx.drawImage(ui, 0, 0, FW, PH); tx.globalAlpha = 1; tx.fillStyle = '#000'; const isl = ss(.02, .2, k); if (isl > 0) { tx.globalAlpha = isl; tx.beginPath(); tx.roundRect(FW/2-150, 30, 300, 84, 42); tx.fill(); tx.globalAlpha = 1; } tex.needsUpdate = true;
  const d = 1-dark(t); area.color.set('#e8a94a'); area.intensity = 7*d*Math.max(.15, 1); mir.material.uniforms.k.value = .34*d; 
  const e = Math.sin((t-PULL)*.55)*.5; const kk = k, yaw = kk*(-.20+.10*e), el = kk*.115, dist = mix(fill, fill*2.27, kk); const ty = mix(0, 1.12, kk); c2.position.set(Math.sin(yaw)*Math.cos(el)*dist, ty+Math.sin(el)*dist, Math.cos(yaw)*Math.cos(el)*dist); c2.lookAt(0, ty, 0); c2.updateProjectionMatrix(); phone.rotation.x = 0; g2.render(r2, c2);
}
// ---------- one picture: n moments, glow, text
const O = $('#o'), ox = O.getContext('2d'), gl = document.createElement('canvas'); gl.width = 270; gl.height = 480; const gx = gl.getContext('2d');
const TX = [['t0', -9, 1.72], ['t1', 2.12, 3.8], ['t2', 4.12, 5.8], ['t3', 6.12, 7.7], ['t4', 7.95, 8.74], ['t5', 9.35, 10.75], ['t6', 11.8, 13.2], ['t7', 13.4, 14.8]];
function words(t) { for (const [id, a, b] of TX) { const e = $('#'+id); let i = id === 't0' ? (t > 15.2 ? ss(15.3, 15.75, t) : 1-ss(b, b+.2, t)) : ss(a, a+.26, t)*(1-ss(b, b+.18, t)); e.style.opacity = i; e.style.transform = `translateY(${(id === 't0' ? 0 : (1-out((t-a)/.45))*46)}px)`; } }
self.frame = (t, n = 0) => { n = n || ((t >= 8.96 && t < 10.75) || (t >= PULL && t < 12.4) || t > 14.5 || (t > 6.5 && t < 7.6) ? 4 : 2);
  for (let i = 0; i < n; i++) { const u = Math.min(LEN-.001, t+i/n/30*.6); advance(u); const ph = u >= PULL && u < 15.5; if (ph) paintPhone(u); else paintBox(u, false); ox.globalCompositeOperation = 'source-over'; ox.globalAlpha = 1/(i+1); ox.drawImage(ph ? B : A, 0, 0, FW, FH); }
  ox.globalAlpha = 1; gx.globalCompositeOperation = 'source-over'; gx.filter = 'brightness(.92) contrast(1.9) blur(7px)'; gx.drawImage(O, 0, 0, 270, 480); gx.filter = 'none'; ox.globalCompositeOperation = 'screen'; ox.globalAlpha = .42*Math.max(dark(t), t >= PULL ? .45*outOf(t) : .12)*(t > 7.9 && t < OPEN ? 1.7 : 1); ox.drawImage(gl, 0, 0, FW, FH); ox.globalCompositeOperation = 'source-over'; ox.globalAlpha = 1; words(t);
};
advance(.5/60); self.ready = 1;
