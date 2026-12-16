"""Cut a twist-lock hatch and note chamber into the underside of the print mesh, and build its lid.
usage: 9_hatch.py <model_mesh.npz> <out_dir> <name>
Millimetres. The hatch axis is vertical through (0, YC); z=0 is the bed."""
import numpy as np, sys, os, zipfile, manifold3d as m3
M=m3.Manifold; CS=m3.CrossSection
YC=-15.0          # hatch centre along the nave axis (Glory side is -y)
RB=15.0           # bore radius: a 30 mm opening
RG=17.3           # groove radius
RC=17.5           # chamber radius
LEDGE=1.6         # thickness of the ring the lid hangs on (8 layers at 0.2)
GROOVE=1.6        # groove height at its outer wall; a 45 degree ceiling above it stops the lid being pushed through
NECK=0.7          # straight bore above that ceiling, before the chamber widens
ZC1=13.0          # top of the chamber's straight wall; a 45 degree cone closes it above
LID_R=14.7; LUG_R=16.8; LUG_T=1.2; LUG_A=15.0     # lid radius, lug reach, lug thickness, lug half-angle
NOTCH_A=19.0; TURN=90.0; BUMP=0.4; SEG=180
ZG=LEDGE+GROOVE; ZFLOOR=ZG+(RG-RB)+NECK          # groove ceiling starts at ZG; chamber floor
def sector(r0,r1,a0,a1,z0,z1,n=48):
    a=np.radians(np.linspace(a0,a1,n)); p=np.r_[np.c_[r1*np.cos(a),r1*np.sin(a)],np.c_[r0*np.cos(a[::-1]),r0*np.sin(a[::-1])]]
    return M.extrude(CS([p.tolist()]),z1-z0).translate((0,0,z0))
def cyl(r0,r1,z0,z1): return M.cylinder(z1-z0,r0,r1,SEG).translate((0,0,z0))
both=lambda f:f(0)+f(180)
# --- the cut ---
tool=cyl(RB,RB,-1,ZFLOOR+0.01)+cyl(RB+0.5,RB,-0.001,0.5)                      # bore, eased at the bed for the first-layer squish
tool+=both(lambda o:sector(RB-0.2,RG,o-NOTCH_A,o+NOTCH_A,-1,LEDGE+0.01))    # where the lugs go in
tool+=both(lambda o:sector(RB-0.2,RG,o-NOTCH_A,o+TURN+NOTCH_A,LEDGE,ZG+0.01))   # quarter-turn groove; the rest stays as stops
tool+=both(lambda o:cyl(RG,RB,ZG,ZG+RG-RB)^sector(0,RG+1,o-NOTCH_A,o+TURN+NOTCH_A,ZG-0.5,ZFLOOR))   # its ceiling: a 45 degree cone, so it prints unsupported and the lugs cannot pass
tool-=both(lambda o:sector(RB-0.3,RG+0.1,o+TURN-LUG_A-6,o+TURN-LUG_A-2,LEDGE-0.01,LEDGE+BUMP))  # a bump the lug must be lifted over to turn back
tool+=cyl(RC,RC,ZFLOOR,ZC1+0.01)+cyl(RC,0.01,ZC1,ZC1+RC)               # chamber with a self-supporting cone roof
marks=both(lambda o:M.extrude(CS([[[RG+1.6,0],[RG+4.6,-1.7],[RG+4.6,1.7]]]),0.9).translate((0,0,-0.5)).rotate((0,0,o)))   # arrows: slot here = open
marks+=both(lambda o:cyl(1.1,1.1,-0.5,0.4).translate((RG+3.1,0,0)).rotate((0,0,o+TURN)))                                    # dots: slot here = locked
tool=(tool+marks).translate((0,YC,0))
# --- the lid (drawn in place, hanging on the ledge: outer face 0.2 mm shy of the bed plane) ---
lid=cyl(LID_R,LID_R,0.2,LEDGE+LUG_T)+both(lambda o:sector(LID_R-0.3,LUG_R,o-LUG_A,o+LUG_A,LEDGE,LEDGE+LUG_T))
lid-=M.cube((22,2.4,1.2)).translate((-11,-1.2,0.2-0.2))                       # coin slot, along the lug axis
lid-=(cyl(LID_R+1,LID_R+1,0.19,0.5)-cyl(LID_R-0.3,LID_R+0.001,0.19,0.5))      # small bevel on the visible rim
lid=lid.translate((0,YC,0))
d=np.load(sys.argv[1]); body=M(m3.Mesh(np.ascontiguousarray(d['v'],np.float32),np.ascontiguousarray(d['t'],np.uint32)))
assert body.status()==m3.Error.NoError, body.status()
above=tool.trim_by_plane((0,0,1),0.0)
breach=(above-body).volume()
out=body-tool
parts=out.decompose()
print('body tris',body.num_tri(),'-> with hatch',out.num_tri(),'pieces',len(parts),'genus',out.genus())
print('cut volume cm3 %.2f   cut that falls outside the solid: %.4f mm3'%(above.volume()/1000,breach))
print('lid volume cm3 %.2f  lid vs seat interference mm3 %.5f  smallest lid-to-seat gap mm %.3f'%(lid.volume()/1000,(lid^out).volume(),lid.min_gap(out,2.0)))
turned=lid.translate((0,-YC,0)).rotate((0,0,TURN)).translate((0,YC,0))
print('locked position: interference mm3 %.5f  gap mm %.3f'%((turned^out).volume(),turned.min_gap(out,2.0)))
for dz in (0.3,0.7):
    sweep=[(lid.translate((0,-YC,dz)).rotate((0,0,a)).translate((0,YC,0))^out).volume() for a in np.linspace(0,TURN,46)]
    print(f'  lid lifted {dz} mm, swept 0..90 deg: worst interference mm3 %.5f'%max(sweep))
