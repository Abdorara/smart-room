# sound of the pump Reel: python3 mixp.py val.wav mix.wav   (15.6 s; the inside of the pump until 8.25, then the website)
import sys, numpy as np, snd
LEN=15.6; snd.N=int(LEN*snd.SR); from snd import *; import beats as B
N=snd.N; b=Bed(); rs=np.random.default_rng(3)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def env(t,a,d): return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
def boom(d=2.): t=T(d); f=42+60*np.exp(-t/.05); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.5)+lp(nz(d),260)*np.exp(-t/.16)*.9
def ting(f,d=1.6,k=.34): t=T(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.16)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.05))*np.exp(-t/k)*np.minimum(1,t/.002)
def psst(d=.46): t=T(d+.5); a=bp(nz(d+.5),2600,9500)*(np.minimum(1,t/.018)*np.where(t<d,1-.35*t/d,.65*np.exp(-(t-d)/.075))); h=bp(nz(d+.5),7000,15500)*np.minimum(1,t/.03)*np.exp(-t/.34)*.8; w=bp(nz(d+.5),500,1500)*np.exp(-t/.10)*.35; return a*.8+h+w
def head(): t=T(.09); return thunk(210,.09)*.6+bp(nz(.09),1500,5200)*np.exp(-t/.006)*1.1+np.roll(bp(nz(.09),2200,7000)*np.exp(-t/.004),int(.032*SR))*.6
def steel(g=1): t=T(.5); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,a,d in ((2950,1,.05),(4710,.7,.035),(7220,.5,.022),(9800,.3,.012)))*g+bp(nz(.5),1800,8000)*np.exp(-t/.003)*1.2*g+np.sin(2*np.pi*430*t)*np.exp(-t/.02)*.5*g
def coil(d): # a spring that is pressed: small creaks that come closer together
    x=np.zeros(int(d*SR)); s=.02
    while s<d-.05: g=int(.03*SR); i=int(s*SR); t=np.arange(g)/SR; f=1500+900*(s/d)+rs.uniform(-120,120); x[i:i+g]+=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t/.006)*rs.uniform(.5,1); s+=.085*(1-.55*s/d)*rs.uniform(.8,1.2)
    return x
def glug(f=300,d=.12): t=T(d); p=f*(1+1.5*t/d); return np.sin(2*np.pi*np.cumsum(p)/SR)*env(t,.006,.035)
def flow(d,a,z): # liquid in a thin channel, its tone goes from a to z
    t=T(d); f=a*(z/a)**(t/d); x=nz(d); n=24; o=np.zeros(len(t)); seg=len(t)//n+1
    for i in range(n): c=f[min(i*seg+seg//2,len(f)-1)]; w=np.zeros(len(t)); w0=np.clip(1-np.abs((np.arange(len(t))-(i+.5)*seg)/seg),0,1); o+=bp(x,c*.7,min(c*1.5,20000))*w0
    return o*(.75+.25*np.sin(2*np.pi*(7+9*t/d)*t))
# two quick real strokes (down -.10..24, up .38...92 | down 1.06..1.38, up 1.50..2.06), each with its mist
b.add(boom(1.2),0,.36)
for s,o in ((-.02,0),(1.10,.06)):
    s0=max(0,s); b.add(head(),s0,.62); b.add(coil(.26),s0+.02,.24,.15); b.add(psst(.30),s0+.05,.72,.12+o); b.add(thunk(170,.12),s0+.27,.42)
    b.add(whoosh(.5),s0+.42,.14,-.2); b.add(flow(.5,300,520)*np.sin(np.pi*T(.5)/.5),s0+.42,.12); b.add(head(),s0+.93,.30,.05)
b.add(steel(.7),.985,.34,.05)
# the slow stroke starts
b.add(coil(.95),2.12,.17,.15); b.add(whoosh(.9),2.0,.24,-.2)
# the ball falls and shuts
b.add(steel(),2.95,.62,.05); b.add(boom(1.),2.95,.42)
for s,g in ((3.115,.30),(3.24,.15),(3.32,.08)): b.add(steel(g),s,.6,.05)
b.add(coil(1.1),3.1,.12,-.15)
for s,f in ((3.55,420),(3.75,360),(3.98,470)): b.add(glug(f),s,.18,rs.uniform(-.4,.4))
# up it goes
b.add(thunk(140,.2),4.2,.5); b.add(flow(1.75,420,2100)*np.linspace(.5,1,int(1.75*SR)),4.25,.44)
for i in range(13): b.add(glug(330+45*i,.10),4.35+i*.115,.17,rs.uniform(-.5,.5))
b.add(whoosh(.5),5.7,.42)
# round and round, faster
t=T(2.17); f=.9+3.6*(t/2.17)**1.6; ph=2*np.pi*np.cumsum(f)/SR; w=flow(2.17,620,3400)*(.45+.55*(t/2.17)); x=np.stack([w*(.62+.38*np.sin(ph)),w*(.62-.38*np.sin(ph))],1); i=int(6.08*SR); b.o[i:i+len(x)]+=x*.55*.85
t=T(.9); b.add(np.sin(2*np.pi*np.cumsum(120*2**(3.0*t/.9))/SR)*(t/.9)**2*.5+bp(nz(.9),900,7000)*(t/.9)**3,7.34,.42)
for s,f in ((0,1318.5),(2.62,1174.7),(4.35,1396.9),(6.2,1568)): b.add(ting(f,1.8,.5),s+.02,.11,.25)
# out: mist
b.add(psst(.55),8.34,.95,-.12); b.add(boom(2.),8.40,.85); b.add(whoosh(1.4),8.5,.36,-.3); b.add(whoosh(1.3),9.3,.22,.3)
for i,f in enumerate((1318.5,1760,2093,2637,3520)): b.add(ting(f,1.6,.45),8.42+.055*i,.085,(-1)**i*.5)
for i,(s,f) in enumerate(((10.0,880),(10.2,1046.5),(10.4,1174.7),(10.6,1318.5),(10.8,1568),(11.0,1760))): b.add(ting(f,.5,.09),s,.17,(-1)**i*.35); b.add(click(),s,.30)
for s in (11.6,13.2): b.add(click(),s-.01,.6); b.add(head(),s+.02,.55); b.add(psst(.36),s+.05,.50,-.1); b.add(whoosh(.7),s+.15,.18)
b.add(whoosh(.8),14.4,.46); t=T(.42); b.add(bp(nz(.42),2500,11000)*np.sin(np.pi*t/.42)**.7*(.7+.3*np.sin(2*np.pi*95*t)),15.0,.42,.2); b.add(ting(2349,1.,.2),15.4,.10)
m=rd(sys.argv[1]); m=m[:N] if len(m)>=N else np.pad(m,((0,N-len(m)),(0,0)))
g=np.ones(N); k=int(8.4*SR); g[:k]=.85
y=m*g[:,None]+b.o*.52; e=np.ones(N); g0,g1=int(8.225*SR),int(8.335*SR); e[g0:g1]=.015; e[g0-900:g0]=np.linspace(1,.015,900); y*=e[:,None]
print(B.master(np.tanh(y*1.1)/1.1,sys.argv[2]))
