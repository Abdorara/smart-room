from snd import *
import json,sys
P=np.array(json.load(open('pins.json'))); b=Bed(); dt=1/120
# a click each time a pin drops off a tooth or meets one, louder when it moves fast
for i in range(5):
    y=P[:,i]; v=np.diff(np.r_[y,y[:1]])/dt; last=-1
    for f in range(1,len(v)):
        if v[f-1]*v[f]<=0 and (abs(v[f-1])>8 or abs(v[f])>8) and f*dt-last>.05: last=f*dt; b.add(tick(3000+260*i,.05),f*dt,.16+min(.22,max(abs(v[f-1]),abs(v[f]))/260),(i-2)*-.25)
# key against its shoulder, cylinder turning, the refusal
b.add(thunk(170),1.78,.55); b.add(tick(1500,.09),1.78,.4)
for k in range(7): b.add(tick(2100+90*k,.03),3.0+k*.055,.14)
b.add(thunk(105),3.5,.75); b.add(tick(900,.12),3.5,.35); 
for k in range(7): b.add(tick(2700-90*k,.03),4.25+k*.055,.12)
b.add(thunk(120),4.72,.4)
b.add(thunk(170),6.58,.5)
for t in (7.2,7.5,7.8,8.4,8.7): b.add(thunk(140,.2),t+.07,.6); b.add(tick(1200,.08),t+.07,.35); b.add(tick(1700,.06),t+.14,.2)
w=wave.open(sys.argv[1]); m=rd(sys.argv[1]); wr('mix.wav',np.tanh((m*.88+b.o*.6)*1.03))
