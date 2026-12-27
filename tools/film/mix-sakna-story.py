from snd import *
import snd
N8=8*SR; snd.N=N8; b=Bed(); b.o=np.zeros((N8,2))
def add(x,t,g,pan=0): i=(np.arange(len(x))+int(round(t*SR)))%N8; np.add.at(b.o[:,0],i,x*g*(1-max(0,pan))); np.add.at(b.o[:,1],i,x*g*(1+min(0,pan)))
for i in range(16): add(tick(2300 if i%2 else 1850,.05),i*.5,.26,-.25 if i%2 else .25)
add(whoosh(.7),6.45,.42); add(thunk(120),6.52,.25)
t=T(1.9); ch=np.sin(2*np.pi*4350*t)*(np.sin(2*np.pi*31*t)>0)*(np.sin(2*np.pi*2.0*t+.3)>.1); ch=bp(ch,3500,5600)*np.clip(t/.4,0,1)*np.clip((1.9-t)/.4,0,1); add(ch,6.05,.05,.4)
# birds in the morning
rng2=np.random.default_rng(5)
for k in range(9):
    d=.11; q=T(d); f=3200+rng2.random()*1400; x=np.sin(2*np.pi*np.cumsum(f+900*np.sin(2*np.pi*(9+4*rng2.random())*q))/SR)*np.sin(np.pi*q/d)**2; add(x,.7+k*.21+rng2.random()*.06,.05,rng2.random()*1.2-.6)
import wave; w=wave.open('st_lofi.wav'); m=(np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).astype(float)/32768)[:N8]
wr('mixs.wav',np.tanh((m*.95+b.o*.7)*1.02))
