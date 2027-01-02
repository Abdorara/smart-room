# sound of the cards in the spokes: python3 mix20.py mus.wav mix.wav   (8 s)
import sys, subprocess, json, numpy as np, snd
LEN=8.; snd.N=int(LEN*snd.SR); from snd import *; N=snd.N; b=Bed(); rs=np.random.default_rng(20)
def flick(k=1.): # a stiff card that snaps off a spoke
    t=T(.09); q=rs.uniform(.94,1.06)*k; return bp(nz(.09),900,7500)*np.exp(-t/.0026)*1.5+np.sin(2*np.pi*430*q*t)*np.exp(-t/.011)*.9+np.sin(2*np.pi*1120*q*t)*np.exp(-t/.006)*.6+bp(nz(.09),250,1200)*np.exp(-t/.016)*.5
snap=lambda u: 1-np.exp(-np.clip(u,0,1)*9.5)*np.cos(np.clip(u,0,1)*8.5)
def A(t):
    if t<4.70: k=np.floor((t+.18)/.5); return k-1+snap((t+.18-k*.5)/.38)
    u=(t-4.70)/(LEN-.20-4.70); return 9+21*(u*u*2. if u<.34 else .2312+(1-.2312)*(1-max(0,1-(u-.34)/.66)**2.35))
for k in range(10): s=(k+1)*.5-.14 if k else 0.; 
for k in range(1,10): s=k*.5-.18; b.add(flick(),s+.045,.85,(-.2,.2)[k%2]); b.add(flick(1.3)*.4,s+.13,.5,(.2,-.2)[k%2]); b.add(whoosh(.20),s-.06,.16)
b.add(flick(),7.865,.85); 
tt=np.linspace(4.72,7.80,60001); v=np.array([A(x) for x in tt]); c=tt[1:][np.diff(np.floor(v*3.2))>0]; r=np.gradient(c)
for i,s in enumerate(c): b.add(flick(1.1),s,.34+.34*min(1,r[i]/.12),rs.uniform(-.3,.3))
b.add(whoosh(1.3),4.60,.30); b.add(thunk(80,.3),7.90,.5)
m=rd(sys.argv[1])[:N]; y=m*1.0+b.o*.48; y/=np.abs(y).max()/.85; wr('_m2.wav',y); g=0.
for _ in range(4):
    subprocess.run(['ffmpeg','-v','error','-y','-i','_m2.wav','-af',f'highpass=f=28,volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000','-ar','48000',sys.argv[2]],check=True); e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',sys.argv[2],'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(e[e.rindex('{'):e.rindex('}')+1]); g+=-14-float(j['input_i'])
print(j['input_i'],j['input_tp'])
