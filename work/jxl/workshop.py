import bpy, math, json, sys, struct, time, os
from pathlib import Path
import numpy as np
from math import sin,cos,exp,sqrt,pi,tau,radians,atan2,acos
from mathutils import Vector,Quaternion,Euler,Matrix
D=Path(__file__).parent
O=D.parents[1]/'outputs'
stem='江小狸'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='江小狸 | JSUT · 动作预览'
s.unit_settings.system='METRIC'
s.render.fps=24
s.frame_start=1
def C(name,parent=None):
 c=bpy.data.collections.new(name);(parent or s.collection).children.link(c);return c
def ob(name,geo,c):
 o=bpy.data.objects.new(name,geo);c.objects.link(o);return o
def rgb(k):
 if not isinstance(k,str):return k
 v=bytes.fromhex(k.lstrip('#'))
 return tuple(((x/255+.055)/1.055)**2.4 if x>10 else (x/255/12.92) for x in v)
materials={}
def mat(name,col,rough=.48,metal=0,coat=0,paint=False,cloth=0,glow=0):
 m=bpy.data.materials.new(name)
 m.diffuse_color=(*rgb(col),1);m.use_nodes=True
 nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.18
 b.inputs['Specular IOR Level'].default_value=.24 if paint else .31
 if glow:
  b.inputs['Emission Color'].default_value=m.diffuse_color;b.inputs['Emission Strength'].default_value=glow
 if cloth:
  b.inputs['Sheen Weight'].default_value=.13
  tex=nt.nodes.new('ShaderNodeTexNoise');tex.location=(-620,-50);tex.inputs['Scale'].default_value=cloth;tex.inputs['Detail'].default_value=2
  bump=nt.nodes.new('ShaderNodeBump');bump.location=(-360,-30);bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.0025
  nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
 if paint:
  p=nt.nodes.new('ShaderNodeVertexColor');p.layer_name='Tint';p.location=(-410,330);nt.links.new(p.outputs['Color'],b.inputs['Base Color'])
 materials[m]=(rough,metal,glow);return m
fur=mat('01  焦糖棕','AB6E45',.58)
tint=mat('02  面部色彩','FFFFFF',.59,paint=True)
paw=mat('03  手掌','AC6A40',.52)
toast=mat('04  巧克力色','6E3C29',.51)
ear=mat('05  耳朵内侧','914D36',.63)
cream=mat('06  奶油白','FFE5B8',.57)
black=mat('07  咖啡色轮廓','381D20',.48)
eyed=mat('08  琥珀玻璃','FFFFFF',.19,0,.088,True)
shine=mat('09  高光','FFFDF8',.22,0,.18,glow=.19)
tooth=mat('10  门牙','FFFAEA',.32,0,.07)
nose=mat('11  鼻尖','472623',.30,0,.22)
tongue=mat('12  舌头','FC827E',.45)
cheekspot=mat('13  腮红亮斑','FFE9BE',.55)
hoodie=mat('14  雾霾蓝棉布','405F88',.7,cloth=86)
lightblue=mat('15  卫衣折边','4C6994',.67,cloth=86)
rib=mat('16  罗纹织带','385477',.68,cloth=105)
ink=mat('17  藏蓝线迹','223756',.62)
thread=mat('18  水蓝绣线','8AA9C5',.61)
denim=mat('19  水洗丹宁','718DA9',.7,cloth=130)
legedge=mat('20  裤脚','5E7994',.65,cloth=116)
ivory=mat('21  棉线','FFF5DE',.5)
red=mat('22  校徽红','98102A',.5)
aqua=mat('23  湖蓝臂章','7FBDCF',.54)
mint=mat('24  嫩芽绿','C5D395',.46)
orange=mat('25  橘色帆布','E97128',.54,cloth=105)
sole=mat('26  焦糖胶底','8B4A2F',.63)
leather=mat('27  鞋头与鞋带','FFFAE9',.38)
graphite=mat('28  铅芯','332A32',.35)
wood=mat('29  木质笔尖','FFDAA1',.49)
yellow=mat('30  柠檬黄','FFC538',.38)
pink=mat('31  橡皮','F58C7D',.5)
steel=mat('32  笔箍','DAC1A6',.3,.51)
tailmat=mat('33  河狸尾巴','634036',.55)
weave=mat('34  尾巴纹理','75483A',.6)
rig=C('00  动作控制 | Pivots')
face=C('01  脸颊、耳朵与毛簇')
emotion=C('02  表情 | 眼、眉与嘴部')
outfit=C('03  连帽卫衣与校徽')
arms=C('04  手臂和铅笔')
legs=C('05  牛仔裤与帆布鞋')
tail=C('06  尾巴')
studio=C('90  柔光摄影棚 | 不随 GLB 导出')
groups={}; geos={}; parts=[]
def group(name,pos,parent=None):
 g=ob(name,None,rig);g.empty_display_size=.09;g.empty_display_type='PLAIN_AXES'
 g.parent=groups[parent][0] if parent else None
 rest=Vector(pos)-(Vector(groups[parent][1]) if parent else Vector((0,0,0)))
 g.location=rest;g.rotation_mode='QUATERNION'
 groups[name]=g,pos,parent,rest;geos[name]=[]
group('JiangXiaoLi',(0,0,0))
def G(name,pos,parent='JiangXiaoLi'):group(name,pos,parent)
G('Body',(0,0,1.12));G('Head',(0,0,3.08),'Body')
G('Tail',(.3,.60,.96),'Body')
G('Smile',(0,-1.57,3.8),'Head');G('Laugh',(0,-1.57,3.8),'Head')
G('PencilArm',(-1.31,-.03,2.52),'Body')
G('WaveArm',(1.436,-.065,2.55),'Body')
G('WavePaw',(1.77,-.21,1.61),'WaveArm')
for side,sg in [('L',-1),('R',1)]:
 G('Leg'+side,(sg*.76,0,1.06))
 G('Foot'+side,(sg*.76,-.02,.35),'Leg'+side)
 G('Eye'+side,(sg*.735,-1.25,4.51),'Head')
 G('Arc'+side,(sg*.735,-1.26,4.51),'Head')
 G('Brow'+side,(sg*.811,-1.18,5.18),'Head')
P='Head';c=face
def select(p,coll=None):
 global P,c
 P=p
 if coll:c=coll
def mesh(n,vs,fs,m,colors=None,smooth=True):
 v=np.asarray(vs,dtype=float)
 cen=v.mean(axis=0);geo=bpy.data.meshes.new(n);geo.from_pydata((v-cen).tolist(),[],fs)
 geo.update()
 if smooth:geo.polygons.foreach_set('use_smooth',np.ones(len(geo.polygons),dtype=bool))
 geo.materials.append(m);o=ob(n,geo,c)
 if P:
  o.parent=groups[P][0];o.location=Vector(cen)-Vector(groups[P][1]);geos[P].append(o)
 else:o.location=cen
 if colors is not None:
  col=geo.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
  co=np.ones((len(vs),4),dtype=np.float32);co[:,:3]=np.array(colors)
  col.data.foreach_set('color',co.ravel())
 parts.append(o);return o
