# sound of the suspense Reel: python3 mix.py orient.wav   (16 s, 120 bpm; dark until 9.0, then music)
import snd; snd.N=16*snd.SR
from snd import *
import sys
SR=48000; N=16*SR; b=Bed(); rs=np.random.default_rng(8)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def heart(g=1): t=T(.34); f=52+46*np.exp(-t/.02); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.085)+lp(nz(.34),420)*np.exp(-t/.03)*.5
def boom(d=2.2): t=T(d); f=41+60*np.exp(-t/.05); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.55)+lp(nz(d),260)*np.exp(-t/.16)*1.1
def ting(f,d=1.6,k=.34): t=T(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.01*t)*np.exp(-t/.2)+.25*np.sin(2*np.pi*f*3.02*t)*np.exp(-t/.08))*np.exp(-t/k)
def silk(d): t=T(d); return bp(nz(d),2200,7600)*np.sin(np.pi*t/d)**1.2*(.6+.4*np.sin(2*np.pi*9*t))
def clank(): t=T(1.5); return sum(a*np.sin(2*np.pi*f*t+i)*np.exp(-t/d) for i,(f,a,d) in enumerate(((312,1,.5),(507,.8,.42),(831,.7,.3),(1290,.5,.2),(2140,.4,.12),(3370,.3,.07))))*.5+bp(nz(1.5),900,6000)*np.exp(-t/.012)*1.2+np.sin(2*np.pi*58*t)*np.exp(-t/.12)*1.3
# drone: two low strings that lean on each other, opens slowly
t=T(8.86); dr=np.zeros((len(t),2))
for c in (0,1):
    x=sum(a*((((f*(1+.0016*(k-1)*(1+c)))*t+.13*k)%1)*2-1) for f,a in ((73.42,1),(110,.55),(77.78,.42*1),(146.8,.25)) for k in range(3))/6
    y=np.zeros_like(x); seg=SR//4
    lo,hi=lp(x,240),lp(x,1500); k=np.clip(t/8.86,0,1)**2; dr[:,c]=(lo*(1-k*.6)+hi*k*.9)*(.5+.5*np.clip(t/.6,0,1))*(.62+.38*np.sin(2*np.pi*(4+4*k)*t)*k)
dr*=np.clip((8.86-t)/.03,0,1)[:,None]; o=np.zeros((N,2)); o[:len(t)]+=dr*.44
# heart: slow, then fast
for s in list(np.arange(0,6,1.0))+list(np.arange(6,7.5,.75))+[7.5,8.0,8.375,8.625]: b.add(heart(),s,.95); b.add(heart(),s+.21,.55)
for i in range(17): b.add(tick(2300 if i%2 else 2900,.05),i*.5,.13,.35 if i%2 else -.35)
for s,f in ((0,587.3),(2,622.3),(4,698.5),(6,880)): b.add(boom(),s,.62); b.add(ting(f),s+.02,.15,.2); b.add(ting(f*1.4983),s+.14,.08,-.4)
for s in (2,4,6): b.add(whoosh(.7)[::-1].copy()[::-1],s-.62,.20)
b.add(silk(.5),4.3,.16,-.3); b.add(silk(.95),6.6,.42,.2); b.add(silk(.35),7.2,.28,-.3)
t=T(1.35); k=t/1.35; b.add(np.sin(2*np.pi*np.cumsum(180*2**(k*2.4))/SR)*k**2*.35+bp(nz(1.35),700,5200)*k**2.4*.8,7.5,.5); t=T(1.0); b.add(bp(nz(1.0),90,240)*(.6+.4*np.sin(2*np.pi*21*t))*t,7.85,.8)
# it opens
b.add(boom(2.4),9,1.15); b.add(whoosh(.55),8.99,.5); 
for i,f in enumerate((1174.7,1480,1760,2349.3,2960)): b.add(ting(f,1.4,.4),9+.055*i,.15,(-1)**i*.5)
b.add(whoosh(.9),10.7,.40); b.add(thunk(62,.5),11.7,1.0); b.add(thunk(118,.3),11.7,.5); b.add(silk(.95),11.75,.30,.3)
for i,f in enumerate((1174.7,1760,2349.3)): b.add(ting(f,1,.25),12.5+.08*i,.12)
b.add(clank(),13.5,.50); b.add(whoosh(1.4),14.55,.46)
m=rd(sys.argv[1]); mu=np.zeros((N,2)); L=7*SR; seg=m[:L].copy(); tt=np.arange(L)/SR; f=np.clip((tt-5.6)/1.3,0,1); low=np.stack([lp(seg[:,c],380) for c in (0,1)],1); seg=seg*(1-f)[:,None]+low*(f*(1-.75*f))[:,None]; seg*=np.clip((7-tt)/.12,0,1)[:,None]; mu[9*SR:]=seg
y=mu*1.0+o+b.o*.50; e=np.ones(N); g=int(8.87*SR); e[g:9*SR]=.02; e[g-600:g]=np.linspace(1,.02,600); y*=e[:,None]
wr('mix.wav',np.tanh(y*1.42)/1.12)
