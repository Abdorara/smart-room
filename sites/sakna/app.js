import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { phone as touch, pace, shadows, plain, upload } from './light.js';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], root = document.documentElement;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a)*t, sst = (a, b, x) => { x = cl((x - a)/(b - a)); return x*x*(3 - 2*x); }, rad = Math.PI/180;

/* ---------- words ---------- */
const PARTS = ['house', 'roof', 'first', 'ground'];
const L = {
  en: { cur:'DZD', skip:'Skip the model', n1:'Sun hours', n2:'Book a visit', hour:'Hour of the day', model:'Scale model of the house, seen from the garden', floors:'Open the house', part:'Part of the house', day:'Day', time:'Hour',
    s1:'When does the sun come in?', s2:'Each square is half an hour on 21 March. The more yellow, the more of the floor is in the sun. Touch one to see that moment in the model.', v1:'Which part do you want to visit?', v2:'Day', v3:'Hour', f0:'Sakna, office on the port road, Mostaganem', f1:'Saturday to Thursday, 9:00 to 18:00', f2:'Concept website by Abdenour Ralmia. The agency, the house and the prices are invented.', f3:'3D model made for this site.', title:'Sakna, a house you can open',
    house:['Villa Tamaris','Two floors, a roof terrace and a garden with a pool. Drag to walk around it.','Whole house','Closed'], roof:['Roof terrace','A pergola, two beds of plants and six solar panels. It belongs to the first floor.','Roof','Terrace'], first:['First floor','Three bedrooms, a big bathroom and a balcony over the pool.','First floor','Roof off'], ground:['Ground floor','Living room and kitchen open on the garden, with a guest room and an office.','Ground floor','All apart'],
    with:{ house:'Both floors, roof and garden', first:'With the roof terrace', ground:'With the garden and the pool' }, send:'Ask for this visit on WhatsApp', msg:(p, d, t) => `Hello Sakna! I would like to visit ${p} of Villa Tamaris, ${d} at ${t}.`, mp:{ house:'the whole house', first:'the first floor', ground:'the ground floor' }, sqm:'m²', show:(r, h) => `${r}, ${h}` },
  fr: { cur:'DA', skip:'Passer la maquette', n1:'Heures de soleil', n2:'Réserver une visite', hour:'Heure de la journée', model:'Maquette de la maison, vue du jardin', floors:'Ouvrir la maison', part:'Partie de la maison', day:'Jour', time:'Heure',
    s1:'Quand le soleil entre-t-il ?', s2:'Chaque case est une demi-heure du 21 mars. Plus elle est jaune, plus le sol est au soleil. Touchez-en une pour voir ce moment sur la maquette.', v1:'Quelle partie voulez-vous visiter ?', v2:'Jour', v3:'Heure', f0:'Sakna, bureau route du port, Mostaganem', f1:'Du samedi au jeudi, de 9:00 à 18:00', f2:'Site concept par Abdenour Ralmia. L’agence, la maison et les prix sont inventés.', f3:'Maquette 3D créée pour ce site.', title:'Sakna, une maison qui s’ouvre',
    house:['Villa Tamaris','Deux étages, un toit-terrasse et un jardin avec piscine. Glissez pour en faire le tour.','Toute la maison','Fermée'], roof:['Toit-terrasse','Une pergola, des plantes et six panneaux solaires. Il va avec l’étage.','Toit','Terrasse'], first:['L’étage','Trois chambres, une grande salle de bain et un balcon sur la piscine.','Étage','Sans le toit'], ground:['Rez-de-chaussée','Salon et cuisine ouverts sur le jardin, une chambre d’amis et un bureau.','Rez-de-chaussée','Tout séparé'],
    with:{ house:'Les deux niveaux, le toit et le jardin', first:'Avec le toit-terrasse', ground:'Avec le jardin et la piscine' }, send:'Demander cette visite sur WhatsApp', msg:(p, d, t) => `Bonjour Sakna ! Je voudrais visiter ${p} de la Villa Tamaris, ${d} à ${t}.`, mp:{ house:'toute la maison', first:'l’étage', ground:'le rez-de-chaussée' }, sqm:'m²' },
  ar: { cur:'دج', skip:'تجاوز المجسم', n1:'ساعات الشمس', n2:'احجز زيارة', hour:'ساعة النهار', model:'مجسم الدار من جهة الجنان', floors:'افتح الدار', part:'شمن جزء', day:'النهار', time:'الساعة',
    s1:'وقتاش تدخل الشمس؟', s2:'كل مربع نص ساعة نهار 21 مارس. كل ما كان أصفر أكثر، الشمس داخلة أكثر. اضغط على واحد وشوف هاديك الساعة في المجسم.', v1:'شمن جزء حاب تزور؟', v2:'النهار', v3:'الساعة', f0:'سكنى، المكتب في طريق الميناء، مستغانم', f1:'من السبت للخميس، من 9:00 حتى 18:00', f2:'موقع تجريبي من تصميم عبد النور رالمية. الوكالة والدار والأثمان خيالية.', f3:'المجسم مصنوع لهذا الموقع.', title:'سكنى، دار تتفتح',
    house:['فيلا تاماريس','طابقين وسطح وجنان فيه مسبح. اسحب باش تدور بيها.','الدار كاملة','مغلوقة'], roof:['السطح','ظلة ونباتات وست لوحات شمسية. يتبع الطابق الأول.','السطح','التيراس'], first:['الطابق الأول','ثلث بيوت رقاد وحمام كبير وبالكون على المسبح.','الأول','بلا سقف'], ground:['الطابق الأرضي','صالون وكوزينة محلولين على الجنان، وبيت الضياف ومكتب.','الأرضي','كلش مفتوح'],
    with:{ house:'الطابقين والسطح والجنان', first:'مع السطح', ground:'مع الجنان والمسبح' }, send:'اطلب الزيارة في واتساب', msg:(p, d, t) => `السلام سكنى! حاب نزور ${p} في فيلا تاماريس، ${d} على ${t}.`, mp:{ house:'الدار كاملة', first:'الطابق الأول', ground:'الطابق الأرضي' }, sqm:'م²' }
};
const PRICE = { house:78000000, first:38500000, ground:42000000 };
// name in three languages, floor area, place in the model (x, z) and its layer
const ROOMS = [
  { id:'living', p:'ground', n:['Living room','Salon','الصالون'], a:33, x:-2.9, z:1.9 }, { id:'kitchen', p:'ground', n:['Kitchen','Cuisine','الكوزينة'], a:24, x:3.3, z:2.3 }, { id:'guest', p:'ground', n:['Guest room','Chambre d’amis','بيت الضياف'], a:15, x:-3.9, z:-2.5 }, { id:'office', p:'ground', n:['Office','Bureau','المكتب'], a:10, x:5.1, z:-3.0 }, { id:'bath0', p:'ground', n:['Bathroom','Salle de bain','الحمام'], a:9, x:2.2, z:-1.4 },
  { id:'master', p:'first', n:['Main bedroom','Grande chambre','البيت الكبير'], a:20, x:-3.2, z:1.2 }, { id:'kids', p:'first', n:['Children’s room','Chambre d’enfants','بيت الذراري'], a:26, x:2.9, z:2.4 }, { id:'third', p:'first', n:['Third bedroom','Troisième chambre','البيت الثالث'], a:20, x:3.8, z:-2.5 }, { id:'bath1', p:'first', n:['Bathroom','Salle de bain','الحمام'], a:16, x:-3.9, z:-2.6 }, { id:'balcony', p:'first', n:['Balcony','Balcon','البالكون'], a:8, x:-3.2, z:3.75 }
];
const SUN = /*SUN*/{"living":[0,7,12,13,17,20,19,24,21,22,21,22,15,19,18,20,11,10,9,5,3,6,9,5,0],"kitchen":[0,8,12,22,21,19,24,23,25,25,22,22,16,15,15,11,10,6,4,2,0,0,0,2,0],"guest":[0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,4,5,3,0,0,4,2,0,0,0],"office":[0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],"bath0":[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],"master":[0,0,2,3,9,12,16,14,16,11,10,6,6,2,3,5,5,7,5,2,0,8,0,0,0],"kids":[0,2,6,11,14,16,15,20,22,24,20,17,18,16,11,10,9,5,3,1,0,0,0,0,0],"third":[0,0,0,2,3,1,0,0,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],"bath1":[0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,2,3,3,4,5,1,0,0,0],"balcony":[0,27,38,44,47,54,59,57,61,65,67,67,73,71,72,78,73,67,60,58,71,83,46,30,15]}/*SUN*/;

