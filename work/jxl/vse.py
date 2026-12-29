import bpy,sys
from pathlib import Path
d=Path(__file__).resolve().parent
out=d.parents[1]/'outputs'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
r=s.render;r.resolution_x=600;r.resolution_y=720;r.resolution_percentage=100;r.fps=24
s.frame_start=1;s.frame_end=174
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0
se=s.sequence_editor_create()
ss=getattr(se,'strips',None)
if ss is None:ss=se.sequences
strip=ss.new_image('江小狸',str(d/'reel'/'0001.jpg'),channel=1,frame_start=1)
for j in range(2,175):strip.elements.append(f'{j:04d}.jpg')
strip.frame_final_duration=174
print('FFMPEG OPTIONS',r.image_settings.bl_rna.properties.keys(),flush=True)
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='HIGH'
r.ffmpeg.ffmpeg_preset='GOOD'
r.ffmpeg.audio_codec='NONE'
r.filepath=str(d/'JiangXiaoLi.mp4')
r.use_file_extension=True
print(r.filepath,flush=True)
bpy.ops.render.render(animation=True)
print('VIDEO',list(d.glob('*.mp4')),flush=True)

