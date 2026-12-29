// The night, the mist and the bottle. Plain WebGL 2, no library.
// 1. a small fluid carries the mist, and the mist settles where the letters of the name are
// 2. the bottle is a block of glass with a ball of perfume in it: every point of it is followed through the glass with the real angles
const V = `#version 300 es
in vec2 a; out vec2 uv; void main(){ uv = a*.5+.5; gl_Position = vec4(a,0.,1.); }`;
const H = `#version 300 es
precision highp float; precision highp sampler2D; in vec2 uv; out vec4 o;
`;
const NOISE = `
float h1(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
`;
const CURL = H+`uniform sampler2D uV; uniform vec2 px; void main(){ float l=texture(uV,uv-vec2(px.x,0)).y,r=texture(uV,uv+vec2(px.x,0)).y,b=texture(uV,uv-vec2(0,px.y)).x,t=texture(uV,uv+vec2(0,px.y)).x; o=vec4(r-l-t+b,0,0,1); }`;
const VEL = H+NOISE+`uniform sampler2D uV,uC,uD; uniform vec2 px; uniform float dt,asp,time,wind,breeze; uniform vec4 pen,ptr,jet; uniform vec3 amt,rad; uniform vec2 jv; uniform sampler2D uM; uniform vec2 wr; uniform float tw,dur,dir,hold,calmv;
float blob(vec2 d,float r){ return exp(-dot(d,d)/(r*r)); }
void main(){
  vec2 v0=texture(uV,uv).xy, q=uv-dt*v0*vec2(1./asp,1.); vec2 v=texture(uV,q).xy*exp(-dt*.9); vec2 P=vec2(uv.x*asp,uv.y);
  float l=texture(uC,uv-vec2(px.x,0)).x,r=texture(uC,uv+vec2(px.x,0)).x,b=texture(uC,uv-vec2(0,px.y)).x,t=texture(uC,uv+vec2(0,px.y)).x,c=texture(uC,uv).x;
  vec2 f=vec2(abs(t)-abs(b),abs(l)-abs(r)); f/=length(f)+1e-4; v+=f*c*1.6*dt;
  float d=texture(uD,uv).a; v.y+=dt*d*.035;
  // a slow breeze that never stands still
  float s=time*.23; vec2 n=vec2(sin(P.y*9.+s*3.+2.*sin(P.x*5.-s)),cos(P.x*8.-s*2.3+2.*sin(P.y*6.+s*1.4))); v+=dt*breeze*n*.16; v.x+=dt*wind;
  v=mix(v,pen.zw,blob(P-pen.xy,rad.x)*amt.x); v=mix(v,ptr.zw,blob(P-ptr.xy,rad.y)*amt.y);
  vec2 e=P-jet.xy; float al=dot(e,jet.zw),cr=length(e-al*jet.zw),w=.012+max(al,0.)*.24; float J=step(0.,al)*exp(-cr*cr/(w*w))*exp(-al*2.6)*amt.z; v+=dt*jv*J;
  { float along=(P.x-wr.x)/max(wr.y-wr.x,.001); if(dir<0.) along=1.-along; float age=tw-dur*along-.22*vn(P*11.); float form=smoothstep(0.,.42,age); v*=exp(-dt*(texture(uM,uv).r*form*hold*6.+calmv*smoothstep(dur,dur+.9,tw))); }
  v*=smoothstep(0.,.03,uv.y)*smoothstep(1.,.985,uv.y); o=vec4(clamp(v,-4.,4.),0,1); }`;
const DIV = H+`uniform sampler2D uV; uniform vec2 px; void main(){ float l=texture(uV,uv-vec2(px.x,0)).x,r=texture(uV,uv+vec2(px.x,0)).x,b=texture(uV,uv-vec2(0,px.y)).y,t=texture(uV,uv+vec2(0,px.y)).y; o=vec4(.5*(r-l+t-b),0,0,1); }`;
const PRE = H+`uniform sampler2D uP,uB; uniform vec2 px; void main(){ float l=texture(uP,uv-vec2(px.x,0)).x,r=texture(uP,uv+vec2(px.x,0)).x,b=texture(uP,uv-vec2(0,px.y)).x,t=texture(uP,uv+vec2(0,px.y)).x; o=vec4((l+r+b+t-texture(uB,uv).x)*.25,0,0,1); }`;
const GRA = H+`uniform sampler2D uP,uV; uniform vec2 px; void main(){ float l=texture(uP,uv-vec2(px.x,0)).x,r=texture(uP,uv+vec2(px.x,0)).x,b=texture(uP,uv-vec2(0,px.y)).x,t=texture(uP,uv+vec2(0,px.y)).x; o=vec4(texture(uV,uv).xy-.5*vec2(r-l,t-b),0,1); }`;
const DYE = H+NOISE+`uniform sampler2D uV,uD,uM; uniform float dt,asp,time,tw,dur,dir,hold,loose,veil,soft,fill; uniform vec2 wr; uniform vec4 pen,jet; uniform vec3 amt,rad,col;
void main(){
  vec2 v=texture(uV,uv).xy; vec4 d=texture(uD,uv-dt*v*vec2(1./asp,1.)); vec2 P=vec2(uv.x*asp,uv.y);
  vec2 w=.0036*vec2(sin(P.y*31.+time*.9)+sin(P.y*13.-time*.6+P.x*9.),sin(P.x*27.-time*.8)+cos(P.x*12.+time*.5+P.y*7.));
  vec2 mu=uv+w*vec2(1./asp,1.)*loose; float m=mix(texture(uM,mu).r,textureLod(uM,mu,soft).r,.62);
  float along=(P.x-wr.x)/max(wr.y-wr.x,.001); if(dir<0.) along=1.-along; float age=tw-dur*along-.22*vn(P*11.); float form=smoothstep(0.,.42,age);
  float nz=vn(P*19.+vec2(time*.22,-time*.34))*.6+vn(P*43.-vec2(time*.3,time*.5))*.4; float m0=m; m=smoothstep(.18,.86,m+(nz-.5)*.55*loose)*smoothstep(.03,.22,m0); float want=m*form*hold*(.72+.62*nz);
  float up=max(want-d.a,0.)*(1.-exp(-dt*9.)); d+=vec4(col,1.)*up;
  d*=exp(-dt*mix(loose*(1.05+1.5*smoothstep(dur*.9,dur+.7,tw)),.10,m*form*hold));
  vec2 e=P-pen.xy; d+=vec4(col,1.)*dt*amt.x*exp(-dot(e,e)/(rad.z*rad.z))*(.6+.8*vn(P*22.+time*3.));
  e=P-jet.xy; float al=dot(e,jet.zw),cr=length(e-al*jet.zw),wd=.007+max(al,0.)*.20; d+=vec4(col,1.)*dt*amt.z*step(0.,al)*exp(-cr*cr/(wd*wd))*exp(-al*6.)*.9;
  // thin mist that lies in the lower part of the picture
  float low=veil*max(smoothstep(.62,.0,uv.y),fill)*vn(vec2(P.x*4.4+time*.05,P.y*9.-time*.07))*vn(vec2(P.x*9.-time*.04,P.y*19.)); d+=vec4(col,1.)*max(low-d.a,0.)*(1.-exp(-dt*.7));
  o=max(d,0.); }`;
