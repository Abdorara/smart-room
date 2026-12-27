import OpenEXR,numpy as np
def rd(f):
    with OpenEXR.File(f) as x:
        c=x.channels(); k=[n for n in c if n.endswith('RGB') or n.endswith('RGBA')]
        a=c[k[0]].pixels if k else np.stack([c[n].pixels for n in ('R','G','B')],-1)
        return a[...,:3].astype(np.float32)