def sp(x,p):return math.copysign(abs(x)**p,x)
def strip(n,r,closed=True,reverse=False,caps=False):
 f=[];h=n if closed else n-1
 for j in range(r-1):
  a=n*j
  for i in range(h):
   k=a+i;l=a+(i+1)%n;f.append((k,l,l+n,k+n))
 if caps and closed:f+=[tuple(reversed(range(n))),tuple(range(n*(r-1),n*r))]
 return [t[::-1] for t in f] if reverse else f
def ell(name,loc,rad,m,p=1,q=1,n=28,r=16,rot=None,paint=None,warp=None):
 vs=[];colors=[]
 M=Euler(rot,'XYZ').to_matrix() if rot else None
 for j in range(r+1):
  t=-pi*.49996+pi*.99992*j/r
  for i in range(n):
   a=tau*i/n;u=sp(cos(a),q)*sp(cos(t),p);v=sp(sin(a),q)*sp(cos(t),p);w=sp(sin(t),p)
   if paint:colors.append(paint(u,v,w))
   x,y,z=warp(u,v,w) if warp else (u,v,w)
   v=Vector((x*rad[0],y*rad[1],z*rad[2]));v=M@v if M else v
   vs.append(tuple(v+Vector(loc)))
 return mesh(name,vs,strip(n,r+1,caps=True),m,colors or None)
def interp(points,t):
 i=min(len(points)-2,int(t));w=t-i
 a,b,h,d=[points[max(0,min(len(points)-1,j))] for j in [i-1,i,i+1,i+2]]
 return tuple(.5*(2*y+(-x+z)*w+(2*x-5*y+4*z-q)*w*w+(-x+3*y-3*z+q)*w**3) for x,y,z,q in zip(a,b,h,d))
def curve(points,k=5):
 return [interp(points,j/k) for j in range((len(points)-1)*k+1)]
def tube(name,points,rs,m,n=10,k=4,aspect=1,ref=(0,1,0)):
 if isinstance(rs,(float,int)):rs=[rs]*len(points)
 a=curve([tuple(v)+(rad,) for v,rad in zip(points,rs)],k)
 vs=[];old=Vector(ref);centers=[Vector(pt[:3]) for pt in a]
 for j,pt in enumerate(centers):
  t=(centers[min(len(a)-1,j+1)]-centers[max(0,j-1)]).normalized()
  if abs(t.dot(old))>.995:old=Vector((1,0,0)) if abs(t.x)<.95 else Vector((0,0,1))
  u=t.cross(old).normalized();v=t.cross(u).normalized();old=-v
  rad=max(a[j][3],.0005)
  for i in range(n):
   ang=tau*i/n;vs.append(tuple(pt+rad*cos(ang)*u+rad*sin(ang)*aspect*v))
 return mesh(name,vs,strip(n,len(a),caps=True),m)
def lathe(name,levels,m,n=52,k=4,pow=1,warp=None):
 levels=curve(levels,k);vs=[]
 for z,rx,ry,x,y in levels:
  for i in range(n):
   a=tau*i/n;pt=(x+rx*sp(cos(a),pow),y+ry*sp(sin(a),pow),z)
   vs.append(warp(*pt,a) if warp else pt)
 return mesh(name,vs,strip(n,len(levels),caps=True),m)
def line(name,pts,rs,m,n=10,k=5,**kw):return tube(name,pts,rs,m,n,k,**kw)
def circle(name,x,y,z,rx,ry,r,m):
 return tube(name,[(x+rx*cos(a),y+ry*sin(a),z) for a in np.linspace(0,tau,49)],r,m,8,1,ref=(0,0,1))
def mix(A,B,w):return tuple(a+(b-a)*min(1,max(0,w)) for a,b in zip(A,B))
def S(x):x=min(1,max(0,x));return x*x*(3-2*x)
def sq(u):return u*u

# sculpted cheek volume and cream facial mask
profile=curve([(2.887,.02,.02),(2.919,.53,.47),(3.018,.989,.854),(3.19,1.46,1.14),(3.41,1.75,1.31),(3.69,1.90,1.415),(3.94,1.919,1.45),(4.19,1.86,1.47),(4.47,1.755,1.437),(4.78,1.695,1.376),(5.18,1.54,1.22),(5.48,1.289,1.014),(5.71,.941,.774),(5.845,.54,.49),(5.9,.25,.235),(5.92,.008,.008)],10)
import bisect
zs=[p[0] for p in profile]
def dims(z):
 i=min(len(zs)-2,max(0,bisect.bisect_right(zs,z)-1));t=(z-zs[i])/(zs[i+1]-zs[i])
 return (profile[i][1]*(1-t)+profile[i+1][1]*t,profile[i][2]*(1-t)+profile[i+1][2]*t)
def y0(x,z):return -.245*exp(-sq(x/.665)-sq((z-4.006)/.451))-.179*exp(-sq((abs(x)-1.17)/.56)-sq((z-3.795)/.48))
def fy(x,z):
 w,d=dims(z);return -d*sqrt(max(.002,1-sq(x/w)))+y0(x,z)
def on(x,z,off=.02):return (x,fy(x,z)-off,z)
def fl(n,pts,rs,m=black,off=.018,k=5):
 return line(n,[on(x,z,off) for x,z in pts],rs,m,10,k)
sep=lambda x:4.101+.40*exp(-sq(x/.572))+.271*exp(-sq((abs(x)-1.435)/.365))+.075*exp(-sq((abs(x)-1.874)/.159))
v=[];co=[];N=164
for z,rx,ry in profile:
 for i in range(N):
  a=tau*i/N;x=rx*sin(a);b=cos(a);y=-ry*b+y0(x,z)*S(b*5)
  hue=mix(rgb('AB673E'),rgb('B9794B'),.76+.19*(z-4.35))
  chin=mix(rgb('F2C68F'),rgb('FFDFB0'),S((z-2.84)/.72))
  edge=sep(x)-.84*(1-S((b+.09)/.42))
  zc=z
  if b>.05:
   dz=(edge-z);zc=z+.87*dz*exp(-sq(dz/.149))*S((b-.05)/.22)
   if abs(zc-z)>.0001:
    w,d=dims(zc);x=w*sin(a);y=-d*b+y0(x,zc)*S(b*5)
  hue=mix(hue,chin,S(.50+(edge-zc)*(21+115*S((b-.2)/.27)))*S((b+.24)/.32))
  redspot=exp(-sq((abs(x)-1.188)/.336)-sq((zc-3.9)/.248))
  hue=mix(hue,rgb('F77B61'),min(.93,redspot*1.19)*S(4*b))
  v.append((x,y,zc));co.append(hue)
