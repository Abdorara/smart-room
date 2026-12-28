# sounds under the funk track of the story: python3 mixst.py st.wav ms.wav
import sys,wave,numpy as np
import beats as B
from beats import *
w=wave.open(sys.argv[1]); SR=w.getframerate(); assert SR==48000; m=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2)/32768; N=7*SR; m=m[:N]; BT=7/12; o=np.zeros((N,2)); g=np.random.default_rng(3)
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

for i,b in enumerate((1,3,5,7)): add(tap(),b,.45); add(flood(.6),b+.02,.55,.1); add(thud(120),b+.01,.3)
for b in (2,4,6,8): add(whoosh(.22,500,3200),b-.36,.30)
add(thud(70,.16,2600),8,.6); add(whoosh(1.3,300,1500,-1),8.05,.26)
y=m*.82+o*.52; i,tp=B.master(y,sys.argv[2]); print('story',round(i,1),'LUFS',round(tp,1),'dB')
