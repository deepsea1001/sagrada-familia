"""Per 0.2 mm print layer: how much material sticks out past the layer below, by how far.
usage: 8_overhang_stats.py <solid.npz>"""
import numpy as np, sys
from scipy import ndimage as ndi
d=np.load(sys.argv[1]); shape=tuple(int(x) for x in d['shape']); h=float(d['h']); hmm=h*1000/1050.0
F=np.unpackbits(d['occ'])[:np.prod(shape)].reshape(shape).astype(bool)
zs=np.nonzero(F.any((0,1)))[0]; LH=0.2
ks=np.arange(0,int((zs[-1]-zs[0])*hmm/LH))
lay=lambda k: F[:,:,zs[0]+int(round((k+0.5)*LH/hmm))]
thr=[0.3,0.45,0.6,0.9]; tot=np.zeros(len(thr)); area=0; worst=[]
for k in ks[1:]:
    L=lay(k); B=lay(k-1)
    if not L.any(): continue
    area+=L.sum()
    over=L&~B
    if not over.any(): continue
    dist=ndi.distance_transform_edt(~B)*hmm
    for i,t in enumerate(thr):
        m=over&(dist>t); tot[i]+=m.sum()
        if i==2 and m.any(): worst.append((int(m.sum()),k))
print('layers',len(ks),'total layer area cm2 %.0f'%(area*hmm**2/100))
for t,v in zip(thr,tot): print(f'  sticking out more than {t:.2f} mm past the layer below: {v*hmm**2:8.1f} mm2 summed over all layers')
worst.sort(reverse=True); print('  worst layers (>0.6 mm):',[(round(a*hmm**2,2),round(k*LH,1)) for a,k in worst[:6]])
