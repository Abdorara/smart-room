import * as T from 'three';
import { phone, weak, pace, lean } from './light.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const $ = i => document.getElementById(i), root = document.documentElement, load = $('load');
const calm = matchMedia('(prefers-reduced-motion:reduce)');
const lerp = T.MathUtils.lerp, clamp = T.MathUtils.clamp, ease = t => t * t * (3 - 2 * t);

// One camera key per section: position, target, field of view, ground colour, studio light, headlights, doors.
const KEYS = [
  { p: [4.5, 1.05, 7.3], t: [0, .66, 0], f: 24.5, g: '#8d0f14', e: 1.15, h: .25, d: 0, x: .045, y: .02 },
  { p: [1.75, .62, 4.9], t: [.1, .55, 1.4], f: 32, g: '#050608', e: .1, h: 1, d: 0, x: .17, y: .17, w: .95 },
  { p: [9.4, .98, .1], t: [0, .66, 0], f: 24, g: '#c5cacd', e: 1.25, h: .15, d: 0, x: 0, y: .03, w: 1.22 },
  { p: [3.35, .5, 2.75], t: [.55, .42, 1.42], f: 30, g: '#0c0e11', e: .8, h: .3, d: 0, x: -.14, y: .16, w: .72 },
  { p: [5.6, 2.3, 5.6], t: [0, .95, 0], f: 32, g: '#d3cfc7', e: 1.2, h: .15, d: 1, x: .15, y: -.1, w: 1.08 },
  { p: [.5, 1.0, .3], t: [-.02, .64, 1.15], f: 60, g: '#1a0d0d', e: .75, h: .3, d: 1, x: 0, y: .1 },
  { p: [4.9, 1.75, 6.7], t: [0, .5, 0], f: 27, g: '#5d1114', e: 1.15, h: .3, d: 0, x: .13, y: 0 },
  { p: [-3.4, .85, -6.4], t: [.6, .6, 0], f: 30, g: '#050608', e: .3, h: 1, d: 0, x: .17, y: .17 },
].map(k => ({ ...k, p: new T.Vector3(...k.p), t: new T.Vector3(...k.t), g: new T.Color(k.g) }));

const PAINT = [['Carmine', '#a80009', 1, .25, '#5d1114'], ['Pearl', '#e9e6df', .35, .22, '#5a6167'], ['Graphite', '#23272b', 1, .32, '#3b4045'], ['Petrol', '#003a44', 1, .24, '#0b3a42'], ['Dune', '#a8743a', 1, .3, '#6d4a28']];

const canvas = $('gl');
let gl;
try { gl = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }); }
catch { load.querySelector('span').textContent = 'This device cannot show the 3D car, so you get the text only.'; setTimeout(() => root.classList.add('ready'), 1800); }

if (gl) start();

function studio() {
  // A photo studio made of light panels. The paint reflects it, which is what makes the body look real.
  const s = new T.Scene(), panel = (w, h, i, x, y, z, c = '#fff') => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: T.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, .5, 0); s.add(m);
  };
  s.add(new T.Mesh(new T.SphereGeometry(30, 24, 16), new T.MeshBasicMaterial({ color: new T.Color(.05, .052, .058), side: T.BackSide })));
  panel(4.2, 13, 9, 0, 8, 0); panel(1, 13, 7, 6.5, 5.2, 0, '#fff4e6'); panel(1, 13, 7, -6.5, 5.2, 0, '#e8f1ff');
  panel(9, 1.6, 6, 0, 3.4, 11); panel(9, 1.3, 5, 0, 3, -11); panel(14, 1, 1.1, 0, .35, 13); panel(.7, 5, 5, 10, 2, 7); panel(.7, 5, 5, -10, 2, -7);
  const floor = new T.Mesh(new T.CircleGeometry(20, 32), new T.MeshBasicMaterial({ color: new T.Color(.1, .1, .1) })); floor.rotation.x = -Math.PI / 2; floor.position.y = -.4; s.add(floor);
  const g = new T.PMREMGenerator(gl), r = g.fromScene(s, .012); g.dispose(); return r.texture;
}
const soft = (draw, w = 256, h = 256) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };

