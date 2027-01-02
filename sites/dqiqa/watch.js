// The watch of Dqiqa: a hand wound movement whose wheels really turn at the time of the visitor, five dials, one light.
import * as T from 'three';
import { Bag, plate, circle, lathe, teeth, arms, cutout, cap, disc, join, less, clubs, beat, POS, AXIS, MOD, Z, ESC, TEETH, TAU, clamp, mix, smooth } from './gear.js';
const { cos, sin, PI, max, min, abs, hypot, floor } = Math, lin = h => new T.Color(h), V3 = (...a) => new T.Vector3(...a);
const { centre: C, fourth: F, third: TH, escape: E, pallet: P, balance: BAL, barrel: B } = POS;

// ---------- light: soft boxes in a dark studio, reflections of the neighbours traced through a picture of the heights
const VERT = `
uniform mat4 uInv; uniform float uHair; uniform vec3 uBend; varying vec3 vP, vN, vL, vR; varying vec2 vU;
void main() { vec3 p = position, n = normal; vU = uv;
#ifdef HAIR
  float a = uHair*(1.-uv.x), c = cos(a), s = sin(a); p.xy = mat2(c, s, -s, c)*p.xy; n.xy = mat2(c, s, -s, c)*n.xy;
#endif
  vL = p;
#ifdef STRAP
  float k = max(uBend.y, 1e-4), f = uBend.x+k*p.y, sf = sin(f), cf = cos(f); vec3 q = vec3(p.x, (sf-sin(uBend.x))/k+p.z*sf, -(cos(uBend.x)-cf)/k+p.z*cf); n = vec3(n.x, n.y*cf+n.z*sf, -n.y*sf+n.z*cf); p = q;
#endif
  mat4 m = uInv*modelMatrix; vP = (m*vec4(p, 1.)).xyz; vN = mat3(m)*n; vR = mat3(m)*vec3(vL.xy, 0.); gl_Position = projectionMatrix*viewMatrix*modelMatrix*vec4(p, 1.); }`;