low=[(lid.translate((0,-YC,0)).rotate((0,0,a)).translate((0,YC,0))^out).volume() for a in np.linspace(0,TURN,46)]
for nm,a in (('open',0.0),('locked',TURN)):
    hit=[dz for dz in np.arange(0.05,6.0,0.05) if (lid.translate((0,-YC,dz)).rotate((0,0,a)).translate((0,YC,0))^out).volume()>1e-4]
    print(f'  lid pushed straight in, {nm} position: stopped after', round(float(hit[0]),2) if hit else 'NEVER (falls into the chamber)','mm')
print('  lid hanging (not lifted): interference appears at',[round(float(a)) for a,v in zip(np.linspace(0,TURN,46),low) if v>1e-4][:1] or 'never','deg  (the detent)')
def arr(mf): mesh=mf.to_mesh(); return np.asarray(mesh.vert_properties)[:,:3].astype(np.float64),np.asarray(mesh.tri_verts).astype(np.int64)
def write3mf(path,objs,title):
    res='';build=''
    for i,(nm,(v,t)) in enumerate(objs,1):
        vs=''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x,y,z in v); ts=''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in t)
        res+=f'<object id="{i}" type="model" name="{nm}"><mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh></object>'; build+=f'<item objectid="{i}"/>'
    model=f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">{title}</metadata><resources>{res}</resources><build>{build}</build></model>'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',model)
    print(' wrote',path,round(os.path.getsize(path)/1e6,2),'MB')
# the lid prints inner face down, so nothing overhangs
flat=lid.translate((0,-YC,-(LEDGE+LUG_T))).rotate((180,0,0))
coupon=out^M.cube((46,46,9)).translate((-23,YC-23,0))
coupon=coupon.translate((0,-YC,0))
o=sys.argv[2]; n=sys.argv[3]; os.makedirs(o,exist_ok=True)
vb,tb=arr(out); np.savez(f'{o}/{n}_hatch_mesh.npz',v=vb.astype(np.float32),t=tb.astype(np.int32))
vl,tl=arr(lid); np.savez(f'{o}/lid_inplace_mesh.npz',v=vl.astype(np.float32),t=tl.astype(np.int32))
write3mf(f'{o}/{n}_hatch.3mf',[(n+'_hatch',(vb,tb))],'Sagrada Familia 1:1050 with note hatch')
write3mf(f'{o}/hatch_lid.3mf',[('hatch_lid',arr(flat))],'Hatch lid')
write3mf(f'{o}/hatch_fit_test.3mf',[('seat_test',arr(coupon.translate((-28,0,0)))),('hatch_lid',arr(flat.translate((28,0,0))))],'Hatch fit test')
print('lid flat size',np.ptp(arr(flat)[0],axis=0).round(2),'coupon',np.ptp(arr(coupon)[0],axis=0).round(2),'pieces',len(coupon.decompose()))