/* ---------- the day ---------- */
const DAY = [[6,'#1c2450','#e7eaff','#39448a'],[6.9,'#7d6a9c','#fff2ea','#a78fbd'],[7.5,'#ffb79a','#3b1408','#ffd9c6'],[9,'#bfe3ee','#0d3040','#e6f6fa'],[12.5,'#8fd3ee','#08303f','#c5ecfa'],[15.5,'#a9dcea','#0b3140','#d9f2f8'],[17.2,'#ffc56a','#3b1c00','#ffe3ab'],[18.5,'#ff8d57','#3a0f00','#ffbd97'],[19.3,'#d95f6b','#fff1ea','#ee9299'],[20.1,'#5d3f83','#f6ecff','#8262ac'],[21.2,'#1a2148','#e9ebff','#36407c'],[22,'#141a3c','#e9ebff','#2f3870']];
const hex = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16)/255), lin = v => v.map(c => c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4), css = v => `rgb(${v.map(c => Math.round(255*(c <= .0031308 ? c*12.92 : 1.055*c**(1/2.4)-.055))).join(' ')})`;
const DL = DAY.map(d => [d[0], ...d.slice(1).map(h => lin(hex(h)))]);
function day(h) { let i = 0; while (i < DL.length - 2 && h > DL[i+1][0]) i++; const a = DL[i], b = DL[i+1], t = cl((h - a[0])/(b[0] - a[0])); return [1,2,3].map(k => a[k].map((v,j) => mix(v, b[k][j], t))); }
const inkAt = h => { let i = 0; while (i < DL.length - 2 && h > DL[i+1][0]) i++; const a = DL[i], b = DL[i+1], t = sst(.35, .65, (h - a[0])/(b[0] - a[0])); return a[2].map((v,j) => mix(v, b[2][j], t)); };
// the sun of 21 March over Mostaganem; the front of the house looks to 165 degrees, a little east of south
const LAT = 35.93*rad; function sunAt(h) { const H = (h - 13.12)*15*rad, alt = Math.asin(Math.cos(LAT)*Math.cos(H)), az = Math.atan2(-Math.sin(H), -Math.sin(LAT)*Math.cos(H)); return { alt, x:Math.cos(alt)*Math.cos(az - 75*rad), y:Math.sin(alt), z:Math.cos(alt)*Math.cos(az - 165*rad) }; }

