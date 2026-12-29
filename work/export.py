import bpy,sys
from pathlib import Path
f=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX';p.refresh_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 s.cycles.device='GPU'
except:s.cycles.device='CPU'
s.cycles.use_adaptive_sampling=True
s.render.use_persistent_data=True
for job in sys.argv[sys.argv.index('--')+1:]:
 k,w,h,sam,name=job.split(',')
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and int(o.name[:2])==int(k))
 s.render.resolution_x=int(w);s.render.resolution_y=int(h);s.cycles.samples=int(sam)
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
 s.render.filepath=str(f/(name+'.jpg'))
 print('RENDER',k,name,flush=True)
 bpy.ops.render.render(write_still=True)

