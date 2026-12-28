import sys; sys.path.insert(0,'/home/claude/work/blend')
from model import *
spp,pct=int(sys.argv[1]),int(sys.argv[2])
for k in ['orange','moro','lime']:
    s=reset(); s.render.film_transparent=True; s.cycles.film_transparent_glass=True; world((1,.97,.95),.75); bottle(k,0,seed=4)
    a=dict(orange=dict(R=2.7),moro=dict(R=2.6,long=.96),lime=dict(R=2.2,long=1.08,tip=.09))[k]
    e=half(k,**a); e.location=(2.75,-4.4,a['R']*.60); e.rotation_euler=[math.radians(x) for x in (64,0,-12)]
    b=half(k,**a); b.location=(-3.4,3.2,a['R']*.97); b.rotation_euler=[math.radians(x) for x in (150,10,30)]; c=half(k,**a); c.location=b.location; c.rotation_euler=[math.radians(x) for x in (150,10,30)]; c.scale=(1,1,-1)
    sun((-7.5,-9.5,11),1.9,3); area((-10,-24,18),(0,0,8),14,16,1100); area((22,2,14),(0,0,8),5,18,1500)
    cam((0,-62,11.5),(0,0,8.35),101,640,1100); render(f'/home/claude/work/blend/shelf-{k}.png',spp,pct)