const BG = `uniform vec3 b0,b1,lk; uniform vec2 gl; uniform float gr; vec3 ground(vec2 P,float asp){ float d=length((P-gl)*vec2(1.,.86)); float g=exp(-d*d/(gr*gr)); vec3 c=mix(b0,b1,g*.92+.08); return c; }`;
const LIT = H+NOISE+BG+`uniform sampler2D uD,uV; uniform float asp,k,time,rough,shade,fk; uniform vec3 mg; uniform vec2 L;
void main(){ vec4 d=texture(uD,uv); vec2 P=vec2(uv.x*asp,uv.y); vec2 fl=texture(uV,uv).xy; float a=d.a; vec3 c=d.rgb/max(a,1e-3); { vec2 q=P*21.-fl*1.6+vec2(-time*.10,-time*.40); float n=vn(q)*.42+vn(mat2(.8,.6,-.6,.8)*q*2.4+3.1-vec2(time*.2,time*.3))*.33+vn(mat2(.6,-.8,.8,.6)*q*5.6-vec2(time*.5,time*.4))*.25; a*=mix(1.,.55+.9*n,rough*mix(.55,1.,smoothstep(1.2,.2,a))); } float s=0.; vec2 st=L*vec2(1./asp,1.);
  float jt=h1(gl_FragCoord.xy+fract(time)*0.)-.5; for(int i=1;i<7;i++){ float f=float(i)+jt*.95; s+=texture(uD,uv+st*f*f*.0036).a*(.55+f*.25); }
  float T=exp(-s*shade); float g=a-texture(uD,uv+st*.012).a; float al=1.-exp(-a*k); vec3 bg=ground(P,asp);
  vec3 cw=mix(c,vec3(dot(c,vec3(.4)))+vec3(.42,.40,.42),.26*T); vec3 dusk=c*.16+b1*1.55+bg*.25; vec3 lit=mix(dusk,cw*1.38,clamp(T*1.06-.04,0.,1.))+cw*max(g,0.)*.5+lk*max(g,0.)*T*.3; lit*=fk; { float md=length(P-gl); vec3 mm=mg*(exp(-md*md*22.)+.35*exp(-md*3.2)); lit+=mm*(.35+.9*T); bg+=mm*.10; } o=vec4(mix(bg,lit,al),al); }`;
