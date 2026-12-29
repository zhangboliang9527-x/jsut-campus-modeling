import bpy,os,sys,math
from pathlib import Path
s=bpy.context.scene
obs=list(s.objects)
xcams=[o for o in obs if o.type=='CAMERA']
assert len(xcams)==14 and len(bpy.data.libraries)==0
assert len(bpy.data.collections['03   各片区建筑  •  轮廓与层数推估'].all_objects)==138
assert all(math.isfinite(a) for o in obs for t in o.matrix_world for a in t)
for o in obs:
 if '馆体 | 幕墙阴缝' in o.name or '体育馆 | 大跨度悬挑屋面' in o.name or o.name in ['图书馆 · 地图定位','实拍题字 · 江','大爱心 / 旋转轮廓','59号楼 · 中央塔楼','钢笔楼 · 整体定位']:
  from mathutils import Vector
  a=o.matrix_world @ (sum((Vector(p) for p in o.bound_box),Vector())*.125)
  print('GEOM',o.name,round(a.x/.92+483),round(987-a.y/.92))
print('VERIFIED',s.name,len(xcams),'cameras',len(obs),'objects',len(bpy.data.libraries),'linked assets',list(bpy.utils.blend_paths(absolute=True)))
print('VIEW',s.camera.name)