/* ---------- scene ---------- */
const canvas = $('#gl'), still = self.still || 0, small = Math.min(innerWidth, innerHeight) < 600;
let R = null; try { R = new THREE.WebGLRenderer({ canvas, antialias:true, alpha:true, preserveDrawingBuffer:!!still, powerPreference:'high-performance' }); } catch {}
// a device without 3D gets pictures of the model, everything else on the page works the same
let flat = null; const goFlat = () => { if (flat) return; R = null; flat = new Image(); flat.id = 'flat'; flat.alt = ''; canvas.style.visibility = 'hidden'; canvas.after(flat); };
if (!R) goFlat(); else { R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NeutralToneMapping; R.setClearColor(0, 0); }
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(22, 1, 1, 200);
const env = !R ? null : new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture;
const sun = new THREE.DirectionalLight('#fff', 3); sun.castShadow = true; sun.shadow.mapSize.setScalar(small && !still ? 2048 : 4096); sun.shadow.bias = -.0004; sun.shadow.normalBias = .035; sun.shadow.radius = 1.4; scene.add(sun, sun.target); const shade = touch && R ? shadows(THREE, R, sun, 1536) : null;
const layer = {}; for (const k of ['base','ground','first','roof']) { layer[k] = new THREE.Group(); scene.add(layer[k]); }
const U = {}; for (const k in layer) U[k] = { uLm:{ value:null }, uTex:{ value:null }, uIn:{ value:1 }, uSky:{ value:new THREE.Color() }, uLamp:{ value:new THREE.Color() }, uGlow:{ value:0 }, uOff:{ value:0 }, uSunB:{ value:new THREE.Color() } };
const SCALE = [1.96,1.6,1.2,1.0,1.3,1.7,1.4,2.2];
function material(u) {
  const m = new THREE.MeshStandardMaterial({ vertexColors:true, envMap:env, envMapIntensity:1 });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uOff;attribute vec2 aLm;attribute vec4 aProp;varying vec2 vLm;varying vec4 vProp;varying vec3 vPo,vNo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLm=aLm;vProp=aProp;vPo=position*SC;vNo=normal;'.replace('SC', (32767/1300).toFixed(5))).replace('#include <shadowmap_vertex>', '#ifdef USE_SHADOWMAP\nworldPosition.y-=uOff;\n#endif\n#include <shadowmap_vertex>');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
precision highp sampler2DArray;uniform sampler2D uLm;uniform sampler2DArray uTex;uniform float uIn,uGlow;uniform vec3 uSky,uLamp,uSunB;varying vec2 vLm;varying vec4 vProp;varying vec3 vPo,vNo;const float SCL[8]=float[8](${SCALE.map(v => v.toFixed(3)).join(',')});`)
      .replace('#include <color_fragment>', `#include <color_fragment>
int tx=int(vProp.y*255.+.5);if(tx>0){vec3 an=abs(vNo);vec2 q=an.y>.6?vPo.xz:(an.x>an.z?vPo.zy:vPo.xy);diffuseColor.rgb=texture(uTex,vec3(q/SCL[tx-1],float(tx-1))).rgb;}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=max(vProp.x,.06);')
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
vec2 lmv=texture2D(uLm,vLm).rg;lmv=lmv*lmv*4.;float room=mix(1.,uIn,vProp.z);iblIrradiance=vec3(0.);irradiance+=(uSky*lmv.r*room+uSunB*lmv.r*room+uLamp*lmv.g)*PI;radiance*=(uSky+uSunB)*min(1.,lmv.r*room*1.2)*.9;`)
      .replace('#include <emissivemap_fragment>', 'if(vProp.w>.9)totalEmissiveRadiance+=vec3(1.,.66,.32)*uGlow;'); };
  return m;
}
// the sun falls into the open floors exactly as it does when the house is closed: shadows are cast and read in the closed place
const depth = u => { const m = new THREE.MeshDepthMaterial({ depthPacking:THREE.RGBADepthPacking }); m.onBeforeCompile = s => { s.uniforms.uOff = u.uOff; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uOff;').replace('#include <begin_vertex>', `#include <begin_vertex>\ntransformed.y-=uOff/${(32767/1300).toFixed(5)};`); }; return m; };
const ground_ = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ opacity:.2, color:'#1a1030' })); ground_.rotation.x = -Math.PI/2; ground_.position.y = -1.225; ground_.receiveShadow = true; ground_.material.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vGp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGp=position.xy-vec2(0.,2.);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vGp;').replace('#include <tonemapping_fragment>', 'gl_FragColor.a*=smoothstep(24.,12.5,length(vGp));\n#include <tonemapping_fragment>'); }; scene.add(ground_);
const glassM = new THREE.MeshStandardMaterial({ color:'#bfe0ea', transparent:true, opacity:.16, roughness:.04, metalness:0, envMap:env, envMapIntensity:1.5, depthWrite:false, emissive:'#ffb45e', emissiveIntensity:0 });
const img = u => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = j; i.src = u; });
async function load() {
  const [meta, bin, floors, ...lm] = await Promise.all([fetch('house.json').then(r => r.json()), fetch('house.bin').then(r => r.arrayBuffer()), img('floors.webp'), ...['base','ground','first','roof'].map(k => img(k + '.webp'))]);
  const c = document.createElement('canvas'); c.width = 512; c.height = 4096; const x = c.getContext('2d', { willReadFrequently:true }); x.drawImage(floors, 0, 0); const px = x.getImageData(0, 0, 512, 4096).data;
  const ta = new THREE.DataArrayTexture(new Uint8Array(px.buffer), 512, 512, 8); ta.colorSpace = THREE.SRGBColorSpace; ta.wrapS = ta.wrapT = THREE.RepeatWrapping; ta.minFilter = THREE.LinearMipmapLinearFilter; ta.magFilter = THREE.LinearFilter; ta.generateMipmaps = true; ta.anisotropy = R.capabilities.getMaxAnisotropy(); ta.needsUpdate = true;
  Object.keys(layer).forEach((k, i) => {
    const p = meta.parts[k], g = new THREE.BufferGeometry(), S = meta.stride, i16 = new THREE.InterleavedBuffer(new Int16Array(bin, p.v, p.nv*S/2), S/2), i8 = new THREE.InterleavedBuffer(new Int8Array(bin, p.v, p.nv*S), S), u16 = new THREE.InterleavedBuffer(new Uint16Array(bin, p.v, p.nv*S/2), S/2), u8 = new THREE.InterleavedBuffer(new Uint8Array(bin, p.v, p.nv*S), S);
    g.setAttribute('position', new THREE.InterleavedBufferAttribute(i16, 3, 0, true)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(i8, 3, 8, true)); g.setAttribute('aLm', new THREE.InterleavedBufferAttribute(u16, 2, 6, true)); g.setAttribute('aProp', new THREE.InterleavedBufferAttribute(u8, 4, 20, true));
    const col = new Float32Array(p.nv*3), raw = new Uint8Array(bin, p.v, p.nv*S), T = Float32Array.from({ length:256 }, (_, v) => { v /= 255; return v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4; }); for (let n = 0; n < p.nv; n++) for (let q = 0; q < 3; q++) col[n*3+q] = T[raw[n*S+16+q]]; g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.setIndex(new THREE.BufferAttribute(p.w === 2 ? new Uint16Array(bin, p.i, p.ni) : new Uint32Array(bin, p.i, p.ni), 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1.8);
    const t = new THREE.Texture(lm[i]); t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; U[k].uLm.value = t; U[k].uTex.value = ta;
    const m = new THREE.Mesh(g, material(U[k])); m.scale.setScalar(32767/1300); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.customDepthMaterial = depth(U[k]); layer[k].add(m);
  });
  for (const [k, ax, a, b, c2, z0, z1] of meta.glass) { const m = new THREE.Mesh(new THREE.PlaneGeometry(b - a, z1 - z0), glassM); m.position.set(ax === 0 ? (a+b)/2 : c2, (z0+z1)/2, ax === 0 ? c2 : (a+b)/2); if (ax) m.rotation.y = Math.PI/2; layer[k].add(m); }
}

/* ---------- state ---------- */
let lang = 'en', li = 0, W = 1, H = 1, phone = false, sel = 'house', hour = 17.3, part = 'house', dayI = 0, timeI = 2, clock = 0, idle = 0, drag = null;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const sp = { first:{ x:0, v:0, to:0 }, roof:{ x:0, v:0, to:0 }, yaw:{ x:-34, v:0, to:-34 }, pitch:{ x:27, v:0, to:27 }, hour:{ x:17.3, v:0, to:17.3 }, near:{ x:1, v:0, to:1 } };
const OPEN = { house:[0,0,27,1], roof:[0,0,40,1.12], first:[0,8.2,46,.93], ground:[9.2,16.4,45,.86] };
const spring = (s, k, c, dt) => { s.v += ((s.to - s.x)*k - s.v*c)*dt; s.x += s.v*dt; };
function open(id, quick) { sel = id; const o = OPEN[id]; sp.first.to = o[0]; sp.roof.to = o[1]; sp.pitch.to = o[2]; sp.near.to = o[3]; idle = 0; if (id !== 'roof') part = id; if (quick || calm) for (const k of ['first','roof','pitch','near']) { sp[k].x = sp[k].to; sp[k].v = 0; } words(); }
function setHour(h) { hour = cl(h, 6, 22); sp.hour.to = hour; $('#hr').value = hour; $('#hr').setAttribute('aria-valuetext', tm(hour)); idle = 0; if (calm) sp.hour.x = hour; }
const tm = h => { const m = Math.round(h*60/5)*5; return `${Math.floor(m/60)}:${String(m%60).padStart(2, '0')}`; };
function size() {
  for (const k in tagEls) tagEls[k]._w = 0; const t = $('#top'); W = t.clientWidth; H = t.clientHeight; phone = W < 900; const d = still ? (typeof still === 'number' ? still : 1) : beat ? beat.dpr : Math.min(devicePixelRatio || 1, phone ? 2 : 1.75);
  if (R) { R.setPixelRatio(d); R.setSize(W, H, false); } const fs = phone ? W*.248 : Math.min(W*.247, H*.47); const c = $('#clock'); c.style.fontSize = fs + 'px'; c.style.top = (phone ? H*.13 : H*.115) + 'px';
}
const beat = touch && R ? pace(d => { R.setPixelRatio(d); R.setSize(W, H, false); }) : null, going = () => drag || calmT < 1 || Object.values(sp).some(s => Math.abs(s.v) > .004 || Math.abs(s.to - s.x) > .002) ? 2 : 0;
function step(dt) {
  clock += dt; idle += dt; spring(sp.first, 34, 10.5, dt); spring(sp.roof, 34, 10.5, dt); spring(sp.pitch, 30, 11, dt); spring(sp.near, 30, 11, dt); spring(sp.hour, 130, 21, dt); calmT = cl(calmT + ((drag || self.saknaTurn) ? -dt*7 : dt*(Math.abs(sp.yaw.v) > 9 ? -7 : 4))); if (!drag) spring(sp.yaw, 26, 9, dt); sp.first.x = Math.max(-.0, sp.first.x); sp.roof.x = Math.max(sp.first.x, sp.roof.x);
}
const v3 = new THREE.Vector3(), sunC = new THREE.Color(), cA = new THREE.Color('#ff7a2e').convertLinearToSRGB(), tagEls = {};
let lastSky = '', calmT = 1;
function paint() {
  const h = sp.hour.x, s = sunAt(h), lit = sst(-.005, .16, s.alt), nightK = 1 - sst(-.10, .20, s.alt), [sky, , nm] = day(h), ink = inkAt(h);
  // colour of the page
  const key = css(sky); if (key !== lastSky) { lastSky = key; root.style.setProperty('--sky', key); root.style.setProperty('--ink', css(ink)); root.style.setProperty('--n', css(nm)); root.style.setProperty('--sunc', nightK > .7 ? '#f2f4ff' : '#fff2b8'); if (!still) $('meta[name=theme-color]').content = key; }
  if (flat) { const f = `still-${sel}.webp`; if (!flat.src.endsWith(f)) flat.src = f; flat.style.filter = `brightness(${mix(1, .42, nightK).toFixed(3)}) saturate(${mix(1, .8, nightK).toFixed(3)})`; clockText(h); return; }
  // light
  const warm = sst(.03, .62, s.alt); sunC.setRGB(1, mix(.50, .93, warm), mix(.20, .82, warm)); const moon = 1 - sst(-.10, -.02, s.alt); if (moon > 0) sun.color.setRGB(.42, .55, 1); else sun.color.copy(sunC); sun.intensity = moon > 0 ? 1.15*moon : 4.3*lit;
  const skyI = mix(.46, .52, sst(-.12, .30, s.alt)); const g = (sky[0]+sky[1]+sky[2])/3;
  for (const k in U) { const u = U[k]; u.uSky.value.setRGB(...sky.map(c => mix(g, c, .32)*skyI*1.25 + .02)); u.uSunB.value.copy(sunC).multiplyScalar(.20*lit); u.uLamp.value.setRGB(1, .60, .27).multiplyScalar(1.7*nightK); u.uGlow.value = 3.4*nightK + .10; }
  const f = sp.first.x, r = sp.roof.x; layer.first.position.y = f; layer.roof.position.y = r; U.ground.uIn.value = mix(.20, 1, cl(f/3)); U.first.uIn.value = mix(.20, 1, cl((r - f)/3)); U.first.uOff.value = f; U.roof.uOff.value = r;
  glassM.emissiveIntensity = .55*nightK; glassM.opacity = mix(.17, .26, nightK);
  const cy = 2; if (moon > 0) v3.set(-.62, .82, .55).normalize(); else v3.set(s.x, Math.max(s.y, .05), s.z).normalize(); sun.target.position.set(0, cy, 0); sun.position.copy(sun.target.position).addScaledVector(v3, 60); const q = 15.5, sc = sun.shadow.camera; if (Math.abs(sc.right - q) > .01) { sc.left = sc.bottom = -q; sc.right = sc.top = q; sc.near = 20; sc.far = 110; sc.updateProjectionMatrix(); }
  // camera
  const yaw = (sp.yaw.x + (still || touch ? 0 : Math.sin(clock*.25)*1.2*sst(2, 6, idle)))*rad, pit = sp.pitch.x*rad, tall = (phone ? .4 : 1.6) + r*(phone ? .43 : .47), asp = W/H, fit = phone ? Math.max(27/Math.min(asp*1.02, 1), W < 600 ? 57 : 49) : 60*Math.max(1, 1.5/asp); const dist = (phone ? fit*1.75 : fit*1.24)*(1 + r*.018)/sp.near.x;
  cam.aspect = asp; cam.fov = 22; cam.position.set(Math.sin(yaw)*Math.cos(pit)*dist, tall + Math.sin(pit)*dist, Math.cos(yaw)*Math.cos(pit)*dist); cam.lookAt(0, tall, 0); cam.setViewOffset(W, H, phone ? 0 : W*(lang === 'ar' ? .045 : -.012), phone ? H*(.03 + .045*cl(r/8)) : H*.035, W, H); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  if (shade) shade.look(scene, 1, sun.position.x*3+sun.position.y*5+sun.position.z*7); R.render(scene, cam); clockText(h); tags(f, r);
}
const cs = $$('#clock span'); let shown = '';
function clockText(h) { const t = tm(h).padStart(5, ' '); if (t !== shown) { shown = t; [0,1,3,4].forEach((k, i) => cs[i].textContent = t[k] === ' ' ? '' : t[k]); $('#clock').style.marginInlineStart = t[0] === ' ' ? '-.42em' : '0'; $('#clock').style.transform = ''; } }
function tags(f, r) {
  const k = (sel === 'ground' ? cl((f - 7)/1.6) : sel === 'first' ? cl((r - f - 6)/1.6) : 0)*calmT, on = [];
  for (const m of ROOMS) { const e = tagEls[m.id]; if (m.p !== sel || k <= 0) { if (e._o) { e.style.opacity = 0; e._o = 0; } continue; } v3.set(m.x, (m.p === 'first' ? 3.12 + f : 0) + .9, m.z).project(cam); if (!e._w) { e._w = e.offsetWidth; e._h = e.offsetHeight; } on.push({ e, x:(v3.x*.5 + .5)*W, y:(-v3.y*.5 + .5)*H }); }
  // names never cover each other: the lower one moves down
  on.sort((a, b) => a.y - b.y); on.forEach((a, i) => { for (let j = 0; j < i; j++) { const b = on[j]; if (Math.abs(a.x - b.x) < (a.e._w + b.e._w)/2 + 3 && a.y - b.y < b.e._h + 3) a.y = b.y + b.e._h + 3; } a.e.style.transform = `translate(${a.x.toFixed(1)}px,${a.y.toFixed(1)}px) translate(-50%,-50%)`; a.e.style.opacity = k; a.e._o = k; });
}

/* ---------- words on the page ---------- */
const RP = ['#6b2f45','#e8643c','#ffb338','#ffe95a'].map(h => lin(hex(h))); const ramp = k => { const t = cl(k, 0, .999)*3, i = t | 0; return RP[i].map((a, j) => mix(a, RP[i+1][j], t - i)); };
const money = v => v.toLocaleString(lang === 'fr' ? 'fr-FR' : 'en-US') + ' ' + L[lang].cur;
function days() { const o = [], d = new Date(); while (o.length < 6) { d.setDate(d.getDate() + 1); if (d.getDay() !== 5) o.push(new Date(d)); } return o; }
const DAYS = days(), TIMES = ['9:00','11:00','14:00','16:30']; const dn = d => d.toLocaleDateString(lang === 'ar' ? 'ar-DZ' : lang === 'fr' ? 'fr-FR' : 'en-GB', { weekday:'long', day:'numeric', month:'long' });
function words() {
  const t = L[lang]; $('#nm').textContent = t[sel][0]; $('#ds').textContent = t[sel][1]; const p = sel === 'roof' ? 'first' : sel; $('#pr').textContent = money(PRICE[p]);
  $$('#floors button').forEach(b => { const k = b.dataset.p; b.setAttribute('aria-pressed', k === sel); b.innerHTML = `${t[k][2]}<small>${t[k][3]}</small>`; });
  $$('.offers button').forEach(b => { const k = b.dataset.p; b.setAttribute('aria-checked', k === part); b.innerHTML = `<b>${t[k][0] === 'Villa Tamaris' || k === 'house' ? t[k][0] : t[k][0]}</b><span>${t.with[k]}</span><i>${money(PRICE[k])}</i>`; });
  $$('#days button').forEach((b, i) => { b.textContent = dn(DAYS[i]); b.setAttribute('aria-checked', i === dayI); }); $$('#times button').forEach((b, i) => b.setAttribute('aria-checked', i === timeI));
  $('#wa').textContent = t.send; $('#wa').href = 'https://wa.me/?text=' + encodeURIComponent(t.msg(t.mp[part], dn(DAYS[dayI]), TIMES[timeI]));
}
function setLang(l) {
  lang = l; li = ['en','fr','ar'].indexOf(l); root.lang = l; root.dir = l === 'ar' ? 'rtl' : 'ltr'; const t = L[l]; $$('[data-t]').forEach(e => e.textContent = t[e.dataset.t]); $$('[data-a]').forEach(e => e.setAttribute('aria-label', t[e.dataset.a])); $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l)); document.title = t.title;
  ROOMS.forEach(m => { const e = tagEls[m.id]; e.innerHTML = `${m.n[li]} <b>${m.a} ${t.sqm}</b>`; e._w = 0; }); chart(); words(); try { localStorage.setItem('sakna', l); } catch {}
}
function chart() {
  const c = $('#chart'); c.innerHTML = ''; let last = ''; const add = (h, k) => { const e = document.createElement('div'); e.className = k; e.innerHTML = h; c.append(e); return e; };
  for (const m of ROOMS) { if (m.p !== last) { last = m.p; add(L[lang][m.p][0], 'f'); } add(m.n[li], 'l'); const r = add('', 'r'); r.dir = 'ltr'; (SUN[m.id] || Array(25).fill(0)).forEach((v, i) => { const h = 7 + i*.5, b = document.createElement('button'); b.type = 'button'; const k = Math.pow(v/100, .6); b.style.setProperty('--c', k < .02 ? '#1e2650' : css(ramp(k))); b.setAttribute('aria-label', `${m.n[li]}, ${tm(h)}, ${v}%`); b.onclick = () => { scrollTo({ top:0 }); setHour(h); open(m.p); }; r.append(b); }); }
  add('', 'hl'); add('<span>7:00</span><span>10:00</span><span>13:00</span><span>16:00</span><span>19:00</span>', 'h').dir = 'ltr';
}
function radios(box, items, pickIt) { box.innerHTML = ''; items.forEach((x, i) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'radio'); if (typeof x === 'string') { b.dataset.p = x; b.textContent = x; } b.onclick = () => pickIt(i, x); box.append(b); }); box.onkeydown = e => { const l = [...box.children], i = l.indexOf(document.activeElement), d = { ArrowRight:1, ArrowDown:1, ArrowLeft:-1, ArrowUp:-1 }[e.key]; if (d && i >= 0) { e.preventDefault(); const n = l[(i+d+l.length)%l.length]; n.focus(); n.click(); } }; }

