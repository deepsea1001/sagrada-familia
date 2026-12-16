"""Voxel solid -> smooth, watertight triangle mesh in print millimetres.
usage: 4_mesh.py <solid.npz> <out_prefix> <target_tris>"""
import numpy as np, sys, time, os, contextlib
from scipy import ndimage as ndi
from skimage import measure
with contextlib.redirect_stdout(open(os.devnull,'w')):
    import pymeshlab as ml
SCALE=1050.0; SIGMA=0.7; SLAB=64; HALO=4; PRE=5
T0=time.time()
def log(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def reduce(v,f,n):
    ms=ml.MeshSet(); ms.add_mesh(ml.Mesh(np.ascontiguousarray(v,np.float64),np.ascontiguousarray(f,np.int32)))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n),preservetopology=True,preserveboundary=True,boundaryweight=1e6,preservenormal=True,qualitythr=0.3,planarquadric=True,optimalplacement=True)
    m=ms.current_mesh(); return m.vertex_matrix(),m.face_matrix()
d=np.load(sys.argv[1]); shape=tuple(int(x) for x in d['shape']); h=float(d['h']); hmm=h*1000/SCALE
F=np.unpackbits(d['occ'])[:np.prod(shape)].reshape(shape).astype(bool)
target=int(sys.argv[3])
zocc=np.nonzero(F.any((0,1)))[0]; zlo=max(zocc[0]-HALO,0); zhi=min(zocc[-1]+HALO,shape[2]-1)
xo=np.nonzero(F.any((1,2)))[0]; yo=np.nonzero(F.any((0,2)))[0]
x0,x1=max(xo[0]-HALO,0),min(xo[-1]+HALO+1,shape[0]); y0,y1=max(yo[0]-HALO,0),min(yo[-1]+HALO+1,shape[1])
V=[];T=[];nv=0;raw=0
for z0 in range(zlo,zhi,SLAB):
    z1=min(z0+SLAB,zhi)
    a=max(z0-HALO,0); b=min(z1+1+HALO,shape[2])
    vol=F[x0:x1,y0:y1,a:b].astype(np.float32)
    if not vol.any(): continue
    vol=ndi.gaussian_filter(vol,SIGMA,truncate=3.0,mode='nearest')[:,:,z0-a:z1+1-a]
    if vol.max()<0.5 or vol.min()>0.5: continue
    v,f,_,_=measure.marching_cubes(vol,0.5); del vol
    raw+=len(f); v=v+np.array([x0,y0,z0])
    if len(f)>20000: v,f=reduce(v,f,len(f)//PRE)   # cut rings stay fixed, so slabs still weld exactly
    V.append(v);T.append(f+nv);nv+=len(v)
    log('slab',z0,'tris',len(f))
del F
V=np.concatenate(V);T=np.concatenate(T)
log('raw tris',raw,'after slab pass',len(T))
key=np.round(V*256).astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
V=V[first];T=inv.reshape(-1)[T]
T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
log('welded verts',len(V),'tris',len(T))
if len(T)>target: V,T=reduce(V,T,target)
# keep the one printable body: blur can pinch off specks and tiny sealed bubbles
import trimesh
parts=trimesh.Trimesh(np.asarray(V,np.float64),np.asarray(T),process=False).split(only_watertight=False)
big=max(parts,key=lambda c:len(c.faces)); log('bodies',len(parts),'kept faces',len(big.faces),'dropped faces',sum(len(c.faces) for c in parts)-len(big.faces))
V,T=np.asarray(big.vertices),np.asarray(big.faces)
V=(np.asarray(V,np.float64)+0.5)*hmm
V[:,0]-=(V[:,0].min()+V[:,0].max())/2; V[:,1]-=(V[:,1].min()+V[:,1].max())/2; V[:,2]-=V[:,2].min()
T=np.asarray(T,np.int32)
a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]
if np.einsum('ij,ij->i',a,np.cross(b,c)).sum()<0: T=T[:,::-1].copy()   # outward-facing
log('final verts',len(V),'tris',len(T),'size mm',np.ptp(V,axis=0).round(2))
np.savez(sys.argv[2]+'_mesh.npz',v=V.astype(np.float32),t=T)
