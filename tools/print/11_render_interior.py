"""Renders of the carved nave and the door tray. usage: 11_render_interior.py <dir with the meshes from 9_interior.py> <out_prefix>"""
import bpy, sys, numpy as np, math, manifold3d as m3
from mathutils import Vector
M=m3.Manifold; D=sys.argv[1]; N='Sagrada_Familia_1-1050'; X0=-0.25
def load(f):
    d=np.load(f'{D}/{f}_mesh.npz'); return M(m3.Mesh(np.ascontiguousarray(d['v'],np.float32),np.ascontiguousarray(d['t'],np.uint32)))
def arr(mf): mesh=mf.to_mesh(); return np.asarray(mesh.vert_properties)[:,:3].astype(np.float64),np.asarray(mesh.tri_verts).astype(np.int32)
body=load(N+'_interior'); tray=load('tray_inplace'); scroll=load('scroll_inplace')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(name,col,rough=0.6):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; return m
stone=mat('stone',(0.80,0.76,0.66)); bronze=mat('tray',(0.85,0.45,0.12)); paper=mat('paper',(0.95,0.93,0.86),0.8)
def add(mf,material):
    v,t=arr(mf); v=v/100.0
    me=bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel()); me.polygons.add(len(t))
    me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(t),3,np.int32)); me.update(); me.shade_flat()
    ob=bpy.data.objects.new('o',me); sc.collection.objects.link(ob); me.materials.append(material); return ob
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.8,0.84,0.9,1)
l=bpy.data.lights.new('s','SUN'); l.angle=math.radians(8); so=bpy.data.objects.new('s',l); sc.collection.objects.link(so)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_start=0.001
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
sc.render.resolution_x=1400; sc.render.resolution_y=1000; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=90
def shoot(name,objs,loc,tgt,lens,sun=(0.35,0.1,-0.5),energy=2.0,world=0.6):
    obs=[add(m,mt) for m,mt in objs]
    loc=Vector(loc)/100; tgt=Vector(tgt)/100; co.location=loc; co.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
    sd=((tgt-loc).normalized()+Vector(sun)).normalized(); so.rotation_euler=sd.to_track_quat('-Z','Y').to_euler(); l.energy=energy; bg.inputs[1].default_value=world
    sc.render.filepath=f'{sys.argv[2]}_{name}.jpg'; bpy.ops.render.render(write_still=True)
    for o in obs: bpy.data.objects.remove(o)
out=lambda m,s: m.translate((0,-s,0))
shoot('doors_closed',[(body,stone),(tray,bronze)],(10,-104,21),(-0.25,-49,12.5),105)
shoot('doors_out',[(body,stone),(out(tray,14),bronze),(out(scroll,14),paper)],(14,-110,24),(0,-48,12),75)
shoot('nave_section',[(body.trim_by_plane((-1,0,0),-X0),stone),(tray,bronze),(scroll,paper)],(150,-20,45),(0,-20,24),50)
shoot('nave_plan',[(body.trim_by_plane((0,0,-1),-21.0),stone)],(20,-75,150),(0,-22,8),60)