/* ---------- hands ---------- */
canvas.addEventListener('pointerdown', e => { drag = { x:e.clientX, y:sp.yaw.x, t:performance.now(), last:0 }; canvas.setPointerCapture(e.pointerId); idle = 0; });
canvas.addEventListener('pointermove', e => { if (!drag) return; const n = drag.y - (e.clientX - drag.x)*.28; drag.last = n - sp.yaw.x; sp.yaw.x = n; idle = 0; });
const up = () => { if (!drag) return; sp.yaw.to = sp.yaw.x + cl(drag.last*7, -40, 40); sp.yaw.v = drag.last*30; drag = null; }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
$('#hr').addEventListener('input', e => setHour(+e.target.value));
PARTS.slice().sort((a, b) => PARTS.indexOf(a) - PARTS.indexOf(b)).forEach(k => { const b = document.createElement('button'); b.type = 'button'; b.dataset.p = k; b.onclick = () => open(k); $('#floors').append(b); });
radios($('.offers'), ['house','first','ground'], (i, k) => { part = k; words(); }); radios($('#days'), DAYS, i => { dayI = i; words(); }); radios($('#times'), TIMES, i => { timeI = i; words(); });
$$('.lang button').forEach(b => b.onclick = () => setLang(b.dataset.l));
ROOMS.forEach(m => { const e = document.createElement('span'); e.style.opacity = 0; e._o = 1; $('#tags').append(e); tagEls[m.id] = e; });
$('#hr').style.setProperty('--day', `linear-gradient(90deg,${DAY.map(d => `${d[1]} ${((d[0]-6)/16*100).toFixed(1)}%`).join(',')})`);