mesh('江小狸 · 面部与腮红',v,strip(N,len(profile),caps=True),tint,co)
# cup ears
for sg in [-1,1]:
 v=[];co=[]
 lr=[(.01,.039),(.14,.032),(.36,.001),(.51,-.064),(.63,-.127),(.73,-.153),(.83,-.146),(.92,-.099),(1,.012),(.934,.129),(.74,.221),(.42,.262),(.025,.291)]
 for r,y in curve(lr,3):
  for i in range(36):
   t=tau*i/36;u=r*cos(t);w=r*sin(t);x=.33*u;z=.315*w
   v.append((sg*(1.364+.961*x+.265*y),-.257+.96*y-.272*x,5.395+z))
   co.append(mix(rgb('89432C'),rgb('CC895A'),S((r-.46)*5) if y<.13 else 1))
 mesh('小圆耳 · 耳窝',v,strip(36,len(v)//36,reverse=sg<0,caps=True),tint,co)
 line('耳内软骨',[(sg*x,y,z) for x,y,z in [(1.465,-.377,5.392),(1.387,-.34,5.394),(1.35,-.343,5.313),(1.388,-.348,5.261)]],[.009,.036,.038,.006],toast)
 for j,(x,z) in enumerate([(1.576,4.18),(1.65,3.955),(1.676,3.785)]):
  line('蓬松脸颊',[(sg*x,-.25,z+.14),(sg*(x+.173),-.239,z+.049),(sg*(x+.318),-.20,z-.022),(sg*(x+.417-j*.047),-.11,z-.085-j*.026)],[.16,.155,.096,.004],cream if j else fur,n=18,k=5,aspect=1.92)
 for j in range(2):
  x=sg*(1.122+j*.104);z=3.968-j*.002
  ell('腮红上的奶油点',on(x,z,.014),(.036,.015,.065),cheekspot,n=14,r=8,rot=(-.06,.68,sg*.37))
# crown fur sweeps
for ix,(xx,z0,xt,zt,rr) in enumerate([(-.48,5.69,-.104,6.052,.184),(-.141,5.72,.374,6.101,.238),(.217,5.69,.611,5.988,.181)]):
 line('头顶毛簇 '+str(ix+1),[(xx,-.08,z0),(xx+.103,-.128,z0+.101),((xx+xt)*.5+.024,-.133,zt-.102),(xt-.042,-.092,zt-.015),(xt,-.056,zt)],[rr*.66,rr,rr*.689,.046,.003],fur,n=22,k=6,aspect=1.56)
# eyes use curved shells seated on the face
def eye_surface(name,cx,cz,ww,hh,base,dep,material,paint=None):
 v=[];col=[];n=44;L=15
 for j in range(L):
  r=sin(.0001+(pi*.5-.0001)*j/(L-1))
  for i in range(n):
   a=tau*i/n;u=r*cos(a);w=r*sin(a)
   x=cx+ww*u;z=cz+hh*w
   v.append(on(x,z,base+dep*sqrt(max(0,1-r*r))))
   if paint:col.append(paint(u,w,r))
 return mesh(name,v,strip(n,L,reverse=True),material,col or None)
def iris(u,w,r):
 h=mix(rgb('26161A'),rgb('552A22'),S((-w+.12)*1.7))
 h=mix(h,rgb('A25A38'),S((-w-.36)*2.5)*S((1-r)*6))
 h=mix(h,rgb('23141A'),S((r-.84)*9));return h
for ss,sg in [('L',-1),('R',1)]:
 select('Eye'+ss,emotion)
 eye_surface('眼白',sg*.769,4.506,.339,.326,.009,.088,tooth)
 eye_surface('琥珀虹膜',sg*.724,4.532,.265,.315,.081,.119,eyed,iris)
 for offx,offz,w in [(-.051,.109,.073),(.112,-.113,.029),(-.111,-.128,.018)]:
  x=sg*(.724+offx);z=4.532+offz
  off=.081+.119*sqrt(max(0,1-sq(offx/.265)-sq(offz/.315)))
  ell('玻璃眼 · 星点',on(x,z,off+.005),(w,.022,w*1.03),shine,n=16,r=10,rot=(-.35,.0,sg*.268))
 fl('上眼线',[(sg*x,z) for x,z in [(.494,4.697),(.593,4.803),(.756,4.848),(.926,4.79),(1.043,4.676),(1.093,4.585),(1.155,4.603)]],[.011,.024,.033,.038,.038,.032,.002],black,.064)
 select('Arc'+ss)
 fl('眯眼笑',[(sg*x,z) for x,z in [(.449,4.432),(.557,4.564),(.735,4.618),(.908,4.567),(1.071,4.45),(1.135,4.465)]],[.011,.046,.049,.047,.036,.006],black,.075)
 select('Brow'+ss)
 fl('弯眉',[(sg*x,z) for x,z in [(.675,5.196),(.746,5.222),(.83,5.207),(.933,5.145)]],[.008,.039,.045,.012],toast,.024)
 select('Head')
 fl('微笑窝',[(sg*x,z) for x,z in [(.559,3.974),(.623,3.951),(.698,3.898)]],[.002,.017,.004],toast,.013)
 fl('短胡须',[(sg*x,z) for x,z in [(.579,4.04),(.719,4.07),(.852,4.053)]],[.001,.012,.002],toast,.011)
# nose & philtrum
ell('三角鼻头',(0,-1.700,4.255),(.271,.131,.189),nose,p=.82,q=.9,n=40,r=24,warp=lambda x,y,z:(x*(1+.38*z),y,z))
ell('鼻尖反光',(-.09,-1.817,4.332),(.081,.014,.033),cheekspot,n=18,r=9,rot=(-.28,-.11,-.12))
fl('鼻下线',[(0,4.139),(0,4.021),(0,3.914),(0,3.879)],[.024,.023,.022,.026],black,.045)
for mode in ['Smile','Laugh']:
 select(mode)
 if mode=='Laugh':
  ell('张嘴笑',(0,-1.615,3.678),(.42,.078,.27),black,n=40,r=18,rot=(.36,0,0))
  ell('舌尖',(0,-1.605,3.53),(.238,.035,.094),tongue,n=28,r=13,rot=(.45,0,0))
 for sg in [-1,1]:
  if mode=='Smile':
   fl('笑脸轮廓',[(0,3.894),(sg*.112,3.814),(sg*.279,3.773),(sg*.459,3.806),(sg*.56,3.906)],[.027,.033,.032,.03,.01],black,.065)
  else:
   line('开心嘴角',[(0,-1.735,3.901),(sg*.194,-1.677,3.87),(sg*.35,-1.578,3.812),(sg*.526,-1.534,3.886)],[.026,.058,.05,.01],black)
  ell('小门牙',(.104*sg,-1.646 if mode=='Smile' else -1.698,3.686 if mode=='Smile' else 3.775),(.1,.062,.137 if mode=='Smile' else .103),tooth,p=.53,q=.51,n=24,r=16,rot=(.312,sg*.067,0),warp=lambda x,y,z:(x*(1+.095*z),y,z))

select('Body',outfit)
ell('脖颈',(0,-.12,2.934),(.88,.766,.486),fur,n=40)
ell('连帽衫 · 帽兜',(0,.63,2.682),(1.55,.694,.602),hoodie,p=.8,n=52,r=22)
line('帽后拼缝',[(0,1.13,3.05),(0,1.293,2.876),(0,1.32,2.64),(0,1.254,2.41),(0,1.023,2.171)],.014,rib,ref=(1,0,0))
lathe('蓝色卫衣',[(1.242,1.29,.82,0,0),(1.28,1.526,.942,0,0),(1.45,1.615,1.018,0,-.012),(1.813,1.582,1.061,0,-.013),(2.235,1.499,.987,0,-.005),(2.538,1.385,.892,0,0),(2.681,1.255,.847,0,0),(2.79,.88,.749,0,0)],hoodie,pow=.942,n=72)
ell('帽里阴影',(0,-.525,2.727),(1.276,.434,.28),rib,n=48)
for sg in [-1,1]:
 line('翻领 · 厚边帽带',[(sg*.0,-.87,2.534),(sg*.411,-.883,2.668),(sg*.941,-.695,2.828),(sg*1.42,-.35,2.911),(sg*1.532,.085,2.911),(sg*1.317,.598,2.95),(sg*.74,.963,2.967),(0,1.04,2.946)],[.068,.132,.19,.231,.212,.2,.182,.176],lightblue,22,5)
 line('帽沿折痕',[(sg*.061,-.942,2.544),(sg*.364,-.982,2.692),(sg*.844,-.854,2.854),(sg*1.204,-.665,2.981),(sg*1.45,-.482,3.05)],[.009,.018,.017,.014,.002],rib)
 line('肩部拼合',[(sg*.121,-.885,2.476),(sg*.72,-.833,2.573),(sg*1.31,-.663,2.694),(sg*1.62,-.425,2.77)],[.003,.025,.023,.007],ink)
 ell('绳孔',(sg*.407,-.986,2.619),(.079,.044,.078),ink,n=18,r=10)
 ell('绳孔内环',(sg*.407,-1.018,2.619),(.053,.021,.056),steel,n=14,r=9)
 line('帽绳',[(sg*.408,-1.041,2.619),(sg*.455,-1.091,2.451),(sg*.497,-1.119,2.224),(sg*.515,-1.127,2.034)],[.039,.04,.04,.038],ivory,12)
 line('收尾金属扣',[(sg*.515,-1.127,2.041),(sg*.519,-1.123,1.97)],[.052,.054],steel,12,1)
 ell('绳结',(sg*.519,-1.123,1.964),(.057,.059,.067),ivory,n=16,r=9)
lathe('卫衣下摆',[(1.173,1.454,.916,0,0),(1.192,1.56,.98,0,0),(1.246,1.604,1.01,0,0),(1.347,1.604,1.022,0,0),(1.382,1.58,1.021,0,0)],rib,n=72,pow=.946)
circle('下摆明线',0,0,1.345,1.62,1.052,.013,ink)
# campus crest
def badgeY(x,z):
 return -1.091+.223*x*x+.182*(z-1.84)**2
def panel(name,pts,ma,fn=badgeY,raiseby=.01,rim=.008):
 # Pairs of front and rear contours in x/z
 verts=[(x,fn(x,z)-dz,z) for dz in [raiseby,raiseby-.024] for x,z in pts]
 n=len(pts);ar=sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]));fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
 for i in range(n):
  j=(i+1)%n;fs.append((i,i+n,j+n,j))
 if ar<0:fs=[f[::-1] for f in fs]
 obb=mesh(name,verts,fs,ma,smooth=False)
 if rim:line(name+' · 镶边',verts[:n]+[verts[0]],rim,ma,7,1)
 return obb
