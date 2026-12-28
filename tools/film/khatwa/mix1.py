# sounds of the sneaker under the lofi track of the website Reel: python3 mix1.py r1.wav m1.wav
import sys,wave,numpy as np
import beats as B
from beats import *
SR=48000; w=wave.open(sys.argv[1]); m=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2)/32768; N=12*SR; m=m[:N]; BT=.75; o=np.zeros((N,2)); g=np.random.default_rng(3)
def add(y,b,v,pan=0.): i=(np.arange(len(y))+int(round(b*BT*SR)))%N; o[i,0]+=y*v*min(1,1-pan); o[i,1]+=y*v*min(1,1+pan)
nz=lambda d:g.normal(0,1,int(d*SR))
def tap(): t=tt(.05); return flt(nz(.05)[:len(t)],'bandpass',[1600,6500])*np.exp(-t/.0035)+.5*np.sin(TAU*900*t)*np.exp(-t/.008)
def pull(f=240): t=tt(.16); return np.sin(TAU*np.cumsum(f*(1+1.5*(t/.16)**1.5))/SR)*np.exp(-t/.05)+.4*flt(nz(.16)[:len(t)],'bandpass',[700,3800])*np.exp(-t/.03)
def flood(d=.62): # thick paint that runs out from one point
    n=int(d*SR); y=np.zeros(n); z=nz(d); K=20
    for i in range(K): u,v=i*n//K,(i+1)*n//K; f=420*(9**((i+.5)/K)); k=flt(z[max(0,u-1500):v],'bandpass',[f*.55,min(f*1.5,20000)]); y[u:v]=k[-(v-u):]
    t=np.arange(n)/SR; y*=np.minimum(1,t/.03)*np.exp(-t/.20)
    for k in range(22): i=int(g.uniform(.01,.35)*SR); q=tt(g.uniform(.012,.04)); f=g.uniform(380,1500); b=np.sin(TAU*np.cumsum(f*(1+1.1*q/q[-1]))/SR)*np.exp(-q/(.35*q[-1])); y[i:i+len(b)]+=b[:n-i]*g.uniform(.1,.35)
    return y
def thud(f,d=.06,hi=4200): t=tt(.3); return .8*np.sin(TAU*np.cumsum(f*(1+.7*np.exp(-t/.02)))/SR)*np.exp(-t/d)+.9*flt(nz(.3)[:len(t)],'bandpass',[500,hi])*np.exp(-t/.02)
def whoosh(d,a,b,p=2.): 
    n=int(d*SR); y=np.zeros(n); K=20; z=nz(d)
    for i in range(K): u,v=i*n//K,(i+1)*n//K; x=(i+.5)/K; f=a*(b/a)**np.sin(np.pi*x/1.0 if p<0 else np.pi*x/2); k=flt(z[max(0,u-1500):v],'bandpass',[f*.6,min(f*1.7,20000)]); y[u:v]=k[-(v-u):]
    return y*np.sin(np.pi*np.arange(n)/n)**2
def bell(f): t=tt(.8); return (np.sin(TAU*f*t)+.4*np.sin(TAU*2.76*f*t)*np.exp(-t/.08))*np.exp(-t/.22)
for b in (1,3,5,7): add(tap(),b,.42); add(pull(210+20*b),b+.03,.34,-.15)
for i,b in enumerate((2,4,6,8)): add(tap(),b,.5); add(flood(),b+.03,.42,.1); add(thud(110),b+.02,.22)
add(tap(),9.02,.5)
W=dict(outsole=0,midsole=.05,insole=.09,collar=.13,vamp=.17,quarter=.20,tongue=.24,sideL=.28,sideR=.28,toe=.33,heel=.36,eyestay=.40,laces=.46)
for i,(k,v) in enumerate(W.items()): add(thud(95+9*i,.05+.03*(i==0)),9.05+v*.95+.50,.30+.012*i,{'toe':-.4,'heel':.4}.get(k,0))
add(thud(62,.18,2600),10.0,.75); add(whoosh(.62,300,2100),9.2,.24); add(whoosh(1.7,260,1700,-1),10.1,.36,-.1)
for b,q in ((11.5,(880,1108.7,1318.5)),(13,(987.8,1174.7,1480))): add(tap(),b,.5); add(flood(.8),b+.03,.52); [add(bell(f),b+.06+.09*i,.055,.4*(-1)**i) for i,f in enumerate(q)]
add(tap(),14.35,.5); add(flood(.6),14.38,.36); y=whoosh(.5,2600,500); add(y,14.42,.40); add(pull(420)[::-1],14.86,.26)
add(whoosh(.42,250,3400),14.98,.44); add(thud(66,.2,3000),15.44,.85); add(flt(nz(1.),'highpass',3400)*np.exp(-tt(1.)/.22),15.45,.22); [add(thud(170+26*k,.03,6500),15.47+.045*k,.24,.6*(-1)**k) for k in range(11)]
y=m*.80+o*.50; i,tp=B.master(y,sys.argv[2]); print('website Reel',round(i,1),'LUFS',round(tp,1),'dB'); print('music rms',np.sqrt((m**2).mean()),'sounds rms',np.sqrt((o**2).mean())*.5)
