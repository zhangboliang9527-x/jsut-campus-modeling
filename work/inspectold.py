import bpy,collections,mathutils,os
from pathlib import Path
f=open(Path(__file__).parent/'inventory.txt','w',encoding='utf8')
def p(*args):print(*args,file=f)
s=bpy.context.scene
p(s.name,len(s.objects),s.render.engine,len(bpy.data.meshes),len(bpy.data.materials),sum(len(m.polygons) for m in bpy.data.meshes))
for c in bpy.data.collections:
 obs=list(c.objects)
 pts=[o.matrix_world@mathutils.Vector(v) for o in obs if o.type in ('MESH','CURVE','FONT') for v in o.bound_box]
 p(c.name,len(obs),*[tuple(round(a(t),2) for a in (min,max)) for t in zip(*pts)],'|',','.join(o.name for o in obs[:3]))
p('Lights',[(o.name,o.data.type,o.data.energy) for o in s.objects if o.type=='LIGHT'][:10])
p('Cams',[(o.name,tuple(map(int,o.location))) for o in s.objects if o.type=='CAMERA'])
p('imgs',[(i.name,bool(i.packed_file),i.filepath) for i in bpy.data.images][:20])
p('MATERIALS')
for m in bpy.data.materials:p(m.name,m.users,' '.join(str(round(x,2)) for x in m.diffuse_color[:3]),' '.join(n.type for n in m.node_tree.nodes) if m.use_nodes else '')
f.close()
prefs=bpy.context.preferences.addons["cycles"].preferences
for t in ['OPTIX','CUDA']:
 try:
  prefs.compute_device_type=t;prefs.refresh_devices()
  print('DEVICES',[(d.name,d.type) for d in prefs.devices])
 except:pass

