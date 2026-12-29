import sys, numpy as np, snd
LEN=8.4; snd.N=int(LEN*snd.SR); from snd import *; import beats as B
exec(open('mixr.py').read().split("b.add(wind(9.0)")[0].split("b=Bed(); ")[1].replace("LEN=15.6",""),globals()); N=snd.N; b=Bed()
for i in range(5):
    s=i*1.2; b.add(head(),s,.75); b.add(psst(.34),s+.03,.58,(-1)**i*.2); b.add(whoosh(.7),s-.05,.24,.3); b.add(ting([1174.7,1318.5,1568,1760,2093][i],1.1,.28),s+.08,.13,-.3)
b.add(whoosh(1.1),6.5,.30); [b.add(ting(f,1.4,.4),6.95+.09*i,.09,(-1)**i*.4) for i,f in enumerate((1568,1976,2349.3))]
m=rd(sys.argv[1])[:N]; m=np.pad(m,((0,N-len(m)),(0,0))); y=m+b.o*.46; f=int(.25*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; print(B.master(np.tanh(y*1.1)/1.1,sys.argv[2]))
