# Second Reel: every part that lands brings one instrument. python3 snd2.py out.wav
import sys,numpy as np,random,wave
import beats as B
from beats import *
SEC=16*16/30; q=SEC/16; seed=4; B.rng=np.random.default_rng(seed); random.seed(seed); r=random.Random(seed)
enter={l:2+i for i,l in enumerate(B.LAYERS)}; x=B.afro(4,'AAAD',4*240/SEC,r,SEC,enter,15.5)
N=len(x); o=np.zeros((N,2)); g=np.random.default_rng(8)
def add(y,b,v,pan=0.): i=(np.arange(len(y))+int(round(b*q*SR)))%N; o[i,0]+=y*v*min(1,1-pan); o[i,1]+=y*v*min(1,1+pan)
def nz(d): return g.normal(0,1,int(d*SR))
def thud(f=92,d=.10,tone=.9,skin=.5,lo=300,hi=2400,sd=.02): t=tt(.4); y=tone*np.sin(TAU*np.cumsum(f*(1+.7*np.exp(-t/.02)))/SR)*np.exp(-t/d); s=flt(nz(.4)[:len(t)],'bandpass',[lo,hi])*np.exp(-t/sd); return y+skin*s
def whoosh(d,a,b,up=True): # air of a part that falls
    n=int(d*SR); y=np.zeros(n); K=16; z=nz(d)
    for i in range(K): u,v=i*n//K,(i+1)*n//K; f=a*(b/a)**((i+.5)/K); k=flt(z[max(0,u-1500):v],'bandpass',[f*.6,min(f*1.7,20000)]); y[u:v]=k[-(v-u):]
    e=np.linspace(0,1,n)**2.4 if up else (1-np.linspace(0,1,n))**1.6; return y*e
def zip_(): # laces through seven holes
    y=np.zeros(int(.5*SR))
    for k in range(7): t=tt(.045); z=flt(nz(.045)[:len(t)],'bandpass',[2200,7500])*np.sin(np.pi*t/.045)**1.2; i=int(k*.034*SR); y[i:i+len(z)]+=z*(.5+.07*k)
    return y
L=[('outsole',thud(78,.13,1.1,.5,200,1500,.03),.62),('midsole',thud(70,.16,1.2,.35,200,1100,.03),.66),('insole',thud(140,.05,.35,.9,500,3000,.04),.5),('lining',thud(120,.05,.25,.9,400,2600,.07),.5),('vamp',thud(165,.05,.6,.9,700,4200,.022),.5),('quarter',thud(150,.05,.6,.9,700,4200,.024),.5),('tongue',thud(200,.04,.3,.9,900,5000,.045),.46),('saddle',thud(175,.045,.6,1.,900,5600,.018),.52),('toe',thud(130,.06,.8,1.,700,4600,.02),.56),('heel',thud(125,.06,.8,1.,700,4600,.02),.56),('eyestay',thud(210,.04,.5,1.,1000,6500,.016),.5),('laces',zip_(),.62)]
for i,(k,y,v) in enumerate(L):
    p={'toe':-.35,'heel':.35}.get(k,0); add(y,2+i-(.02 if k!='laces' else .25),v,p); add(whoosh(.21,350,2600),2+i-.21/q,.16+.008*i,p)
    if k=='saddle': add(y,2+i+.05,v*.7,.3)
# crouch, jump, burst
t=tt(.34); cr=np.sin(TAU*np.cumsum(180+260*(t/.34)**2)/SR)*np.sin(np.pi*t/.34)*.0; add(whoosh(.45,240,3200),14.95,.5); y=thud(60,.22,1.4,.7,150,3000,.05); add(y,15.53,.8); pop=flt(nz(1.4),'highpass',3200)*np.exp(-tt(1.4)/.34); add(pop,15.53,.30)
for k in range(12): add(thud(180+22*k,.03,.7,.6,900,6000,.012),15.56+.035*k,.20,.6*(-1)**k)
add(whoosh(.75,2600,500,False),15.62,.34); add(whoosh(.62,300,2400),2-.62/q-.42,.16)
y=x/np.abs(x).max()*.8+o*.62; i,tp=B.master(y,sys.argv[1]); print('second Reel',round(i,1),'LUFS',round(tp,1),'dB',len(y)/SR)