def shield(W,H,z0):
 a=[(0,.49),(.213,.47),(.357,.433),(.491,.372),(.482,-.081),(.451,-.196),(.366,-.292),(.202,-.394),(0,-.502)]
 return [(x*W,z0+y*H) for x,y in a]+[(-x*W,z0+y*H) for x,y in a[-2:0:-1]]
panel('校徽 · 锁边',shield(.837,.95,1.875),rib,raiseby=.017,rim=.021)
panel('校徽 · 象牙白底',shield(.797,.911,1.877),ivory,raiseby=.034,rim=.013)
panel('盾形徽 · 红底',shield(.58,.631,1.87),red,raiseby=.076,rim=.009)
# machine embroidery of cedar, book and rays
tr=[(0,2.119),(.124,1.991),(.072,1.994),(.17,1.91),(.093,1.922),(.198,1.831),(.137,1.84),(.221,1.8),(.03,1.824),(0,1.802)]
panel('徽记 · 树',tr+[(-x,z) for x,z in tr[-2:0:-1]],ivory,raiseby=.106,rim=.003)
for sg in [-1,1]:
 line('徽记 · 展开的书',[(sg*x,badgeY(x,z)-.109,z) for x,z in [(0,1.721),(.062,1.749),(.132,1.746),(.198,1.743)]],[.015,.018,.017,.004],ivory,7,3)
# Real lettering converted to polygon outlines
ft=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
def char(ch,x,z,sy,ang,m,yy):
 geo=bpy.data.curves.new('字形','FONT');geo.body=ch;geo.font=ft;geo.align_x='CENTER';geo.align_y='CENTER';geo.size=1;geo.resolution_u=3;geo.fill_mode='BOTH';geo.extrude=.001
 tx=ob('字样',geo,c);dg=bpy.context.evaluated_depsgraph_get();dat=bpy.data.meshes.new_from_object(tx.evaluated_get(dg))
 vv=[v.co for v in dat.vertices]
 if vv:
  mx=(max(v.x for v in vv)+min(v.x for v in vv))/2;my=(max(v.y for v in vv)+min(v.y for v in vv))/2;sc=sy/(max(v.y for v in vv)-min(v.y for v in vv))
  pts=[(x+sc*((v.x-mx)*cos(ang)-(v.y-my)*sin(ang)),yy-v.z*sc,z+sc*((v.x-mx)*sin(ang)+(v.y-my)*cos(ang))) for v in vv]
  mesh('校徽题字 · '+ch,pts,[tuple(p.vertices) for p in dat.polygons],m,smooth=False)
 bpy.data.objects.remove(tx,do_unlink=True);bpy.data.meshes.remove(dat);bpy.data.curves.remove(geo)
for j,a in enumerate('江苏理工学院'):
 x=(j-2.5)*.103;z=2.247-.65*x*x;char(a,x,z,.072,-x*1.12,red,-1.129)
for j,a in enumerate('1984'):char(a,(j-1.5)*.027,1.648,.031,0,ivory,-1.188)
# graduation cap diamond patch
def pa(x,z):return -1.058+.437*(x-.71)+.221*(z-2.2)
def patchxy(u,v):return .822+u*.915-v*.349,2.185+v*.937+u*.352
for size,m,off in [(.192,aqua,.008),(.157,ink,.025),(.124,rib,.039)]:
 panel('湖蓝色小布章',[patchxy(a*size,b*size) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],m,pa,raiseby=off,rim=.013)
