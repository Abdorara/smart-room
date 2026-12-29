# sound of the Reel: python3 mixr.py trap.wav mix.wav   (16 s; dark until 8.0, trap at 150 bpm after that)
import sys, numpy as np, snd
LEN=8; snd.N=int(LEN*snd.SR); from snd import *; import beats as B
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

for i,h in enumerate((.5,1.5,2.5,3.5,4.5)): slam(h,(.85,.95,.85,.75,.5)[i],(392,360,430,476,640)[i],i+2); b.add(whoosh(.46),h-.46,.40,(-1)**i*.4)
b.add(thunk(300,.12),5.22,.6); b.add(dial(),5.24,.5); b.add(whoosh(1.2),4.95,.26); b.add(ding(1318.5),5.5,.18)
m=rd(sys.argv[1]); g=np.ones(N)
for h in (.5,1.5,2.5,3.5,4.5): t=np.arange(int(.3*SR)); g[int(h*SR)+t]*=1-.4*np.exp(-t/SR/.10)
y=m[:N]*g[:,None]*.85+b.o*.50
print(B.master(np.tanh(y*1.15)/1.15,sys.argv[2]))
