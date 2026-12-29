# Sky, cameras, and composition
sunData=bpy.data.lights.new('晴天 / 斜射太阳','SUN')
sun=obj('日光  /  暖白',sunData,cameraC)
sun.rotation_euler=Vector((.54,.67,-1.2)).to_track_quat('-Z','Y').to_euler()
sunData.energy=4.6;sunData.angle=radians(3.6);sunData.color=(1,.89,.755)
world=bpy.data.worlds.new('晴天  /  蔚蓝天光')
s.world=world;world.use_nodes=True
nt=world.node_tree;bg=next(i for i in nt.nodes if i.type=='BACKGROUND')
def node(typ,x,y):
 a=nt.nodes.new(typ);a.location=x,y;return a
n=node('ShaderNodeTexCoord',-1070,200)
v=node('ShaderNodeSeparateXYZ',-831,200);nt.links.new(n.outputs['Generated'],v.inputs[0])
r=node('ShaderNodeValToRGB',-591,230);nt.links.new(v.outputs[2],r.inputs[0])
for k,(pos,col) in enumerate([(0,(1.08,1.454,1.94)),(.085,(.604,1.039,1.76)),(.42,(.196,.545,1.196)),(1,(.092,.296,.777))]):
 e=r.color_ramp.elements[k] if k<2 else r.color_ramp.elements.new(pos);e.position=pos;e.color=(*col,1)
nt.links.new(r.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.69
s.render.engine='CYCLES'
s.cycles.samples=40;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.038
s.render.resolution_percentage=100;s.render.resolution_x=2400;s.render.resolution_y=1500
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
s.view_settings.exposure=-.25
cams=[]
def lens(n,eye,aim,mm,ortho=0):
 cam=bpy.data.cameras.new(n);o=obj(n,cam,cameraC);o.location=xyz(*eye)
 o.rotation_euler=(Vector(xyz(*aim))-o.location).to_track_quat('-Z','Y').to_euler()
 if ortho:cam.type='ORTHO';cam.ortho_scale=ortho*SC
 cam.clip_start=.15;cam.clip_end=8000;cam.lens=mm;cam.dof.use_dof=False;cam.sensor_fit='HORIZONTAL'
 cams.append(o);return o
lens('01   中吴校区  /  全景',(-245,1640,1175),(609,525,0),36,1810)
lens('02   卫星图核对  /  北门在下 · 44比37',(660,555,1730),(660,555,0),38,1320)
lens('03   图书馆  /  飞越主轴',(339,855,210),(492,472,10),39)
lens('04   凌波湖  /  回望图书馆',(606,297,64),(475,468,16),39)
lens('05   南岸  /  59号楼与体育馆',(446,594,154),(351,270,10),37)
lens('06   西侧运动区',(735,678,152),(886,407,0),36)
lens('07   校门  /  中吴大道',(463,1066,7),(485,979,8),36)
lens('08   广场  /  图书馆',(483,651,6),(491,472,13),31)
lens('09   南苑  /  体育馆和田径场',(226,27,192),(476,223,0),34)
lens('10   总平面  /  上北下南',(660,555,1730),(660,555,0),38,1320).rotation_euler.z=pi
lens('11   北门  /  中轴线',(480,1280,680),(555,517,0),26)
lens('12   凌波湖  /  空中视角',(145,766,305),(469,438,0),37)
s.camera=cams[0]
for i,cam in enumerate(cams):cam['机位序号']=i+1
s.render.filepath='//JSUT_'
s['总图版本']='中吴校区 · 晴天｜全校楼群、水系与路网'
s['坐标说明']='北门为原点，+Y 由北门指向图书馆（约向南），+X 约向西。1 单位 = 1 米。'
s['比例和方向']='171 号截图顺时针旋转 90°，500 m 比例条约 544 px。视角 02 北门在下，10 北门在上。'
s['重建范围']='基于卫星图与旧模型的可编辑视觉近似。楼高和檐口、桥面、林木、停车位、校外环境未经实测。'
s['建筑单元']=ndx['building']
s['说明']='详见文本 JSUT · 工程说明。'
note=bpy.data.texts.new('JSUT · 工程说明')
note.write("""江苏理工学院  /  中吴校区
晴天 · 全校总布局

参考  171 全景卫星图，172—186 分区卫星图、135 平面图、北门和各楼实拍。旧模型保留校门、钢笔楼、图书馆、报告厅、59 号楼和体育馆，并重新定位。
方向  以北门为原点，+Y 从北门朝图书馆。取景 02 对照卫星，取景 10 为北朝上。两个正俯视机位建议使用 2640×2220 分辨率，其余建议 2400×1500。
编辑  切换相机时可在集合 09 选中相机后按 Ctrl+小键盘 0。选中楼翼后按小键盘小数点聚焦。集合 07 可以单独关闭树冠，08 为示意街区。
精度  依据截图比例与屋顶、道路相对关系手工拟合。卫星斜视、树冠、楼影及图源年代造成偏差，局部小路和隐蔽轮廓推估。不是测绘或施工资料。
分层  03 中 138 个可替换单元包含连廊、附楼、突出间。建筑高度、窗格、配色和屋顶设施为推估。草坪、桥栏、运动区场线、林木和周边仅作场景表现。无视频动画。""")
for space in [a.spaces.active for screen in bpy.data.screens for a in screen.areas if a.type=='VIEW_3D']:
 space.clip_end=6500;space.clip_start=.3;space.overlay.show_overlays=False
 space.shading.type='SOLID';space.shading.color_type='MATERIAL';space.shading.light='STUDIO';space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
 space.region_3d.view_location=xyz(615,522,0);space.region_3d.view_distance=1230;space.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion();space.region_3d.view_perspective='ORTHO'
 space.camera=cams[0]
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
with open(base/'plan.json','w',encoding='utf8') as f:json.dump(dict(foot=foot,roads=roads,water=ponds,boundary=boundary),f,ensure_ascii=False)
bpy.context.preferences.filepaths.save_version=0
s.cycles.device='GPU'
print('COUNTS',len(s.objects),len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'江苏理工学院中吴校区-晴天总布局.blend'),compress=True)