panel('胸针 · 书页',[patchxy(x,z) for x,z in [(-.109,.019),(.009,.094),(.11,.036),(.006,-.039)]],mint,pa,raiseby=.062,rim=.004)
# denim legs
ell('连身牛仔短裤',(0,.005,1.04),(1.43,.764,.374),denim,p=.68,q=.85,n=48,r=16)
line('牛仔门襟',[(0,-.796,1.211),(0,-.779,1.01),(.026,-.762,.88),(.094,-.725,.842)],[.013,.014,.014,.005],legedge)
for ss,sg in [('L',-1),('R',1)]:
 select('Leg'+ss,legs)
 x=sg*.764
 ell('泡泡裤腿',(x,.017,.968),(.752,.816,.393),denim,.664,.814,n=36,r=20)
 ell('弹力束脚',(x,-.012,.61),(.601,.668,.14),legedge,.62,.91,n=32,r=13)
 for u in np.linspace(0,pi,15):
  a=.592*cos(u);b=-.665*sin(u)
  line('束脚压纹',[(x+a*.945,b*.941-.01,.505),(x+a,b-.014,.592),(x+a*.999,b-.011,.656)],[.005,.011,.005],rib,6,2)
 for j in range(3):
  dx=(.22+j*.112)*sg
  line('裤脚褶皱',[(x+dx,-.663+j*.073,.665),(x+dx*1.17,-.714+j*.066,.732),(x+dx*1.24,-.708+j*.068,.819)],[.006,.016,.001],legedge,7,4)
 line('斜口袋',[(sg*1.034,-.795,1.218),(sg*1.168,-.743,1.097),(sg*1.343,-.622,1.025),(sg*1.441,-.452,1.024)],[.014,.024,.023,.009],legedge,10)
 line('口袋明线',[(sg*1.027,-.795,1.177),(sg*1.155,-.757,1.064),(sg*1.328,-.634,.995),(sg*1.421,-.469,.986)],[.003,.009,.01,.004],ivory,7)
 ell('短袜',(x,-.024,.452),(.345,.389,.187),sole,n=20,r=10)
 select('Foot'+ss)
 xf=sg*.815;ang=sg*.272
 def shoe(u,v,z):return (xf+u*cos(ang)-v*sin(ang),-.147+u*sin(ang)+v*cos(ang),z)
 def shoes(x,y,z,a):return shoe(x,y,z)
 lathe('焦糖底',[(.008,.504,.707,0,0),(.026,.566,.774,0,0),(.067,.57,.788,0,0),(.102,.564,.78,0,0)],sole,n=40,k=2,pow=.78,warp=shoes)
 lathe('白色鞋底',[(.055,.561,.774,0,0),(.081,.584,.80,0,0),(.166,.578,.803,0,0),(.195,.552,.782,0,0)],leather,n=40,k=3,pow=.762,warp=shoes)
 lathe('橙色帆布面',[(.168,.548,.779,0,0),(.268,.534,.756,0,0),(.401,.495,.662,0,.04),(.523,.401,.517,0,.105),(.548,.339,.439,0,.107)],orange,n=40,k=4,pow=.822,warp=shoes)
 ell('圆头鞋壳',shoe(0,-.544,.227),(.509,.266,.181),leather,p=.884,q=.782,rot=(0,0,ang),n=36,r=16,warp=lambda u,v,w:(u,v,max(w,-.156)))
 for j in range(3):
  yz=-.536+.123*j;zz=.463+.052*j
  line('圆鞋带',[shoe(u,yz-.026*cos(u*5.5),zz-.063*sq(u/.29)) for u in [-.298,-.192,0,.192,.298]],[.027,.037,.038,.037,.027],leather,9,4)
  for sign in [-1,1]:ell('鞋带孔',shoe(.291*sign,yz,zz-.064),(.04,.042,.029),steel,n=12,r=7)

select('Body',arms)
ell('左肩',(1.313,-.014,2.424),(.419,.472,.419),hoodie,n=30,r=16)
select('WaveArm',arms)
line('左袖 · 摆动',[(1.293,.02,2.465),(1.402,.008,2.469),(1.586,-.018,2.329),(1.755,-.091,2.028),(1.759,-.153,1.774),(1.737,-.18,1.68)],[.196,.362,.404,.392,.357,.305],hoodie,27,5,aspect=1.299)
line('左袖 · 罗纹收口',[(1.754,-.161,1.81),(1.762,-.175,1.733),(1.746,-.211,1.594),(1.746,-.224,1.542)],[.322,.346,.324,.282],rib,26,4,aspect=1.132)
select('WavePaw')
ell('挥手的肉掌',(1.757,-.229,1.423),(.297,.27,.354),paw,n=26,r=16)
ell('小拇指',(1.555,-.408,1.419),(.125,.143,.164),paw,rot=(.2,.498,0),n=20,r=12)
for dx in [-.083,.058]:
 x=1.751+dx
 line('指缝',[(x,-.353,1.118),(x-.008,-.421,1.203),(x+.019,-.481,1.335)],[.004,.013,.003],toast,8)
select('PencilArm')
line('右袖 · 抱笔', [(-1.097,.015,2.536),(-1.346,-.037,2.457),(-1.591,-.139,2.273),(-1.704,-.36,2.06),(-1.697,-.702,1.969),(-1.524,-.956,2.045),(-1.344,-1.093,2.189)],[.317,.409,.405,.419,.407,.394,.311],hoodie,28,6,ref=(0,0,1))
line('右袖 · 罗纹收口',[(-1.506,-.981,2.076),(-1.436,-1.061,2.106),(-1.355,-1.137,2.156),(-1.309,-1.171,2.182)],[.363,.384,.375,.314],rib,24,4,ref=(0,0,1))
line('袖口织边',[(-1.414,-1.084,2.117),(-1.383,-1.111,2.135),(-1.36,-1.137,2.153)],[.375,.382,.372],lightblue,24,3,ref=(0,0,1))
# hexagonal drawing pencil
base=Vector((-.881,-1.36,1.752))
axis=Vector((-.334,-.071,.941)).normalized();u=axis.cross(Vector((0,1,0))).normalized();v=axis.cross(u)
def pen(n,m,hls,steps=32,smooth=True):
 vs=[]
 for h,r in hls:
  for j in range(steps):
   a=tau*j/steps+pi/6;vs.append(tuple(base+axis*h+u*cos(a)*r+v*sin(a)*r))
 return mesh(n,vs,strip(steps,len(hls),caps=True),m,smooth=smooth)