const FRAG = `
precision highp float; precision highp sampler2D;
varying vec3 vP, vN, vL, vR; varying vec2 vU;
uniform vec3 uEye, uFloor, uFloor2, uCol, uCol2, uSun; uniform mat3 uRot, uEnv; uniform float uTop, uRough, uPat, uMetal, uCoat, uLid, uSide, uOcc, uGlow, uOut, uGain; uniform vec4 uPP, uSweep, uSeed; uniform sampler2D uMapM, uMapD, uTex, uTex2;
#define H(a) fract(sin(dot(a, vec2(12.9898, 78.233)))*43758.5453)
float hash(vec2 p) { p = fract(p*vec2(.1031, .1030)); p += dot(p, p.yx+33.33); return fract((p.x+p.y)*p.x); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hash(i), hash(i+vec2(1, 0)), f.x), mix(hash(i+vec2(0, 1)), hash(i+1.), f.x), f.y); }
float n1(float x) { float i = floor(x), f = fract(x); f = f*f*(3.-2.*f); return mix(hash(vec2(i, 7.)), hash(vec2(i+1., 7.)), f)-.5; }
float grain(float x) { float w = fwidth(x); return n1(x)*clamp(1.6-w, 0., 1.)+n1(x*.31+9.)*clamp(1.6-w*.31, 0., 1.)+.6*n1(x*.09+3.)*clamp(1.6-w*.09, 0., 1.); }
float box(vec3 d, vec3 c, vec3 u, vec3 v, vec2 h, float s) { float z = dot(d, c); if (z < .03) return 0.; vec2 p = abs(vec2(dot(d, u), dot(d, v))/z), q = 1.-smoothstep(h-s, h+s, p); return q.x*q.y; }
float sweep() { if (uSweep.w < .5) return 0.; vec2 q = gl_FragCoord.xy-uSweep.xy; float a = atan(q.x, q.y); if (a < 0.) a += 6.2831853; return step(a, uSweep.z); }
vec3 env(vec3 d, float r, vec3 fl, float fill) { d = uEnv*d; float s = .035+r*.55, az = atan(d.y, d.x), rim = smoothstep(.12, .55, length(d.xy));
  vec3 c = mix(fl*.16+.03, vec3(.17, .18, .20), smoothstep(-.75, .45, d.y)); c *= mix(1., .25+1.25*smoothstep(-.35-r*2., .35+r*2., sin(az*3.+.9)+.35*sin(az*5.-.4)), rim); c += fill*vec3(.72, .70, .675)*pow(max(0., dot(d, vec3(-.06, .30, .952))), 5.)*(.62+.38*smoothstep(-.35, .45, d.y+d.x*.25)); c *= 1.-.45*smoothstep(.05+r*.5, 0., length(d.xy-vec2(.02, -.05))-.05);
  c += vec3(1., .985, .96)*3.1*box(d, vec3(-.2425, .5335, .8103), vec3(.9578, 0., .2867), vec3(-.1529, -.8456, .5112), vec2(.52, .20), s);
  c += vec3(.90, .96, 1.)*2.5*box(d, vec3(-.8575, .0490, .5121), vec3(.5127, 0., .8586), vec3(-.0421, -.9988, .0251), vec2(.13, .85), s);
  c += vec3(1., .90, .78)*2.0*box(d, vec3(.7809, -.2603, .5678), vec3(.5881, 0., -.8088), vec3(-.2105, -.9655, -.1531), vec2(.16, .42), s);
  c += vec3(1.)*5.5*box(d, vec3(.3714, .6500, .6630), vec3(.8724, 0., -.4887), vec3(.3176, -.7599, .5670), vec2(.05, .05), s*.6)/(1.+r*9.);
  return c; }
vec3 soft(vec3 n, vec3 fl) { return mix(fl*.42+.05, vec3(.34, .355, .38), smoothstep(-.9, .9, n.y))+vec3(1., .98, .95)*1.25*max(0., dot(n, uSun)+.12)/1.12+vec3(.85, .93, 1.)*.25*max(0., dot(n, vec3(-.85, .05, .5))); }
// walks through the picture of the heights: what stands in the way of a ray, and its colour
vec4 trace(vec3 p, vec3 r, float j) { vec3 acc = vec3(0.); float left = 1., t = .10*(1.+j);
  for (int i = 0; i < STEPS; i++) { vec3 q = p+r*t; if (q.z > 4.9) break; vec2 w = q.xy/35.+.5; vec4 h = textureLod(uMapM, w, clamp(log2(t*MAPK), 0., 7.)); float a = left*smoothstep(-.03, .08+.22*t, h.a-q.z); acc += h.rgb*a*(r.z > 0. ? .26 : 1.); left -= a; if (left < .03) break; t *= GROW; }
  if (r.z < 0.) { acc += vec3(.05, .035, .02)*left; left *= .15; } return vec4(acc, left); }
float ao(vec3 p) { float a = 1.; vec2 w = p.xy/35.+.5; for (int i = 0; i < 3; i++) { float l = float(i)*1.3+1.6, s = exp2(l)/MAPK; a *= 1.-.42*clamp((textureLod(uMapM, w, l).a-p.z)/s, 0., 1.3); } return a; }
float shade(vec3 p) { float l = 1., t = .12; for (int i = 0; i < 9; i++) { vec3 q = p+uSun*t; vec4 h = textureLod(uMapD, q.xy/35.+.5, clamp(log2(t*MAPK*.30), 0., 5.)); float d = h.a-q.z; l *= 1.-.55*smoothstep(-.06, .08, d)*(1.-smoothstep(.34, .5, d)); t += .17; } return max(l, .22); }
vec3 tone(vec3 c) { c *= uGain; float p = max(c.r, max(c.g, c.b)); if (p > .76) { float d = .24, n = 1.-d*d/(p+d-.76); c *= n/p; c = mix(vec3(n), c, 1./(.16*(p-n)+1.)); } return pow(clamp(c, 0., 1.), vec3(1./2.2)); }
void main() {
  float sw = sweep(); if (uSide > .5) { if (uSide < 1.5 ? sw < .5 : sw > .5) discard; }
  vec3 N = normalize(vN), V = normalize(uEye-vP); if (uTop < .5 && dot(N, V) < 0. && uPat != 20.) N = -N;
  vec3 col = mix(uCol, uCol2, sw), fl = mix(uFloor, uFloor2, sw), A = vec3(0.); float ro = uRough, si = 0., metal = uMetal, coat = uCoat, dark = 1.; int pat = int(uPat+.5);
  if (pat == 1) { float r = length(vL.xy); A = normalize(vR+1e-5); si = uPP.x; N = normalize(N+A*grain(r*uPP.y)*uPP.z); } // turned in circles
  else if (pat == 2) { vec2 d = vec2(cos(uPP.x), sin(uPP.x)); float x = dot(vP.xy, d)/uPP.y, f = fract(x)-.5; A = vec3(d, 0.); vec2 o = vec2(vP.x*d.x+vP.y*d.y, -vP.x*d.y+vP.y*d.x); N = normalize(N+A*(f*uPP.z+grain(o.y*26.+abs(f)*abs(f)*40.)*.05)); si = .05; dark = 1.-.25*smoothstep(.44, .5, abs(f)); } // stripes of a bridge
  else if (pat == 3) { float s = uPP.y; vec2 q = vP.xy/s, c = vec2(0.); float best = -1.; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = floor(q)+vec2(i, j), o = g+.5+vec2(mod(g.y, 2.)*.5, 0.); float d = length(q-o), k = g.y*3.+g.x*.37+40.; if (d < .78 && k > best) { best = k; c = q-o; } } float r = length(c); A = vec3(c/(r+1e-4), 0.); si = uPP.x; N = normalize(N+A*(.03+grain(r*13.+best)*.07)); dark = 1.-.22*smoothstep(.62, .78, r); } // small overlapping circles
  else if (pat == 4) { vec2 d = vec2(cos(uPP.x), sin(uPP.x)); A = vec3(d, 0.); si = uPP.w; N = normalize(N+A*grain(dot(vL.xy, d)*uPP.y)*uPP.z); } // straight
  else if (pat == 5) { float a = atan(vP.y, vP.x); A = normalize(vec3(-vP.y, vP.x, 0.)); si = uPP.x; N = normalize(N+A*(grain(a*uPP.y)*uPP.z)); } // rays of a dial
  else if (pat == 7) { vec2 q = vL.xy*vec2(1., 1.)*1.5; float a = vn(q*1.9)+.5*vn(q*4.3+7.)+.25*vn(q*9.1), b = vn(q*1.9+vec2(.13, 0.))+.5*vn(q*4.3+7.+vec2(.28, 0.))+.25*vn(q*9.1+vec2(.6, 0.)), c = vn(q*1.9+vec2(0., .13))+.5*vn(q*4.3+7.+vec2(0., .28))+.25*vn(q*9.1+vec2(0., .6)); N = normalize(N+uPP.x*vec3(a-b, a-c, 0.)); col *= .80+.28*a; } // leather
  else if (pat == 9) { float s = abs(vL.x*cos(uPP.x)-vL.y*sin(uPP.x)); if (s < uPP.y && vN.z > .5) { dark = .12; } A = normalize(vR+1e-5); si = .03; } // screw
  else if (pat == 11) { vec4 m = texture2D(uTex, vP.xy*vec2(-1., 1.)/35.+.5); vec2 e = vec2(1./1024., 0.), w = vP.xy*vec2(-1., 1.)/35.+.5; float a = texture2D(uTex, w+e.xy).r-texture2D(uTex, w-e.xy).r, b = texture2D(uTex, w+e.yx).r-texture2D(uTex, w-e.yx).r; A = vec3(1., 0., 0.); si = .10; N = normalize(N+A*grain(vP.x*30.)*.10+vec3(-a, b, 0.)*.9); dark = 1.-.72*m.r; } // the back, with the engraving
  vec3 Nw = uRot*N, print = vec3(0.); float ink = 0.;
  if (pat == 5 || pat == 6) { vec4 m = texture2D(uTex, vP.xy/35.+.5); ink = m.a; print = pow(m.rgb/max(m.a, .01), vec3(2.2)); }
  if (uTop > .5) { vec3 c = metal > .5 ? col*(.42*dark) : col*.3; if (ink > 0.) c = mix(c, print*.3, ink); gl_FragColor = vec4(c*(.35+.65*abs(N.z)), vP.z); return; }
  float j = uSeed.w > .5 ? H(gl_FragCoord.xy*.37+uSeed.xy) : .5, j2 = uSeed.w > .5 ? H(gl_FragCoord.yx*.51+uSeed.yx+3.) : .5; float lid = 1.-.62*uLid*uOcc;
  if (pat == 20) { // the glass: nothing but what it mirrors
    vec3 R = uRot*reflect(-V, N); float f = .035+.9*pow(1.-clamp(abs(dot(N, V)), 0., 1.), 5.); vec3 c = env(R, .0, fl, .05)*f; float a = clamp(max(c.r, max(c.g, c.b))*.6, 0., 1.); gl_FragColor = vec4(pow(clamp(c*uGain, 0., 1.), vec3(1./2.2))*uOut, a*uOut); return; }
  vec3 o = vec3(0.); vec3 R0 = reflect(-V, N); vec4 tr = vec4(0., 0., 0., 1.);
  if (uOcc > .05) { tr = trace(vP+N*.02, normalize(R0+ro*.5*(vec3(j, j2, j*j2)-.5)), j); tr = vec4(tr.rgb*uOcc, mix(1., tr.a, uOcc)); }
  float nv = clamp(dot(N, V), 0., 1.), fr = pow(1.-nv, 5.);
  if (metal > .5) { vec3 e = vec3(0.); 
    for (int i = 0; i < AN; i++) { float k = (float(i)+j)/float(AN)*2.-1.; k = k*(.35+.65*k*k); vec3 n = normalize(N+A*(k*si)); vec3 r = reflect(-V, n); if (uSeed.w > .5) r = normalize(r+ro*.8*(vec3(H(gl_FragCoord.xy+uSeed.xy+float(i)), H(gl_FragCoord.yx+uSeed.yx+float(i)*3.), j2)-.5)); e += env(uRot*r, ro, fl, 1.); }
    e /= float(AN); vec3 f = col+(1.-col)*fr*.6; o = f*(e*tr.a*lid+tr.rgb*1.25*lid)*dark;
    if (coat > 0.) { vec3 q = env(uRot*reflect(-V, normalize(vN)), .02, fl, .1); o = o*.94+q*(.04+.5*fr)*coat; } }
  else { vec3 al = mix(col, print, ink); float a = uOcc > .05 ? ao(vP+N*.03) : 1.; o = al*soft(Nw, fl)*a*lid*dark; vec3 q = env(uRot*R0, ro, fl, .25); o += q*(.04+.5*fr)*coat*tr.a*lid+tr.rgb*.05;
    if (uGlow > 0.) { vec3 q2 = env(uRot*refract(-V, N, .58), .3, fl, 1.); o += col*(q2.g*.55+.22+.6*pow(nv, 2.))*uGlow*lid; } }
  if (pat == 5 || pat == 6) { if (ink > 0. && metal > .5) { vec3 p2 = print*soft(Nw, fl)+env(uRot*R0, .25, fl, .3)*.03; o = mix(o, p2, ink); } float r = length(vP.xy), sh = shade(vP); o *= mix(.38, 1., smoothstep(17.05, 15.6, r+vP.y*.035))*sh; }
  else if (pat == 12) { o *= 1.; }
  gl_FragColor = vec4(tone(o)*uOut, uOut); }`;

// ---------- the five watches: one for an instant, a minute, an hour, a day and a month
export const IDS = ['lahda', 'dqiqa', 'saa', 'nhar', 'chhar'];
export const LOOK = {
  lahda: { bg: '#0a6a4c', ink: '#ff9d6c', dial: '#075a3c', strap: '#8a4118', metal: '#dfe2e6', hand: '#ffb48a' },
  dqiqa: { bg: '#f0743a', ink: '#12291f', dial: '#f2a27c', strap: '#16231c', metal: '#e2e4e6', hand: '#16244a' },
  saa: { bg: '#f1e3c8', ink: '#c5341c', dial: '#fbf5e6', strap: '#1c2c52', metal: '#e6e6e4', hand: '#1f3f9c' },
  nhar: { bg: '#20469b', ink: '#ffcd3a', dial: '#f6c94a', strap: '#c98b3c', metal: '#e0e3e8', hand: '#fff4dc' },
  chhar: { bg: '#f3aaa4', ink: '#5d1130', dial: '#13204a', strap: '#6a1730', metal: '#f2b795', hand: '#ffe2cf' } };
