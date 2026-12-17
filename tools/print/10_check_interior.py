"""Layer check of the carved region, on the meshes: what starts in mid-air and how far layers overhang, before and after.
usage: 10_check_interior.py <model_mesh.npz> <model_interior_mesh.npz>"""
import numpy as np, sys, manifold3d as m3
M=m3.Manifold; CS=m3.CrossSection
BOX=(-26,-61,0,26,16,58); LAYER=0.2
def load(f):
    d=np.load(f); return M(m3.Mesh(np.ascontiguousarray(d['v'],np.float32),np.ascontiguousarray(d['t'],np.uint32)))
clip=M.cube((BOX[3]-BOX[0],BOX[4]-BOX[1],BOX[5]-BOX[2])).translate(BOX[:3])
def scan(body):
    body=body^clip; prev=None; isl=[]; ovh={0.3:0.0,0.45:0.0,0.6:0.0,0.9:0.0}; area=0.0
    for z in np.arange(LAYER/2,BOX[5],LAYER):
        cs=body.slice(float(z)); area+=cs.area()
        if prev is not None:
            for c in cs.decompose():
                if c.area()>0.02 and (c^prev).area()<1e-6: b=c.bounds(); isl.append((round(float(z),1),round(c.area(),3),round((b[0]+b[2])/2,1),round((b[1]+b[3])/2,1)))
            for r in ovh: ovh[r]+=(cs-prev.offset(r,m3.JoinType.Round,2.0,16)).area()
        prev=cs
    return isl,ovh,area
for name,f in (('before',sys.argv[1]),('with interior',sys.argv[2])):
    isl,ovh,area=scan(load(f))
    print(f'{name}: layer area {area/100:.0f} cm2; regions starting in mid-air: {len(isl)}; material past the layer below by more than '+', '.join(f'{r} mm: {a:.1f} mm2' for r,a in ovh.items()))
    if isl: print('   largest of them %.3f mm2, all together %.2f mm2'%(max(i[1] for i in isl),sum(i[1] for i in isl)))
