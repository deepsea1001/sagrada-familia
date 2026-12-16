"""Turn the surface voxels into a printable solid. usage: 3_solidify.py <shell.npz> <out.npz>"""
import numpy as np, sys, time
from scipy import ndimage as ndi
SCALE=1050.0
R_CLOSE=0.50   # mm: openings up to 2x this are sealed before filling
R_VOIDS=(1.0,2.0,3.0)  # mm: wider seals, used only to find roomy interior voids to fill
R_SLIVER=0.3   # mm
D_CARVE=0.75   # mm: depth to which sealed openings are re-cut as recesses
THIN_R=0.25    # mm: features narrower than 2x this are thickened by this much per side
OVH_TOL=0.30   # mm: overhang ledges narrower than ~2x this are left unsupported
REACH=0.6      # mm: longest unsupported stub the print check accepts
BRACKET_MAX=8.0 # mm: furthest a bracket may reach sideways for its support
PILLAR_MAX=8.0 # mm: tallest pillar added under a part that would otherwise print in mid-air
MIN_FLOATER=400  # voxels
SLAB=1.6       # mm: base slab under street level
BASE=120.0     # mm square
T0=time.time()
def log(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def dil6(a):
    o=a.copy()
    o[1:]|=a[:-1]; o[:-1]|=a[1:]; o[:,1:]|=a[:,:-1]; o[:,:-1]|=a[:,1:]; o[:,:,1:]|=a[:,:,:-1]; o[:,:,:-1]|=a[:,:,1:]
    return o
def dil26(a):
    o=a.copy(); o[1:]|=a[:-1]; o[:-1]|=a[1:]
    b=o.copy(); b[:,1:]|=o[:,:-1]; b[:,:-1]|=o[:,1:]
    o=b.copy(); o[:,:,1:]|=b[:,:,:-1]; o[:,:,:-1]|=b[:,:,1:]
    return o
def dilate(a,n):
    for i in range(n): a=dil26(a) if i%3==1 else dil6(a)
    return a
def erode(a,n):
    a=~a; a=dilate(a,n); np.logical_not(a,out=a); return a
def exterior(free):
    """voxels of `free` connected (6) to the grid boundary corner"""
    lab,_=ndi.label(free,output=np.int32)
    k=lab[0,0,-1]; assert k>0
    return lab==k
def disk(r):
    n=int(np.ceil(r)); y,x=np.mgrid[-n:n+1,-n:n+1]; return (x*x+y*y)<=r*r+0.25
d=np.load(sys.argv[1]); shape=tuple(int(x) for x in d['shape']); org=d['org']; h=float(d['h'])
S=np.unpackbits(d['occ'])[:np.prod(shape)].reshape(shape).astype(bool)
hmm=h*1000/SCALE; vx=lambda mm:max(1,int(round(mm/hmm)))
zi=lambda zm:int(np.floor((zm-org[2])/h))
log('shape',shape,'voxel mm',hmm)
import os
if os.path.exists(sys.argv[2]+".ckpt.npy"):
    F=np.unpackbits(np.load(sys.argv[2]+".ckpt.npy"))[:np.prod(shape)].reshape(shape).astype(bool); log("resumed from checkpoint")
else:
    # ground: fill beneath any surface that lies below floor level (podium, stairs)
    z0=zi(0.35); low=S[:,:,:z0]
    low|=np.flip(np.logical_or.accumulate(np.flip(low,2),axis=2),2)
    # 1 seal + flood + restore
    def closed_fill(S,r):
        Sd=dilate(S,r); np.logical_not(Sd,out=Sd)
        out=exterior(Sd); del Sd
        np.logical_not(out,out=out)
        Fx=erode(out,r); del out
        Fx|=S
        return Fx
    F=closed_fill(S,vx(R_CLOSE)); log('closed fill',F.sum()/1e6,'M')
    # 1b roomy interior voids that leak through doors and windows: found on a half-resolution grid
    ev=tuple(s-s%2 for s in shape)
    pool=lambda a:a[:ev[0],:ev[1],:ev[2]].reshape(ev[0]//2,2,ev[1]//2,2,ev[2]//2,2).any((1,3,5))
    Sc=pool(S); Fc=pool(F); cv=lambda mm:max(1,int(round(mm/(2*hmm))))
    voids=np.zeros_like(Sc)
    for R in R_VOIDS:
        V=closed_fill(Sc,cv(R)); V&=~Fc
        n=cv(R+0.25); X=dilate(erode(V,n),n); X&=V
        for i in range(cv(0.45*R+0.5)): X=(dil26(X) if i%3==1 else dil6(X)); X&=V   # reach into corners
        log('  seal',R,'mm: voids',X.sum()*8/1e6,'M of',V.sum()*8/1e6,'M'); voids|=X
    del V,X,Sc,Fc
    up=np.repeat(np.repeat(np.repeat(voids,2,0),2,1),2,2); del voids
    F[:ev[0],:ev[1],:ev[2]]|=up; del up
    n=vx(R_SLIVER); F=erode(dilate(F,n),n); F|=S           # seal the slivers left along walls
    log('with interiors',F.sum()/1e6,'M')
    # 2 re-cut openings the sealing covered, straight inwards, never through a real surface (in z slices to bound memory)
    D=vx(D_CARVE); halo=D+3; step=160; before=int(F.sum())
    G=np.empty_like(F)
    for z0 in range(0,shape[2],step):
        a=max(z0-halo,0); b=min(z0+step+halo,shape[2])
        f=F[:,:,a:b]
        if not f.any(): G[:,:,z0:z0+step]=False; continue
        f=f.copy(); s=S[:,:,a:b]; E=~f; Hk=None
        for k in range(D):
            En=dil6(E); Lk=np.greater(En,E); Lk&=f
            if Hk is None: Hk=np.greater(Lk,s)
            else: t=dil6(Hk); t&=Lk; Hk=np.greater(t,s)
            f&=~Hk; E=En
        G[:,:,z0:z0+step]=f[:,:,z0-a:z0-a+min(step,shape[2]-z0)]
    F=G; del G,E,En,Lk,Hk,f,s
    log('carved',(before-int(F.sum()))/1e6,'M')
    # 3 thicken features too thin for a 0.4 nozzle (per layer, in plan)
    ro=disk(THIN_R/hmm); rd=disk(THIN_R/hmm)
    added=0
    for z in range(shape[2]):
        L=F[:,:,z]
        if not L.any(): continue
        thin=L&~ndi.binary_opening(L,ro)
        if thin.any():
            g=ndi.binary_dilation(thin,rd); added+=int((g&~L).sum()); L|=g
    log('thickened, added',added/1e6,'M')
    np.save(sys.argv[2]+'.ckpt.npy',np.packbits(F,axis=None))
# 4 brackets: working down from the top, every voxel that overhangs the layer below by more than a small
# ledge gets a supporting voxel one step down and one step towards the nearest solid in that lower layer.
# Repeated layer after layer this grows 45-degree gussets under arms and pointed arches under bridges.
near=disk(1+OVH_TOL/hmm); Dmax=BRACKET_MAX/hmm; added=0; s8=ndi.generate_binary_structure(2,2)
for z in range(shape[2]-2,-1,-1):
    A=F[:,:,z+1]
    if not A.any(): continue
    L=F[:,:,z]
    if not L.any(): continue
    N=A&~ndi.binary_dilation(L,near)
    if not N.any(): continue
    O=A&~ndi.binary_dilation(L,s8)                 # everything beyond 45 degrees...
    lab,_=ndi.label(O,s8); keep=np.unique(lab[N&O]); keep=keep[keep>0]
    O=np.isin(lab,keep)                            # ...in patches that exceed the ledge tolerance somewhere
    dist,(ix,iy)=ndi.distance_transform_edt(~L,return_indices=True)
    p=np.argwhere(O&(dist<=Dmax))
    if not len(p): continue
    tx=ix[p[:,0],p[:,1]]-p[:,0]; ty=iy[p[:,0],p[:,1]]-p[:,1]; n=np.hypot(tx,ty)
    ux=p[:,0]+np.rint(tx/n).astype(int); uy=p[:,1]+np.rint(ty/n).astype(int)
    before=int(L.sum()); L[ux,uy]=True; added+=int(L.sum())-before
log('brackets, added',added/1e6,'M')
# 5 base slab
zs=zi(-2.8); half=BASE/2*SCALE/1000
cx=(-61.53+61.92)/2; cy=(-67.76+53.15)/2
ix0=int(round((cx-half-org[0])/h)); ix1=int(round((cx+half-org[0])/h)); iy0=int(round((cy-half-org[1])/h)); iy1=int(round((cy+half-org[1])/h))
zb=zs-vx(SLAB); assert zb>=0 and ix0>=0 and iy0>=0 and ix1<=shape[0] and iy1<=shape[1],(zb,ix0,ix1,iy0,iy1,shape)
F[:,:,:zb]=False
F[ix0:ix1,iy0:iy1,zb:zs+1]=True
# the podium top is made dead flat (the film ground slopes by a voxel or so, which would print as contour lines)
foot=F[:,:,zi(-0.3)].copy(); F[foot,zs:zi(0.0)+1]=True
# anything under the podium level sits on the slab
lowz=zi(0.0)
col=np.flip(np.logical_or.accumulate(np.flip(F[:,:,zs:lowz+1],2),axis=2),2); F[:,:,zs:lowz+1]|=col
# 4b print check, layer by layer from the bed: every voxel must rest (within 45 degrees) on the layer below,
# or lie within REACH of something that does (a short bridge or stub). What fails gets a pillar straight
# down if solid is close below, otherwise it is trimmed.
INF=np.int16(10000); Rv=vx(REACH); Hv=vx(PILLAR_MAX)
dist=np.full(shape[:2],INF,np.int16); gap=np.zeros(shape[:2],np.int16); pill=trim=0
fp4=ndi.generate_binary_structure(2,1); fp8=ndi.generate_binary_structure(2,2)
for z in range(zb,shape[2]):
    L=F[:,:,z]
    if z==zb: dist=np.where(L,0,INF).astype(np.int16)
    elif L.any():
        m=ndi.minimum_filter(dist,footprint=fp8)
        dist=np.where(L,m,INF)
        U=L&(dist>Rv)
        if U.any():
            for i in range(Rv):
                nd=ndi.minimum_filter(dist,footprint=fp4 if i%2 else fp8)+np.int16(1)
                dist=np.where(L,np.minimum(dist,nd),INF)
            U=L&(dist>Rv)
            if U.any():
                can=U&(gap<=Hv)
                for g in np.unique(gap[can]): F[can&(gap==g),z-int(g):z]=True
                pill+=int(can.sum()); dist[can]=0
                rest=U&~can; trim+=int(rest.sum()); L[rest]=False; dist[rest]=INF
    else: dist[:]=INF
    gap=np.where(F[:,:,z],0,np.minimum(gap+1,30000)).astype(np.int16)
log('print check: pillar footprints',pill,'voxels, trimmed',trim,'voxels')
# 6 one body: drop floaters, fill sealed voids
del S
lab,n=ndi.label(F,structure=np.ones((3,3,3),bool),output=np.int32)   # diagonal contact counts: brackets step diagonally
cnt=np.zeros(n+1,np.int64)
for i in range(0,shape[0],64): cnt+=np.bincount(lab[i:i+64].ravel(),minlength=n+1)
cnt[0]=0; main=cnt.argmax()
log('components',n,'main',cnt[main]/1e6,'M  dropped voxels',(cnt.sum()-cnt[main]),'largest dropped',np.sort(cnt)[-6:-1])
# floating pieces big enough to matter are tied straight down to the body; specks are dropped
objs=ndi.find_objects(lab)
for k in np.nonzero(cnt>=MIN_FLOATER)[0]:
    if k==main: continue
    sx,sy,sz=objs[k-1]; sub=lab[sx,sy,:sz.stop]; own=sub==k
    fp=own.any(2); zlow=np.where(fp,own.argmax(2),0)
    ismain=sub==main; tied=0
    for i,j in np.argwhere(fp):
        below=np.nonzero(ismain[i,j,:zlow[i,j]])[0]
        if len(below): sub[i,j,below[-1]:zlow[i,j]]=main; tied+=1
    if tied: sub[own]=main
    print('   floater',int(cnt[k]),'voxels at m',[round(float((s.start+s.stop)/2*h+o),1) for s,o in zip((sx,sy,sz),org)],'tied down' if tied else 'dropped',flush=True)
F=lab==main; del lab
# sealed voids: outside air is found on a half-resolution grid, then grown a few voxels into fine crevices
ev=tuple(s-s%2 for s in shape)
Cs=F[:ev[0],:ev[1],:ev[2]].reshape(ev[0]//2,2,ev[1]//2,2,ev[2]//2,2).any((1,3,5))
Ec=exterior(~Cs); del Cs
air=np.ones(shape,bool); air[:ev[0],:ev[1],:ev[2]]=np.repeat(np.repeat(np.repeat(Ec,2,0),2,1),2,2); del Ec
for i in range(6): air=dil6(air); air&=~F
F=~air; del air
log('final',F.sum()/1e6,'M voxels  volume cm3',F.sum()*hmm**3/1000)
np.savez(sys.argv[2],occ=np.packbits(F,axis=None),shape=shape,org=org,h=h,zb=zb,box=[ix0,ix1,iy0,iy1])