const WIN = disc(BAL, 4.35), WIDE = join(1.2, disc(BAL, 4.45), disc(E, 3.3), disc(F, 4.25));

export async function makeWatch(canvas, { still = false, weak = false, film = false, map = 1024, tex = 2048, fonts = true } = {}) {
  const Rr = new T.WebGLRenderer({ canvas, alpha: true, antialias: !still, powerPreference: 'high-performance', preserveDrawingBuffer: still }); Rr.outputColorSpace = T.LinearSRGBColorSpace; Rr.setClearColor(0, 0); Rr.toneMapping = T.NoToneMapping; Rr.autoClear = false;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(24, 1, 1, 4000), w = new T.Group(), mv = new T.Group(), lid = new T.Group(); scene.add(w); w.add(mv, lid); scene.matrixWorldAutoUpdate = true;
  const rt = () => new T.WebGLRenderTarget(map, map, { type: T.HalfFloatType, format: T.RGBAFormat, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, depthBuffer: true }), tM = rt(), tD = rt();
  const none = new T.DataTexture(new Uint8Array(4), 1, 1); none.needsUpdate = true;
  const top = new T.OrthographicCamera(-17.5, 17.5, 17.5, -17.5, 1, 60); top.position.set(0, 0, 40); w.add(top);
  const g = k => ({ value: k }), U = { uInv: g(new T.Matrix4()), uRot: g(new T.Matrix3()), uEnv: g(new T.Matrix3()), uEye: g(V3()), uFloor: g(lin('#0a6a4c')), uFloor2: g(lin('#0a6a4c')), uSun: g(V3(-.42, .62, .76).normalize()), uTop: g(0), uMapM: g(tM.texture), uMapD: g(tD.texture), uLid: g(1), uSweep: g(new T.Vector4(0, 0, 0, 0)), uSeed: g(new T.Vector4(0, 0, 0, film ? 1 : 0)), uHair: g(0), uGain: g(1.12), uTex2: g(null) };
  const mats = [], STEPS = film ? 9 : weak ? 3 : 5, AN = film ? 4 : weak ? 2 : 3;
  const mat = (col, o = {}) => { const m = new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: o.both ? T.DoubleSide : T.FrontSide, transparent: !!o.glass, depthWrite: !o.glass, defines: { STEPS, AN, GROW: film ? '1.5' : weak ? '2.6' : '1.95', MAPK: (map/35).toFixed(2), ...(o.hair ? { HAIR: 1 } : {}), ...(o.strap ? { STRAP: 1 } : {}) },
      uniforms: { ...U, uCol: g(lin(col)), uCol2: g(lin(col)), uRough: g(o.r ?? .08), uPat: g(o.p ?? 0), uPP: g(new T.Vector4(...(o.pp || [0, 0, 0, 0]))), uMetal: g(o.m ?? 1), uCoat: g(o.coat ?? 0), uSide: g(0), uOcc: g(o.occ ?? 1), uGlow: g(o.glow ?? 0), uTex: g(o.tex || null), uOut: g(1), uBend: g(V3(1, .04, 0)) } });
    if (o.glass) { m.blending = T.CustomBlending; m.blendSrc = T.OneFactor; m.blendDst = T.OneMinusSrcAlphaFactor; } mats.push(m); return m; };
  // what lies on top is drawn first, the rest is hidden and costs nothing
  const put = (bag, m, parent, layer = 0) => { const x = new T.Mesh(bag.geo ? bag.geo() : bag, m); x.frustumCulled = false; if (layer) x.layers.enable(layer); parent.add(x); if (layer === 1) { x.geometry.computeBoundingBox(); x.renderOrder = 20-x.geometry.boundingBox.max.z; } return x; }, grp = (p, parent = mv, z = 0) => { const q = new T.Group(); q.position.set(p[0], p[1], z); parent.add(q); return q; };
  const BRASS = '#f0c36a', GOLD = '#f6cf86', STEEL = '#d5d7da', ROSE = '#f3ad84', BLUE = '#2c56c8', RUBY = '#c40a24';
  const mt = { brassC: mat(BRASS, { p: 1, pp: [.20, 15, .13, 0], r: .10 }), brass: mat(GOLD, { r: .07 }), steel: mat(STEEL, { r: .05 }), floor: mat('#50555f', { p: 1, pp: [.14, 9, .07, 0], r: .2 }), lever: mat('#e4e6ea', { p: 4, pp: [0, 22, .10, .14], r: .10, occ: .5 }), steelG: mat(STEEL, { p: 4, pp: [0, 26, .12, .12], r: .10 }), plate: mat('#6d737e', { p: 3, pp: [.20, .72], r: .12 }), bridge: mat('#dd8a5c', { p: 2, pp: [.62, 1.55, .17, 0], r: .10 }), blue: mat(BLUE, { p: 9, pp: [.6, .075], r: .05 }), ruby: mat(RUBY, { m: 0, coat: 1, glow: .55, r: .02 }), hair: mat('#3f6be0', { hair: 1, both: 1, r: .12 }), bal: mat('#f4c56e', { p: 1, pp: [.10, 20, .07, 0], r: .06 }), spring: mat('#c9ced6', { r: .10 }), ratchet: mat(STEEL, { p: 5, pp: [.16, 40, .12, 0], r: .09 }) };
  mt.ratchet.uniforms.uPat.value = 1;

  // ---------- movement
  const W1 = 1;
  { const sink = [less((x, y) => hypot(x, y)-16.2, disc(B, 7.25), disc(BAL, 4.5), disc(F, 4.75), join(.6, disc(E, 3.0), disc(P, 1.9), cap(P, BAL, 1.5)), disc(C, 2.2))][0];
    put(plate(circle(17.1, 160), [], -1.6, -.75, .05), mt.floor, mv, W1); put(cutout(sink, [-17, -17, 17, 17], -.8, 0, .1, .16, { seg: 3 }), mt.plate, mv, W1); }
  const pinion = (z, m, h0, h1, mm = mt.steel, parent) => put(plate(teeth(z, m, { add: .85, ded: 1.25, fat: .2 }), [], h0, h1, .03, { seg: 1 }), mm, parent, W1);
  const shaft = (r, h0, h1, parent, mm = mt.steel) => put(lathe([[r, h0], [r, h1-r*.5], [r*.6, h1-.02], [0, h1]], 32), mm, parent, W1);
  const wheel = (z, m, h, t, n, hub, rim, parent, o = {}) => { const r = z*m/2; put(plate(teeth(z, m), arms(n, hub, r-rim, o.w || .62, o), h, h+t, .045, { seg: 2 }), o.mat || mt.brassC, parent, W1); put(lathe([[hub*.72, h+t-.01], [hub*.72, h+t+.09], [hub*.6, h+t+.16], [0, h+t+.16]], 48), mt.brass, parent, W1); };
  const gB = grp(B), gC = grp(C), gT = grp(TH), gF = grp(F), gE = grp(E), gP = grp(P), gBal = grp(BAL);
  { const r = TEETH.barrel*MOD.b/2; // the barrel: teeth outside, the long spring inside, a lid with windows
    put(plate(teeth(TEETH.barrel, MOD.b), [circle(r-.62, 120)], .55, .95, .05), mt.brassC, gB, W1); put(lathe([[r-.45, .15], [r-.45, 1.28], [r-.52, 1.36], [r-.78, 1.36], [r-.85, 1.28], [r-.85, .15]], 128), mt.brass, gB, W1); put(plate(circle(r-.5, 96), [], .1, .2, .02), mt.brassC, gB, W1);
    put(plate(circle(r-.82, 128), arms(3, 2.35, r-1.5, 1.25, { curve: .5, round: .7 }), 1.16, 1.3, .05), mt.bridge, gB, W1);
    const s = new Bag(), N = 1100, turns = 9.5, rr = f => mix(1.15, r-.98, Math.pow(f, .86)), q = (f, o, z) => { const a = f*turns*TAU, d = rr(f)+o; return [d*cos(a), d*sin(a), z]; }, nn = (f, k) => { const a = f*turns*TAU; return [k*cos(a), k*sin(a), 0]; };
    for (let i = 0; i < N; i++) { const a = i/N, b = (i+1)/N, h = .065, z0 = .28, z1 = 1.06, up = [0, 0, 1]; s.quad(q(a, h, z1), q(b, h, z1), q(b, -h, z1), q(a, -h, z1), up, up, up, up); s.quad(q(a, h, z0), q(b, h, z0), q(b, h, z1), q(a, h, z1), nn(a, 1), nn(b, 1), nn(b, 1), nn(a, 1)); s.quad(q(b, -h, z0), q(a, -h, z0), q(a, -h, z1), q(b, -h, z1), nn(b, -1), nn(a, -1), nn(a, -1), nn(b, -1)); } put(s, mt.spring, gB, W1); shaft(1.1, .2, 1.5, gB); }
  const gR = grp(B, mv); put(plate(teeth(44, .145, { add: .9, fat: .2 }), arms(4, 1.5, 2.45, .7, { round: .3 }), 1.62, 1.86, .06, { seg: 3 }), mt.ratchet, gR, W1); put(lathe([[1.15, 1.8], [1.15, 2.0], [1.0, 2.1], [0, 2.14]], 48), mt.blue, gR, W1);
  const KW = [B[0]+5.05*cos(.30), B[1]+5.05*sin(.30)], gK = grp(KW); put(plate(teeth(26, .145, { add: .9, fat: .2 }), [circle(.62, 32)], 1.62, 1.86, .06, { seg: 3 }), mt.ratchet, gK, W1); put(lathe([[.85, 1.8], [.85, 1.96], [.72, 2.05], [0, 2.08]], 40), mt.blue, gK, W1); // the wheel that the crown turns
  wheel(TEETH.centre, MOD.c, 1.5, .22, 5, 1.35, .95, gC); pinion(TEETH.centreP, MOD.b, .3, 1.42, mt.steel, gC); shaft(.42, 0, 4.4, gC);
  wheel(TEETH.third, MOD.t, 2.25, .2, 5, 1.05, .8, gT, { w: .5 }); pinion(TEETH.thirdP, MOD.c, 1.35, 2.2, mt.steel, gT); shaft(.26, 0, 3.0, gT);
  wheel(TEETH.fourth, MOD.f, 1.05, .18, 4, .9, .68, gF, { w: .46 }); pinion(TEETH.fourthP, MOD.t, 1.25, 2.55, mt.steel, gF); shaft(.22, 0, 4.4, gF);
  put(plate(clubs(), arms(5, .62, 1.52, .26, { round: .2 }), 1.55, 1.75, .03, { seg: 2, soft: .9 }), mt.steelG, gE, W1); pinion(TEETH.escapeP, MOD.f, .95, 1.5, mt.steel, gE); put(lathe([[.5, 1.7], [.5, 1.84], [.4, 1.9], [0, 1.9]], 40), mt.brass, gE, W1); shaft(.13, 0, 2.95, gE);
  { const Lf = 3.6, e = [-3.002, 0], on = (a, r) => [e[0]+r*cos(a), e[1]+r*sin(a)], A = 30*PI/180; // the anchor, seen from its own axis: the balance lies to the right
    const seat = s => cap(on(s*A, ESC.r+.36), on(s*A, ESC.r+1.12), .27), body = less(join(.16, disc([0, 0], .52), cap([0, 0], on(A, ESC.r+.95), .25, .2), cap([0, 0], on(-A, ESC.r+.95), .25, .2), seat(1), seat(-1), cap([0, 0], [Lf-.5, 0], .21, .17), cap([Lf-.5, 0], [Lf+.12, .32], .2, .12), cap([Lf-.5, 0], [Lf+.12, -.32], .2, .12)), cap([Lf-.3, 0], [Lf+.6, 0], .15));
    put(cutout(body, [-1.9, -2.1, 4.2, 2.1], 1.5, 1.74, .045, .035, { seg: 3 }), mt.lever, gP, W1); shaft(.14, 0, 2.2, gP); put(lathe([[.3, 1.7], [.3, 1.8], [0, 1.82]], 32), mt.brass, gP, W1);
    for (const s of [-1, 1]) { const hw = 2.6*PI/180*ESC.r, a = s*A, rot = (r, t) => { const c = cos(a+.0), q = sin(a+.0), tilt = t*.0; return [e[0]+(r)*c-(t)*q, e[1]+(r)*q+(t)*c]; }; // the stone: a slanted end, deeper on the side where the tooth leaves
      put(plate([rot(ESC.r+.088, -hw), rot(ESC.r-.088, hw), rot(ESC.r+1.0, hw+.10), rot(ESC.r+1.0, -hw+.10)], [], 1.46, 1.80, .025, { seg: 2, under: true }), mt.ruby, gP, W1); } }
  { const pin = .75; // the balance: a heavy rim with gold screws, a small roller with a ruby pin
    put(plate(circle(3.9, 180), arms(3, .95, 3.3, .58, { round: .5 }), 2.55, 2.95, .07, { seg: 3, under: true }), mt.bal, gBal, W1); put(lathe([[.75, 2.9], [.75, 3.08], [.62, 3.16], [0, 3.16]], 48), mt.brass, gBal, W1);
    const sc = new Bag(); for (let i = 0; i < 16; i++) { const a = (i+.5)/16*TAU, s = lathe([[.2, 0], [.2, .2], [.15, .25], [0, .25]], 20).map((x, y, z) => [z+3.86, x, y], (x, y, z) => [z, x, y]).map((x, y, z) => [x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z+2.75], (x, y, z) => [x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z]); sc.add(s); } put(sc, mt.brass, gBal, W1);
    put(lathe([[1.08, 1.95], [1.08, 2.12], [1.0, 2.18], [0, 2.18]], 64), mt.steel, gBal, W1); put(plate(circle(.115, 20, pin, 0), [], 1.42, 2.0, .03, { under: true }), mt.ruby, gBal, W1); shaft(.16, .6, 4.0, gBal);
    const s = new Bag(), N = 900, turns = 10.5, h = .022, z0 = 3.26, z1 = 3.52, q = (f, o, z) => { const a = f*turns*TAU, r = mix(.72, 2.75, f)+o; return [r*cos(a), r*sin(a), z]; }, nn = (f, k) => { const a = f*turns*TAU; return [k*cos(a), k*sin(a), 0]; }, up = [0, 0, 1];
    for (let i = 0; i < N; i++) { const a = i/N, b = (i+1)/N, t = s.u.length; s.quad(q(a, h, z1), q(b, h, z1), q(b, -h, z1), q(a, -h, z1), up, up, up, up); s.quad(q(a, h, z0), q(b, h, z0), q(b, h, z1), q(a, h, z1), nn(a, 1), nn(b, 1), nn(b, 1), nn(a, 1)); s.quad(q(b, -h, z0), q(a, -h, z0), q(a, -h, z1), q(b, -h, z1), nn(b, -1), nn(a, -1), nn(a, -1), nn(b, -1)); const f = [a, b, b, a, b, a, a, b, b, a, b, a, b, a, a, b, a, b]; for (let k = 0; k < 18; k++) s.u[t+k*2] = f[k]; }
    const G = grp(BAL); put(s, mt.hair, G, W1); gBal.hair = G; }
  // bridges, with polished edges, blue screws and rubies
  const jewel = (p, z, r = .42, parent = mv) => { const q = grp(p, parent, z); put(lathe([[r+.24, -.02], [r+.24, .05], [r+.17, .09], [r+.05, .05], [r, -.05]], 48), mt.brass, q, W1); put(lathe([[r+.02, -.04], [r-.06, .04], [r*.62, .0], [r*.34, -.07], [r*.3, -.2]], 40), mt.ruby, q, W1); }, screw = (p, z, r = .62) => { const q = grp(p, mv, z); put(lathe([[r, -.1], [r, .12], [r-.08, .2], [0, .2]], 48), mt.blue, q, W1); q.children[0].rotation.z = (p[0]*7.3+p[1]*3.1)%3; };
  const bridge = (f, z0, z1, h = .1) => put(cutout(f, [-17, -17, 17, 17], z0, z1, .11, h, { seg: 3 }), mt.bridge, mv, W1), edge = (x, y) => hypot(x, y)-16.1, inEdge = f => (x, y) => max(f(x, y), edge(x, y));
  const Bo = [B[0], B[1]], tail = [B[0]-8.1, B[1]+1.2], tail2 = [11.6, 9.6], t3 = [13.2, -5.6], t4 = [6.2, -13.4];
  bridge(inEdge(less(join(1.1, cap(tail, Bo, 1.35, 1.0), cap(Bo, KW, 1.05), cap(KW, tail2, 1.25, 1.7), cap(Bo, C, 1.0, 1.25)), disc(Bo, .0))), 2.2, 2.62); // barrel and centre
  bridge(inEdge(join(1.0, cap(t3, TH, 1.55, .95), cap(TH, F, .9, .95), cap(F, E, .9, .82), cap(F, t4, .8, 1.5))), 2.62, 3.05);
  bridge(inEdge(join(.5, cap([-14.2, .6], BAL, 1.6, .9), disc(BAL, 1.05))), 3.75, 4.2);
  { const b = [P[0]+2.5*cos(AXIS+1.62), P[1]+2.5*sin(AXIS+1.62)]; put(cutout(cap(P, b, .40, .58), [-14, -14, 0, 0], 1.98, 2.24, .06, .07, { seg: 3 }), mt.bridge, mv, W1); jewel(P, 2.24, .2); screw(b, 2.18, .36); }
  jewel(C, 2.62, .55); jewel(TH, 3.05, .4); jewel(F, 3.05, .36); jewel(E, 3.05, .3); jewel(BAL, 4.2, .42); jewel(Bo, 2.62, .5); screw(tail, 2.56, .75); screw(tail2, 2.56, .75); screw(t3, 2.99, .75); screw(t4, 2.99, .7); screw([-14, .9], 4.12, .66); screw([10.9, -11.2], .0, .6); screw([-3.4, 14.6], .0, .55);
  if (!still || film) {} 

  // ---------- case, glass, crown, strap
  const cs = { pol: mat('#dfe2e6', { r: .045, occ: 0 }), bru: mat('#dfe2e6', { p: 4, pp: [PI/2, 9, .10, .10], r: .10, occ: 0 }), reh: mat('#c9ccd0', { p: 1, pp: [.05, 12, .05, 0], r: .12, occ: 0 }), glass: mat('#ffffff', { p: 20, glass: 1, occ: 0 }), back: mat('#dfe2e6', { p: 11, r: .10, occ: 0 }), strap: mat('#8a4118', { p: 7, pp: [.55, 0, 0, 0], m: 0, r: .34, coat: .35, strap: 1, occ: 0 }), stitch: mat('#f3dcb8', { m: 0, r: .5, coat: .15, strap: 1, occ: 0 }) };
  const box = new T.Group(); w.add(box);
  put(lathe([[17.3, 6.4], [17.75, 7.35], [18.0, 7.5], [18.5, 7.3], [19.6, 6.1], [20, 5.5], [20.05, 5.1]].reverse(), 200), cs.pol, lid); // bezel
  put(lathe([[16.35, -.2], [16.75, 4.9], [17.0, 5.1], [17.3, 6.45]].reverse().map(a => a), 160).map((x, y, z) => [x, y, z], (x, y, z) => [x, y, z]), Object.assign(cs.reh, { side: T.DoubleSide }), box);
  put(lathe([[17.1, 5.12], [20.05, 5.12], [20.2, 5.0], [20.25, 4.7], [20.25, -1.2], [20.05, -1.6], [18.6, -2.9], [18.3, -3.0]].reverse(), 200), cs.bru, box); put(lathe([[18.3, -3.0], [17.6, -3.35], [0, -3.35]].reverse(), 160), cs.back, box);
  put(lathe([[17.5, 7.3], [17.45, 7.7], [17.2, 7.95], [14, 8.35], [9, 8.66], [4, 8.8], [0, 8.82]], 120), cs.glass, lid).renderOrder = 9;
  { const s = []; for (const [y, z] of [[16.9, 3.6], [18, 4.35], [20, 4.0], [22, 2.7], [23.7, .7], [24.5, -1.4], [24.3, -2.4], [23.4, -2.8], [22, -2.3], [20, -1.3], [18, -.9], [16.9, -.5]]) s.push([y, z]); // lugs: the side of the watch, cut out of thick metal
    const cr = new T.CatmullRomCurve3(s.map(p => V3(p[0], p[1], 0)), true, 'catmullrom', .5).getPoints(64).slice(0, -1).map(p => [p.x, p.y]), b = plate(cr, [], 0, 2.75, .55, { seg: 3, under: true }), L = new Bag();
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) { const c = new Bag().add(b); c.map((x, y, z) => [sx*(10.35+z), sy*x, y], (x, y, z) => [sx*z, sy*x, y]); if (sx*sy < 0) { for (let i = 0; i < c.p.length; i += 9) for (const k of ['p', 'n']) for (let j = 0; j < 3; j++) { const t = c[k][i+3+j]; c[k][i+3+j] = c[k][i+6+j]; c[k][i+6+j] = t; } } L.add(c); } put(L, cs.pol, box); }
  { const q = []; for (let i = 0; i < 36; i++) for (const [a, h] of [[-.5, -.16], [-.2, .1], [.2, .1]]) { const t = (i+a)/36*TAU; q.push([(3.1+h)*cos(t), (3.1+h)*sin(t)]); } const k = plate(q, [], 0, 3.1, .3, { seg: 3 }).map((x, y, z) => [21.1+z, x, y+1.8], (x, y, z) => [z, x, y]); put(k, cs.pol, box); put(lathe([[1.6, 0], [1.6, 1.4]], 40).map((x, y, z) => [20+z, x, y+1.8], (x, y, z) => [z, x, y]), cs.pol, box); }
  const straps = [0, 1].map(k => { const q = new T.Group(), Ls = k ? 92 : 74, n = 110, prof = []; q.position.set(0, (k ? -1 : 1)*19.5, 1.3); if (k) q.rotation.z = PI; box.add(q); // leather: thick beside the case, flat further on
    const X = 34, wd = s => mix(9.95, 8.6, smooth(0, 60, s)), th = s => mix(1.9, 1.05, smooth(2, 30, s)), pt = (i, s) => { const a = i/X*2-1, hw = wd(s), e = 1-Math.pow(abs(a), 10), x = a*hw, pad = .55*smooth(1, .55, abs(a)), z = (th(s)*.55+pad*th(s)*.6)*Math.pow(max(0, e), .35)-.1*smooth(.80, .84, abs(a))*smooth(.90, .86, abs(a))*1.2; return [x, s, z]; };
    const b = new Bag(), sub = (a, c) => [a[0]-c[0], a[1]-c[1], a[2]-c[2]], nor = (i, s) => { const e = .02, p = sub(pt(min(X, i+e), s), pt(max(0, i-e), s)), t = sub(pt(i, s+.1), pt(i, s-.1)), v = [p[1]*t[2]-p[2]*t[1], p[2]*t[0]-p[0]*t[2], p[0]*t[1]-p[1]*t[0]], l = hypot(...v) || 1; return i === 0 ? [-1, 0, .1] : i === X ? [1, 0, .1] : v.map(x => x/l); };
    for (let j = 0; j < n; j++) { const s0 = j/n*Ls, s1 = (j+1)/n*Ls; for (let i = 0; i < X; i++) b.quad(pt(i, s0), pt(i+1, s0), pt(i+1, s1), pt(i, s1), nor(i, s0), nor(i+1, s0), nor(i+1, s1), nor(i, s1)); b.quad([wd(s0), s0, -1], [-wd(s0), s0, -1], [-wd(s1), s1, -1], [wd(s1), s1, -1], ...Array(4).fill([0, 0, -1])); for (const e of [-1, 1]) { const q = [[e*wd(s0), s0, -1], [e*wd(s1), s1, -1], [e*wd(s1), s1, .02], [e*wd(s0), s0, .02]]; if (e < 0) q.reverse(); b.quad(...q, ...Array(4).fill([e, 0, 0])); } }
    put(b, cs.strap, q); const st = new Bag(); for (let s = 2.2; s < Ls-4; s += 2.15) for (const e of [-1, 1]) { const x = e*wd(s)*.85, r = .17, L = 1.35; for (let k = 0; k < 8; k++) { const a = k/8*PI, c = (k+1)/8*PI, z = th(s)*.60+.04, p = (t, y, f) => [x+r*f*cos(t), y, z+r*f*sin(t)], m = t => [cos(t), 0, sin(t)]; for (const [y0, y1, f0, f1] of [[s, s+.18, .2, 1], [s+.18, s+L-.18, 1, 1], [s+L-.18, s+L, 1, .2]]) st.quad(p(a, y0, f0), p(a, y1, f1), p(c, y1, f1), p(c, y0, f0), m(a), m(a), m(c), m(c)); } } put(st, cs.stitch, q); return q; });

  // ---------- dials and hands
  const canvasTex = (n, draw, srgb) => { const c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'); x.scale(n/35, -n/35); x.translate(17.5, -17.5); draw(x, c); const t = new T.CanvasTexture(c); t.premultiplyAlpha = true; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.colorSpace = T.NoColorSpace; return t; };
  const clock = (h, r) => [r*sin(h/12*TAU), r*cos(h/12*TAU)];
  const txt = (x, s, px, py, size, font = 'Goblin', rot = 0) => { x.save(); x.translate(px, py); x.rotate(-rot); x.scale(.01, -.01); const wt = /^\d+ /.exec(font); x.font = `${wt ? wt[0] : ''}${size*100}px ${font.slice(wt ? wt[0].length : 0)}`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; const m = x.measureText(s); x.fillText(s, 0, (m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2); x.restore(); };
  const ticks = (x, n, r0, r1, w, c = [0, 0], skip = () => false) => { x.lineWidth = w; for (let i = 0; i < n; i++) { if (skip(i)) continue; const a = i/n*TAU; x.beginPath(); x.moveTo(c[0]+r0*sin(a), c[1]+r0*cos(a)); x.lineTo(c[0]+r1*sin(a), c[1]+r1*cos(a)); x.stroke(); } };
  const PRINT = {
    lahda(x) { x.fillStyle = x.strokeStyle = '#ffd9bf'; ticks(x, 60, 15.3, 16.3, .11); ticks(x, 12, 15.1, 16.3, .26); ticks(x, 300, 15.9, 16.3, .05); txt(x, 'DQIQA', 2.6, 6.1, 1.35); txt(x, 'LAHDA', 2.6, 4.4, .62); },
    dqiqa(x) { x.fillStyle = x.strokeStyle = '#1d130e'; ticks(x, 60, 14.9, 16.2, .12); ticks(x, 12, 14.5, 16.2, .34); for (let i = 1; i <= 12; i++) { const a = i/12*TAU, c = [12.6*sin(a), 12.6*cos(a)]; if (WIN(...c) > 1.9) txt(x, String(i*5), ...c, 1.75); } for (const [c, n, r] of [[[0, 7.2], 12, 3.7], [F, 60, 3.3]]) { x.lineWidth = .1; x.beginPath(); x.arc(c[0], c[1], r, 0, TAU); x.stroke(); ticks(x, n, r-.55, r, n === 12 ? .2 : .07, c); if (n === 60) ticks(x, 12, r-.75, r, .16, c); } for (let i = 1; i <= 12; i++) { const a = i/12*TAU; txt(x, String(i), 2.45*sin(a), 7.2+2.45*cos(a), .86, '700 Beiruti'); } txt(x, 'DQIQA', 6.2, .9, 1.0); txt(x, 'MINUTE FIRST', 6.2, -.6, .72, '700 Beiruti'); },
    saa(x) { x.fillStyle = x.strokeStyle = '#1b2550'; ticks(x, 144, 15.4, 16.2, .07); ticks(x, 48, 15.1, 16.2, .13); ticks(x, 12, 14.4, 16.2, .36); for (let i = 1; i <= 12; i++) { const a = i/12*TAU, c = [11.9*sin(a), 11.9*cos(a)]; if (WIN(...c) > 1.9) txt(x, String(i), ...c, 2.7); } txt(x, 'DQIQA', 0, 5.6, 1.15); txt(x, 'ONE HAND IS ENOUGH', 0, 4.1, .72, '700 Beiruti'); },
    nhar(x) { const n = '#10204f'; x.save(); x.beginPath(); x.arc(0, 0, 17.4, PI, TAU); x.closePath(); x.fillStyle = n; x.fill(); x.restore(); for (let i = 0; i < 24; i++) { const a = (i-12)/24*TAU, up = i >= 6 && i <= 18; x.strokeStyle = x.fillStyle = up ? n : '#ffe9a8'; x.lineWidth = i%2 ? .16 : .34; x.beginPath(); x.moveTo(15*sin(a), 15*cos(a)); x.lineTo(16.2*sin(a), 16.2*cos(a)); x.stroke(); const s = [12.9*sin(a), 12.9*cos(a)]; if (i%2 === 0 && i%12 !== 6 && WIN(...s) > 1.3) txt(x, String(i || 24), s[0], s[1], 1.5); } x.fillStyle = n; txt(x, 'DQIQA', 0, 6.4, 1.15); x.fillStyle = '#ffe9a8'; txt(x, 'ONE TURN A DAY', 3.4, -5.2, .74, '700 Beiruti'); },
    chhar(x) { let s = 7; const r = () => (s = (s*16807)%2147483647)/2147483647; for (let i = 0; i < 1500; i++) { const a = r()*TAU, d = 17*Math.sqrt(r()), z = .018+.05*r()*r(); x.fillStyle = `rgba(${200+55*r()|0},${200+40*r()|0},255,${.25+.75*r()})`; x.beginPath(); x.arc(d*cos(a), d*sin(a), z, 0, TAU); x.fill(); } x.fillStyle = x.strokeStyle = '#ffe2cf'; ticks(x, 60, 15.6, 16.2, .09); txt(x, 'DQIQA', 6.6, .55, 1.0); txt(x, 'MOON OF TONIGHT', 6.6, -.9, .66, '700 Beiruti'); } };
  if (fonts) await Promise.all(['20px Goblin', '700 20px Beiruti'].map(f => document.fonts.load(f, 'DQIQA 0123').catch(() => {})));
  const model = {}; let MOON = null;
  const build = id => { const L = LOOK[id], G = new T.Group(), q = {}, own = (c, o) => { const m = mat(c, { occ: 0, ...o }); (G.mats ||= []).push(m); return m; }, D = 2; lid.add(G); G.visible = false;
    const face = own(L.dial, id === 'saa' ? { p: 6, m: 0, coat: 1, r: .03 } : id === 'nhar' ? { p: 6, m: 0, r: .06, coat: 1 } : id === 'chhar' ? { p: 6, m: 1, r: .2, coat: 1 } : { p: 5, pp: [.42, 150, .035, 0], r: .14, coat: .8 }); face.uniforms.uTex.value = canvasTex(tex, PRINT[id]);
    const metal = own(id === 'lahda' || id === 'chhar' ? '#ffc49c' : '#e4e6ea', { r: .04 }), dark = own(L.hand, { r: .05, m: 1 }), lume = own('#fff2d8', { m: 0, r: .4, coat: .3 }), win = id === 'lahda' ? WIDE : WIN, moon = id === 'chhar' ? disc([0, 7.4], 4.1) : null;
    const holes = less((x, y) => hypot(x, y)-17.15, win, disc([0, 0], .5), ...(moon ? [moon] : []));
    put(cutout(holes, [-17.6, -17.6, 17.6, 17.6], Z.dial-.4, Z.dial, .06, .12, { seg: 2 }), face, G);
    put(cutout(less((x, y) => win(x, y)-.34, (x, y) => win(x, y)+.02), [-16.5, -14, 7, 1], Z.dial-.2, Z.dial+.13, .09, .09, { seg: 3 }), metal, G, D); // polished frame of the window
    if (moon) put(lathe([[4.45, Z.dial-.1], [4.45, Z.dial+.1], [4.3, Z.dial+.16], [4.05, Z.dial+.02], [4.0, Z.dial-.5]], 96).move(0, 7.4), metal, G, D), put(lathe([[4.3, Z.dial-.4], [4.3, Z.dial-.5], [0, Z.dial-.52]], 64).move(0, 7.4), own('#0b1230', { m: 0, r: .5, coat: .2 }), G);
    if (id === 'lahda' || id === 'chhar') { const b = new Bag(); for (let i = 0; i < 12; i++) { const [cx, cy] = clock(i, 13.3); if (win(cx, cy) < 1.1 || (moon && i === 0)) continue; const a = -i/12*TAU, l = i%3 ? 1.55 : 2.2, hw = i === 0 ? .62 : .34; const q = plate([[-hw, -l/2], [hw, -l/2], [hw, l/2], [-hw, l/2]], [], 0, .3, .12, { seg: 1 }); b.add(q.map((x, y, z) => [x*cos(a)-y*sin(a)+cx, x*sin(a)+y*cos(a)+cy, z+Z.dial], (x, y, z) => [x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z])); } put(b, metal, G, D); }
    if (id === 'lahda') { put(cutout(less(disc(F, 3.75), disc(F, 2.95)), [-5, -13, 5, -3], Z.dial-.2, Z.dial+.1, .07, .06, { seg: 2 }), metal, G, D); const b = new Bag(); for (const a of [1.1, 2.3]) b.add(plate([[3.6, -.22], [5.2, -.3], [5.2, .3], [3.6, .22]], [], Z.dial-.3, Z.dial-.08, .03).map((x, y, z) => [x*cos(a)-y*sin(a)+F[0], x*sin(a)+y*cos(a)+F[1], z], (x, y, z) => [x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z])); put(b, metal, G, D);
      const t = new Bag(); for (let i = 0; i < 12; i++) { const a = i/12*TAU; t.add(plate([[3.05, -.06], [3.62, -.06], [3.62, .06], [3.05, .06]], [], Z.dial+.09, Z.dial+.13, .01, { seg: 1 }).map((x, y, z) => [x*cos(a)-y*sin(a)+F[0], x*sin(a)+y*cos(a)+F[1], z], (x, y, z) => [x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z])); } put(t, own('#123f30', { m: 0, r: .4 }), G, D); }
    const hand = (at, z, bags) => { const g = grp(at, G, z); for (const [b, m] of bags) put(b, m, g, D); return g; }, hub = (r, h = .45) => lathe([[r, 0], [r, h], [r-.1, h+.1], [0, h+.1]], 40);
    const leaf = (len, wd, back = 2.4) => { const q = []; for (let i = 0; i <= 22; i++) { const f = i/22; q.push([wd*(f < .55 ? mix(.5, 1, Math.sin(f/.55*PI/2)) : mix(1, .06, Math.pow((f-.55)/.45, 1.25))), f*len]); } return [...q, ...q.slice().reverse().map(p => [-p[0], p[1]]), [-wd*.45, -back], [wd*.45, -back]]; }, slim = (len, a, b, back = 3) => [[a, -back], [a*.8, 0], [b, len], [-b, len], [-a*.8, 0], [-a, -back]];
    if (id === 'lahda') { const slot = (l0, l1, w) => [[w, l0], [w*1.1, l1*.7], [w*.35, l1], [-w*.35, l1], [-w*1.1, l1*.7], [-w, l0]]; q.h = hand(C, Z.hour, [[plate(leaf(8.8, 1.02), [slot(2.6, 7.0, .46)], 0, .24, .09, { seg: 2 }), metal], [plate(slot(2.6, 7.0, .46), [], .02, .15, .02), lume], [hub(1.15, .2), metal]]); q.m = hand(C, Z.minute, [[plate(leaf(13.6, .82), [slot(3.4, 11.2, .36)], 0, .22, .08, { seg: 2 }), metal], [plate(slot(3.4, 11.2, .36), [], .02, .14, .02), lume], [hub(.95, .3), metal]]); q.s = hand(F, Z.second, [[plate(slim(2.95, .17, .05, 1.1), [], 0, .12, .04), own('#ff6a33', { m: 0, r: .2, coat: 1 })], [hub(.42, .2), metal]]); }
    if (id === 'dqiqa') { q.m = hand(C, Z.minute, [[plate(slim(13.9, .5, .16, 4.2), [], 0, .22, .08), dark], [hub(1.0, .32), dark]]); q.h = hand([0, 7.2], Z.second, [[plate(slim(2.1, .26, .1, .9), [], 0, .16, .05), dark], [hub(.5, .2), dark]]); q.s = hand(F, Z.second, [[plate(slim(2.9, .15, .05, 1.1), [], 0, .12, .04), dark], [hub(.4, .2), dark]]); }
    if (id === 'saa') q.h = hand(C, Z.hour, [[plate(leaf(13.9, .72, 4.4), [], 0, .26, .1, { seg: 2 }), dark], [hub(1.35, .34), dark]]);
    if (id === 'nhar') { const sun = []; for (let i = 0; i < 32; i++) { const a = i/32*TAU, r = i%2 ? 1.25 : 1.75; sun.push([r*cos(a), 9.4+r*sin(a)]); } const o = own('#ff8a2a', { r: .08, coat: .6 }); q.h = hand(C, Z.hour, [[plate([[.34, -3], [.24, 8.2], [-.24, 8.2], [-.34, -3]], [], 0, .2, .07), dark], [plate(sun, [], .02, .26, .08), o], [hub(1.15, .2), dark]]); q.m = hand(C, Z.minute, [[plate(slim(14.2, .3, .1, 3.4), [], 0, .2, .07), dark], [hub(.85, .32), dark]]); }
    if (id === 'chhar') { const ring = (y, r, l, a) => [[...[[a, -2.6], [a*.8, y-r*.96]], ...Array.from({ length: 25 }, (_, i) => { const t = -PI/2+.16+(TAU-.32)*i/24*.5; return [r*cos(t), y+r*sin(t)]; }), [.1, l], [-.1, l], ...Array.from({ length: 25 }, (_, i) => { const t = PI/2+.16+(PI-.32)*i/24; return [r*cos(t), y+r*sin(t)]; }), [-a*.8, y-r*.96], [-a, -2.6]], [circle(r*.62, 36, 0, y+.12)]]; const [a, b] = ring(5.6, .95, 8.4, .22), [c, d] = ring(9.3, .85, 13.6, .18); q.h = hand(C, Z.hour, [[plate(a, b, 0, .22, .06), metal], [hub(.95, .2), metal]]); q.m = hand(C, Z.minute, [[plate(c, d, 0, .2, .06), metal], [hub(.8, .3), metal]]);
      const ball = mat('#fbe9d0', { p: 12, m: 0, r: .3, coat: .5, occ: 0 }), night = mat('#18295e', { p: 12, m: 0, r: .08, coat: 1, occ: 0 }); G.mats.push(ball, night); const sph = new T.SphereGeometry(3.86, 64, 48, 0, PI), g = grp([0, 7.4], G, Z.dial-2.1); const a1 = new T.Mesh(sph, ball), a2 = new T.Mesh(sph, night); a2.rotation.y = PI; for (const m of [a1, a2]) { m.frustumCulled = false; g.add(m); } q.ball = g; } // half light, half night, turned to the moon of today
    G.q = q; model[id] = G; return G; };
  for (const id of IDS) build(id);
  const engrave = canvasTex(1024, () => {}), paintBack = (name, date) => { const c = engrave.image, x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#000'; x.fillRect(0, 0, 1024, 1024); x.fillStyle = x.strokeStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 2; for (const r of [452, 372]) { x.beginPath(); x.arc(512, 512, r, 0, TAU); x.stroke(); } const ring = 'DQIQA · HAND WOUND · 42 HOURS · 18 000 · 5 BAR · '; x.font = '30px Goblin'; const s = ring.repeat(1), W = x.measureText(s).width, R = 412; let a = -PI/2-PI*.0; for (const ch of s) { const k = x.measureText(ch).width/W*TAU; x.save(); x.translate(512+R*cos(a+k/2), 512+R*sin(a+k/2)); x.rotate(a+k/2+PI/2); x.fillText(ch, 0, 2); x.restore(); a += k; }
    const ar = /[\u0600-\u06ff]/.test(name); let z = 150; const ft = ar ? 'Kufam' : 'Goblin'; do { x.font = `${z}px ${ft}`; z -= 4; } while (x.measureText(name).width > 620 && z > 30); x.fillText(name, 512, 490); x.font = '52px Goblin'; if (date) x.fillText(date, 512, 640); engrave.needsUpdate = true; };
  cs.back.uniforms.uTex.value = engrave; paintBack('Amina', '02.01.2027');

  // ---------- state
  const S = { t: 0, beats: 0, a: 'lahda', b: null, sweep: 0, cx: 0, cy: 0, tilt: [0, 0], roll: 0, flip: 0, lift: 0, bend: 1, wind: 0, view: null, W: 1, H: 1, px: 1, strap: null, moon: .5, out: 1, show: true };
  const hands = (G, t) => { const q = G.q, id = IDS.find(i => model[i] === G), m = t/3600, h = t/43200; if (q.m) q.m.rotation.z = -m*TAU; if (q.h) q.h.rotation.z = id === 'nhar' ? -(t/86400-.5)*TAU : -h*TAU; if (q.s) q.s.rotation.z = -floor(t*5+.5+1e-6)/5/60*TAU-(beat(t*5).tooth-floor(t*5+.5))/5/60*TAU; if (q.ball) q.ball.rotation.y = (.5-S.moon)*TAU; };
  const gear = (th, a, za, zb) => a+PI-TAU/zb*((th-a)/(TAU/za)-.5), ang = (p, q) => Math.atan2(q[1]-p[1], q[0]-p[0]);
  function pose() { const t = S.t, b = beat(t*5), e0 = AXIS-30*PI/180-2.6*PI/180; // an odd tooth count has just been locked on the first stone
    gE.rotation.z = e0+(b.tooth+1)*12*PI/180; gP.rotation.z = AXIS+b.fork; gBal.rotation.z = AXIS+PI+b.th; gBal.hair.rotation.z = .4; U.uHair.value = b.th;
    const tf = gear(gE.rotation.z, ang(E, F), 7, 70), tt = gear(tf, ang(F, TH), 10, 75), tc = gear(tt, ang(TH, C), 10, 80), tb = gear(tc, ang(C, B), 12, 76); gF.rotation.z = tf; gT.rotation.z = tt; gC.rotation.z = tc; gB.rotation.z = tb; gR.rotation.z = -S.wind*26/44; gK.rotation.z = S.wind+ .1;
    hands(model[S.a], t); if (S.b) hands(model[S.b], t); }
  const c1 = lin('#fff'), set = (m, a, b) => { m.uniforms.uCol.value.set(a); m.uniforms.uCol2.value.set(b || a); };
  function dress() { const A = LOOK[S.a], Bm = S.b ? LOOK[S.b] : A; for (const id of IDS) { const G = model[id], on = id === S.a || id === S.b; G.visible = on; if (on) for (const m of G.mats) m.uniforms.uSide.value = !S.b ? 0 : id === S.b ? 1 : 2; }
    for (const k of ['pol', 'bru', 'reh', 'back']) set(cs[k], A.metal, Bm.metal); set(cs.strap, S.strap || A.strap, S.strapB || S.strap || Bm.strap); U.uFloor.value.set(A.bg); U.uFloor2.value.set(Bm.bg); }
  // the camera looks at a point of the watch: p, half of what is seen (mm), turn and height of the camera, place on the screen
  const view = { p: [0, 0, 5], mm: 24, az: 0, el: 0, rl: 0, fov: 24, sx: .5, sy: .5, fit: 0 };
  const off = V3(), eye = V3(), upv = V3();
  function aim(v) { const { W, H } = S, asp = W/H; cam.fov = v.fov; cam.aspect = asp; cam.near = .5; cam.far = 3000; cam.updateProjectionMatrix(); const half = Math.tan(v.fov*PI/360), D = (v.h || (v.r ? 20*(H/2)/v.r : v.mm/min(1, asp)))/half; // h: half of the height that is seen, in mm
    cam.projectionMatrix.elements[8] += 1-2*v.sx; cam.projectionMatrix.elements[9] += 2*v.sy-1; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    off.set(sin(v.az)*cos(v.el), sin(v.el), cos(v.az)*cos(v.el)).multiplyScalar(D); eye.set(...v.p).add(off); upv.set(sin(v.rl), cos(v.rl), 0); cam.position.copy(eye); cam.up.copy(upv); cam.lookAt(v.p[0], v.p[1], v.p[2]); S.D = D;
    if (S.lens) { cam.updateMatrixWorld(); const e = cam.matrixWorld.elements, [a, b] = S.lens, P = cam.projectionMatrix.elements, f = S.focus || D; cam.position.x += e[0]*a+e[4]*b; cam.position.y += e[1]*a+e[5]*b; cam.position.z += e[2]*a+e[6]*b; P[8] -= a/(f*half*asp)+S.jit[0]*2/(W*S.px); P[9] -= b/(f*half)+S.jit[1]*2/(H*S.px); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); } }
  const unseen = [gB, gR, gK, gT]; function rig() { const shut = S.lift < .1 && abs(S.slide || 0) < .1; for (const q of unseen) q.visible = !shut; w.rotation.set(S.tilt[1], S.tilt[0]+S.flip, S.roll, 'XYZ'); w.updateMatrixWorld(true); lid.position.set(S.slide || 0, 0, S.lift); const D = S.D || 200; lid.visible = S.lift < D*.9; cam.updateMatrixWorld(); w.updateMatrixWorld(true);
    U.uInv.value.copy(w.matrixWorld).invert(); U.uRot.value.setFromMatrix4(w.matrixWorld); U.uEye.value.copy(cam.position).applyMatrix4(U.uInv.value); const o = max(clamp(S.lift/12), clamp(abs(S.slide || 0)/30)); U.uLid.value = (1-o); const k = S.bend; cs.strap.uniforms.uBend.value.set(mix(.06, .78, k), mix(.002, .036, k), 0); cs.stitch.uniforms.uBend.value.copy(cs.strap.uniforms.uBend.value);
    U.uSweep.value.set(S.cx*S.px, (S.H-S.cy)*S.px, S.sweep, S.b ? 1 : 0); }
  let maps = 0; function heights(force) { const old = Rr.getRenderTarget(); U.uTop.value = 1; U.uMapM.value = U.uMapD.value = none; const sw = U.uSweep.value.w, sd = []; U.uSweep.value.w = 0; if (S.b) for (const id of [S.a, S.b]) for (const m of model[id].mats) { sd.push([m, m.uniforms.uSide.value]); m.uniforms.uSide.value = 0; }
    Rr.setClearColor(0, 0); const inside = S.lift > .5 || S.deep || force; if (inside || maps%6 === 0) { top.layers.set(1); Rr.setRenderTarget(tM); scene.background = null; Rr.setClearColor(new T.Color(0, 0, 0), 0); Rr.clear(); Rr.render(scene, top); }
    if (S.lift < 30 && abs(S.slide || 0) < 60 && !S.back) { const lz = lid.position.clone(); lid.position.set(0, 0, 0); lid.updateMatrixWorld(true); lid.visible = true; top.layers.set(2); Rr.setRenderTarget(tD); Rr.clear(); const keep = S.b && [model[S.a].visible, model[S.b].visible]; if (S.b) model[S.sweep > PI ? S.a : S.b].visible = false; Rr.render(scene, top); if (S.b) { model[S.a].visible = model[S.b].visible = true; } lid.position.copy(lz); lid.visible = S.lift < (S.D || 200)*.9; lid.updateMatrixWorld(true); }
    maps++; U.uTop.value = 0; U.uMapM.value = tM.texture; U.uMapD.value = tD.texture; U.uSweep.value.w = sw; for (const [m, v] of sd) m.uniforms.uSide.value = v; Rr.setRenderTarget(old); }
  function draw(target = null) { pose(); aim(S.view || view); rig(); heights(); Rr.setRenderTarget(target); Rr.setClearColor(0, 0); Rr.clear(); if (S.show) Rr.render(scene, cam); }
  const size = (W, H, d) => { S.W = W; S.H = H; S.px = d; Rr.setPixelRatio(d); Rr.setSize(W, H, false); };
  return { S, T, R: Rr, scene, cam, w, mv, lid, U, mats, mt, cs, view, draw, size, dress, pose, aim, rig, heights, paintBack, model, POS, beat, straps, box };
}
