# sound of the bread Reel: python3 mix9.py mus.wav mix.wav   (14 s; inside the dough until 7, then the website)
import sys, subprocess, json, numpy as np, snd
LEN=float(sys.argv[3]) if len(sys.argv)>3 else 14.; snd.N=int(LEN*snd.SR); from snd import *; N=snd.N; b=Bed(); rs=np.random.default_rng(9)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def blub(f=150,d=.20,up=1.9): t=T(d); p=f*(1+(up-1)*(t/d)**1.5); return np.sin(2*np.pi*np.cumsum(p)/SR)*np.minimum(1,t/.012)*np.exp(-t/(d*.34))+.12*bp(nz(d),300,1400)*np.exp(-t/.02)
def breath(d): t=T(d); e=np.sin(np.pi*t/d)**2; return bp(nz(d),260,1100)*e+.35*bp(nz(d),1400,3600)*e*e
def snap(): t=T(.03); return bp(nz(.03),rs.uniform(900,2600),rs.uniform(4200,9000))*np.exp(-t/rs.uniform(.0012,.005))
def crackle(d,n,up=1.): # a crust that sings when it leaves the oven
    x=np.zeros(int(d*SR)+3000)
    for _ in range(n): i=int(d*SR*rs.random()**(1/up)); q=snap()*rs.uniform(.15,1)**2; x[i:i+len(q)]+=q
    return x
def saw(d,up): # one stroke of a toothed knife through a crust: teeth, crumbs, air
    t=T(d); e=np.sin(np.pi*np.clip(t/d,0,1))**.6; f=(70+120*np.sin(np.pi*t/d))*(1.1 if up else 1); teeth=np.maximum(0,np.sin(2*np.pi*np.cumsum(f)/SR))**3; x=bp(nz(d),1100 if up else 800,6200)*(.25+1.1*teeth)*e+.5*bp(nz(d),300,900)*e*teeth; c=crackle(d,16)[:len(x)]; return x*.55+c*1.1*e
def board(): t=T(.16); return np.sin(2*np.pi*310*t)*np.exp(-t/.018)+.6*np.sin(2*np.pi*742*t)*np.exp(-t/.010)+bp(nz(.16),500,3000)*np.exp(-t/.006)*.7
def steel(g=1): t=T(.9); return sum(a*np.sin(2*np.pi*f*t+.3*np.sin(2*np.pi*5*t))*np.exp(-t/d) for f,a,d in ((2210,.6,.16),(3480,1,.22),(5230,.7,.15),(7710,.4,.09)))*np.minimum(1,t/.01)*g
def boom(d=1.4): t=T(d); f=44+70*np.exp(-t/.05); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.38)+lp(nz(d),300)*np.exp(-t/.12)*.7
def pop(): return blub(420,.07,1.6)
# the dough breathes
for k in range(3): b.add(breath(1.7),.1+2*k,.16,.3*(-1)**k); b.add(breath(1.1)[::-1],1.3+2*k,.08,-.3)
t=.5
while t<6.3:
    g=.16+.30*(t/6.3); b.add(blub(rs.uniform(110,240)*(1+.25*t/6),rs.uniform(.12,.26)),t,g*rs.uniform(.6,1.1),rs.uniform(-.6,.6)); t+=rs.choice([.5,.25,.25,.125] if t>3 else [.5,.5,.25])*(1 if t<4.5 else .7)
# the oven
b.add(crackle(3.2,420,2.4),3.5,.50,0); d=3.25; x=lp(nz(d),170)*(T(d)/d)**1.4; b.add(x,3.47,.60); b.add(bp(nz(1.5),350,2600)*(T(1.5)/1.5)**2.6,5.22,.26)
for s in (4.98,5.5,5.98,6.3): b.add(snap()*2+0,s,.6); b.add(bp(nz(.12),500,2400)*np.exp(-T(.12)/.03),s,.34,rs.uniform(-.5,.5))
gate=np.ones(N); i0,i1=int(6.70*SR),int(6.965*SR); gate[i0-400:i0]=np.linspace(1,0,400); gate[i0:i1]=0; b.o*=gate[:,None]
# the knife, the light
b.add(steel(),6.97,.34,.2); b.add(saw(.24,0),6.98,.95,.2); b.add(boom(),7.02,.60); b.add(whoosh(1.25,False),7.10,.34); b.add(crackle(.7,70,.5),7.05,.34)
for c,l in ((9,.62),(10,.62),(11,.62),(12,.62)):
    for k in range(5): b.add(saw(l/5*1.08,k%2),c-l+k*l/5,.56+.05*k,.25*(-1)**k)
    b.add(board(),c,.42,.1); b.add(thunk(78,.26),c+.36,.55); b.add(crackle(.35,30,.5),c+.34,.34,-.15); b.add(whoosh(.34),c-l-.22,.10)
for s in (1.5,3.05,5.0,7.28,8.62,8.85,12.36): b.add(pop(),s,.15)
# back into the next hole
b.add(whoosh(1.3),12.70,.42); d=1.; b.add(lp(nz(d),160)*(T(d)/d),13.,.40); b.add(blub(120,.3),13.62,.30)
m=rd(sys.argv[1]); y=m[:N]*1.0+b.o*.52; y/=np.abs(y).max()/.85; wr('_m.wav',y)
g=0.
for _ in range(4):
    subprocess.run(['ffmpeg','-v','error','-y','-i','_m.wav','-af',f'highpass=f=28,volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000','-ar','48000',sys.argv[2]],check=True); e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',sys.argv[2],'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(e[e.rindex('{'):e.rindex('}')+1]); g+=-14-float(j['input_i'])
print(j['input_i'],j['input_tp']); a=rd(sys.argv[2]); print(' '.join(f'{20*np.log10(np.sqrt((a[int(i*SR/4):int((i+1)*SR/4)]**2).mean())+1e-9):.0f}' for i in range(int(LEN*4))))
