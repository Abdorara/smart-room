# sound of the Reel: python3 mixr.py trap.wav mix.wav   (16 s; dark until 8.0, trap at 150 bpm after that)
import sys, numpy as np, snd
LEN=16; snd.N=int(LEN*snd.SR); from snd import *; import beats as B
N=snd.N; b=Bed(); TAU=2*np.pi
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def iron(f=430,d=2.2,k=.55,hard=1.,seed=1): # a heavy piece of iron: tones that do not fit together, the high ones die first
    r=np.random.default_rng(seed); t=T(d); x=0
    for i,m in enumerate((1,1.51,2.14,2.87,3.66,4.71,5.93,7.4,9.1,11.3)): x=x+np.sin(TAU*f*m*(1+r.uniform(-.02,.02))*t+r.uniform(0,6))*np.exp(-t/(k/(1+.42*i)))*(.9**i)*r.uniform(.6,1)
    return x*.22+bp(nz(d),1800,9000)*np.exp(-t/.006)*.9*hard
def rubber(p=1.): # the disc lands: rubber, floor, air
    t=T(1.6); f=44+88*np.exp(-t/.030); return (np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t/.26)*1.25+lp(nz(1.6),240)*np.exp(-t/.10)*1.1+bp(nz(1.6),300,1700)*np.exp(-t/.022)*.8)*p
def boom(d=2.2): t=T(d); f=38+64*np.exp(-t/.06); return np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t/.6)+lp(nz(d),200)*np.exp(-t/.2)*.7
def slam(s,g=1.,f=410,seed=1): b.add(rubber(),s,.95*g); b.add(iron(f,1.9,.42,1.,seed),s,.62*g,.12); b.add(iron(f*1.93,1.,.16,.5,seed+4),s+.028,.26*g,-.3); b.add(iron(f*.98,1.2,.30,.6,seed+7),s+.055,.20*g,.3)
def roll(d): # a disc of iron turns on concrete
    t=T(d); w=.5+.5*np.sin(TAU*1.35*t)+.25*np.sin(TAU*2.9*t+1); g=bp(nz(d),70,360)*w*.9+bp(nz(d),900,2600)*np.clip(np.sin(TAU*31*t+2*np.sin(TAU*1.35*t)),.55,1)*w*.10; r=0
    for i,f in enumerate((212,341,503,790,1210)): r=r+np.sin(TAU*f*t+3*np.sin(TAU*.7*t+i))*(.5+.5*np.sin(TAU*(1.35+.2*i)*t+i))*.05/(1+.4*i)
    return (g+r)*np.minimum(1,t/.02)*np.clip((d-t)/.12,0,1)
def drone(d): t=T(d); return (np.sin(TAU*41.2*t)+.6*np.sin(TAU*43.6*t+1)+.25*np.sin(TAU*82.8*t))*(.75+.25*np.sin(TAU*.25*t))
def dial(): t=T(.10); return bp(nz(.10),2200,8200)*np.exp(-t/.0035)*1.3+np.sin(TAU*1460*t)*np.exp(-t/.011)*.7+np.sin(TAU*310*t)*np.exp(-t/.02)*.6
def breath(d): t=T(d); return bp(nz(d),700,4200)*(t/d)**1.6*(1+.3*np.sin(TAU*23*t))+bp(nz(d),250,700)*(t/d)*.3
def strain(d,f=66): t=T(d); return (np.sin(TAU*np.cumsum(f*(1+.55*t/d)*(1+.02*np.sin(TAU*19*t)))/SR)*.7+bp(nz(d),130,520)*(.5+.5*np.sin(TAU*27*t))*.7+bp(nz(d),1500,3600)*np.clip(np.sin(TAU*41*t),.8,1)*.12)*np.sin(np.pi*t/d)**.7
def ding(f,k=.30): t=T(1.4); return (np.sin(TAU*f*t)+.45*np.sin(TAU*f*2.01*t)*np.exp(-t/.1)+.2*np.sin(TAU*f*3.98*t)*np.exp(-t/.04))*np.exp(-t/k)*np.minimum(1,t/.0015)
D=drone(8.45); e=np.minimum(1,np.minimum(T(8.45)/.4,1)); b.add(D*e,-.5,.24)
b.add(roll(2.95),-.5,1.0,-.15); b.add(iron(196,3.,.9,.25,3),0.,.20,.2)
for s,g in ((2.4,1.),(4.0,1.),(5.6,1.),(7.2,.8)): b.add(boom(),s,.62*g); b.add(iron(168,2.6,.8,.35,int(s*5)),s,.26*g,.2 if s==4. else -.2)
for i in range(4): b.add(dial(),2.4+.4*i+.06,.85,.25*(-1)**i); b.add(thunk(120,.2),2.4+.4*i+.06,.35)
b.add(whoosh(1.5),4.05,.26,-.4); b.add(iron(880,1.6,.5,.0,8),4.5,.07,.4); b.add(roll(1.7),5.6,.42,.2)
b.add(iron(300,2.,.6,.7,11),6.42,.30,.1); b.add(rubber(.5),6.42,.42)            # put back
b.add(breath(.66),7.18,.42)
slam(8.0,1.15,392,2); b.add(boom(),8.0,.8)
b.add(whoosh(.75),9.1,.34,-.2); b.add(strain(1.0,60),8.98,.34)
for q,s in ((0,10.17),(1,10.30),(2,10.43)): b.add(ding((1046.5,1318.5,1568)[q]),s,.20,(-.3,0,.3)[q])
b.add(whoosh(.36,True),10.88,.30); slam(11.2,1.0,300,5); b.add(boom(1.4),11.2,.5); b.add(rubber(.5),11.37,.5); b.add(iron(300,.8,.2,.4,6),11.37,.15); b.add(rubber(.3),11.47,.35)
for h,f,g in ((12.0,436,.95),(12.8,474,1.0)): b.add(click(),h-.49,.55); b.add(whoosh(.46),h-.47,.30,.3); slam(h,g,f,int(h*10))
b.add(strain(1.5,56),13.25,.42); b.add(whoosh(1.2),13.4,.22)
b.add(ding(1046.5),15.10,.18,-.3); b.add(ding(1318.5),15.23,.18); b.add(ding(1568),15.36,.16,.3)
b.add(thunk(150,.3),15.46,.9); b.add(dial(),15.46,.6)                            # the light goes out
m=rd(sys.argv[1]); y=np.zeros((N,2)); i0=8*SR; k=min(len(m),N-i0); y[i0:i0+k]=m[:k]; off=int(15.46*SR); y[off:off+900]*=np.linspace(1,0,900)[:,None]; y[off+900:]=0
g=np.ones(N)
for h in (8.0,11.2,12.0,12.8): t=np.arange(int(.32*SR)); g[int(h*SR)+t]*=1-.42*np.exp(-t/SR/.10)
dk=np.ones(N); dk[:int(7.9*SR)]=.60; a=int(15.5*SR); dk[a:]=np.linspace(1,.60,N-a); y=y*g[:,None]*.86+b.o*dk[:,None]*.55; e=np.ones(N); a0,a1=int(7.86*SR),int(7.995*SR); e[a0:a1]=.01; e[a0-700:a0]=np.linspace(1,.01,700); y*=e[:,None]
print(B.master(np.tanh(y*1.15)/1.15,sys.argv[2]))
