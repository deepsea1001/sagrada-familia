"""Surface-voxelise the exported triangles. usage: 2_voxelise.py <voxel_mm> <out.npz>"""
import numpy as np, sys, json, time
SCALE=1050.0
h_mm=float(sys.argv[1]); out=sys.argv[2]
h=h_mm*SCALE/1000.0            # voxel edge in real metres
d=np.load('mesh.npz'); v=d['v']; t=d['t']; c=d['c']
cols=[x[0] for x in json.load(open('cols.json'))]
skip=[i for i,n in enumerate(cols) if any(k in n for k in sys.argv[3:])]
keep=~np.isin(c,skip); t=t[keep]; c=c[keep]
print('tris',len(t),'skipped',[cols[i] for i in skip])
pad=6
cx=(-61.53+61.92)/2; cy=(-67.76+53.15)/2
mn=np.array([cx-63.6,cy-63.6,-4.9]); mx=np.array([cx+63.6,cy+63.6,173.4])
org=mn-pad*h
shape=tuple((np.ceil((mx-mn)/h).astype(int)+2*pad).tolist())
print('h',h,'shape',shape,np.prod(shape)/1e6,'M')
occ=np.zeros(shape,bool); flat=occ.reshape(-1)
def mark(p):
    i=np.floor((p-org)/h).astype(np.int64)
    ok=((i>=0)&(i<np.array(shape))).all(1); i=i[ok]
    flat[(i[:,0]*shape[1]+i[:,1])*shape[2]+i[:,2]]=True
t0=time.time()
for s in range(0,len(v),4_000_000): mark(v[s:s+4_000_000].astype(np.float64))
A=v[t[:,0]];B=v[t[:,1]];C=v[t[:,2]]
L=np.maximum(np.maximum(np.linalg.norm(A-B,axis=1),np.linalg.norm(B-C,axis=1)),np.linalg.norm(C-A,axis=1))
n=np.ceil(L/(0.6*h)).astype(np.int32)
print('subdiv hist',np.bincount(np.minimum(n,20)))
for k in np.unique(n):
    if k<=1: continue
    idx=np.nonzero(n==k)[0]
    ij=[(i,j) for i in range(k+1) for j in range(k+1-i)]
    W=np.array([(i/k,j/k,1-i/k-j/k) for i,j in ij],np.float32)
    step=max(1,3_000_000//len(W))
    for s in range(0,len(idx),step):
        q=idx[s:s+step]
        P=(W[None,:,0,None]*A[q][:,None,:]+W[None,:,1,None]*B[q][:,None,:]+W[None,:,2,None]*C[q][:,None,:]).reshape(-1,3)
        mark(P.astype(np.float64))
print('filled',occ.sum()/1e6,'M voxels',time.time()-t0,'s')
np.savez(out,occ=np.packbits(occ,axis=None),shape=shape,org=org,h=h)