async function start() {
  if (phone) lean(T);
  gl.toneMapping = T.ACESFilmicToneMapping; gl.toneMappingExposure = 1.02; gl.setClearColor(0, 0);
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(28, 1, .05, 80), car = new T.Group(), spin = new T.Group();
  scene.environment = studio(); spin.add(car); scene.add(spin);
  const rim = new T.DirectionalLight('#cfe0ff', 0); rim.position.set(-4, 5, -7); scene.add(rim);
  const lampIn = new T.PointLight('#fff1e2', 0, 4, 1.4); lampIn.position.set(.1, 1.06, .62); spin.add(lampIn);

  const size = weak ? 2710680 : 4163240, loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  let gltf;
  try {
    const r = (await fetch(new URL(weak ? './car-phone.js' : './car-model.js', import.meta.url))).body.getReader(), parts = []; let got = 0;
    for (;;) { const { done, value } = await r.read(); if (done) break; parts.push(value); got += value.length; load.style.setProperty('--p', Math.min(100, got / size * 100)); }
    const text = await new Blob(parts).text(), bytes = Uint8Array.from(atob(text.slice(text.indexOf('"') + 1, text.lastIndexOf('"'))), c => c.charCodeAt(0));
    gltf = await loader.parseAsync(bytes.buffer, '');
  }
  catch { load.querySelector('span').textContent = 'The car did not load. Reload the page to try again.'; return; }
  const model = gltf.scene; car.add(model);

  // Materials
  const mats = {}; model.traverse(o => { if (o.isMesh) { mats[o.material.name] = o.material; o.material.envMapIntensity = 1; } });
  const glass = new T.MeshPhysicalMaterial({ color: '#0a0c0e', metalness: 0, roughness: .02, transparent: true, opacity: .42, clearcoat: 1, side: T.DoubleSide, depthWrite: false }); if (weak) glass.clearcoat = 0;
  const paint = mats['Paint 1 Carmine']; paint.clearcoat = 1; paint.clearcoatRoughness = .03; paint.normalScale.setScalar(.1);
  for (const n of ['Rim1', 'Rim2', 'Brake', 'Mirror', 'Hardware']) if (mats[n]) mats[n].emissiveIntensity = 0;
  if (mats.Brakelight) mats.Brakelight.emissive.set('#ff1408');
  if (mats.Mirror) mats.Mirror.roughness = .03;
  const lamp = mats.Headlight, tail = mats.Brakelight, dash = mats.Dashboard;
  const glassMeshes = [];
  model.traverse(o => { if (o.isMesh && o.material.name === 'Glass') { o.material = glass; o.renderOrder = 5; glassMeshes.push(o); } });
  const get = n => model.getObjectByName(n);
  const box = new T.Box3(); model.updateWorldMatrix(true, true);
  for (const n of ['WheelFrontL', 'WheelRearL']) get(n).traverse(o => o.isMesh && box.expandByObject(o, true)); model.position.y -= box.min.y + .004;
  const doors = [['BodyDoorLColor1', 1], ['BodyDoorRColor1', -1]].map(([n, s]) => ({ o: get(n), s, q: get(n).quaternion.clone() }));
  const wheels = ['WheelFrontL', 'WheelFrontR', 'WheelRearL', 'WheelRearR'].map(n => {
    const w = get(n); model.updateWorldMatrix(true, true);
    for (const m of [...w.children]) if (/BrakePad/.test(m.name)) w.parent.attach(m);
    return { w, q: w.quaternion.clone() };
  });

  // Mirror image under the floor: a glossy studio floor without a second render pass
  car.updateWorldMatrix(true, true);
  const mirror = model.clone(true), ground = { value: KEYS[0].g.clone() }, veil = { value: .8 }, seen = new Map();
  mirror.traverse(o => {
    if (!o.isMesh) return;
    if (o.material === glass || /^Interior/.test(o.name)) { o.visible = false; return; }
    if (!seen.has(o.material)) {
      const m = o.material.clone(); m.onBeforeCompile = s => {
        s.uniforms.uGround = ground; s.uniforms.uVeil = veil;
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vDeep;').replace('#include <project_vertex>', '#include <project_vertex>\nvDeep = -(modelMatrix * vec4(transformed, 1.)).y;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uGround; uniform float uVeil; varying float vDeep;').replace('#include <dithering_fragment>', '#include <dithering_fragment>\ngl_FragColor = vec4(mix(gl_FragColor.rgb, uGround, mix(uVeil, 1., smoothstep(.02, .85, vDeep))), 1.);');
      };
      m.customProgramCacheKey = () => 'mirror'; seen.set(o.material, m);
    }
    o.material = seen.get(o.material);
  });
  const paint2 = seen.get(paint);
  const under = new T.Group(); under.scale.y = -1; under.add(mirror); spin.add(under);
  const mdoors = doors.map(d => ({ ...d, o: mirror.getObjectByName(d.o.name) })), all = [...wheels, ...wheels.map(({ w, q }) => ({ w: mirror.getObjectByName(w.name), q }))];
  const shade = new T.Mesh(new T.PlaneGeometry(4.6, 6.6), new T.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, color: '#000', alphaMap: soft((c, w, h) => { c.fillStyle = '#000'; c.fillRect(0, 0, w, h); c.filter = 'blur(20px)'; c.fillStyle = '#fff'; c.beginPath(); c.roundRect(w * .23, h * .185, w * .54, h * .63, 34); c.fill(); }, 256, 366), opacity: .82 }));
  shade.rotation.x = -Math.PI / 2; shade.position.y = .004; shade.renderOrder = 2; spin.add(shade);

  // Glow in front of the lamps
  const flare = soft((c, w) => { const g = c.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.12, 'rgba(200,225,255,.55)'); g.addColorStop(.4, 'rgba(120,165,255,.12)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, w, w); });
  const glows = [];
  const addGlow = (mesh, color, s, dz) => { if (!mesh) return; const b = new T.Box3().setFromObject(mesh), c = b.getCenter(new T.Vector3()); for (const x of [b.min.x * .68, b.max.x * .68]) { const m = new T.Sprite(new T.SpriteMaterial({ map: flare, color, blending: T.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0, toneMapped: false })); m.position.set(x, c.y, dz > 0 ? b.max.z - .18 : b.min.z + .05); m.scale.set(s * 1.9, s, 1); m.userData.front = dz > 0; m.renderOrder = 6; spin.add(m); glows.push(m); } };
  addGlow(get('BodyHeadlights'), '#bcd6ff', 1.25, 1); addGlow(get('BodyTaillights'), '#ff2a1c', .9, -1);
  const spill = new T.Mesh(new T.PlaneGeometry(5.5, 7), new T.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending, opacity: 0, color: '#6d8cc4', map: soft((c, w, h) => { c.filter = 'blur(12px)'; for (const x of [.33, .67]) { const g = c.createRadialGradient(w * x, h * .92, 4, w * x, h * .55, h * .5); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(w * (x - .05), h * .95); c.lineTo(w * (x - .3), 20); c.lineTo(w * (x + .3), 20); c.lineTo(w * (x + .05), h * .95); c.fill(); } }) }));
  spill.rotation.x = -Math.PI / 2; spill.rotation.z = Math.PI; spill.position.set(0, .012, 5.3); spill.renderOrder = 3; spin.add(spill);

  // Colour choice
  const want = { c: new T.Color(PAINT[0][1]), g: new T.Color(PAINT[0][4]), m: 1, r: .25 };
  $('sw').insertAdjacentHTML('beforeend', PAINT.map((p, i) => `<label style="--c:${p[1]}"><input type="radio" name="paint" value="${i}" aria-label="${p[0]}"${i ? '' : ' checked'}></label>`).join(''));
  $('sw').addEventListener('change', e => { const p = PAINT[e.target.value]; want.c.set(p[1]); want.m = p[2]; want.r = p[3]; want.g.set(p[4]); $('cn').textContent = p[0]; wake(); });
  paint.color.copy(want.c);

  // Drag to turn
  let yaw = 0, yawTo = 0, px = null; const drag = $('drag');
  drag.addEventListener('pointerdown', e => { px = e.clientX; drag.setPointerCapture(e.pointerId); });
  drag.addEventListener('pointermove', e => { if (px === null) return; yawTo += (e.clientX - px) * .009; px = e.clientX; wake(); });
  for (const n of ['pointerup', 'pointercancel']) drag.addEventListener(n, () => px = null);

  // Scroll position to key position
  // the address bar of a phone comes and goes: the picture keeps the full height
  const high = () => phone ? canvas.clientHeight : innerHeight, beat = phone ? pace(d => { gl.setPixelRatio(d); gl.setSize(innerWidth, high(), false); }) : null;
  let stops = [], was = '';
  const measure = () => {
    const w = innerWidth, h = high(), k = w+'x'+h; if (k !== was) { was = k; gl.setPixelRatio(beat ? beat.dpr : Math.min(devicePixelRatio, w < 700 ? 1.6 : 1.8)); gl.setSize(w, h, false); } cam.aspect = w / h;
    stops = [...document.querySelectorAll('[data-k]')].map(s => s.offsetTop); wake();
  };
  const at = y => { let i = 0; while (i < stops.length - 2 && y >= stops[i + 1]) i++; const a = stops[i], b = stops[i + 1]; return i + clamp((y - a) / (b - a || 1), 0, 1); };

  const P = new T.Vector3(), L = new T.Vector3(), G = new T.Color(), q = new T.Quaternion(), ax = new T.Vector3(1, 0, 0), az = new T.Vector3(0, 0, 1), q2 = new T.Quaternion();
  let acc = 0, pos = 0, last = performance.now(), idle = 0, t0 = null, running = false, wheelA = 0;
  function frame(now) {
    const dt = Math.max(0, Math.min(.05, (now - last) / 1000)); last = now;
    const to = at(scrollY), k = calm.matches ? 1 : 1 - Math.exp(-dt * 5.2);
    const move = Math.abs(to - pos) + Math.abs(yawTo - yaw); pos = Math.abs(to - pos) < 1e-4 ? to : lerp(pos, to, k); yaw = lerp(yaw, yawTo, calm.matches ? 1 : 1 - Math.exp(-dt * 9));
    acc += dt; const go = !beat || beat.draw(now, idle < 2 ? 2 : 0); if (go) { render(pos, now, acc); acc = 0; }
    const wheelOn = Math.abs(pos - 3) < .6 && !calm.matches, intro = t0 && now - t0 < 3200;
    const paintMoving = Math.abs(paint.color.r - want.c.r) + Math.abs(paint.color.g - want.c.g) + Math.abs(paint.color.b - want.c.b) > .002;
    idle = move > 1e-3 || wheelOn || intro || paintMoving ? 0 : idle + 1;
    if (idle < 12 && !document.hidden) requestAnimationFrame(frame); else running = false;
  }
  function render(u, now, dt) {
    const i = Math.min(KEYS.length - 2, Math.floor(u)), f = ease(u - i), a = KEYS[i], b = KEYS[i + 1], tall = cam.aspect < 1;
    P.lerpVectors(a.p, b.p, f); L.lerpVectors(a.t, b.t, f);
    // swing around the car, never through it; only the cabin scene goes inside
    const away = Math.abs(u - 5), into = 1 - clamp(away / .42, 0, 1), near = 1 - T.MathUtils.smoothstep(away, .3, .95);
    if (away >= 1) { const ra = Math.hypot(a.p.x, a.p.z), rb = Math.hypot(b.p.x, b.p.z), c = Math.hypot(P.x, P.z) || 1, m = Math.max(1, lerp(ra, rb, f) / c * .96); P.x *= m; P.z *= m; }
    P.sub(L).multiplyScalar(tall ? lerp(lerp(1, lerp(a.w || 1, b.w || 1, f) / cam.aspect, .85), 1, near) : 1).add(L);
    cam.fov = lerp(a.f, b.f, f) + (tall ? 16 * near : 0); cam.position.copy(P); cam.lookAt(L);
    const sx = tall ? .045 * (1 - near) : lerp(a.x, b.x, f) * clamp((cam.aspect - 1) / .6, 0, 1), sy = tall ? lerp(a.y, b.y, f) : 0;
    const wW = innerWidth, wH = high(); cam.setViewOffset(wW, wH, -sx * wW, sy * wH, wW, wH); cam.updateProjectionMatrix();
    G.lerpColors(a.g, b.g, f); ground.value.copy(G).convertLinearToSRGB(); const css = '#' + G.getHexString(); root.style.setProperty('--ground', css);
    const lum = G.r * .3 + G.g * .59 + G.b * .11; root.style.setProperty('--ink', lum > .28 ? '#101418' : '#fff');
    const e = lerp(a.e, b.e, f), h = lerp(a.h, b.h, f), d = lerp(a.d, b.d, f);
    let sweep = 0; if (t0 && now - t0 < 3200 && !calm.matches) { const s = (now - t0) / 3200; sweep = (1 - ease(Math.min(1, s))) * 2.4; }
    scene.environmentIntensity = e * (1 - Math.min(1, sweep) * .75); scene.environmentRotation.y = sweep + u * .12; rim.intensity = clamp(.55 - e, 0, .5) * 7;
    if (lamp) lamp.emissiveIntensity = 1 + h * 26; if (tail) tail.emissiveIntensity = .5 + h * 3.2; if (dash) dash.emissiveIntensity = 1.2;
    const front = P.z > .4 ? 1 : 0;
    for (const s of glows) s.material.opacity = s.userData.front === !!front ? h * h * .85 * (1 - near) : 0;
    spill.material.opacity = clamp(h - .45, 0, 1) * .75 * (1 - near); veil.value = lerp(.8, 1, near); shade.material.opacity = .82 * (1 - near);
    for (const { o, s, q: q0 } of [...doors, ...mdoors]) { q.setFromAxisAngle(ax, ease(d) * 1.0); q2.setFromAxisAngle(az, -s * ease(d) * .22); o.quaternion.copy(q0).premultiply(q).premultiply(q2); }
    glass.opacity = lerp(.42, .12, into); lampIn.intensity = into * 2.6; under.visible = shade.visible = near < .98;
    if (Math.abs(u - 3) < .6 && !calm.matches) wheelA += dt * 5 * (1 - Math.abs(u - 3) / .6); q.setFromAxisAngle(ax, wheelA + u * 1.6); for (const { w, q: q0 } of all) w.quaternion.copy(q0).multiply(q);
    const turn = 1 - clamp(Math.abs(u - 6) / .5, 0, 1); spin.rotation.y = yaw * ease(turn);
    const kp = 1 - Math.exp(-dt * 6); KEYS[6].g.lerp(want.g, kp); paint.color.lerp(want.c, kp); paint.metalness = lerp(paint.metalness, want.m, kp); paint.roughness = lerp(paint.roughness, want.r, kp);
    paint2.color.copy(paint.color); paint2.metalness = paint.metalness; paint2.roughness = paint.roughness;
    gl.render(scene, cam);
  }
  function wake() { idle = 0; if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); } }
  addEventListener('scroll', wake, { passive: true }); addEventListener('resize', measure); document.addEventListener('visibilitychange', () => document.hidden || wake()); calm.addEventListener('change', wake);
  new ResizeObserver(measure).observe(document.body); measure(); pos = at(scrollY);
  await gl.compileAsync(scene, cam).catch(() => {});
  t0 = performance.now(); render(pos, t0, 0); root.classList.add('ready'); wake();
}

$('f').addEventListener('submit', e => { e.preventDefault(); const ok = /^\S+@\S+\.\S+$/.test($('mail').value.trim()); $('msg').textContent = ok ? 'Saved your place. On the live site we would email you a date.' : 'Enter an email like name@example.com.'; $('mail').setAttribute('aria-invalid', !ok); if (!ok) $('mail').focus(); });
