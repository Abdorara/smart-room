# sounds of the box under the music: python3 snd-sniwa.py mus1.wav   (film second = page second - 2)
from snd import *
import sys
P=2.0; b=Bed(); at=lambda t:(t-P)%12
def pat(k=1.): t=T(.16); return (np.sin(2*np.pi*np.cumsum(150*k*(1+.8*np.exp(-t/.008)))/SR)*np.exp(-t/.030)*.9+bp(nz(.16),1800,6500)*np.exp(-t/.010)*.55+bp(nz(.16),500,1500)*np.exp(-t/.018)*.6)
def paper(d=.12): t=T(d); return bp(nz(d),2600,9000)*np.exp(-t/.03)*(np.random.default_rng(4).random(len(t))>.93)*2.2
def ting(f,d=.7): t=T(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.01*t)*np.exp(-t/.12)+.22*np.sin(2*np.pi*f*3.02*t)*np.exp(-t/.05))*np.exp(-t/.20)
def silk(d): t=T(d); return bp(nz(d),2200,7600)*np.sin(np.pi*t/d)**1.2*(.6+.4*np.sin(2*np.pi*9*t))
for t,k in ((1,1),(2,.92),(9,1.05),(9.5,.98),(10,1.1),(10.5,1),(11,1.08),(11.5,.95),(12,1)): b.add(pat(k),at(t),.62,-.1); b.add(paper(),at(t+.01),.5,.25); b.add(click(),at(t-.5)-.0,.35,.2)
b.add(whoosh(.95),at(2.08),.34); b.add(thunk(62,.5),at(3.0),1.25); b.add(thunk(118,.3),at(3.0),.6); t=T(.4); b.add(bp(nz(.4),260,2100)*np.exp(-t/.07),at(3.0),.5)
b.add(silk(.95),at(3.05),.34,.3); b.add(silk(.4),at(3.62),.30,-.3)
for t,f in ((4.5,1174.7),(4.75,1480),(5.0,1760),(5.25,2349.3)): b.add(ting(f),at(t),.17,.15); b.add(click(),at(t),.22)
b.add(click(),at(7.0),.5); b.add(silk(.45),at(7.02),.30); b.add(whoosh(.7),at(7.42),.32)
for i in range(9): b.add(pat(1.5+.12*i),at(7.98+i*.072),.26,(-1)**i*.3)
y=rd(sys.argv[1])*.9+b.o*.42; wr('mix.wav',np.tanh(y*1.03)/1.02)
