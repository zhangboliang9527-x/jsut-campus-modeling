from pathlib import Path
import bpy,sys,math,json,struct,numpy as np
from mathutils import Vector
D=Path(__file__).parent
O=D.parents[1]/'outputs'
bpy.ops.wm.open_mainfile(filepath=str(O/'江小狸-表情与动作.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
print('BLEND',len(s.objects),s.frame_end,len(bpy.data.actions),len(bpy.data.libraries),s.camera.name,flush=True)
assert s.frame_end==276 and len(s.timeline_markers)==6
for f in (1,23,75,110,179,215,256):
 s.frame_set(f)
 print('FRAME',f,[tuple(round(v,2) for v in bpy.data.objects[x].scale) for x in ('EyeL','EyeR','Laugh')],flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
gpath=O/'江小狸-互动角色.glb'
g=gpath.read_bytes();j=json.loads(g[20:20+int.from_bytes(g[12:16],'little')])
assert int.from_bytes(g[8:12],'little')==len(g)
print('clips',[(k['name'],len(k['channels'])) for k in j['animations']],flush=True)
bpy.ops.import_scene.gltf(filepath=str(gpath))
s=bpy.context.scene
print('IMPORT',len(s.objects),len(bpy.data.actions),len(bpy.data.meshes))
print('ACTIONS',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions][:12])
print('NLA', [i.name for i in bpy.data.objects['WaveArm'].animation_data.nla_tracks])
assert len(bpy.data.meshes)>10
assert len(bpy.data.actions)>=6
coords=[o.matrix_world@Vector(v) for o in s.objects if o.type=='MESH' for v in o.bound_box]
print('EXTENTS',[(min(p),max(p)) for p in zip(*coords)])
print('CHECK_OK',flush=True)

