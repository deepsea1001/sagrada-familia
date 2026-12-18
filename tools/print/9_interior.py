"""Carve a nave with columns behind an open main door into the print mesh, and build the door tray that carries a note.
usage: 9_interior.py <model_mesh.npz> <out_dir> <name>
Millimetres, z=0 is the bed. The Glory facade (the main door) faces -y. Everything is drawn about the nave axis
at x=0 and shifted by X0 at the end. Every ceiling is a 45 degree pointed arch, so nothing needs support."""
import numpy as np, sys, os, zipfile, manifold3d as m3
M=m3.Manifold; CS=m3.CrossSection
X0=-0.25                 # nave axis: midway between the two central porch columns
F=7.5                    # floor: the level of the porch in front of the door
YF=-44.5                 # inside face of the front wall (the facade is about 4 mm thick)
A=4.8; ZN=47.0; YN=6.0   # central nave: half-width, springing of its vault, end of the straight part (a round apse follows)
YH=-40.0; ZL=24.0        # the first bay stays low, under the facade towers: where the tall nave starts, and the low vault's springing
XI=7.4; XO=18.8; ZA=25.0; YAF=YF+2.5   # aisles: inner and outer wall, springing of their vault, front wall
PITCH=7.0; NBAY=7        # arcade bays, counted from the front wall
COL_R=1.3; ZARC=18.0     # column radius, springing of the arcade arches
DW=3.4; DZ=15.2          # door: half-width, top of its straight sides (pointed above)
WIN_W=0.7; WZ0=43.5; WZ1=47.0; WIN_X=8.3; WINS=(1,2,3,4,5)   # clerestory windows: half-width, sill, top of straight sides, how far out they cut, which bays
CROP=(-51.5,-58.9,44.3,58.0)                      # the base trimmed to the building: x0, y0, x1, y1
SCHOOL=(-60.0,-39.5,-47.5,-18.0); GROUND=4.375    # the separate school building, taken off down to the podium it stands on
YA=YF+PITCH*NBAY
def tf(m,rows,t=(0,0,0)): return m.transform(np.c_[np.array(rows,float),np.array(t,float)])
def prism_y(poly,y0,y1):   # poly in (x,z), extruded from y0 to y1
    return tf(M.extrude(CS([poly]),y1-y0),[[1,0,0],[0,0,-1],[0,1,0]],(0,y1,0))
def prism_x(poly,x0,x1):   # poly in (y,z), extruded from x0 to x1
    return tf(M.extrude(CS([poly]),x1-x0),[[0,0,1],[1,0,0],[0,1,0]],(x0,0,0))
