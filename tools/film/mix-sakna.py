from snd import *
import sys
B=.5; b=Bed()
for x in (0,3,21.1): b.add(click(),x*B-.02,.55,.25)
b.add(whoosh(.75),.02,.34,-.1); b.add(whoosh(.8),3*B+.02,.36,.1); b.add(whoosh(.5,False),21.15*B,.34)
b.add(thunk(82),(21.1*B+.42)%12,.75); b.add(thunk(110),(21.1*B+.50)%12,.45)
for i in range(24): b.add(tick(2600,.02),(7+i*.15)*B,.05+.0*i,.3)     # the slider
for i in range(22): b.add(tick(2600,.02),(16.2+i*.19)*B,.05,.3)
b.add(whoosh(1.0),11.6*B,.10,.4); b.add(whoosh(.8),14*B,.10,.4)
# crickets of the evening, only while it is night
t=T(3.4); ch=np.sin(2*np.pi*4350*t)*(np.sin(2*np.pi*31*t)>0)*(np.sin(2*np.pi*2.0*t+.3)>.1); ch=bp(ch,3500,5600); e=np.clip(t/.6,0,1)*np.clip((3.4-t)/.6,0,1); b.add(ch*e,9.8*B,.045,.5); b.add(np.roll(ch,int(.21*SR))*e,9.8*B,.035,-.6)
y=rd(sys.argv[1])*.92+b.o*.55; wr('mix1.wav',np.tanh(y*1.03)/1.02)
