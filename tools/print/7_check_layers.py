"""Independent layer check of a voxel solid: count regions that would start printing in mid-air.
usage: 7_check_layers.py <solid.npz>"""
import numpy as np, sys
from scipy import ndimage as ndi
d=np.load(sys.argv[1]); shape=tuple(int(x) for x in d['shape']); h=float(d['h']); org=d['org']; hmm=h*1000/1050.0
F=np.unpackbits(d['occ'])[:np.prod(shape)].reshape(shape).astype(bool)
s8=ndi.generate_binary_structure(2,2)
zs=np.nonzero(F.any((0,1)))[0]; isl=[]
for z in range(zs[0]+1,zs[-1]+1):
    L=F[:,:,z]; B=F[:,:,z-1]
    if not L.any() or not (L&~ndi.binary_dilation(B,s8)).any(): continue
    lab,n=ndi.label(L,s8)
    sup=np.zeros(n+1,bool); sup[np.unique(lab[ndi.binary_dilation(B,s8)])]=True
    for k in np.nonzero(~sup[1:])[0]+1:
        w=np.argwhere(lab==k); isl.append((z,len(w),*w.mean(0)))
isl=np.array(isl).reshape(-1,4)
print('regions starting in mid-air:',len(isl))
if len(isl):
    a=isl[:,1]*hmm**2; print('  area mm2: total %.2f  largest %.2f'%(a.sum(),a.max()))
    for z,nv,x,y in isl[np.argsort(-isl[:,1])[:8]]: print(f'  height {((z-zs[0])*hmm):6.1f} mm  area {nv*hmm**2:.2f} mm2  at ({x*h+org[0]:.1f},{y*h+org[1]:.1f},{z*h+org[2]:.1f}) m')