def box(x0,x1,y0,y1,z0,z1): return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def arch(c,hw,z0,zs): return [(c-hw,z0),(c+hw,z0),(c+hw,zs),(c,zs+hw),(c-hw,zs)]
both=lambda m: m+m.mirror((1,0,0))
# --- the cut ---
nave=prism_y(arch(0,A,F,ZL),YF,YH+0.01)+prism_y(arch(0,A,F,ZN),YH,YN)+M.revolve(CS([[(0,F),(A,F),(A,ZN),(0,ZN+A)]]),96).translate((0,YN,0))
aisles=both(prism_y(arch((XI+XO)/2,(XO-XI)/2,F,ZA),YAF,YA))
ycs=[YF+PITCH*k for k in range(NBAY+1)]
arcade=M()
for y0,y1 in zip(ycs[:-1],ycs[1:]): arcade+=prism_x(arch((y0+y1)/2,(y1-y0)/2,F,ZARC),A-0.05,XI+0.05)
cols=M()
for yc in ycs: cols+=M.cylinder(ZARC+COL_R-F+1,COL_R,COL_R,48).translate(((A+XI)/2,yc,F-1))   # what stays standing
arcade=both(arcade-cols)
altar=M.cylinder(0.6,3.4,3.4,64).translate((0,YN+0.6,F-0.01))+box(-1.6,1.6,YN+0.9,YN+2.3,F,F+2.0)   # a step and an altar in the apse
door=prism_y(arch(0,DW,F,DZ),-49.8,YF+0.05)
path=box(-DW,DW,-58.8,-48.0,F,F+1.4)                 # a level way in from the edge of the esplanade, through its parapet
wins=M()
for k in WINS: wins+=prism_x(arch(YF+PITCH*(k+0.5),WIN_W,WZ0,WZ1),0,WIN_X)
core=nave+aisles+arcade-altar
tool=(core+door+path+both(wins)).translate((X0,0,0))
d=np.load(sys.argv[1]); body=M(m3.Mesh(np.ascontiguousarray(d['v'],np.float32),np.ascontiguousarray(d['t'],np.uint32)))
assert body.status()==m3.Error.NoError, body.status()
out=body-tool
full=out.volume()
out=(out^box(CROP[0],CROP[2],CROP[1],CROP[3],-1,400))-box(SCHOOL[0],SCHOOL[2],SCHOOL[1],SCHOOL[3],GROUND,40)
parts=out.decompose(); vols=sorted([p.volume() for p in parts],reverse=True)
print('body tris',body.num_tri(),'-> with interior',out.num_tri(),'pieces',len(parts),'(volumes mm3 of the smaller ones:',[round(v,3) for v in vols[1:6]],')')
if len(parts)>1: out=max(parts,key=lambda p:p.volume())
print('volume cm3 %.2f -> carved %.2f (removed %.2f) -> base trimmed and school removed %.2f (removed %.2f)'%(body.volume()/1e3,full/1e3,(body.volume()-full)/1e3,out.volume()/1e3,(full-out.volume())/1e3))
ob=out.bounding_box(); print('size mm',np.round(np.array(ob[3:])-np.array(ob[:3]),2))
print('cut that falls outside the solid, core only (mm3): %.3f'%(core.translate((X0,0,0))-body).volume())
# --- the door tray (drawn in place) ---
sl=body.slice(F+0.7)^CS.square((12,5)).translate((X0-6,-60))
pf=min(np.asarray(p)[:,1].min() for p in sl.to_polygons())      # front face of the parapet
print('parapet front face at y=%.2f'%pf)
FIT=0.10; FIT_TOP=0.15                           # gap between the door piece and the doorway: at each side, and under the pointed top (which sags a little in printing)
YT=-2.0; SW=2.9; PW=DW-FIT; YPB=-46.5            # back of the tray, half-width of its floor, half-width and back face of the door piece
PZ=DZ+DW-FIT_TOP*2**0.5-PW                       # top of the door piece's straight sides
head=box(-5.5,5.5,pf-0.15-1.6,pf-0.15,F,F+2.2)
strip=box(-SW,SW,pf-1.0,YPB,F,F+0.6)+box(-SW,SW,YPB-0.01,YT,F,F+1.0)       # thin where it crosses the porch, so less of the door is hidden
rails=both(box(SW-0.8,SW,YPB,YT,F+1.0,F+2.0))
back=box(-SW,SW,YT-1.0,YT,F+1.0,F+4.0)
# The doors are the piece of the facade that the doorway removed (door, frame, lintel, tympanum), smaller by FIT,
# so with the tray pushed home the front looks as it did. The relief below is added on top of it.
plate=prism_y([(-PW,F),(PW,F),(PW,PZ),(0,PZ+PW),(-PW,PZ)],-49.8,YPB).translate((X0,0,0))^body
plate-=both(box(PW-0.2,PW+1,-50,YPB+1,F-0.1,F+0.4)).translate((X0,0,0))      # relief at the foot, where the first layers on the bed spread
XD=-0.30; DL=-2.05; DR=1.45; YD=-48.25; DTOP=11.3     # the door itself in that piece: centre line, edges, face, top (measured)
YTY=-48.38; XP=-0.30                                  # the tympanum's face and the centre of its stepped triangle
det=M()
for k,z in enumerate((8.35,9.15,9.95,10.75)):        # rows of raised dashes on each leaf: the real doors are covered in rows of raised lettering
    for a,b in ((0,0.60),(0.95,1.45)) if k%2==0 else ((0,0.85),):
        det+=box(DL+a,DL+b,YD-0.30,YD+0.2,z,z+0.4)+box(DR-b,DR-a,YD-0.30,YD+0.2,z,z+0.4)
    if k%2: det+=box(XD-0.75,XD-0.3,YD-0.30,YD+0.2,z,z+0.4)+box(XD+0.3,XD+0.75,YD-0.30,YD+0.2,z,z+0.4)
