# sound of the Reel: python3 mixr.py val.wav mix.wav   (15.6 s; dark until 8.4)
import sys, numpy as np, snd
LEN=15.6; snd.N=int(LEN*snd.SR); from snd import *; import beats as B
N=snd.N; b=Bed(); 
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def heart(): t=T(.34); f=50+46*np.exp(-t/.02); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.09)+lp(nz(.34),420)*np.exp(-t/.03)*.4
def boom(d=2.): t=T(d); f=42+60*np.exp(-t/.05); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.5)+lp(nz(d),260)*np.exp(-t/.16)*.9
def ting(f,d=1.6,k=.34): t=T(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.16)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.05))*np.exp(-t/k)*np.minimum(1,t/.002)
def psst(d=.46,g=1.): # a pump: click of the head, air, a fine hiss that dies slowly
    t=T(d+.5); a=bp(nz(d+.5),2600,9500)*(np.minimum(1,t/.018)*np.where(t<d,1-.35*t/d,.65*np.exp(-(t-d)/.075))); h=bp(nz(d+.5),7000,15500)*np.minimum(1,t/.03)*np.exp(-t/.34)*.8; w=bp(nz(d+.5),500,1500)*np.exp(-t/.10)*.35; return (a*.8+h+w)*g
def head(): t=T(.09); return thunk(210,.09)*.6+bp(nz(.09),1500,5200)*np.exp(-t/.006)*1.1+np.roll(bp(nz(.09),2200,7000)*np.exp(-t/.004),int(.032*SR))*.6
def wind(d): t=T(d); return bp(nz(d),160,620)*(.6+.4*np.sin(2*np.pi*.31*t+1))*np.sin(np.pi*t/d)**.5
def shimmer(d,f): t=T(d); return sum(np.sin(2*np.pi*f*k*t*(1+.002*i)+i)*(.5+.5*np.sin(2*np.pi*(3.1+i)*t+i)) for i,k in enumerate((1,1.5,2.01,3.02)))/4*np.sin(np.pi*t/d)**2
b.add(wind(9.0)[:int(8.6*SR)],-.3+LEN if 0 else 0,.55,-.2)
for s in (0,1.2,2.4,3.6,4.8,6.0,6.8,7.4,7.8,8.1): b.add(heart(),s,.70); b.add(heart(),s+.2,.40)
for s,f in ((2.4,1318.5),(4.2,1174.7),(6.0,1108.7),(7.6,987.8)): b.add(ting(f,1.8,.5),s,.15,.25); b.add(boom(1.2),s,.38)
b.add(shimmer(1.7,1760),4.25,.10,.3); b.add(whoosh(1.5),4.2,.20,-.3)
b.add(bp(nz(1.4),300,900)*np.sin(np.pi*T(1.4)/1.4)**2*(.6+.4*np.sin(2*np.pi*17*T(1.4))),6.05,.18)
t=T(.7); b.add(bp(nz(.7),400,3200)*(t/.7)**2.5,7.55,.5)
# the pump
b.add(head(),8.40,.95); b.add(psst(.50),8.425,.85,-.15); b.add(boom(1.8),8.40,.75); b.add(whoosh(1.3),8.6,.34,-.3); b.add(whoosh(.9),9.0,.22,.3)
for i,f in enumerate((1318.5,1760,2093,2637)): b.add(ting(f,1.6,.45),8.42+.05*i,.085,(-1)**i*.5)
b.add(whoosh(.9),9.68,.42)
for i,(s,f) in enumerate(((10.0,880),(10.2,1046.5),(10.4,1174.7),(10.6,1318.5),(10.8,1568),(11.0,1760))): b.add(ting(f,.5,.09),s,.17,(-1)**i*.35); b.add(click(),s,.30)
for s in (11.6,13.2): b.add(click(),s-.01,.6); b.add(head(),s+.02,.55); b.add(psst(.36),s+.05,.50,-.1); b.add(whoosh(.7),s+.15,.18)
b.add(whoosh(1.25),14.5,.52); b.add(wind(1.0),14.7,.35)
m=rd(sys.argv[1]); m=m[:N] if len(m)>=N else np.pad(m,((0,N-len(m)),(0,0)))
y=m*1.0+b.o*.50; e=np.ones(N); g0,g1=int(8.25*SR),int(8.395*SR); e[g0:g1]=.015; e[g0-900:g0]=np.linspace(1,.015,900); y*=e[:,None]
print(B.master(np.tanh(y*1.1)/1.1,sys.argv[2]))
