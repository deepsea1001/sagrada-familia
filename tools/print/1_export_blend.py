"""Export every mesh of a camera study as world-space triangles (metres). usage: 1_export_blend.py <study.blend>  -> mesh.npz, cols.json"""
import bpy, sys, numpy as np, json
bpy.ops.wm.open_mainfile(filepath=sys.argv[1], use_scripts=False)
sc=bpy.context.scene
V=[];T=[];C=[];names=[];off=0;info=[]
cols=[c for c in sc.collection.children]
for ci,c in enumerate(cols):
    names.append(c.name)
    nt=0; mn=np.full(3,1e9); mx=-mn
    for o in c.all_objects:
        if o.type!='MESH': continue
        me=o.data
        me.calc_loop_triangles()
        n=len(me.vertices)
        v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
        M=np.array(o.matrix_world,dtype=np.float64)
        v=(v@M[:3,:3].T+M[:3,3]).astype(np.float32)
        t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
        if len(t)==0: continue
        V.append(v);T.append(t+off);C.append(np.full(len(t),ci,np.int16));off+=n;nt+=len(t)
        mn=np.minimum(mn,v.min(0));mx=np.maximum(mx,v.max(0))
    info.append((c.name,nt,mn.round(1).tolist(),mx.round(1).tolist()))
    print(c.name,nt,mn.round(1),mx.round(1))
np.savez('mesh.npz',v=np.concatenate(V),t=np.concatenate(T),c=np.concatenate(C))
json.dump(info,open('cols.json','w'),ensure_ascii=False)
