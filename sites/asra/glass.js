// The glass: fruit that splits and gives its juice, a liquid with waves, colours that mix, letters that float.
export function makeGlass(THREE, canvas, F, opt) {
  const R = new THREE.WebGLRenderer({ canvas, antialias:true, alpha:true, preserveDrawingBuffer:!!opt.still, powerPreference:'high-performance' });
  R.toneMapping = THREE.NoToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.autoClear = false;
  const { phone:touch, shadows, plain } = opt.light || {}, scene = new THREE.Scene(), root = new THREE.Group(); scene.add(root);
  const cam = new THREE.PerspectiveCamera(24, 1, .1, 200), V3 = THREE.Vector3;
  const cl = (x,a=0,b=1) => Math.min(b, Math.max(a, x)), ss = (x,a=0,b=1) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }, lerp = (a,b,t) => a + (b-a)*t;
  const rgb = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16)/255);
  let seed = 7; const rnd = () => { seed = (seed*16807) % 2147483647; return seed/2147483647; };
  const HZ = .24, G = 9, ZB = -1.0, ZF = 1.12, ZL = -.55, ZI = .42; // horizon, gravity, back and front of the glass, letters, where the juice lands

  /* ---------- light ---------- */
  { const e = new THREE.Scene(); e.background = new THREE.Color(.50,.50,.52);
    const box = (w,h,x,y,z,i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w,h), new THREE.MeshBasicMaterial({ color:new THREE.Color(i,i,i), side:THREE.DoubleSide })); m.position.set(x,y,z); m.lookAt(0,0,0); e.add(m); };
    box(5,4,-5,6,4,9); box(1.6,7,7,2,2,5); box(9,3,0,8,-4,3); box(8,3,0,-6,3,.35); box(2,2,-1,2,9,2.2);
    const p = new THREE.PMREMGenerator(R); scene.environment = p.fromScene(e, .02).texture; scene.environmentIntensity = .8; p.dispose(); }
  const sun = new THREE.DirectionalLight('#fff6ea', 1.62); sun.position.set(-3.4,5.6,6.6); sun.castShadow = true; sun.shadow.mapSize.set(1024,1024); sun.shadow.bias = -.0012; sun.shadow.normalBias = .03; sun.shadow.radius = 5; scene.add(sun, sun.target); if (touch) shadows(THREE, R, sun, 768);

  /* ---------- pictures ---------- */
  const TL = new THREE.TextureLoader(), load = (u, srgb) => { const t = TL.load(u, () => { dirty = true; }); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  let dirty = true; const pics = {}, wait = [];
  const grab = id => pics[id] || (pics[id] = { map:load(id+'.webp', true), bump:load(id+'-b.webp') });
  const loaded = u => new Promise(r => TL.load(u, t => r(t), undefined, () => r(null)));
  const peelB = load('peel.webp'); peelB.wrapS = peelB.wrapT = THREE.RepeatWrapping; peelB.repeat.set(3.7,3.7);
  const blush = load('blush.webp'); blush.wrapS = blush.wrapT = THREE.RepeatWrapping;

  /* ---------- half a fruit ---------- */
  function shell(cap) {
    const rings = cap ? 26 : 30, seg = 72, P = [], N = [], T = [], C = [], I = [];
    for (let i = 0; i <= rings; i++) for (let j = 0; j <= seg; j++) { const a = j/seg*Math.PI*2, c = Math.cos(a), s = Math.sin(a);
      if (cap) { const r = i/rings; P.push(r*c, r*s, 0); N.push(0,0,1); T.push(.5+.485*r*c, .5+.485*r*s); C.push(1); }
      else { const f = i/rings*Math.PI/2, r = Math.cos(f), q = Math.SQRT2*Math.sin((Math.PI/2-f)/2); P.push(r*c, r*s, -Math.sin(f)); N.push(r*c, r*s, -Math.sin(f)); T.push(.5+.5*q*c, .5+.5*q*s); C.push(0); } }
    for (let i = 0; i < rings; i++) for (let j = 0; j < seg; j++) { const a = i*(seg+1)+j, b = a+seg+1; cap ? I.push(a,b,b+1,a,b+1,a+1) : I.push(a,b,b+1,a,b+1,a+1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P,3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N,3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T,2)); g.setAttribute('aCap', new THREE.Float32BufferAttribute(C,1)); g.setIndex(I); return g;
  }
  const capG = shell(true), peelG = shell(false);
  const DEF = `
attribute float aCap; uniform float uS,uE,uN,uDry; varying vec3 vO;
vec3 dfm(vec3 p){ float r=length(p.xy), a=atan(p.y,p.x); vec3 q=p;
 q.z*=uE; q.z-=uN*exp(-r*r*24.)*(1.-aCap);
 float c=aCap*(1.-r*r); q.z+=c*(.045+.24*uS-.26*uDry*(1.-uS));
 float s=uS; q.x*=1.-.47*s*(1.-.3*p.y*p.y); q.y*=1.+.16*s*(1.-.2*r); q.z+=s*(.62*p.x*p.x-.12);
 float w=smoothstep(.55,1.,r); q+=normalize(p+vec3(0.,0.,.0001))*(s*.013+uDry*.008)*w*(sin(a*7.+p.z*6.+sin(a*3.)*1.9)+.6*sin(a*13.+2.));
 q.xy+=w*(1.-aCap*.3)*vec2(sin(a*3.+1.),cos(a*2.))*.012;
 float tw=s*.34*p.z+s*.10; float cs=cos(tw),sn=sin(tw); q.xy=mat2(cs,-sn,sn,cs)*q.xy; return q; }`;
  const hook = (m, u, extra) => { m.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + DEF)
      .replace('#include <beginnormal_vertex>', `vec3 n0=normal; vec3 t1=normalize(abs(n0.y)<.9?cross(vec3(0.,1.,0.),n0):cross(vec3(1.,0.,0.),n0)); vec3 t2=cross(n0,t1); vec3 d0=dfm(position), d1=dfm(position+t1*.012), d2=dfm(position+t2*.012); vec3 objectNormal=normalize(cross(d1-d0,d2-d0));`)
      .replace('#include <begin_vertex>', 'vec3 transformed=dfm(position); vO=position;');
    if (extra) extra(s); }; return m; };
  const NOI = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y);}`;
  class Half { constructor(sd) {
      const u = this.u = { uS:{value:0}, uE:{value:1}, uN:{value:0}, uDry:{value:0}, uC1:{value:new THREE.Color()}, uC2:{value:new THREE.Color()}, uBl:{value:blush}, uJ:{value:new THREE.Color()}, uSd:{value:sd} };
      this.cap = new THREE.Mesh(capG, hook(new THREE.MeshPhysicalMaterial({ roughness:.34, clearcoat:.40, clearcoatRoughness:.14, bumpScale:3.2, emissive:'#ffffff', emissiveIntensity:.27, envMapIntensity:.40 }), u, s => {
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO; uniform float uS,uDry; uniform vec3 uJ;').replace('#include <map_fragment>', `#include <map_fragment>
          float rr=length(vO.xy), pulp=smoothstep(.88,.78,rr); float lum=dot(diffuseColor.rgb,vec3(.3,.6,.1));
          diffuseColor.rgb=mix(diffuseColor.rgb, mix(vec3(lum),diffuseColor.rgb,.80)*1.06+vec3(.05,.045,.03), uDry*pulp*.38);
          diffuseColor.rgb*=1.-uS*pulp*.20*smoothstep(.25,0.,abs(vO.x));`); }));
      this.peel = new THREE.Mesh(peelG, hook(new THREE.MeshPhysicalMaterial({ roughness:.40, clearcoat:.38, clearcoatRoughness:.32, bumpMap:peelB, bumpScale:2.4, envMapIntensity:1.0 }), u, s => {
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO; uniform vec3 uC1,uC2; uniform float uSd; uniform sampler2D uBl;').replace('#include <map_fragment>', `
          float bl=texture2D(uBl,vO.xy*vec2(uSd,1.)*.31+vec2(.2,.6)).r; float po=texture2D(bumpMap,vBumpMapUv).r;
          vec3 pc=mix(uC1,uC2,smoothstep(.30,.72,bl+.18*vO.y)); pc*=mix(.94,1.26,smoothstep(.25,.75,po)); pc=mix(pc,pc*1.12+vec3(.05,.045,.03),smoothstep(-.05,0.,vO.z)); diffuseColor.rgb=pc;`); }));
      const g = this.g = new THREE.Group(); g.add(this.cap, this.peel); g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.customDepthMaterial = hook(new THREE.MeshDepthMaterial({ depthPacking:THREE.RGBADepthPacking }), u); } }); root.add(g); }
    dress(id) { if (this.id === id) return; this.id = id; const f = F[id], p = grab(id); this.cap.material.map = p.map; this.cap.material.emissiveMap = p.map; this.cap.material.bumpMap = p.bump; this.cap.material.needsUpdate = true; this.u.uE.value = f.long; this.u.uN.value = f.tip; this.u.uC1.value.set(f.peel[0]); this.u.uC2.value.set(f.peel[1]); this.peel.material.bumpScale = f.pore*.42; } }
  const sets = [0,1].map(() => ({ h:[new Half(1), new Half(-1)], key:null, p:[new V3(), new V3()], r:[new V3(), new V3()], s:[0,0] }));

  /* ---------- juice: one material for stream and drops ---------- */
  const wet = new THREE.MeshPhysicalMaterial({ roughness:.16, clearcoat:.9, clearcoatRoughness:.05, emissiveIntensity:.42, envMapIntensity:.85 });
  const SR = 44, SS = 18, stG = new THREE.BufferGeometry(); { stG.setAttribute('position', new THREE.BufferAttribute(new Float32Array((SR+1)*(SS+1)*3),3)); const I = []; for (let i = 0; i < SR; i++) for (let j = 0; j < SS; j++) { const a = i*(SS+1)+j, b = a+SS+1; I.push(a,b+1,b,a,a+1,b+1); } stG.setIndex(I); }
  const streams = [0,1].map(() => { const m = new THREE.Mesh(stG.clone(), wet); m.frustumCulled = false; m.castShadow = true; root.add(m); return { m, hist:new Float32Array(180), hp:0 }; });
  const ND = 170, drops = [], dm = new THREE.InstancedMesh(new THREE.SphereGeometry(1,12,9), wet, ND); dm.frustumCulled = false; dm.castShadow = true; root.add(dm);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = new V3(0,1,0), tv = new V3(), ts = new V3();

  /* ---------- liquid ---------- */
  let NX = 88; const NZ = 16; let h, v, X = 3, topM, wallM, topG, wallG;
  const GX = 72, GY = 40, N = GX*GY; let ux = new Float32Array(N), uy = new Float32Array(N), t1 = new Float32Array(N), t2 = new Float32Array(N), pr = new Float32Array(N), dv = new Float32Array(N), dye = [0,1,2].map(() => new Float32Array(N)), dye2 = [0,1,2].map(() => new Float32Array(N));
  const dyeB = new Uint8Array(N*4).fill(255), dyeT = new THREE.DataTexture(dyeB, GX, GY, THREE.RGBAFormat); dyeT.magFilter = dyeT.minFilter = THREE.LinearFilter;
  const mir = new THREE.WebGLRenderTarget(8,8,{ samples:0 });
  const LU = { tDye:{value:dyeT}, tRef:{value:mir.texture}, uRes:{value:new THREE.Vector2()}, uX:{value:3}, uT:{value:0}, uFoam:{value:0}, uImp:{value:new THREE.Vector2(0,ZI)}, uDeep:{value:new V3()}, uBot:{value:3}, uCam:{value:new V3()}, uSun:{value:new V3(-3.4,5.6,6.6).normalize()}, uFlow:{value:0} };
  const topMat = new THREE.ShaderMaterial({ uniforms:LU, side:THREE.DoubleSide, vertexShader:'varying vec3 vP,vN; void main(){vP=position;vN=normal;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader:`precision highp float; varying vec3 vP,vN; uniform sampler2D tDye,tRef; uniform vec2 uRes,uImp; uniform float uX,uT,uFoam,uFlow; uniform vec3 uCam,uSun; ${NOI}
   vec2 bub(vec2 p,float sz){ vec2 i=floor(p); float b=0.,hl=0.; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 g=i+vec2(float(x),float(y)); float k=h21(g); vec2 c=g+.5+.42*vec2(sin(k*40.+uT*.35),cos(k*71.-uT*.3)); float r=sz*(.35+.65*h21(g+7.3)); float d=length(p-c); float e=smoothstep(r,r-.07,d); float ring=e*smoothstep(r-.20,r-.02,d); b=max(b,e*.45+ring*.55); hl=max(hl,smoothstep(.10,.0,length(p-c-vec2(-.28,-.3)*r))*e);} return vec2(b,hl);}
   void main(){ vec3 N=normalize(vN); if(N.y<0.)N=-N; vec3 V=normalize(uCam-vP); float n1=vn(vP.xz*9.+uT*.6)-.5; N=normalize(N+vec3(n1*.05,0.,n1*.05));
   float fr=.03+.97*pow(1.-max(dot(N,V),0.),5.); fr=min(fr,.62);
   vec2 uv=gl_FragCoord.xy/uRes; vec3 ref=pow(max(texture2D(tRef,clamp(uv+vec2(N.x*.10,N.z*.16-.004),.002,.998)).rgb,0.),vec3(1./2.2));
   vec3 b=texture2D(tDye,vec2(vP.x/(2.*uX)+.5,.03)).rgb; float df=dot(N,uSun)/uSun.y; b*=mix(.86,1.12,smoothstep(.55,1.25,df)); b=mix(b,sqrt(b),.10+.16*smoothstep(0.,.10,vP.y-0.));
   vec2 q=vP.xz-uImp; float r=length(q); b*=1.-.22*exp(-r*r*26.)*uFlow;
   float am=uFoam*(smoothstep(1.35,.25,r+.35*(vn(vP.xz*3.2+uT*.12)-.5))) + .55*smoothstep(.16,.0,vP.z+1.0)+.40*smoothstep(.20,.0,1.12-vP.z)*(.4+uFoam);
   am*=smoothstep(.10,.42,vn(vP.xz*5.+vec2(uT*.10,3.))); vec2 f1=bub(vP.xz*8.5,.52),f2=bub(vP.xz*17.+4.,.54); float fo=clamp(max(f1.x*smoothstep(.40,.85,am),f2.x*smoothstep(.10,.6,am)),0.,1.);
   vec3 c=mix(b,ref*mix(vec3(1.),b,.42),fr*.80); c+=.10*pow(max(dot(N,normalize(vec3(-.3,1.,-.55)+V)),0.),34.); float sp=pow(max(dot(N,normalize(uSun+V)),0.),240.); c+=sp*.9; vec3 fc=mix(b,vec3(1.,.985,.95),.62); c=mix(c,fc,fo*.80); c+=(f1.y*step(.4,am)+f2.y*step(.2,am)*.7)*.45; gl_FragColor=vec4(c,1.);}` });
  const wallMat = new THREE.ShaderMaterial({ uniforms:LU, side:THREE.DoubleSide, vertexShader:'attribute float aD; varying float vD,vX; void main(){vD=aD;vX=position.x;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader:`precision highp float; varying float vD,vX; uniform sampler2D tDye; uniform float uX,uT,uBot,uFoam,uFlow; uniform vec3 uDeep; ${NOI}
   void main(){ vec2 p=vec2(vX,vD); float n1=vn(p*2.3+vec2(0.,-uT*.10)),n2=vn(p*5.7+vec2(uT*.07,-uT*.05)); vec2 w=(vec2(n1,n2)-.5);
   vec2 g=vec2(vX/(2.*uX)+.5,clamp(vD/max(uBot,.2),0.,1.)); vec3 c=texture2D(tDye,vec2(g.x,.02+.96*g.y)+w*vec2(.030,.055)).rgb;
   c*=1.+.07*(n1-.5)+.04*(n2-.5); vec2 pp=vec2(vX*20.+n2*7.,vD*20.-uT*.3+n1*7.); float pu=vn(pp)*.6+vn(pp*2.3+3.)*.4; c+=c*(pu-.5)*.055*smoothstep(uBot,uBot*.4,vD);
   c*=mix(1.09,.93,smoothstep(0.,1.6,vD)); c=mix(c,sqrt(c),.24*exp(-vD*5.));
   for(int k=0;k<2;k++){ float s=k==0?7.:13.; vec2 q=vec2(vX*s,vD*s+uT*(k==0?1.5:2.1)); vec2 i=floor(q); float r0=h21(i+float(k)*9.); vec2 cc=i+.5+.3*vec2(sin(r0*50.),cos(r0*31.)); float rr=.10+.16*fract(r0*17.); float d=length(q-cc); float on=step(.80-.22*uFoam,r0)*smoothstep(1.5,.1,vD)*(.25+uFoam); c+=on*(smoothstep(rr,rr-.05,d)*smoothstep(rr-.12,rr-.02,d)*.22+smoothstep(.07,.0,length(q-cc+vec2(rr*.4,rr*.45)))*.4); }
   float m=smoothstep(.050,.012,vD); c=mix(c,vec3(1.),m*.42); c*=1.-.10*smoothstep(.12,.06,vD)*(1.-m);
   c=mix(c,uDeep,smoothstep(uBot*.62,uBot*.98,vD)); gl_FragColor=vec4(c,1.);}` });
  function pool() {
    if (topM) { scene.remove(topM, wallM); topG.dispose(); wallG.dispose(); }
    const n = (NX+1)*(NZ+1); h = new Float32Array(n); v = new Float32Array(n); topG = new THREE.BufferGeometry(); topG.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n*3),3)); topG.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n*3),3)); const I = [];
    for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const a = j*(NX+1)+i, b = a+NX+1; I.push(a,b,b+1,a,b+1,a+1); } topG.setIndex(I);
    wallG = new THREE.BufferGeometry(); wallG.setAttribute('position', new THREE.BufferAttribute(new Float32Array((NX+1)*6),3)); wallG.setAttribute('aD', new THREE.BufferAttribute(new Float32Array((NX+1)*2),1)); const J = []; for (let i = 0; i < NX; i++) J.push(i,i+NX+1,i+NX+2,i,i+NX+2,i+1); wallG.setIndex(J);
    topM = new THREE.Mesh(topG, topMat); wallM = new THREE.Mesh(wallG, wallMat); topM.frustumCulled = wallM.frustumCulled = false; topM.renderOrder = wallM.renderOrder = -1; scene.add(topM, wallM);
  }
  const at = (x,z) => { const i = cl((x+X)/(2*X)*NX,0,NX-.001), j = cl((z-ZB)/(ZF-ZB)*NZ,0,NZ-.001), a = i|0, b = j|0, f = i-a, g = j-b, k = b*(NX+1)+a, w = NX+1; return (h[k]*(1-f)+h[k+1]*f)*(1-g)+(h[k+w]*(1-f)+h[k+w+1]*f)*g; };
  function hit(x,z,p,r=.13) { const dx = 2*X/NX, dz = (ZF-ZB)/NZ, ci = Math.round((x+X)/dx), cj = Math.round((z-ZB)/dz), n = Math.ceil(r*2.4/Math.min(dx,dz)); for (let j = Math.max(0,cj-n); j <= Math.min(NZ,cj+n); j++) for (let i = Math.max(0,ci-n); i <= Math.min(NX,ci+n); i++) { const a = i*dx-X-x, b = j*dz+ZB-z; v[j*(NX+1)+i] += p*Math.exp(-(a*a+b*b)/(r*r)); } }
  function waves(dt) { const w = NX+1, cx = Math.pow(1.75*NX/(2*X),2)*dt, cz = Math.pow(1.75*NZ/(ZF-ZB),2)*dt, da = Math.exp(-1.5*dt); let m = 0;
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) { const k = j*w+i, c = h[k]; v[k] += ((i ? h[k-1] : c) + (i < NX ? h[k+1] : c) - 2*c)*cx + ((j ? h[k-w] : c) + (j < NZ ? h[k+w] : c) - 2*c)*cz; v[k] = v[k]*da - h[k]*1.2*dt; }
    for (let k = 0; k < h.length; k++) { h[k] = cl(h[k] + v[k]*dt, -.34, .34); m += h[k]; } m /= h.length; for (let k = 0; k < h.length; k++) h[k] -= m; }

  /* colours in the juice: a small fluid, 72 x 40 cells */
  const eddy = Array.from({ length:11 }, () => ({ t:0, x:0, y:0, w:0, r:3 })); const id = (i,j) => j*GX+i;
  function adv(d, s, dt, k) { for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) { const q = id(i,j); let x = cl(i - ux[q]*dt*GX/2.2, 0, GX-1.001), y = cl(j - uy[q]*dt*GY, 0, GY-1.001); const a = x|0, b = y|0, f = x-a, g = y-b, m = id(a,b); d[q] = ((s[m]*(1-f)+s[m+1]*f)*(1-g) + (s[m+GX]*(1-f)+s[m+GX+1]*f)*g)*k; } }
  function mixStep(dt, flow, inC, avg) {
    const c0 = GX/2, sway = Math.sin(clock*2.1)*2.2; for (let j = 0; j < 5; j++) for (let i = -4; i <= 4; i++) { const q = id(c0+i|0, j), w = Math.exp(-i*i/5)*(1-j/6); uy[q] += flow*w*dt*5.2; ux[q] += flow*w*dt*sway*1.6; for (let k = 0; k < 3; k++) dye[k][q] += (inC[k]-dye[k][q])*Math.min(1, flow*w*dt*26); }
    for (const e of eddy) { e.t -= dt; if (e.t < 0) { e.t = .35+rnd()*.7; e.x = c0+(rnd()-.5)*GX*.34; e.y = 4+rnd()*(GY-9); e.w = (rnd()-.5)*13; e.r = 2.2+rnd()*3.4; } const a = (.10+flow)*dt*e.w, n = Math.ceil(e.r*2); for (let j = Math.max(1,(e.y-n)|0); j < Math.min(GY-1,e.y+n); j++) for (let i = Math.max(1,(e.x-n)|0); i < Math.min(GX-1,e.x+n); i++) { const dx = i-e.x, dy = j-e.y, w = Math.exp(-(dx*dx+dy*dy)/(e.r*e.r))*a/e.r, q = id(i,j); ux[q] -= dy*w; uy[q] += dx*w; } }
    const dmp = Math.exp(-.55*dt); adv(t1,ux,dt,dmp); adv(t2,uy,dt,dmp); [ux,t1] = [t1,ux]; [uy,t2] = [t2,uy];
    for (let j = 0; j < GY; j++) { ux[id(0,j)] = ux[id(GX-1,j)] = 0; } for (let i = 0; i < GX; i++) { if (uy[id(i,0)] < 0) uy[id(i,0)] = 0; uy[id(i,GY-1)] = 0; }
    for (let j = 1; j < GY-1; j++) for (let i = 1; i < GX-1; i++) { const q = id(i,j); dv[q] = -.5*(ux[q+1]-ux[q-1] + (uy[q+GX]-uy[q-GX])*1.2); pr[q] *= .7; }
    for (let n = 0; n < 10; n++) { for (let j = 1; j < GY-1; j++) for (let i = 1; i < GX-1; i++) { const q = id(i,j); pr[q] = (dv[q]+pr[q-1]+pr[q+1]+pr[q-GX]+pr[q+GX])*.25; } for (let i = 0; i < GX; i++) { pr[id(i,0)] = pr[id(i,1)]; pr[id(i,GY-1)] = pr[id(i,GY-2)]; } for (let j = 0; j < GY; j++) { pr[id(0,j)] = pr[id(1,j)]; pr[id(GX-1,j)] = pr[id(GX-2,j)]; } }
    for (let j = 1; j < GY-1; j++) for (let i = 1; i < GX-1; i++) { const q = id(i,j); ux[q] -= .5*(pr[q+1]-pr[q-1]); uy[q] -= .5*(pr[q+GX]-pr[q-GX])/1.2; }
    const rl = 1-Math.exp(-dt*(lvl < 12 ? 5 : .42)); for (let k = 0; k < 3; k++) { adv(dye2[k],dye[k],dt,1); [dye[k],dye2[k]] = [dye2[k],dye[k]]; const d = dye[k]; for (let q = 0; q < N; q++) d[q] += (avg[k]-d[q])*rl; }
  }
  const paintDye = () => { for (let q = 0; q < N; q++) { dyeB[q*4] = dye[0][q]*255; dyeB[q*4+1] = dye[1][q]*255; dyeB[q*4+2] = dye[2][q]*255; } dyeT.needsUpdate = true; };

  /* ---------- the name that floats ---------- */
  const words = []; const letterG = new THREE.PlaneGeometry(1,1);
  const shade = new THREE.Mesh(new THREE.PlaneGeometry(60,60), new THREE.ShadowMaterial({ opacity:.24, color:'#5b0c2c' })); shade.position.z = ZL+.05; shade.receiveShadow = true; shade.renderOrder = 3; scene.add(shade);
  function word(text, color, ar, pop) {
    const FS = 320, cv = document.createElement('canvas'), c = cv.getContext('2d'), font = ar ? `900 ${FS}px Alexandria` : `${FS}px Gasoek`; c.font = font; const mt = c.measureText(text), W1 = mt.width/FS, asc = ar ? .74 : .765, fam = ar ? 'ar' : 'la';
    const wpx = g.W*(g.phone ? .93 : .925), px = k => k*g.visH*(g.D-ZL)/g.D/g.H; let fs = wpx/W1; const capMax = g.H*(g.phone ? .235 : .43); fs = Math.min(fs, capMax/asc); const ky = ar ? 1 : cl(capMax/(fs*asc), 1, g.phone ? 2.5 : 1.45), cap = px(fs*asc*ky), W = px(fs*W1);
    const parts = ar ? [text] : [...text], out = { text, L:[], dead:0, cap, sink:ar ? .06*cap - px(fs*mt.actualBoundingBoxDescent/FS)*ky : .20*cap, y:pop ? -cap*1.5 : 0, vy:pop ? 1.5 : 0 };
    parts.forEach((ch,i) => { const cc = document.createElement('canvas'), pad = 24; c.font = font; const x0 = ar ? 0 : c.measureText(text.slice(0,i)).width, w = c.measureText(ch).width; cc.width = Math.ceil(w)+pad*2; cc.height = Math.ceil(FS*1.5); const k = cc.getContext('2d'); k.font = font; k.fillStyle = '#fff'; if (ar) { k.direction = 'rtl'; k.textAlign = 'right'; k.fillText(ch, cc.width-pad, FS*1.05); } else k.fillText(ch, pad, FS*1.05);
      const t = new THREE.CanvasTexture(cc); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.Mesh(letterG, new THREE.MeshBasicMaterial({ map:t, transparent:true, toneMapped:false, color, depthWrite:false })); m.renderOrder = 1; m.frustumCulled = false;
      const s = px(fs)/FS, wh = cc.width*s, hh = cc.height*s*ky; m.scale.set(wh,hh,1); const base = FS*1.05*s*ky - hh/2; root.add(m); // base: baseline under the middle of the picture
      out.L.push({ m, x:-W/2 + (ar ? W/2 : (x0+w/2)*s), wd:w*s, base, y:0, vy:0, a:0, va:0, k:rnd() }); });
    words.push(out); return out;
  }
  function drown(w) { w.dead = 1e-3; }
  const kill = w => { w.L.forEach(l => { root.remove(l.m); l.m.material.map.dispose(); l.m.material.dispose(); }); words.splice(words.indexOf(w),1); };

  /* ---------- sizes ---------- */
  const g = { W:1, H:1 };
  function size(W, H, dpr, mirrorK) {
    const phone = W < 900; const Rpx = phone ? Math.min(.37*W, .178*H) : Math.min(.248*H, .185*W); const visH = H/Rpx, D = visH*2.35; Object.assign(g, { W, H, phone, visH, D, L0:phone ? .705 : .845, L1:phone ? .40 : .46, fy:phone ? .335 : .405 });
    R.setPixelRatio(dpr); R.setSize(W, H, false); cam.fov = 2*Math.atan(visH/2/D)*180/Math.PI; cam.aspect = W/H; cam.position.set(0,0,D); cam.updateProjectionMatrix(); cam.projectionMatrix.elements[9] = 2*HZ-1; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    X = visH*W/H/2*(D-ZB)/D*1.06; const nx = phone ? 46 : 92; if (nx !== NX || !topM) { NX = nx; } pool(); LU.uX.value = X; LU.uRes.value.set(W*dpr, H*dpr); LU.uCam.value.copy(cam.position); mir.setSize(Math.round(W*(mirrorK||.5)), Math.round(H*(mirrorK||.5)));
    const e = Math.max(visH*.62, visH*W/H*.62); Object.assign(sun.shadow.camera, { left:-e, right:e, top:e, bottom:-e, near:.1, far:40 }); sun.shadow.camera.updateProjectionMatrix();
  }
  const syOf = ml => g.L0 + (g.L1-g.L0)*ml/1000, yAt = (sy,z) => (HZ-sy)*g.visH*(g.D-z)/g.D, scr = (x,y,z) => [g.W/2 + x*g.D/(g.D-z)/g.visH*g.H, g.H*(HZ - y*g.D/(g.D-z)/g.visH)];

  /* ---------- time ---------- */
  let clock = 0, lvl = 0, lv = 0, flow = 0, foam = 0, prevMl = null, acc = 0, C = new V3(), Cv = new V3(), Sc = 1, tiltX = 0, tiltY = 0, squirt = 0, lastS = 0, bg = [1,1,1], deep = [1,1,1], fresh = true, dripT = 0;
  const eIO = t => t < .5 ? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2, eO = t => 1-Math.pow(1-t,3);
  const off = () => g.phone ? [.56,.38,-.44] : [1.0,.22,-.42];
  function pose(q, k, up) { // q: place in the life of one fruit. k: 0 front half, 1 back half
    const P = new V3(), A = new V3(), o = off(); const open = eIO(cl((q-.20)/.20)), inn = eO(cl((q+.14)/.26)), out = cl((q-.885)/.17), sd = k ? 1 : -1;
    P.y = (1-inn)*(g.visH*.62); A.x = (1-inn)*3.2; A.z = (1-inn)*1.1*sd;
    P.x += k ? lerp(.0,o[0],open) : lerp(0,-o[0]*.30,open); P.y += k ? o[1]*up*open : -.10*open; P.z += k ? o[2]*open : .40*open; P.x += sd*.10*Math.sin(Math.PI*cl(open));
    A.y = k ? lerp(-Math.PI/2,-.30,open) : lerp(Math.PI/2,.06,open); A.x += (k ? -.16 : -.05)*open; A.z += (k ? .32 : 0)*open;
    const e = out*out*(3-2*out); P.x += sd*e*(g.phone ? 3.2 : 5.4); P.y += e*1.9 - e*e*.4; P.z += e*1.0; A.z -= sd*e*2.3; A.y += sd*e*1.2;
    const s = ss(q,.40,.60)*(1-ss(q,.84,.93)); return { P, A, s: s*(k ? .55 : 1)*(.86+.14*Math.sin(q*52)), dry: ss(q,.5,.86) };
  }
  function burst(n, set) { const hf = set.h[0].g; for (let i = 0; i < n && drops.length < ND; i++) { const a = rnd()*6.283, r = Math.sqrt(rnd())*.8; tv.set(Math.cos(a)*r*.6, Math.sin(a)*r, .12).applyMatrix4(hf.matrixWorld); if (root.scale.y < 0) return; drops.push({ x:tv.x, y:tv.y, z:tv.z, vx:Math.cos(a)*(1+rnd()*2.2), vy:1.4+rnd()*2.8+Math.sin(a)*.8, vz:.4+rnd()*1.8, r:.010+.024*rnd()*rnd(), t:0 }); } }
  function step(dt, S) { // S: { ml, id, key, q, inC, avg, deep, bg, jump }
    clock += dt; if (prevMl === null) { prevMl = S.ml; lvl = S.ml; for (let k = 0; k < 3; k++) dye[k].fill(S.avg[k]); }
    const rate = (S.ml-prevMl)/dt; prevMl = S.ml; flow += (cl(rate/330) - flow)*(1-Math.exp(-dt*(rate/330 > flow ? 22 : 9)));
    lv += ((S.ml-lvl)*70 - lv*15)*dt; lvl += lv*dt; const yL = yAt(syOf(cl(lvl,-30,1040)), ZF); g.yL = yL;
    for (let k = 0; k < 3; k++) { bg[k] += (S.bg[k]-bg[k])*(1-Math.exp(-dt*11)); deep[k] += (S.deep[k]-deep[k])*(1-Math.exp(-dt*7)); }
    shade.material.color.set(S.ink); wet.color.setRGB(S.inC[0],S.inC[1],S.inC[2],THREE.SRGBColorSpace); wet.emissive.copy(wet.color);
    // place of the fruit: above the juice, it steps back as the glass fills
    const full = cl(lvl/1000), want = lerp(1, g.phone ? .72 : .58, ss(full,.12,1)); Sc += (want-Sc)*(1-Math.exp(-dt*8)); const f = F[S.id], fs = f.size*Sc;
    const ySurf = yL, cy = Math.max((HZ-g.fy)*g.visH, ySurf + (1.16+.34)*fs); const k9 = 1-Math.exp(-dt*9); C.y += ((fresh ? cy : cy)-C.y)*(fresh ? 1 : k9);
    // two sets of halves take turns
    const use = S.key % 2, A = sets[use], B = sets[1-use], kp = 1-Math.exp(-dt*20), press = S.press || 0;
    if (A.key !== S.key || A.h[0].id !== S.id) { A.key = S.key; A.snap = true; A.h.forEach(x => x.dress(S.id)); }
    for (const [st, q, live] of [[A, S.q, true], [B, S.q2, false]]) {
      const show = q !== null && q < 1.06 && q > -.14 && (live || S.id2); if (!live && show) { const kk = S.key2; if (st.key !== kk || st.h[0].id !== S.id2) { st.key = kk; st.snap = true; } st.h.forEach(x => x.dress(S.id2)); }
      st.h.forEach((hf,k) => { hf.g.visible = !!show; if (!show) return; const p = pose(q,k,1-.75*full), ff = F[hf.id].size*Sc; if (live) { p.s = cl(p.s + press*(k ? .25 : .5)*(1-p.s)); }
        p.P.multiplyScalar(ff); if (st.snap) { st.p[k].copy(p.P); st.r[k].copy(p.A); st.s[k] = p.s; } st.p[k].lerp(p.P,kp); st.r[k].lerp(p.A,kp); st.s[k] += (p.s-st.s[k])*(1-Math.exp(-dt*26));
        hf.u.uS.value = st.s[k]; hf.u.uDry.value = p.dry; const bob = Math.sin(clock*1.3+k)*.018; hf.g.position.copy(st.p[k]).add(C); hf.g.position.y += bob; hf.g.rotation.set(st.r[k].x+tiltX*.8, st.r[k].y+tiltY*.9, st.r[k].z+Math.sin(clock*.9+k*2)*.012, 'YXZ'); hf.g.scale.setScalar(ff); hf.g.updateMatrixWorld(); }); st.snap = false; }
    fresh = false;
    // juice leaves the lower rim
    const s0 = A.s[0]; const push = Math.max(0,(s0-lastS)/dt); lastS = s0; squirt += push*dt*26; while (squirt > 1) { squirt--; if (S.ml > 0 || press) burst(1, A); }
    const out = flow*ss(S.q,.40,.45)*(1-ss(S.q,.86,.92)); streams.forEach((s,k) => { s.hp = (s.hp+1)%180; const want = Math.round(clock*120); for (; s.n < want; s.n++) { s.i = (s.i+1)%180; s.hist[s.i] = out*(k ? .30 : 1)*(A.h[0].g.visible ? 1 : 0); } if (s.n === undefined) { s.n = want; s.i = 0; }
      const hf = A.h[k], rimY = -(1+.16*A.s[k])*.985; tv.set(k ? -.10 : .02, rimY, k ? .02 : -.04).applyMatrix4(hf.g.matrixWorld); const x0 = tv.x, y0 = tv.y+.07*fs, z0 = tv.z-.11*fs, y1 = yL+at(x0, k ? z0 : ZI)-.02, d = Math.max(.05,y0-y1), v0 = 1.5, zt = k ? z0-.1 : ZI, pos = s.m.geometry.attributes.position.array; let any = 0;
      if (S.geo) for (let i = 0; i <= SR; i++) { const u = i/SR, dd = d*u*u*.35+d*u*.65, vv = Math.sqrt(v0*v0+2*G*dd), tf = (vv-v0)/G, back = Math.min(170,Math.round(tf*120)), fl = s.hist[(s.i-back+360)%180]; let r = fl < .012 ? 0 : (.052+.125*Math.sqrt(fl))*Math.pow(v0/vv,.52)*(k ? .8 : 1)*fs/Math.max(.8,Sc); any = Math.max(any,r);
        const w1 = Math.sin(dd*7-clock*19+k)*.5+Math.sin(dd*15.7-clock*31)*.5; r *= 1+.13*w1*ss(u,.08,.5); const lip = Math.exp(-dd*dd*20), open = 1; const cx = x0+Math.sin(dd*3.1-clock*9)*.018*u, cz = lerp(z0,zt,ss(u,.12,.75)), wx = r*(1+.70*lip)*open, wz = r*(1+.2*lip)*open;
        for (let j = 0; j <= SS; j++) { const a = j/SS*6.28318, tw = Math.sin(a*3+dd*8-clock*14)*.09*u; const o = (i*(SS+1)+j)*3; pos[o] = cx+Math.cos(a)*wx*(1+tw); pos[o+1] = y0-dd; pos[o+2] = cz+Math.sin(a)*wz*(1+tw); } }
      if (S.geo) s.m.visible = any > 0; if (any > 0) { s.m.geometry.attributes.position.needsUpdate = true; s.m.geometry.computeVertexNormals(); const nn = s.m.geometry.attributes.normal.array; for (let i = 0; i <= SR; i++) { const a = i*(SS+1)*3, b = a+SS*3; for (let c = 0; c < 3; c++) nn[a+c] = nn[b+c] = (nn[a+c]+nn[b+c])/2; } }
      const endF = s.hist[(s.i-Math.min(170,Math.round((Math.sqrt(v0*v0+2*G*d)-v0)/G*120))+360)%180]; s.end = endF; if (endF > .02) { hit(x0+(rnd()-.5)*.08, zt+(rnd()-.5)*.08, -(3.4+8.5*Math.sin(clock*24+k*2))*endF*dt*9, .16); if (rnd() < endF*dt*34 && drops.length < ND) { const a = rnd()*6.283; drops.push({ x:x0+Math.cos(a)*.1, y:yL+.05, z:zt+Math.sin(a)*.1, vx:Math.cos(a)*(.4+rnd()*1.1), vy:1.3+rnd()*2.1, vz:Math.sin(a)*(.3+rnd()*.7), r:.009+.018*rnd(), t:0 }); } } if (!k) { LU.uFlow.value = endF; LU.uImp.value.set(x0,ZI); } });
    foam += ((streams[0].end || 0)*1.0-foam)*(1-Math.exp(-dt*((streams[0].end||0) > foam ? 5 : .55)));
    // one slow drop while nobody scrolls
    dripT += dt; if (flow < .02 && S.q > .40 && S.q < .9 && dripT > 1.15 && drops.length < ND && s0 > .02+0*S.ml) { dripT = 0; tv.set(0,-(1+.16*s0),0).applyMatrix4(A.h[0].g.matrixWorld); drops.push({ x:tv.x, y:tv.y-.03, z:ZI*.7, vx:0, vy:-.1, vz:0, r:.036, t:0 }); }
    for (let i = drops.length-1; i >= 0; i--) { const p = drops[i]; p.vy -= G*dt; p.x += p.vx*dt; p.y += p.vy*dt; p.z += p.vz*dt; p.t += dt; const inside = Math.abs(p.x) < X && p.z > ZB && p.z < ZF; if (inside && p.y < yL+at(p.x,p.z)) { hit(p.x,p.z,-Math.min(1.6,14*p.r*Math.abs(p.vy)*.5),.10); drops.splice(i,1); } else if (p.y < yL-3 || p.t > 3) drops.splice(i,1); }
    // letters float
    for (const w of [...words]) { if (w.dead) { w.dead += dt; w.y -= (.6+w.dead*9)*dt*w.cap; if (w.y < -w.cap*2.2) { kill(w); continue; } } else { w.vy += (-w.y*46 - w.vy*6.2)*dt; w.y += w.vy*dt; }
      for (const l of w.L) { const a = yL+at(l.x-l.wd*.3,ZL), b = yL+at(l.x+l.wd*.3,ZL), m = (a+b)/2 + (l.k-.5)*.05, sl = cl((b-a)/(l.wd*.6),-.5,.5); if (!l.on) { l.on = 1; l.y = m; } l.vy += ((m-l.y)*95-l.vy*9)*dt; l.y += l.vy*dt; l.va += ((sl*.55+Math.sin(clock*.8+l.k*9)*.018-l.a)*70-l.va*7)*dt; l.a += l.va*dt; l.m.position.set(l.x, l.y-w.sink+l.base+w.y+Math.sin(clock*1.1+l.k*6)*.012, ZL-l.k*.02); l.m.rotation.z = l.a; } }
    if (S.wave) hit(S.wave[0],S.wave[1],S.wave[2],.2);
    waves(dt); acc += dt; if (acc > 1/62) { mixStep(Math.min(acc,.03), LU.uFlow.value, S.inC, S.avg); acc = 0; }
    LU.uT.value = clock; LU.uFoam.value = cl(foam*1.15); LU.uDeep.value.set(...deep); g.C = C; g.fs = fs;
  }
  function draw() {
    const yL = g.yL, w = NX+1, P = topG.attributes.position.array, Nn = topG.attributes.normal.array, dx = 2*X/NX, dz = (ZF-ZB)/NZ;
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) { const k = j*w+i, o = k*3; P[o] = i*dx-X; P[o+1] = yL+h[k]; P[o+2] = ZB+j*dz; const sx = (h[k+(i<NX?1:0)]-h[k-(i?1:0)])/(2*dx), sz = (h[k+(j<NZ?w:0)]-h[k-(j?w:0)])/(2*dz), l = 1/Math.hypot(sx,1,sz); Nn[o] = -sx*l; Nn[o+1] = l; Nn[o+2] = -sz*l; }
    topG.attributes.position.needsUpdate = topG.attributes.normal.needsUpdate = true; const bot = yAt(1.02,ZF), B = wallG.attributes.position.array, A = wallG.attributes.aD.array; LU.uBot.value = yL-bot;
    for (let i = 0; i <= NX; i++) { const y = yL+h[NZ*w+i]; B[i*3] = B[(i+w)*3] = i*dx-X; B[i*3+1] = y; B[(i+w)*3+1] = bot; B[i*3+2] = B[(i+w)*3+2] = ZF; A[i] = 0; A[i+w] = y-bot; } wallG.attributes.position.needsUpdate = wallG.attributes.aD.needsUpdate = true;
    drops.forEach((p,i) => { const sp = Math.hypot(p.vx,p.vy,p.vz), st = 1+Math.min(1.6,sp*.16); tv.set(p.vx,p.vy,p.vz).normalize(); Q.setFromUnitVectors(UP,tv); ts.set(p.r/Math.sqrt(st),p.r*st,p.r/Math.sqrt(st)); M4.compose(tv.set(p.x,p.y,p.z),Q,ts); dm.setMatrixAt(i,M4); }); dm.count = drops.length; dm.instanceMatrix.needsUpdate = true;
    paintDye();
    // what the surface mirrors: the same scene upside down
    topM.visible = wallM.visible = shade.visible = false; root.scale.y = -1; root.position.y = 2*yL; root.updateMatrixWorld(true); R.setRenderTarget(mir); R.setClearColor(new THREE.Color().setRGB(bg[0],bg[1],bg[2],THREE.SRGBColorSpace),1); R.clear(); const sh = R.shadowMap.enabled; R.shadowMap.autoUpdate = false; R.render(scene,cam);
    root.scale.y = 1; root.position.y = 0; root.updateMatrixWorld(true); topM.visible = wallM.visible = shade.visible = true; R.setRenderTarget(null); R.setClearColor(0,0); R.clear(); if (touch) { if (turn++%2 === 0) R.shadowMap.needsUpdate = true; } else R.shadowMap.autoUpdate = true; R.render(scene,cam); dirty = false;
  }
  let turn = 0; if (touch) plain(scene);
  return { dpr(d) { R.setPixelRatio(d); R.setSize(g.W, g.H, false); LU.uRes.value.set(g.W*d, g.H*d); }, R, g, size, step, draw, word, drown, words, kill, syOf, scr, ready:first => Promise.all([loaded(first+'.webp'), loaded(first+'-b.webp'), loaded('peel.webp'), loaded('blush.webp')]), warm:ids => ids.forEach(grab), tilt(x,y) { tiltY = x; tiltX = y; }, get bg() { return bg; }, get deep() { return deep; }, get flow() { return flow; }, get level() { return lvl; }, get drops() { return drops.length; } };
}