for k in range(5): det+=box(XP-1.3+0.25*k,XP+1.3-0.25*k,YTY-0.30,YTY+0.2,13.4+0.4*k,13.8+0.4*k+0.01)   # the stepped triangle, which is too shallow in the source to print
plate=plate+det-box(XD-0.15,XD+0.15,YD-0.6,YD+0.30,F,DTOP)                                           # and the line between the two leaves
tray=(head+strip+rails+back).translate((X0,0,0))+plate
tray=max(tray.decompose(),key=lambda p:p.volume())
print('tray: pieces',len(tray.decompose()),'volume cm3 %.2f'%(tray.volume()/1e3),'size',np.round(np.array(tray.bounding_box()[3:])-np.array(tray.bounding_box()[:3]),2))
print('tray seated: overlap with model mm3 %.5f   smallest gap mm %.3f'%((tray^out).volume(),tray.min_gap(out,3.0)))
sweep=[(tray.translate((0,-s,0))^out).volume() for s in np.arange(0.5,62,0.5)]
print('tray pulled straight out 0.5..62 mm: worst overlap mm3 %.5f'%max(sweep))
for dx in (-0.8*FIT,0.8*FIT): print('  same, shifted %+.2f mm sideways: worst overlap mm3 %.5f'%(dx,max((tray.translate((dx,-s,0))^out).volume() for s in np.arange(0,62,1.0))))
print('  tray pushed 0.3 mm further in: overlap mm3 %.4f (the stop)'%(tray.translate((0,0.3,0))^out).volume())
scroll=M.cylinder(40,3,3,48).rotate((-90,0,0)).translate((X0,YPB+0.5,F+2.0+np.sqrt(9-(SW-0.8)**2)))
print('6 mm scroll, 40 mm long, on the tray: overlap with tray %.4f, with model %.4f mm3; pulled out: worst %.4f'%((scroll^tray).volume(),(scroll^out).volume(),max((scroll.translate((0,-s,0))^out).volume() for s in np.arange(0,62,1.0))))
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
bb=tray.bounding_box(); flat=tray.translate((-(bb[0]+bb[3])/2,-(bb[1]+bb[4])/2,-bb[2]))     # the tray prints as it lies
test=out^box(X0-13,X0+13,-60,-29.5,0,27)                                                  # the porch, the door and the first two bays
test=max(test.decompose(),key=lambda p:p.volume())                                       # drop crumbs of the porch canopy cut by the top face
tb=test.bounding_box(); test=test.translate((-(tb[0]+tb[3])/2,-(tb[1]+tb[4])/2,0))
o=sys.argv[2]; n=sys.argv[3]; os.makedirs(o,exist_ok=True)
for nm,mf in ((n+'_interior',out),('tray_inplace',tray),('interior_cut',tool),('scroll_inplace',scroll)):
    v,t=arr(mf); np.savez(f'{o}/{nm}_mesh.npz',v=v.astype(np.float32),t=t.astype(np.int32))
write3mf(f'{o}/{n}_interior.3mf',[(n+'_interior',arr(out.translate((-(ob[0]+ob[3])/2,-(ob[1]+ob[4])/2,0))))],'Sagrada Familia 1:1050 with an open nave')   # centred for the slicer
write3mf(f'{o}/door_tray.3mf',[('door_tray',arr(flat))],'Door tray')
write3mf(f'{o}/interior_test.3mf',[('door_and_nave_test',arr(test.translate((0,-12,0)))),('door_tray',arr(flat.rotate((0,0,90)).translate((0,22,0))))],'Door and nave test')
print('test piece',np.round(np.array(test.bounding_box()[3:])-np.array(test.bounding_box()[:3]),2),'pieces',len(test.decompose()))