/* ---------- start ---------- */
let first = 'en'; try { first = localStorage.getItem('sakna') || 'en'; } catch {} const hs = location.hash.slice(1); if (Object.hasOwn(L, hs)) first = hs; else if (!Object.hasOwn(L, first)) first = 'en';
setLang(first); size(); setHour(17.3);
const ready = Promise.all([R ? load().catch(e => { console.warn(e); goFlat(); }) : 0, document.fonts.load('800 100px Unb').catch(() => 0)]).then(() => {
  size(); paint(); let last = 0, busy = true; if (!still && !calm) { sp.yaw.x = -62; sp.hour.x = 14.5; }
  const loop = t => { const dt = Math.min(.05, (t - last)/1000 || .016); last = t; if (scrollY < H) { for (let i = 0, n = Math.ceil(dt/.009); i < n; i++) step(dt/n); if (!beat || beat.draw(t, going())) paint(); } requestAnimationFrame(loop); };
  if (!still) requestAnimationFrame(loop);
  addEventListener('resize', () => { const t = $('#top'); if (t.clientWidth !== W || Math.abs(t.clientHeight - H) > 90) { size(); paint(); } });
});
self.sakna = { ready, open, setHour, setLang, paint, sp, tick(dt) { for (let i = 0, n = Math.ceil(dt/.0085); i < n; i++) step(dt/n); }, state:() => ({ sel, hour, part }) };