const FIN = H+NOISE+BG+`uniform sampler2D uL,uT; uniform vec2 res,bc; uniform float asp,bs,press,time,seed,show,front,lvl,tube,bare,cardAll; uniform vec3 rot; uniform vec3 sig,liq,key,card,ink; uniform vec3 view; uniform float tone;
const float D=4.6, ZB=1.5; const vec3 EYE=vec3(0.,.42,D);
mat3 M; // world to bottle
vec3 back(vec3 p,vec3 d){ float t=(p.z+ZB)/max(-d.z,.02); vec2 h=p.xy+d.xy*t; vec2 q=(h*D+EYE.xy*ZB)/(D+ZB); vec2 P=bc+q*bs; vec2 u=clamp(vec2(P.x/asp,P.y),.002,.998); return texture(uL,u).rgb; }
float box2(vec3 d,vec3 c,vec3 r,vec3 u,vec2 s,float e){ float w=dot(d,c); if(w<.05) return 0.; vec2 q=vec2(dot(d,r),dot(d,u))/w; q=abs(q); return smoothstep(s.x+e,s.x-e,q.x)*smoothstep(s.y+e,s.y-e,q.y)*(.42+.58*smoothstep(-s.y,s.y,dot(d,u)/w))*(.5+.5*smoothstep(s.x,-s.x,dot(d,r)/w)); }
vec3 env(vec3 p,vec3 d,float r){
  vec3 c=mix(b0*.55,b1*.8,smoothstep(-.7,.9,d.y));
  c+=key*2.6*box2(d,normalize(vec3(-.86,.30,.42)),normalize(vec3(.42,0.,.86)),vec3(0.,1.,0.),vec2(.24,.95),.05+r);
  c+=key*.55*box2(d,normalize(vec3(-.30,.12,.95)),normalize(vec3(.95,0.,.30)),vec3(0.,1.,0.),vec2(.05,.8),.04+r);
  c+=lk*2.4*box2(d,normalize(vec3(.92,.12,.12)),normalize(vec3(-.12,0.,.92)),vec3(0.,1.,0.),vec2(.10,1.1),.05+r);
  c+=key*1.5*box2(d,normalize(vec3(.1,.95,-.2)),vec3(1.,0.,0.),normalize(vec3(0.,.2,.95)),vec2(.55,.34),.10+r);
  if(d.z<-.02) c=mix(c,back(p,d),smoothstep(-.02,-.30,d.z)); return c; }
vec3 W(vec3 v){ return v*M; } // bottle to world
const vec3 HB=vec3(.5,.5,.5); const float RB=.105, RS=.392; const vec3 CS=vec3(0.,-.005,0.);
float rbox(vec3 ro,vec3 rd,vec3 sz,float ra){ // rounded box, exact (after Inigo Quilez)
  vec3 m=1./rd,n=m*ro,k=abs(m)*(sz+ra),t1=-n-k,t2=-n+k; float tN=max(max(t1.x,t1.y),t1.z),tF=min(min(t2.x,t2.y),t2.z); if(tN>tF||tF<0.) return -1.; float t=tN;
  vec3 p=ro+t*rd,s=sign(p); ro*=s; rd*=s; p*=s; p-=sz; p=max(p.xyz,p.yzx); if(min(min(p.x,p.y),p.z)<0.) return t;
  vec3 oc=ro-sz,dd=rd*rd,oo=oc*oc,od=oc*rd; float r2=ra*ra; t=1e20; { float b=od.x+od.y+od.z,c=oo.x+oo.y+oo.z-r2,h=b*b-c; if(h>0.) t=-b-sqrt(h); }
  { float a=dd.y+dd.z,b=od.y+od.z,c=oo.y+oo.z-r2,h=b*b-a*c; if(h>0.){ h=(-b-sqrt(h))/a; if(h>0.&&h<t&&abs(ro.x+rd.x*h)<sz.x) t=h; } }
  { float a=dd.z+dd.x,b=od.z+od.x,c=oo.z+oo.x-r2,h=b*b-a*c; if(h>0.){ h=(-b-sqrt(h))/a; if(h>0.&&h<t&&abs(ro.y+rd.y*h)<sz.y) t=h; } }
  { float a=dd.x+dd.y,b=od.x+od.y,c=oo.x+oo.y-r2,h=b*b-a*c; if(h>0.){ h=(-b-sqrt(h))/a; if(h>0.&&h<t&&abs(ro.z+rd.z*h)<sz.z) t=h; } }
  return t>1e19?-1.:t; }
vec3 nbox(vec3 p,vec3 sz){ return normalize(sign(p)*max(abs(p)-sz,0.)); }
bool cyl(vec3 ro,vec3 rd,float y0,float y1,float R,inout float tb,out vec3 n){
  float a=dot(rd.xz,rd.xz),b=dot(ro.xz,rd.xz),c=dot(ro.xz,ro.xz)-R*R,h=b*b-a*c; bool k=false; n=vec3(0.,1.,0.); if(h<0.) return false; h=sqrt(h); float t=(-b-h)/a,y=ro.y+t*rd.y; float bv=min(.022,(y1-y0)*.3);
  if(t>1e-3&&t<tb&&y>y0&&y<y1){ tb=t; vec3 p=ro+t*rd; n=vec3(p.x/R,0.,p.z/R); n=normalize(n+vec3(0.,1.,0.)*(pow(smoothstep(y1-bv,y1,y),2.)*1.4-pow(smoothstep(y0+bv,y0,y),2.)*1.4)); k=true; }
  float yc=rd.y<0.?y1:y0; t=(yc-ro.y)/rd.y; vec2 q=ro.xz+t*rd.xz; float l=length(q); if(t>1e-3&&t<tb&&l<R){ tb=t; n=normalize(vec3(0.,rd.y<0.?1.:-1.,0.)+vec3(q.x,0.,q.y)/R*pow(smoothstep(R-bv,R,l),2.)*1.4); k=true; } return k; }
// the metal parts: ring, stem, spray head. Colour in the last three values of the result
bool metal(vec3 ro,vec3 rd,inout float tb,out vec3 col,float px){
  vec3 n,nn; bool k=false; float id=0.; float t=tb;
  if(cyl(ro,rd,.50,.60,.172,t,nn)){ k=true; n=nn; id=1.; }
  if(cyl(ro,rd,.60,.70,.062,t,nn)){ k=true; n=nn; id=2.; }
  float py=press*.052; if(cyl(ro,rd,.662-py,.94-py,.128,t,nn)){ k=true; n=nn; id=3.; }
  if(!k) return false; tb=t; vec3 p=ro+t*rd; vec3 F=vec3(1.,.80,.55); float ao=1.;
  if(id==1.){ if(abs(n.y)<.2){ float an=atan(p.z,p.x),g=sin(an*88.); n=normalize(n+vec3(-p.z,0.,p.x)/.172*g*.42*smoothstep(.02,.004,px)*smoothstep(.505,.52,p.y)*smoothstep(.595,.58,p.y)); } ao=n.y>.5?smoothstep(.05,.15,length(p.xz)):1.; ao*=.6+.4*smoothstep(.5,.54,p.y); }
  if(id==2.) ao=.45;
  if(id==3.) ao=.55+.45*smoothstep(.66,.72,p.y+py);
  vec3 wn=W(n),wd=W(rd),wr=reflect(wd,wn); vec3 e=env(W(p),wr,.10); float fr=pow(1.-max(dot(-wd,wn),0.),5.); col=(e*1.25*mix(F,vec3(1.),fr)+F*key*(.05+.13*max(dot(wn,normalize(vec3(-.5,.6,.6))),0.)))*ao;
  if(id==3.){ vec3 hd=M*normalize(vec3(HX,.0,HZ)); vec2 q=vec2(dot(p.xz,vec2(hd.z,-hd.x)),p.y+py-.835); float r=length(q); if(dot(p.xz,hd.xz)>0.&&abs(n.y)<.3){ float a=px*1.2; vec3 w=vec3(.93,.90,.96)*(.16+.5*max(dot(wn,normalize(vec3(-.6,.5,.6))),0.))*key; col=mix(col,vec3(.02),smoothstep(.040+a,.040-a,r)*.7); col=mix(col,w,smoothstep(.034+a,.034-a,r)); col=mix(col,vec3(.004),smoothstep(.0085+a,.0085-a,r)); } }
  return true; }
float schl(float c){ float x=1.-c; return .04+.96*x*x*x*x*x; }
float fres(float ci,float e){ float s2=(1.-ci*ci)/(e*e); if(s2>=1.) return 1.; float ct=sqrt(1.-s2),a=(ci-e*ct)/(ci+e*ct),b=(e*ci-ct)/(e*ci+ct); return .5*(a*a+b*b); }
vec4 label(vec3 p){ if(p.z<.497) return vec4(0.); vec2 u=p.xy/vec2(.56,.14)+vec2(.5,.5+.03/.14); if(u.x<0.||u.y<0.||u.x>1.||u.y>1.) return vec4(0.); return vec4(texture(uT,u).a); }
// returns colour and cover
vec4 bottle(vec2 q,float px){
  vec3 ro=EYE,rd=normalize(vec3(q,0.)-EYE); vec3 r0=M*ro,d=M*rd;
  if(bare>.5){ vec3 oc=r0-CS; float b=dot(oc,d),c=dot(oc,oc)-RS*RS,h=b*b-c; if(h<0.) return vec4(0.); vec3 p=r0+d*(-b-sqrt(h)),m=normalize(p-CS); float ci=max(dot(-d,m),0.),F=schl(ci); vec3 x=refract(d,m,1./1.365); float len=-2.*dot(p-CS,x); vec3 p2=p+x*len,m2=normalize(p2-CS); vec3 y=normalize(refract(x,-m2,1.365)); vec3 e=env(W(p2),W(y),.2); float ga=max(dot(W(m2),normalize(vec3(.62,-.52,-.35))),0.);
    vec3 col=env(W(p),W(reflect(d,m)),.05)*F+(1.-F)*exp(-sig*len)*(e+card*(.55+.45*smoothstep(.0,.8,ci)))+liq*card*.30*pow(ga,3.); vec2 sw=m.xy*3.1+vec2(time*.05,0.)+1.1*vec2(vn(m.xy*4.+time*.07),vn(m.yx*4.-time*.05)); col*=.66+.40*vn(sw)+.20*vn(sw*2.7); return vec4(col*mix(.30,1.,smoothstep(.0,.42,ci)),smoothstep(.0,.05,ci)); }
  float tm=1e9; vec3 mc; bool hm=metal(r0,d,tm,mc,px); vec3 sz=HB-RB; float t=rbox(r0,d,sz,RB);
  if(t<0.||tm<t){ return hm?vec4(mc,1.):vec4(0.); }
  vec3 p=r0+d*t,n=nbox(p,sz); float ci=max(dot(-d,n),0.),F=schl(ci); vec3 rf=reflect(d,n); vec3 col=vec3(0.),rc; float t2=1e9;
  if(n.y>.4&&metal(p+n*.002,rf,t2,rc,px)) col=rc*F; else col=env(W(p),W(rf),.0)*F;
  vec4 lb=label(p); if(lb.a>.0){ col=mix(col,ink+F*env(W(p),W(rf),.2),lb.a); }
  vec3 th=vec3((1.-F)*(1.-lb.a)); vec3 x=refract(d,n,1./1.5); bool drunk=false;
  for(int i=0;i<6;i++){
    vec3 bo=p+x*4.; float te=4.-rbox(bo,-x,sz,RB); vec3 oc=p-CS; float b=dot(oc,x),c=dot(oc,oc)-RS*RS,h=b*b-c; float ts=h>0.?-b-sqrt(h):-1.;
    if(ts>1e-3&&ts<te){ // into the ball
      th*=exp(-ts*vec3(.10,.13,.06)); p+=x*ts; drunk=true; vec3 m=normalize(p-CS); bool wet=p.y<lvl; float e=wet?1.5/1.365:1.5; float f=fres(max(dot(-x,m),0.),1./e); if(f>.999){ x=reflect(x,m); p+=m*.0005; continue; }
      col+=th*f*env(W(p),W(reflect(x,m)),.02)*.8; th*=1.-f; x=normalize(refract(x,m,e)); float len=0.; vec3 pi=p;
      for(int j=0;j<3;j++){ // through the perfume, and the air above it
        vec3 os=p-CS; float bs2=dot(os,x),tt=-bs2+sqrt(max(bs2*bs2-dot(os,os)+RS*RS,0.)); float ty=abs(x.y)>1e-4?(lvl-p.y)/x.y:-1.;
        if(ty>1e-3&&ty<tt){ if(wet) len+=ty; p+=x*ty; vec3 un=vec3(0.,wet?-1.:1.,0.); float ee=wet?1.365:1./1.365; float ff=fres(abs(x.y),1./ee); if(ff>.98||ff>.45&&wet){ x=reflect(x,un); } else { col+=th*exp(-sig*len)*ff*env(W(p),W(reflect(x,un)),.05); x=normalize(refract(x,un,ee)); th*=1.-ff; wet=!wet; } p+=x*1e-4; }
        else { if(wet) len+=tt; p+=x*tt; break; } }
      // the thin tube of the pump
      { vec3 a=pi,dd=normalize(p-pi); float aa=dot(dd.xz,dd.xz),b1_=dot(a.xz,dd.xz),c1=dot(a.xz,a.xz),L=sqrt(max(c1-b1_*b1_/max(aa,1e-4),0.)); float tq=-b1_/max(aa,1e-4); if(tube>.5&&tq>0.&&tq<length(p-pi)){ float ty=a.y+dd.y*tq; if(ty>-.33){ float r=L/.021; float g=smoothstep(1.+px/.02,1.-px/.02,r); th*=1.-g*(.18+.5*smoothstep(.55,.95,r)); col+=th*g*smoothstep(.45,.2,abs(r-.45))*liq*.10; } } }
      vec3 ab=exp(-sig*len); m=normalize(p-CS); vec3 wp=W(m);
      // light of the lamp gathered by the ball on its far side
      float ga=max(dot(wp,normalize(vec3(.62,-.52,-.35))),0.); col+=th*liq*key*(1.-exp(-len*3.2))*(.055+1.35*pow(ga,5.)+.30*pow(ga,2.));
      th*=ab; e=wet?1.365/1.5:1./1.5; f=fres(max(dot(x,m),0.),1./e); vec3 nx=refract(x,-m,e); if(dot(nx,nx)<.1) nx=reflect(x,-m); x=normalize(nx); th*=1.-min(f,.9); p+=x*1e-3; continue; }
    p+=x*te; th*=exp(-te*vec3(.10,.13,.06)); vec3 m=nbox(p,sz); float co=max(dot(x,m),0.); float f=fres(co,1./1.5);
    if(m.y>.8&&length(p.xz)<.17){ col+=th*vec3(1.,.8,.55)*(.10*key+.25*env(W(p),W(reflect(x,-m)),.3)); th*=0.; break; }
    if(f>.999){ x=reflect(x,-m); p+=x*1e-3; continue; }
    vec4 l2=i<2?label(p):vec4(0.); vec3 y=normalize(refract(x,-m,1.5)); vec3 wy=W(y),wp=W(p); vec3 e=env(wp,wy,.0); if(i>2) e=mix(e,env(wp,wy,.5),.8); if(wy.z<-.1){ vec2 hq=wp.xy+wy.xy*(wp.z+ZB)/-wy.z; e+=card*exp(-dot(hq,hq)*1.1)*(drunk?1.:cardAll); }
    e=mix(e,ink,l2.a*.9); col+=th*(1.-f)*e; th*=f; if(max(th.x,max(th.y,th.z))<.03) break; x=reflect(x,-m); p+=x*1e-3; }
  col+=th*b0*.5; return vec4(col,1.); }
vec3 knee(vec3 c){ c*=tone; vec3 h=max(c-.72,0.); return min(c,.72)+.28*(1.-exp(-h/.42)); }
void main(){
  vec2 P0=vec2(uv.x*asp,uv.y), P=vec2(asp*.5,.5)+view.xy+(P0-vec2(asp*.5,.5))/view.z; vec2 u=vec2(P.x/asp,P.y); vec4 l=texture(uL,clamp(u,.001,.999)); vec3 c=l.rgb;
  float px=1./(res.y*bs*view.z);
  if(show>0.){ vec2 q=(P-bc)/bs; if(abs(q.x)<.86&&q.y>-.80&&q.y<1.12){ float cy=cos(rot.x),sy=sin(rot.x),cp=cos(rot.y),sp=sin(rot.y),cr=cos(rot.z),sr=sin(rot.z);
      mat3 Y=mat3(cy,0.,-sy, 0.,1.,0., sy,0.,cy),X=mat3(1.,0.,0., 0.,cp,sp, 0.,-sp,cp),Z=mat3(cr,sr,0., -sr,cr,0., 0.,0.,1.); M=transpose(Z*X*Y);
      vec3 s=vec3(0.); float al=0.; for(int i=0;i<AA;i++){ float f=float(i); vec2 j=AA==1?vec2(0.):(vec2(fract(f*.5+.25),fract(f*.25+.125+.5*mod(f,2.)*.5))-.5); vec4 b=bottle(q+j*px,px); s+=b.rgb*b.a; al+=b.a; } s/=float(AA); al/=float(AA);
      float fa=texture(uL,clamp(u+vec2(.013,-.017),.001,.999)).a,fr=front<=1.?fa*front:smoothstep(.13,.46,fa)*(front-1.); vec3 bc3=mix(s/max(al,.001),l.rgb*(front<=1.?1.:.62),fr); c=mix(c,bc3,al*show); } }
  c=knee(c); c=pow(max(c,0.),vec3(1./2.2)); c+=(h1(gl_FragCoord.xy+seed*61.7)-.5)*GRAIN; o=vec4(c,1.); }`;
