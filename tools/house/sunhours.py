import bpy
import numpy as np, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
V=[];T=[];off=0
for k in('base','ground','first','roof'):
    z=np.load(f'out/{k}_geo.npz'); P=z['P']; V+=[tuple(map(float,p)) for p in P]; T+=[(off+i,off+i+1,off+i+2) for i in range(0,len(P),3)]; off+=len(P)
b=BVHTree.FromPolygons(V,T); S=2.9+.22
RO=dict(living=(.2,6.4,.2,5.1,0),kitchen=(6.6,11.8,.2,4.5,0),guest=(.2,4.1,5.3,8.8,0),office=(9.7,11.8,4.7,8.8,0),bath0=(7.5,9.5,4.7,8.8,0),master=(.2,5.5,1.65,5.0,S),kids=(5.7,11.8,.2,4.2,S),third=(7.7,11.8,4.4,8.8,S),bath1=(.2,4.1,5.2,8.8,S),balcony=(.2,5.5,.2,1.4,S))
LAT=math.radians(35.93); out={}
for r,(x0,x1,y0,y1,z) in RO.items():
    row=[]
    for i in range(25):
        h=7+i*.5; H=math.radians((h-13.12)*15); alt=math.asin(math.cos(LAT)*math.cos(H)); az=math.atan2(-math.sin(H),-math.sin(LAT)*math.cos(H)); a75,a165=math.radians(75),math.radians(165)
        X=math.cos(alt)*math.cos(az-a75); Y=math.sin(alt); Z=math.cos(alt)*math.cos(az-a165); d=Vector((X,-Z,Y)); n=0;m=0
        for u in np.linspace(.04,.96,16):
            for v in np.linspace(.04,.96,12):
                p=Vector((x0+(x1-x0)*u,y0+(y1-y0)*v,z+.12)); m+=1
                if alt>.01 and b.ray_cast(p,d,60)[0] is None: n+=1
        row.append(round(100*n/m))
    out[r]=row; print(r,row)
json.dump(out,open('out/sun.json','w'))
