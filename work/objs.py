import bpy,mathutils
from pathlib import Path
with open(Path(__file__).parent/'obs.txt','w',encoding='utf8') as f:
 for o in bpy.context.scene.objects:
  pts=[o.matrix_world@mathutils.Vector(v) for v in o.bound_box]
  print(o.name, ('<-'+o.parent.name if o.parent else '*'),*[tuple(round(a(t),2) for a in (min,max)) for t in zip(*pts)] if o.type!='EMPTY' else (str(list(o.location)),),file=f)
 for m in bpy.data.meshes:
  if '枝叶' in m.name: print(m.name,len(m.polygons),file=f)

