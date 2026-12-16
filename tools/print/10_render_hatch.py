"""Underside and cutaway renders of the hatch. usage: 10_render_hatch.py <dir with the meshes from 9_hatch.py> <out_prefix>"""
import bpy, sys, numpy as np, math, manifold3d as m3
from mathutils import Vector
M=m3.Manifold; D=sys.argv[1]; YC=-15.0
def load(f):
    d=np.load(f); return M(m3.Mesh(np.ascontiguousarray(d['v'],np.float32),np.ascontiguousarray(d['t'],np.uint32)))
def arr(mf): mesh=mf.to_mesh(); return np.asarray(mesh.vert_properties)[:,:3].astype(np.float64),np.asarray(mesh.tri_verts).astype(np.int32)
body=load(D+'/Sagrada_Familia_1-1050_hatch_mesh.npz'); lid=load(D+'/lid_inplace_mesh.npz')
locked=lid.translate((0,-YC,0)).rotate((0,0,90)).translate((0,YC,0))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(name,col,rough=0.55):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; return m
def add(name,mf,material):
    v,t=arr(mf); v=v/100.0
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel()); me.polygons.add(len(t))
    me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(t),3,np.int32)); me.update(); me.shade_flat(); me.shade_flat()
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); me.materials.append(material); return ob
stone=mat('stone',(0.80,0.74,0.62)); gold=mat('lid',(0.85,0.45,0.12)); paper=mat('paper',(0.95,0.93,0.86),0.8); red=mat('ribbon',(0.7,0.05,0.08))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.84,0.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
l=bpy.data.lights.new('s','SUN'); l.energy=3.0; l.angle=math.radians(6); so=bpy.data.objects.new('s',l); sc.collection.objects.link(so)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
sc.render.film_transparent=False; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=90
def shoot(loc,tgt,lens,res,sunrot,path):
    co.location=Vector(loc); co.rotation_euler=(Vector(tgt)-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
    so.rotation_euler=[math.radians(a) for a in sunrot]; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
# 1 underside, as if the model were turned over in the hand
objs=[add('body',body,stone),add('lid',locked,gold)]
l.energy=1.6; w.node_tree.nodes['Background'].inputs[1].default_value=0.25
shoot((0.55,-1.5,-2.4),(0,-0.05,0.0),70,(1400,1100),(238,0,35),sys.argv[2]+'_underside.jpg')
l.energy=1.1; w.node_tree.nodes['Background'].inputs[1].default_value=0.45
for o in objs: bpy.data.objects.remove(o)
# 2 cutaway along the nave, with a rolled note for scale
half=body.trim_by_plane((1,0,0),0.0)
scroll=M.cylinder(25,5,5,64).rotate((0,90,0)).translate((-12.5,YC,2.9+5))
band=M.cylinder(3,5.25,5.25,64).rotate((0,90,0)).translate((-1.5,YC,2.9+5))
add('half',half,stone); add('lid',locked.trim_by_plane((1,0,0),0.0),gold); add('scroll',scroll.trim_by_plane((1,0,0),0.0)+scroll.trim_by_plane((-1,0,0),0.0).translate((0,0,0)),paper); add('band',band,red)
shoot((-3.2,-0.75,0.42),(0,-0.12,0.21),80,(1500,1000),(60,0,-70),sys.argv[2]+'_cutaway.jpg')
