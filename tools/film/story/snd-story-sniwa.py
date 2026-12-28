import snd; snd.N=8*snd.SR
from snd import *
import sys; exec(open('snd-sniwa.py').read().split("P=2.0;")[0].split("import sys")[0]); src=open('snd-sniwa.py').read(); exec(src[src.index('def pat'):src.index('for t,k in')])
b=Bed(); b.add(whoosh(.6),7.9,.30); b.add(thunk(62,.5),.5,1.25); b.add(thunk(118,.3),.5,.6); t=T(.4); b.add(bp(nz(.4),260,2100)*np.exp(-t/.07),.5,.5); b.add(silk(.95),.55,.34,.3); b.add(silk(.4),1.12,.30,-.3)
for t0,f in ((2,1174.7),(3,1480),(4,1760),(5,1568),(6,2349.3),(6.5,1174.7)): b.add(ting(f),t0,.17,.15); b.add(ting(f/2),t0,.12,-.2); b.add(thunk(120,.2),t0,.4); b.add(whoosh(.5),t0-.1,.12,.3)
y=rd(sys.argv[1])[:N]*.9+b.o*.42; wr('mix8.wav',np.tanh(y*1.03)/1.02)