pen('橡皮头',pink,[(0,.104),(.013,.139),(.035,.157),(.144,.157),(.173,.147)])
pen('压花铝套',steel,[(.149,.147),(.16,.159),(.33,.159),(.354,.15)])
for z in [.17,.214,.292,.327]:pen('铝套滚边',toast if z==.214 else steel,[(z-.008,.159),(z,.17),(z+.009,.159)])
pen('六角铅笔',yellow,[(.345,.174),(1.372,.174)],6,False)
pen('削出的原木',wood,[(1.372,.174),(1.452,.145),(1.661,.068)],6,False)
pen('笔尖',graphite,[(1.657,.068),(1.791,.014),(1.796,.005)],12)
ell('握笔的肉掌',(-1.198,-1.312,2.369),(.318,.296,.357),paw,n=28,r=20)
for j in range(3):
 z=2.201+.168*j;x=-1.116-.019*j
 ell('弯曲手指',(x,-1.512,z),(.267,.144,.135),paw,n=24,r=14,rot=(0,-.258,0))
ell('握笔拇指',(-.99,-1.29,2.545),(.143,.176,.154),paw,n=24,r=16)
# paddle tail and subtle diamond ridges on top
select('Tail',tail)
chain=[(.34,.506,.942,.212,.19),(.755,1.01,.813,.329,.28),(1.211,1.446,.617,.485,.299),(1.755,1.737,.401,.542,.332),(2.162,1.809,.366,.382,.255),(2.362,1.829,.334,.155,.117),(2.398,1.833,.329,.008,.01)]
pts=curve(chain,6);vs=[];ll=len(pts)
def tailP(j,ang,eps=0):
 x,y,z,w,h=pts[j];t=(Vector(pts[min(j+1,ll-1)][:3])-Vector(pts[max(j-1,0)][:3])).normalized()
 ax=Vector((0,0,1)).cross(t).normalized();ay=t.cross(ax).normalized()
 return tuple(Vector((x,y,z))+ax*((w+eps)*cos(ang))+ay*((h+eps)*sin(ang)))
for j in range(ll):
 for i in range(32):vs.append(tailP(j,tau*i/32))
mesh('扁平的河狸尾巴',vs,strip(32,ll,caps=True),tailmat)
for sign in [-1,1]:
 for j in range(1,32,4):
  p=[tailP(j+sg,.5*pi+sign*(sg*.254),.001) for sg in range(-7,8) if 7<j+sg<31]
  if len(p)>2:line('尾巴菱纹',p,.01,weave,6,2)

groups['JiangXiaoLi'][0].scale=(.22,)*3
for k in ['ArcL','ArcR','Laugh']:groups[k][0].scale=(.00001,)*3

select(None,studio)
s.render.engine='CYCLES'
s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.04;s.render.use_persistent_data=True
p=bpy.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX';p.refresh_devices()
 for dev in p.devices:dev.use=dev.type=='OPTIX'
 if any(dev.type=='OPTIX' for dev in p.devices):s.cycles.device='GPU'
except:pass
s.world=bpy.data.worlds.new('柔和天光');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.91,.95,1.,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.52
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
s.view_settings.exposure=.065
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.resolution_x=1200;s.render.resolution_y=1400
K=.22
def light(name,pos,energy,size,col,aim=(0,0,3.1)):
 l=bpy.data.lights.new(name,'AREA');l.energy=energy*K*K;l.shape='DISK';l.size=size*K;l.color=col
 a=ob(name,l,c);a.location=Vector(pos)*K;a.rotation_euler=(Vector(aim)*K-a.location).to_track_quat('-Z','Y').to_euler()
light('左侧柔光箱',(-4,-6,9),780,5.6,(1,.833,.671))
light('右补光',(5,-4,5.6),438,5.5,(.736,.86,1))
light('暖色轮廓',(3,3.8,8),970,4,(1,.82,.57))
light('顶灯',(-3.7,2.1,7.6),514,4.5,(.67,.856,1))
ground=mat('摄影棚 · 晴空浅蓝','C1DBE2',.85)
mesh('柔光底板',[(-100,-100,-.001),(100,-100,-.001),(100,100,-.001),(-100,100,-.001)],[(0,1,2,3)],ground)
cam=ob('肖像',bpy.data.cameras.new('肖像'),c);s.camera=cam
def pose(deg=0,pitch=5,span=7.3,zc=3,x0=0):
 a=radians(deg);t=radians(pitch)
 center=Vector((x0,0,zc))*K
 cam.location=center+Vector((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))*24*K
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO';cam.data.ortho_scale=span*K
pose()
def render(name,f=1,deg=0,pitch=5,span=7.3,zc=3,x0=0,size=(760,890),sam=8):
 s.frame_set(f);pose(deg,pitch,span,zc,x0);s.cycles.samples=sam;s.render.resolution_x,s.render.resolution_y=size
 s.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)