const DV = `#version 300 es
in vec4 d; uniform float asp,pr; uniform vec3 view; out float b; void main(){ vec2 P=(d.xy-view.xy-vec2(asp*.5,.5))*view.z+vec2(asp*.5,.5); gl_Position=vec4(P.x/asp*2.-1.,P.y*2.-1.,0.,1.); gl_PointSize=max(1.,d.z*pr*view.z); b=d.w; }`;
const DF = `#version 300 es
precision mediump float; in float b; uniform vec3 col; out vec4 o; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=smoothstep(1.,.2,r)*b; o=vec4(col*a,a*.0); }`;

export function makeMist(canvas, { still = false, phone = false, aa = 1, grain = 1.6, fine = 1 } = {}) {
  const g = canvas.getContext('webgl2', { alpha:false, antialias:false, powerPreference:'high-performance', preserveDrawingBuffer:!!still }); if (!g) return null;
  if (!g.getExtension('EXT_color_buffer_float') && !g.getExtension('EXT_color_buffer_half_float')) return null; g.getExtension('OES_texture_float_linear');
  const HD = [.62, .78], quad = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, quad); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), g.STATIC_DRAW);
  const prog = (v, f) => { const p = g.createProgram(); for (const [t,s] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]) { const h = g.createShader(t); g.shaderSource(h, s); g.compileShader(h); g.attachShader(p, h); p[t] = h; } g.bindAttribLocation(p, 0, 'a'); g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getShaderInfoLog(p[g.FRAGMENT_SHADER]) || g.getShaderInfoLog(p[g.VERTEX_SHADER]) || g.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = g.getProgramParameter(p, g.ACTIVE_UNIFORMS); i < n; i++) { const a = g.getActiveUniform(p, i); u[a.name] = [g.getUniformLocation(p, a.name), a.type]; } return { p, u }; };
  const fin = n => prog(V, FIN.replaceAll('AA', String(n)).replace('HX', HD[0].toFixed(3)).replace('HZ', HD[1].toFixed(3)).replace('GRAIN', (grain/255).toFixed(5)));
  const K = { curl:prog(V,CURL), vel:prog(V,VEL), div:prog(V,DIV), pre:prog(V,PRE), gra:prog(V,GRA), dye:prog(V,DYE), lit:prog(V,LIT), fin:fin(aa), dro:prog(DV,DF) }; let finSharp = null;
  const tex = (w, h, ifmt, fmt, type, fl) => { const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, ifmt, w, h, 0, fmt, type, null); for (const [k,v] of [[g.TEXTURE_MIN_FILTER,fl],[g.TEXTURE_MAG_FILTER,fl],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); const f = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, f); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); g.clearColor(0,0,0,0); g.clear(g.COLOR_BUFFER_BIT); return { t, f, w, h }; };
  const pair = (...a) => { let x = tex(...a), y = tex(...a); return { get r() { return x; }, get w() { return y; }, swap() { [x,y] = [y,x]; }, free() { for (const q of [x,y]) { g.deleteTexture(q.t); g.deleteFramebuffer(q.f); } } }; };
  const pic = src => { const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, src); g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE); return t; };
  function run(k, to, U, vp) { g.bindFramebuffer(g.FRAMEBUFFER, to ? to.f : null); g.viewport(0, 0, vp ? vp[0] : to.w, vp ? vp[1] : to.h); g.useProgram(k.p); let n = 0; for (const a in k.u) { const [loc,ty] = k.u[a], v = U[a]; if (v === undefined) continue; if (ty === g.SAMPLER_2D) { g.activeTexture(g.TEXTURE0+n); g.bindTexture(g.TEXTURE_2D, v.t || v); g.uniform1i(loc, n++); } else if (ty === g.FLOAT) g.uniform1f(loc, v); else if (ty === g.FLOAT_VEC2) g.uniform2fv(loc, v); else if (ty === g.FLOAT_VEC3) g.uniform3fv(loc, v); else g.uniform4fv(loc, v); } if (k !== K.dro) { g.bindBuffer(g.ARRAY_BUFFER, quad); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.drawArrays(g.TRIANGLES, 0, 3); } }

  let W = 1, H = 1, asp = 1, vel, dye, prs, cur, dvg, lit, mask = pic(document.createElement('canvas')), lab = mask, box = null;
  const lin = h => [1,3,5].map(i => Math.pow(parseInt(h.slice(i,i+2),16)/255, 2.2)), mix = (a,b,t) => a.map((v,i) => v+(b[i]-v)*t);
  const N = 260, dp = new Float32Array(N*4), dv = new Float32Array(N*2), dl = new Float32Array(N), dbuf = g.createBuffer(); let dn = 0;
  let rs = 7; const rnd = () => (rs = (rs*16807)%2147483647)/2147483647;
  const S = { t:0, tw:99, dur:1, dir:1, hold:0, wr:[0,1], loose:1, veil:.55, breeze:1, wind:0, bs:.3, bc:[.5,.4], rot:[.35,0,0], spin:0, press:0, pressV:0, down:0, col:[1,.6,.3], now:null, to:null, mixT:1, ptr:[0,0,0,0], pa:0, jetT:9, jetLen:.42, view:[0,0,1], show:1, front:.42, lvl:.30, tone:1, writeT:9, pen:[0,0,0,0], frozen:false, rough:1, shade:.30, fill:0, tube:1, fk:1, mixD:1.1, mg:[0,0,0], bare:0, cardAll:1, soft:2.8, dens:1.45, calmv:1.1, ink:[.02,.0,.05] };
  const look = p => ({ b0:lin(p.b0), b1:lin(p.b1), fog:lin(p.fog), liq:lin(p.liq), key:lin(p.key).map(v => v*(p.kp ?? 1)), lk:lin(p.lk), card:lin(p.card).map(v => v*(p.cp ?? 1)), sig:lin(p.liq).map(v => -Math.log(Math.max(v,.004))/.70*(p.thick ?? 1)) });
  const cur2 = () => { if (S.mixT >= 1) return S.to; const e = S.mixT*S.mixT*(3-2*S.mixT), o = {}; for (const k in S.to) o[k] = mix(S.now[k], S.to[k], e); return o; };
  const proj = p => { const k = 4.6/(4.6-p[2]); return [S.bc[0]+S.bs*(p[0]*k), S.bc[1]+S.bs*(.42+(p[1]-.42)*k)]; };
  const nozzle = () => { const l = Math.hypot(HD[0],HD[1]); return proj([.128*HD[0]/l, .835-S.press*.052, .128*HD[1]/l]); };
  function size(w, h, dpr) {
    const s = Math.round(w*dpr), r = Math.round(h*dpr); if (canvas.width !== s || canvas.height !== r) { canvas.width = s; canvas.height = r; } if (w === W && h === H && vel) return; W = w; H = h; const na = w/h, f = (phone ? .8 : 1)*fine; asp = na;
    const sv = (na < 1 ? 168 : 112)*Math.min(f, 1.25), dy = (na < 1 ? 720 : 470)*f, hw = [g.RGBA16F, g.RGBA, g.HALF_FLOAT, g.LINEAR]; [vel,dye,prs].forEach(p => p && p.free()); for (const q of [cur,dvg,lit]) if (q) { g.deleteTexture(q.t); g.deleteFramebuffer(q.f); }
    const a = [Math.round(sv*na), Math.round(sv)], b = [Math.round(dy*na), Math.round(dy)]; vel = pair(...a, ...hw); prs = pair(...a, ...hw); cur = tex(...a, ...hw); dvg = tex(...a, ...hw); dye = pair(...b, ...hw); lit = tex(...b, ...hw);
  }
  // a word: canvas with the letters in white, and the rectangle they fill (in parts of the height, y up)
  function word(cv, rect, rtl) { g.deleteTexture(mask); mask = pic(cv); S.wr = [rect.x0, rect.x1]; box = rect; S.dir = rtl ? -1 : 1; }
  // the pump is pressed: mist leaves the head, flies to the beginning of the word and writes it
  function spray({ dur = 1.05, power = 1 } = {}) { S.down = .16; S.jetT = 0; S.writeT = 0; S.dur = dur; S.tw = -.42; S.hold = 1; S.power = power; for (let i = 0; i < N; i++) { dl[i] = -.05-rnd()*S.jetLen; } dn = N; }
  function settle() { S.tw = 9; S.hold = 1; S.writeT = 9; }
  const bez = (a,b,c,t) => [0,1].map(i => (1-t)*(1-t)*a[i]+2*t*(1-t)*b[i]+t*t*c[i]);
  function penAt(t) { const T0 = .42, n = nozzle(), r = box, x0 = S.dir > 0 ? r.x0 : r.x1, x1 = S.dir > 0 ? r.x1 : r.x0, my = (r.y0+r.y1)/2, h = (r.y1-r.y0)/2; const st = [x0, my]; if (t < T0) { const e = Math.max(0, (t-.04)/(T0-.04)); return bez(n, [n[0]+(x0-n[0])*.45, Math.max(n[1],my)+h*1.25], st, e*e*(3-2*e)*.6+e*.4); } const e = (t-T0)/S.dur; return [x0+(x1-x0)*e, my+Math.sin(e*Math.PI*2*(r.n||4)+.2)*h*.72*Math.min(1,e*12)]; }
  function step(dt) {
    S.t += dt; S.tw += dt; if (S.mixT < 1) S.mixT = Math.min(1, S.mixT+dt/S.mixD); if (S.down > 0) S.down -= dt; { const k = S.down > 0 ? 1 : 0; S.pressV += ((k-S.press)*900-S.pressV*42)*dt; S.press = Math.max(0, S.press+S.pressV*dt); }
    let pen = [0,0,0,0], pa = 0; if (S.writeT < .42+S.dur && box) { const a = penAt(S.writeT), b = penAt(S.writeT+dt); pen = [b[0],b[1],(b[0]-a[0])/dt*.55,(b[1]-a[1])/dt*.55]; pa = 1; S.writeT += dt; S.pen = pen; }
    const jo = S.jetT < S.jetLen ? Math.min(1, S.jetT*30)*(S.power||1) : 0; S.jetT += dt; const nz = nozzle(), tgt = box ? penAt(.2) : [nz[0],nz[1]+.2]; let jd = [tgt[0]-nz[0], tgt[1]-nz[1]]; const jl = Math.hypot(...jd)||1; jd = jd.map(v => v/jl);
    const c = cur2(), px = [1/vel.r.w, 1/vel.r.h], u = box ? (box.y1-box.y0) : .2;
    run(K.curl, cur, { uV:vel.r, px });
    run(K.vel, vel.w, { uV:vel.r, uC:cur, uD:dye.r, px, dt, asp, time:S.t, wind:S.wind, breeze:S.breeze, pen, ptr:S.ptr, jet:[...nz,...jd], jv:jd.map(v => v*16), amt:[pa*.55, Math.min(1,S.pa), jo], rad:[u*.34, .075, .02], uM:mask, wr:S.wr, tw:S.tw, dur:S.dur, dir:S.dir, hold:S.hold, calmv:S.calmv }); vel.swap(); S.pa *= Math.exp(-dt*9);
    run(K.div, dvg, { uV:vel.r, px }); for (let i = 0; i < (phone ? 9 : 14); i++) { run(K.pre, prs.w, { uP:prs.r, uB:dvg, px }); prs.swap(); } run(K.gra, vel.w, { uP:prs.r, uV:vel.r, px }); vel.swap();
    run(K.dye, dye.w, { uV:vel.r, uD:dye.r, uM:mask, dt, asp, time:S.t, tw:S.tw, dur:S.dur, dir:S.dir, hold:S.hold, soft:S.soft, fill:S.fill, loose:S.loose, veil:S.veil, wr:S.wr, pen, jet:[...nz,...jd], amt:[pa*5.2, 0, jo*26], rad:[0,0,u*.30], col:c.fog }); dye.swap();
    if (dn) { let live = 0; const l0 = [jd[0], jd[1]]; for (let i = 0; i < N; i++) { if (dl[i] < -9) continue; live++; dl[i] += dt; if (dl[i] < 0) continue; if (dl[i]-dt < 0) { const an = (rnd()+rnd()+rnd()-1.5)*.42, sp = 1.1+rnd()*1.5, x = l0[0]*Math.cos(an)-l0[1]*Math.sin(an), y = l0[0]*Math.sin(an)+l0[1]*Math.cos(an); dp[i*4] = nz[0]; dp[i*4+1] = nz[1]; dv[i*2] = x*sp; dv[i*2+1] = y*sp; dp[i*4+2] = .6+rnd()*rnd()*2.6; } const k = Math.exp(-dt*(4.6-dp[i*4+2]*.8)); dv[i*2] *= k; dv[i*2+1] = dv[i*2+1]*k-dt*.10; dp[i*4] += dv[i*2]*dt; dp[i*4+1] += dv[i*2+1]*dt; const a = dl[i]/(.5+dp[i*4+2]*.22); dp[i*4+3] = a >= 1 ? 0 : (1-a)*(.35+.65*Math.abs(Math.sin(i*7.3+dl[i]*24))); if (a >= 1) dl[i] = -99; } if (!live) dn = 0; }
  }
  function draw(sharp) {
    const c = cur2(), G = [S.bc[0], S.bc[1]+S.bs*.10], gr = S.bs*1.75; run(K.lit, lit, { uD:dye.r, uV:vel.r, time:S.t, rough:S.rough, shade:S.shade, fk:S.fk, mg:S.mg, asp, k:S.dens, L:[-.62,.78], b0:c.b0, b1:c.b1, lk:c.lk, gl:G, gr });
    if (sharp && !finSharp && aa < 4) finSharp = fin(4);
    run(sharp && finSharp ? finSharp : K.fin, null, { uL:lit, uT:lab, res:[canvas.width,canvas.height], bc:S.bc, asp, bs:S.bs, press:S.press, time:S.t, seed:S.t%1, show:S.show, front:S.front, lvl:S.lvl, tube:S.tube, bare:S.bare, cardAll:S.cardAll, ink:S.ink, rot:S.rot, sig:c.sig, liq:c.liq, key:c.key, card:c.card, view:S.view, tone:S.tone, b0:c.b0, b1:c.b1, lk:c.lk, gl:G, gr }, [canvas.width,canvas.height]);
    if (dn && S.show > 0) { run(K.dro, null, { asp, pr:canvas.height/H*(H > 1200 ? H/900 : 1), view:S.view, col:c.fog.map(v => v*.7+.45) }, [canvas.width,canvas.height]); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE); g.bindBuffer(g.ARRAY_BUFFER, dbuf); const vis = dp.slice(); for (let i = 0; i < N; i++) if (dl[i] < 0) vis[i*4+3] = 0; g.bufferData(g.ARRAY_BUFFER, vis, g.DYNAMIC_DRAW); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 4, g.FLOAT, false, 0, 0); g.drawArrays(g.POINTS, 0, N); g.disable(g.BLEND); }
  }
  return { S, size, word, spray, settle, step, draw, nozzle, proj, g, get asp() { return asp; },
    colour(p, cut) { const n = look(p); if (cut || !S.to) { S.to = n; S.mixT = 1; return; } S.now = cur2(); S.to = n; S.mixT = 0; },
    label(cv) { lab = pic(cv); }, touch(x, y, vx, vy, a = 1) { S.ptr = [x, y, vx, vy]; S.pa = Math.max(S.pa, a); },
    clear() { for (const q of [vel.r,vel.w,dye.r,dye.w,prs.r,prs.w]) { g.bindFramebuffer(g.FRAMEBUFFER, q.f); g.clearColor(0,0,0,0); g.clear(g.COLOR_BUFFER_BIT); } }, get moving() { return S.writeT < .42+S.dur || S.jetT < 1.4 || S.mixT < 1 || S.pa > .02; } };
}
