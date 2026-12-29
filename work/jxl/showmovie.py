import bpy, pathlib
d=pathlib.Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
strips=s.sequence_editor_create().strips
st=strips.new_movie('verify',str(d/'JiangXiaoLi.mp4'),channel=1,frame_start=1)
print('MP4_FRAME_CHECK',st.frame_duration,st.fps)
assert st.frame_duration==174
s.render.resolution_x=600
s.render.resolution_y=720
s.render.resolution_percentage=100
s.render.fps=24
s.view_settings.view_transform='Standard'
s.frame_set(20)
s.render.filepath=str(d/'checkframe.png')
bpy.ops.render.render(write_still=True)