# key the rigid pivots; all poses in units of reference drawing
clips={'Idle':72,'Walk':24,'Wave':54,'Happy':48,'Wink':36,'Jump':36}
def anim(label,f):
 L=clips[label];t=f/L;w=t*tau
 def pulse(a,b,d,e):return S((f-a)/(b-a))*S((e-f)/(e-d))
 def blink(b):return pulse(b-2,b,b+1,b+3.6)
 wave=walk=happy=wink=jo=jump=lift=crouch=rock=waveosc=0.
 breath=sin(w);close=flirt=laugh=0.;wag=sin(w)
 if label=='Idle':
  close=blink(22);rock=sin(w)*.024
 if label=='Walk':
  breath=-.5*cos(w*2);walk=1.;rock=sin(w)*.058
 if label=='Wave':
  wave=pulse(1,12,42,53);waveosc=sin((f-9)*tau/13.15)*wave
  rock=(-.105+.025*sin(w*3))*wave
  close=max(blink(6),pulse(27,29,36,39));laugh=pulse(12,13,37,38)
 if label=='Happy':
  happy=pulse(2,10,35,46);close=pulse(5,8,36,39)
  rock=.085*sin(w*2)*happy;laugh=pulse(7,8,34,35)
 if label=='Wink':
  wink=pulse(1,11,21,33);flirt=pulse(7,10,20,24)
  rock=.143*wink
 if label=='Jump':
  jo=pulse(6,12,21,28);jump=max(0,1-((f-16.5)/6.5)**2)
  crouch=pulse(1,7,7.5,10)+pulse(22.5,25.5,26,33)*.72
  close=max(blink(7),pulse(14,16,23,25));laugh=pulse(11,12,24,25)
  rock=-.086*jo
  lift=.81*jump
 side=.091*sin(w)*walk
 up=.021*breath+.051*walk*sin(w)**2+.041*wave+.072*happy*sin(w*2.0)**2+lift-.075*crouch
 poseData={}
 def tr(n,d=(0,0,0),r=(0,0,0),scale=(1,1,1)):
  poseData[n]=(tuple(groups[n][3]+Vector(d)),tuple(Euler(r,'XYZ').to_quaternion()),tuple(scale))
 tr('JiangXiaoLi',scale=(K,K,K))
 tr('Body',(side,0,up),(.012*breath-.072*crouch+.035*jump,rock*.42,-.093*walk*cos(w)+.037*wave-.085*wink),(1+.035*crouch,1+.018*crouch,1+.005*breath-.047*crouch+.019*jo))
 tr('Head',(0,0,.013*breath+.02*wave+.04*jump),(.026*breath+.046*happy*sin(2*w)+.024*walk*sin(w*2)+.048*wave-.065*crouch,.78*rock,.074*sin(w)*int(label=='Idle')+.076*walk*cos(w)+.105*wave+.125*wink))
 tr('PencilArm',(-.034*wink,-.064*wink-.034*wave,.085*wink+.074*happy+.07*jo),(.106*walk*cos(w)+.073*happy*cos(w*2)+.091*wink-.085*jo,.036*breath+.082*wink+.12*jo,.041*wink-.052*walk*cos(w)))
 tr('WaveArm',(.05*wave,-.26*wave-.082*happy,.03*wave),(-.36*wave-.418*walk*cos(w)-.16*wink-.25*jo,-.026*(breath+1)-1.776*wave-.241*waveosc-.221*happy-.12*happy*sin(w*2)-1.075*jo-.183*wink,.034*walk*sin(w)-.14*wave))
 tr('WavePaw',(0,0,-.062*wave),(-.166*wave,-.281*waveosc-.036*walk,.051*waveosc))
 tr('Tail',(0,0,.085*walk+.098*wave+.165*happy+.142*wink+.22*crouch),(.07*walk*sin(w)+.076*happy+.062*wink+.1*jump,.015*breath-.055*jump,.16*wag+.18*walk*sin(w)+.18*waveosc+.094*happy*sin(2*w)))
 for ss,sg in [('L',-1),('R',1)]:
  # At contact the torso passes over the planted foot. The free foot toes off then swings forward.
  phase=(t+(0 if sg<0 else .5))%1
  sw=0 if phase<.5 else sin((phase-.5)*tau)
  swing=walk*sw
  dy=walk*(2*phase-.5 if phase<=.5 else .5*cos((phase-.5)*tau))
  dz=.224*swing+lift
  angle=dy*.294+.022*swing+.115*jump*sg
  sa=.075*sg*jump
  legx=sg*.045*jump
  legr=(angle,-sa,.038*sg*swing+.072*sg*jump)
  tilt=-.19*swing*sin((phase-.5)*tau*2)+.085*sg*jump
  balance=(Vector((0,0,-.71))-Euler(legr).to_matrix()@Vector((0,0,-.71)))
  baseZ=lift+.144*swing-.041*crouch
  tr('Leg'+ss,(legx,.075*dy,baseZ),legr,(1,1-.053*walk,1-.046*crouch-.129*swing))
  atFoot=Euler(legr).to_matrix().transposed()@Vector((0,.925*dy,-.71+dz+abs(tilt)*.642-baseZ))
  delta=(atFoot.x,atFoot.y/(1-.053*walk),atFoot.z/(1-.046*crouch-.129*swing)+.71)
  tr('Foot'+ss,delta,(tilt-angle,sa,0),(1,1/(1-.053*walk),1/(1-.046*crouch-.129*swing)))
  shut=max(close,flirt if sg>0 else 0.)
  vis=.00001 if shut>.71 else 1.
  tr('Eye'+ss,(0,.6 if vis<.2 else -.045*shut,0),scale=(vis,vis,vis*max(.07,1.-.995*shut)))
  tr('Arc'+ss,(0,0 if vis<.2 else .46,0),scale=(1.,)*3 if vis<.2 else (.00001,)*3)
  tr('Brow'+ss,(0,.025*happy,.015*breath+.061*happy+.042*wave+.074*jo+(.092 if sg<0 else -.046)*wink),r=(0,.168*sg*happy+.129*wink,0))
 for shape,active in [('Smile',laugh<.5),('Laugh',laugh>=.5)]:
  tr(shape,(0,0 if active else .4,0),scale=(1,)*3 if active else (.00001,)*3)
 return poseData
def motion(o,pose,frame=None):
 o.location,o.rotation_quaternion,o.scale=pose
 if frame:
  for kind in ('location','rotation_quaternion','scale'):o.keyframe_insert(data_path=kind,frame=frame)
samples={name:[anim(name,i) for i in range(n+1)] for name,n in clips.items()}
starts={};f=1
for name,n in clips.items():
 starts[name]=f;s.timeline_markers.new(name,frame=f)
 for i,poseData in enumerate(samples[name]):
  for k,pt in poseData.items():
   if k!='JiangXiaoLi':motion(groups[k][0],pt,f+i)
 f+=n+1
s.frame_end=f-1
for gname,(o,*_) in groups.items():
 if not o.animation_data:continue
 act=o.animation_data.action;act.name='JXL / '+gname
 for layer in act.layers:
  for strip1 in layer.strips:
   for bag in strip1.channelbags:
    for fc in bag.fcurves:
     iscut=gname.startswith(('Arc','Smile','Laugh','Eye')) and (fc.data_path=='location' or fc.data_path=='scale')
     for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if iscut else 'LINEAR'
s.frame_set(1)
print('Animation clips:',starts,flush=True)

# glTF 2.0. All coordinates local to edit-friendly rigid pivots. +Z forward, Y up.
from collections import defaultdict
def P3(a):return [float(a[0]),float(a[2]),float(-a[1])]
def Q4(q):return [float(q[1]),float(q[3]),float(-q[2]),float(q[0])]
def Sc(a):return [float(a[0]),float(a[2]),float(a[1])]
buf=bytearray()
g={'asset':{'version':'2.0','generator':'JSUT - Jiang Xiao Li / Blender'},'scene':0,'scenes':[{'name':'JiangXiaoLi','nodes':[0]}],'nodes':[],'materials':[],'accessors':[],'meshes':[],'bufferViews':[],'animations':[]}
def put(k,item):
 g[k].append(item);return len(g[k])-1
def acc(x,kind,typ=5126,bounds=False,target=0):
 a=np.ascontiguousarray(x,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[typ])
 assert np.all(np.isfinite(a))
 vi={'buffer':0,'byteOffset':len(buf),'byteLength':int(a.nbytes)}
 buf.extend(a.tobytes());buf.extend(b'\x00'*(-len(buf)%4))
 if target:vi['target']=target
 itm={'bufferView':put('bufferViews',vi),'componentType':typ,'count':len(a),'type':kind}
 if bounds:
  a=a.reshape(len(a),-1)
  itm['min']=a.min(axis=0).tolist();itm['max']=a.max(axis=0).tolist()
 return put('accessors',itm)
mi={}
for ma,(rough,metal,glow) in materials.items():
 if ma==ground:continue
 pbr={'metallicFactor':metal,'roughnessFactor':rough,'baseColorFactor':list(ma.diffuse_color)}
 ix={'name':ma.name,'doubleSided':True,'pbrMetallicRoughness':pbr}
 if glow:ix['emissiveFactor']=[glow]*3
 mi[ma]=put('materials',ix)
