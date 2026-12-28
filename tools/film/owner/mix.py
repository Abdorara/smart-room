import snd; from snd import *; import sys
snd.N=N=int(14.4*SR); b=Bed(); b.o=np.zeros((N,2)); BAR=1.8; q=BAR/4
def add(x,t,g,pan=0): i=(np.arange(len(x))+int(round(t*SR)))%N; np.add.at(b.o[:,0],i,x*g*(1-max(0,pan))); np.add.at(b.o[:,1],i,x*g*(1+min(0,pan)))
w=wave.open(sys.argv[1]); m=(np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).astype(float)/32768)[:N]
# the shop sounds far away at first, every good step opens the door a little more
bars=[(330,.42),(800,.62),(2300,.85),(None,1),(None,1),(None,1),(None,1),(None,1)]; ext=np.concatenate([m,m,m]); out=np.zeros((N,2)); f=int(.02*SR)
for k,(lp,g) in enumerate(bars):
    y=ext if lp is None else np.stack([sosfilt(butter(4,lp,'low',fs=SR,output='sos'),ext[:,c]) for c in(0,1)],1)
    a,z=int(k*BAR*SR),int((k+1)*BAR*SR); e=np.zeros(3*N); i0=N+a; e[i0:i0+z-a]=1; e[i0-f:i0]=np.linspace(0,1,f); e[i0+z-a-f:i0+z-a]=np.linspace(1,0,f); out+=(y*(e*g)[:,None])[N:2*N]+ (y*(e*g)[:,None])[:N]
# crash: the good page falls down
t=T(.55); f0=520*np.exp(-t/.16)+46; add(np.tanh(np.sin(2*np.pi*np.cumsum(f0)/SR)*2)*np.exp(-t/.22),0.0,.42); add(whoosh(.45,False),0,.5); add(thunk(70,.4),.40,.8)
# nobody: a cricket and the hum of a lamp
c=T(.34); ch=np.sin(2*np.pi*4300*c)*(np.sin(2*np.pi*29*c)>0)*np.sin(np.pi*c/.34); add(bp(ch,3400,5600),.80,.16,.4); add(bp(ch,3400,5600),1.25,.16,.4); h=T(1.4); add(np.sin(2*np.pi*100*h)*np.clip(h/.2,0,1)*np.clip((1.4-h)/.2,0,1),.45,.035)
add(thunk(58,.5),1*BAR,1.25); add(whoosh(.25),1*BAR-.2,.3)                       # the big word
add(whoosh(.7),2*BAR-.02,.7); add(tick(1500,.12),2*BAR,.25)                       # the colour
n=nz(.22)*np.exp(-T(.22)/.05); add(bp(n,1500,7500),3*BAR,.35,-.2); add(whoosh(.5),3*BAR+.02,.45); add(thunk(92,.35),3*BAR+.46,1.0); [add(tick(700+90*i,.04),3*BAR+.46+i*.012,.18) for i in range(4)] # photo tears, chair lands on four legs
for i in range(16): add(tick(2500+40*i,.025),4*BAR+.02+.62*(1-(1-i/16)**.55),.15,-.4)       # numbers
add(tick(1900,.2),4*BAR+.72,.30,-.4)
add(whoosh(.3),5*BAR,.3,.4); add(click(),5*BAR+2*q,.9,.4); [add((np.sin(2*np.pi*fq*T(.5))*np.exp(-T(.5)/.13)),5*BAR+2*q+.09+i*.085,.17,.3) for i,fq in enumerate((880,1318.5))]
[add((np.sin(2*np.pi*fq*T(.4))+.3*np.sin(4*np.pi*fq*T(.4)))*np.exp(-T(.4)/.09),6*BAR+q+i*.10,.17,.3) for i,fq in enumerate((1174.7,1568))]
add(whoosh(1.1),7*BAR,.22)
y=out*.92+b.o*.5; wr('mix.wav',np.tanh(y*1.03)/1.02)
