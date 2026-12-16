"""Validate and write STL + 3MF. usage: 5_export.py <prefix_mesh.npz> <out_dir> <name>"""
import numpy as np, sys, zipfile, trimesh, os
d=np.load(sys.argv[1]); v=d['v'].astype(np.float64); t=d['t']
m=trimesh.Trimesh(v,t,process=False)
m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces()); m.remove_unreferenced_vertices()
print('tris',len(m.faces),'watertight',m.is_watertight,'winding ok',m.is_winding_consistent,'bodies',m.body_count if len(m.faces)<3e6 else '?')
if not m.is_watertight:
    e=trimesh.grouping.group_rows(m.edges_sorted,require_count=1); print('  open edges',len(e))
    trimesh.repair.fill_holes(m); print('  after fill_holes watertight',m.is_watertight)
if m.volume<0: m.invert()
u,c=np.unique(m.edges_sorted,axis=0,return_counts=True); print("edge sharing histogram (all must be 2):",np.bincount(c).tolist())
print('volume cm3',round(m.volume/1000,1),'extents mm',m.extents.round(2),'bounds',m.bounds.round(2).tolist())
out=sys.argv[2]; name=sys.argv[3]; os.makedirs(out,exist_ok=True)
m.export(f'{out}/{name}.stl')
V=m.vertices; T=m.faces
vs=''.join(f'<vertex x="{x:.3f}" y="{y:.3f}" z="{z:.3f}"/>' for x,y,z in V)
ts=''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in T)
model=('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
 f'<metadata name="Title">Sagrada Familia 1:1050</metadata><resources><object id="1" type="model" name="{name}"><mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh></object></resources>'
 '<build><item objectid="1"/></build></model>')
with zipfile.ZipFile(f'{out}/{name}.3mf','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model',model)
for f in ('stl','3mf'): print(f, round(os.path.getsize(f'{out}/{name}.{f}')/1e6,1),'MB')