nodekeys=list(groups)
s.frame_set(1);tris=0
for k,(o,pos,parent,rest) in groups.items():
 node={'name':k,'translation':P3(rest),'rotation':Q4(o.rotation_quaternion),'scale':Sc(o.scale)}
 children=[nodekeys.index(q) for q,det in groups.items() if det[2]==k]
 if children:node['children']=children
 bymat=defaultdict(list)
 for obb in geos[k]:bymat[obb.data.materials[0]].append(obb)
 primitives=[]
 for ma,objs in bymat.items():
  verts=[];normals=[];colors=[];indices=[];base=0
  for obb in objs:
   geo=obb.data;geo.calc_loop_triangles()
   vn=len(geo.vertices);tn=len(geo.loop_triangles)
   pos3=np.empty((vn,3),np.float32);nn=np.empty_like(pos3)
   geo.vertices.foreach_get('co',pos3.ravel());geo.vertices.foreach_get('normal',nn.ravel())
   pos3+=np.array(obb.location,np.float32)
   idx=np.empty((tn,3),np.int32);geo.loop_triangles.foreach_get('vertices',idx.ravel())
   if geo.color_attributes.get('Tint'):
    cc=np.empty((vn,4),np.float32);geo.color_attributes['Tint'].data.foreach_get('color',cc.ravel());colors.append(cc)
   if not geo.polygons[0].use_smooth:
    tmp=pos3[idx.ravel()];nn=np.empty((tn,3),np.float32);geo.loop_triangles.foreach_get('normal',nn.ravel())
    nn=np.repeat(nn,3,axis=0);pos3=tmp
    idx=np.arange(len(pos3),dtype=np.int32)
   indices.append(idx.ravel()+base);base+=len(pos3)
   verts.append(pos3);normals.append(nn)
  def cv(t):
   a=np.concatenate(t)[:,[0,2,1]];a[:,2]*=-1;return a
  n0=cv(normals);lens=np.linalg.norm(n0,axis=1);n0[lens<1e-6]=(0,1,0);n0/=np.linalg.norm(n0,axis=1)[:,None]
  att={'POSITION':acc(cv(verts),'VEC3',bounds=True,target=34962),'NORMAL':acc(n0,'VEC3',target=34962)}
  if colors:att['COLOR_0']=acc(np.clip(np.concatenate(colors),0.,1.),'VEC4',target=34962)
  indexes=np.concatenate(indices)
  tris+=len(indexes)//3
  primitives.append({'attributes':att,'indices':acc(indexes,'SCALAR',5123 if base<65535 else 5125,target=34963),'material':mi[ma]})
 if primitives:node['mesh']=put('meshes',{'primitives':primitives,'name':k+' mesh'})
 put('nodes',node)
for label,frames in samples.items():
 sam=[];chan=[];ti=acc(np.arange(len(frames))/24.,'SCALAR',bounds=True)
 for i,k in enumerate(nodekeys[1:],1):
  for j,(path,fn) in enumerate(zip(['translation','rotation','scale'],[P3,Q4,Sc])):
   vals=np.array([fn(row[k][j]) for row in frames],np.float32)
   if np.allclose(vals,g['nodes'][i][path]):continue
   interp='STEP' if k.startswith(('Eye','Arc','Smile','Laugh')) and j!=1 else 'LINEAR'
   out=acc(vals,'VEC4' if j==1 else 'VEC3')
   chan.append({'sampler':len(sam),'target':{'node':i,'path':path}})
   sam.append({'input':ti,'output':out,'interpolation':interp})
 put('animations',{'name':label,'samplers':sam,'channels':chan})
g['buffers']=[{'byteLength':len(buf)}]
data=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode('utf8')
data+=b' '*(-len(data)%4)
glb=struct.pack('<4sIIII',b'glTF',2,28+len(data)+len(buf),len(data),0x4e4f534a)+data+struct.pack('<II',len(buf),0x004e4942)+buf
(O/'江小狸-互动角色.glb').write_bytes(glb)
print('GLB WRITTEN',len(glb),'bytes',tris,'triangles',len(g['nodes']),'nodes',len(g['animations']),'actions',flush=True)
s.frame_set(1);pose(0,4,7.95,3.32,.09)
s.render.resolution_x=1200;s.render.resolution_y=1400
s.render.filepath='//JXL_'
s['动作表']='Idle 01–73   Walk 74–98   Wave 99–153   Happy 154–202   Wink 203–239   Jump 240–276'
s['角色']='江小狸 · 江苏理工学院校园 IP。身高约 1.34 m，脚下为原点。'
txt=bpy.data.texts.new('江小狸  /  使用说明')
txt.write("""江小狸 · JIANG XIAO LI
江苏理工学院 · 校园导览角色
空格播放，时间线标记用于定位动作。24 fps。
01–73     Idle    呼吸与眨眼
74–98     Walk    原地步行，24 帧一循环，末帧与首帧相同
99–153    Wave    挥手打招呼
154–202   Happy   眯眼开怀笑
203–239   Wink    歪头眨眼
240–276   Jump    蹲身、起跳、落地
控制器在集合 00，采用层级节点和分件动画，表情由眼睛、眉毛、嘴型的节点切换。保持原点在脚下。制作新动作可操作 Head、WaveArm、PencilArm、WavePaw、LegL / R 等控制器。
网页 GLB 已将六段按英文名分别封装，Y 轴向上，面朝 +Z。请把位移施加到角色的父节点。Walk 建议在 1 倍速时每秒前进 0.44 m，需要快走时同步调整时间。摄影棚只用于 Blender 预览。
角色参考校方江小狸正面插画。背部、尾部与校徽微小细节为建模推定。""")
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.overlay.show_overlays=False;v.region_3d.view_location=(0,0,.67);v.region_3d.view_distance=2.4;v.region_3d.view_rotation=cam.rotation_euler.to_quaternion();v.region_3d.view_perspective='ORTHO';v.shading.type='SOLID';v.shading.color_type='VERTEX';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
# Native file retains tint in solid previews
for o in parts:
 if o.data and not o.data.color_attributes.get('Tint'):
  a=o.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
  a.data.foreach_set('color',np.tile(np.array(o.data.materials[0].diffuse_color,dtype=np.float32),len(o.data.vertices)))
 if o.data:o.data.color_attributes.active_color_index=0
tint.diffuse_color=(*rgb('BC7B50'),1);eyed.diffuse_color=(*rgb('39211C'),1)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/'江小狸-表情与动作.blend'),compress=True)
print('BLEND WRITTEN',flush=True)
render("hero",1,7,5,7.31,3.009,.04,(1320,1540),25)
render("wave",118,-5,5,7.31,3,.189,(1240,1420),22)
render("wink",218,9,4,7.31,3,.03,(1000,1150),16)
s.render.film_transparent=True
bpy.data.objects['柔光底板'].hide_render=True
s.render.image_settings.color_mode='RGBA'
render("clear",1,0,4,7.23,3,.03,(864,1008),15)


