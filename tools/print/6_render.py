"""Cycles preview of the print mesh. usage: 6_render.py <mesh.npz> <out_prefix> [res]"""
import bpy, sys, numpy as np, math
from mathutils import Vector
d=np.load(sys.argv[1]); v=d['v'].astype(np.float64)/1000.0*10; t=d['t']   # mm -> scene units (1 unit = 100 mm)
res=int(sys.argv[3]) if len(sys.argv)>3 else 1400
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
me=bpy.data.meshes.new('print'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(t),3,np.int32))
me.update(); me.validate()
ob=bpy.data.objects.new('print',me); sc.collection.objects.link(ob)
mat=bpy.data.materials.new('pla'); mat.use_nodes=True; b=mat.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.80,0.74,0.62,1); b.inputs['Roughness'].default_value=0.55
me.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); pl=bpy.context.object
pm=bpy.data.materials.new('bed'); pm.use_nodes=True; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.055,0.06,0.07,1); pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.6; pl.data.materials.append(pm)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.75,0.8,0.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.55
def sun(rot,energy,ang=4):
    l=bpy.data.lights.new('s','SUN'); l.energy=energy; l.angle=math.radians(ang); o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(a) for a in rot]; sc.collection.objects.link(o)
cam=bpy.data.cameras.new('c'); cam.lens=85; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.resolution_x=res; sc.render.resolution_y=int(res*1.2); sc.view_settings.view_transform='Standard'
sc.render.threads_mode='FIXED'; sc.render.threads=4
views={'nativity':(52,62),'glory':(-38,62),'passion':(218,60),'top':(20,12)}
want=sys.argv[4].split(',') if len(sys.argv)>4 else list(views)
first=True
for name in want:
    az,pol=views[name]
    if first: sun((50,0,az+115),4.0); first=False
    tgt=Vector((0,0,0.72 if name!='top' else 0.35)); r=5.6 if name!='top' else 5.0
    a=math.radians(az); p=math.radians(pol)
    co.location=tgt+Vector((r*math.sin(p)*math.sin(a),-r*math.sin(p)*math.cos(a),r*math.cos(p)))
    co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{sys.argv[2]}_{name}.png'; bpy.ops.render.render(write_still=True)
