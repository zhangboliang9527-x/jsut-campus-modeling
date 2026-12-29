import bpy,math,random,sys,json,time,os
from mathutils import Vector,Matrix
from math import sin,cos,pi,tau,hypot,atan2,radians
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
out=base.parent/'outputs'
s=bpy.context.scene
s.name='江苏理工学院 · 中吴校区 | 晴日'
for k in list(s.keys()): del s[k]
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1
R=random.Random(20261215)
SC=.92
X=483;Y=987
def xyz(x,y,z=0):return ((x-X)*SC,(Y-y)*SC,z)
def C(name,parent=None):
 c=bpy.data.collections.new(name);(parent or s.collection).children.link(c);return c
def obj(name,data,c):
 o=bpy.data.objects.new(name,data);c.objects.link(o);return o
def root(name,c,x,y,z=0):
 o=obj(name,None,c);o.location=xyz(x,y,z);o.empty_display_size=2;o.empty_display_type='PLAIN_AXES';return o
def drop(ob):bpy.data.objects.remove(ob,do_unlink=True)
for c in list(bpy.data.collections):
 if c.name.startswith(('整体校园','整校鸟瞰','沿途布局','新布局','地面','体育馆 · 周边地坪')):
  for o in list(c.objects):drop(o)
for o in list(s.objects):
 if o.type in ['CAMERA','LIGHT'] or o.name.startswith(('湖对岸暂定','广场 · 整体铺装','背面庭院 · 地面')):drop(o)
for c in list(bpy.data.collections):
 if c.name.startswith('林荫道 · 香樟'):
  for o in list(c.objects):
   if o.location.y>274 or any(abs(o.location.y-v)<5 for v in (65,144,215,254)):drop(o)
land=C('01   地标建筑  •  实拍建模')
axis=C('02   北门林荫大道  •  实拍建模')
for c in list(s.collection.children):
 if c in (land,axis):continue
 (axis if c.name.startswith(('03','林荫')) else land).children.link(c);s.collection.children.unlink(c)
for c in list(bpy.data.collections):
 if c.name.startswith('新增 |'):c.name='南岸组团  /  59 号楼与体育馆'
 if c.name.startswith('06 | 图'):c.name='草坪  /  I ♡ JSUT'
for _ in range(4):
 for c in list(bpy.data.collections):
  if c not in (land,axis) and not len(c.children) and not len(c.objects):bpy.data.collections.remove(c)
def get(n):return bpy.data.objects[n]
lib=root('定位  /  图书馆与报告厅',land,492,479,.035)
for o in list(s.objects):
 if o.name.startswith('图书馆 · 整体定位'):
  o.parent=lib;o.location=(0,0,0)
lib.scale=(1.15,1.30,1.11)
report=get('报告厅 | 独立位置与大小')
report.location.x+=10;report.location.y-=2;report.scale.x*=.87;report.scale.y*=1.24
sign=get('图书馆 · 地图定位')
sign.location=xyz(483,606+0,.14)
sign.location.y+=65.7
# old sign offset -65.7
pen=get('钢笔楼 · 整体定位')
pen.location=xyz(534,981,.045);pen.scale=(1.175,1.34,1.0)
for a,x,y,sc in [('59号楼',269,241,(.87,.94,.96)),('体育馆',405,309,(.963,.972,.98))]:
 o=get('01 | '+a+'主体 | 校园定位（可整体调整）')
 o.location=xyz(x,y,.15);o.scale=sc
 for k in list(o.keys()):del o[k]
 o['位置依据']='卫星图171，参照177、178、180的屋面和地面交界'
gate=root('定位  /  中吴大道北门',land,483,987)
for o in list(land.all_objects):
 if o.parent is None and o not in (gate,lib,sign,pen) and o.type!='EMPTY':
  o.parent=gate
gate.scale=(1.05,1.05,1.0)
bpy.context.view_layer.update()
print('LANDMARKS READY',len(s.objects),flush=True)
bld=C('03   各片区建筑  •  轮廓与层数推估')
sport=C('04   田径场与球场')
street=C('05   路网、广场与桥梁')
hydro=C('06   凌波湖、河道与驳岸')
green=C('07   香樟、混交林与绿地')
sur=C('08   校外环境  •  示意')
cameraC=C('09   晴天日光与取景')
def mat(n,col,r=.73,metal=0,grain=None):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
 if grain:
  def node(typ,x,y):
   a=nt.nodes.new(typ);a.location=(x,y);return a
  k,gain,depth=grain
  geo=node('ShaderNodeNewGeometry',-1060,200)
  tex=node('ShaderNodeTexNoise',-820,240);tex.inputs['Scale'].default_value=k;tex.inputs['Detail'].default_value=5
  nt.links.new(geo.outputs[0],tex.inputs[0])
  ramp=node('ShaderNodeValToRGB',-555,230)
  for i,sg in enumerate((-1,1)):
   e=ramp.color_ramp.elements[i];e.position=.29+.42*i;e.color=(*(v*(1+sg*gain) for v in col),1)
  nt.links.new(tex.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],b.inputs['Base Color'])
  bump=node('ShaderNodeBump',-320,-160);bump.inputs['Distance'].default_value=depth;bump.inputs['Strength'].default_value=.32
  nt.links.new(tex.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],b.inputs['Normal'])
 return m
lawn=mat('草坪 / 春夏混色',(.163,.296,.068),.92,0,(.108,.46,.108))
grass=mat('河岸 / 苔绿',(.078,.167,.048),.95,0,(.21,.58,.14))
meadow=mat('修剪草地',(.234,.405,.088),.96,0,(.26,.33,.057))
lake=mat('凌波湖 / 青碧波纹',(.021,.139,.16),.215,.24,(.74,.16,.065))
river=mat('河道 / 灰绿',(.043,.136,.116),.27,.2,(.55,.18,.058))
ash=mat('灰黑沥青',(.096,.108,.122),.91,0,(.46,.15,.027))
walk=mat('暖灰石板',(.46,.427,.37),.88,0,(.65,.11,.03))
tile=mat('广场 / 浅金砂岩',(.59,.504,.374),.8,0,(.3,.12,.026))
edge=mat('花岗石护岸',(.348,.345,.301))
slate=mat('板瓦',(.083,.119,.142))
brick=mat('陶瓦',(.419,.116,.057),.82,0,(1.32,.24,.085))
pale=mat('暖白涂层',(.81,.784,.691))
white=mat('道路与场地标线',(.895,.892,.794))
iron=mat('深灰钢',(.068,.091,.114),.46,.53)
alu=mat('铝合金',(.484,.514,.527),.29,.45)
glass=[mat('窗玻璃 / '+str(i),v,.22,.40) for i,v in enumerate([(.04,.089,.13),(.056,.122,.164),(.121,.192,.235),(.202,.259,.265),(.035,.067,.084)])]
walls=[mat('外墙 / '+n,v,.84,0,(.32,.055,.011)) for n,v in [('米白',(.69,.644,.55)),('浅灰',(.536,.548,.54)),('砂岩',(.619,.474,.368)),('淡赭',(.56,.339,.235)),('砖红',(.405,.161,.091)),('浅暖白',(.755,.733,.664))]]
roof=[mat('屋顶 / '+str(i),v,.82,0,(.86,.14,.03)) for i,v in enumerate([(.388,.4,.385),(.264,.282,.279),(.446,.416,.355),(.185,.242,.256)])]
blue=mat('屋面 / 蓝钢',(.089,.294,.424),.5,.27)
ndx=defaultdict(int)
def ellipse(x,y,a,b=None,n=64):return [(x+a*cos(i*tau/n),y+(b or a)*sin(i*tau/n)) for i in range(n)]
def orient(pts):
 return list(reversed(pts)) if sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0 else pts
def rect(x,y,a,b,t=0):
 return [(x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t)) for u,v in [(-a/2,-b/2),(a/2,-b/2),(a/2,b/2),(-a/2,b/2)]]
def smooth(P,n=2,loop=True):
 for _ in range(n):
  q=[] if loop else [P[0]]
  for (x,y),(u,v) in zip(P,P[1:]+P[:1] if loop else P[1:]):q.extend([(.75*x+.25*u,.75*y+.25*v),(.25*x+.75*u,.25*y+.75*v)])
  P=q if loop else q+[P[-1]]
 return P
def off(p,d,loop=False):
 q=[]
 for i,(x,y) in enumerate(p):
  a,b=p[i-1] if i or loop else p[0];u,v=p[(i+1)%len(p)] if loop or i<len(p)-1 else p[-1]
  r=atan2(y-b,x-a);t=atan2(v-y,u-x)
  if not loop and i==0:r=t
  if not loop and i==len(p)-1:t=r
  f=d/max(.35,1+cos(r-t));q.append((x-f*(sin(r)+sin(t)),y+f*(cos(r)+cos(t))))
 return q
class M:
 def __init__(self):
  self.v=[];self.f=[];self.mi=[];self.ms={}
 def face(self,idx,m):
  self.f.append(idx);self.mi.append(self.ms.setdefault(m,len(self.ms)))
 def add(self,vs,fs,m):
  k=len(self.v);self.v.extend(vs)
  for f in fs:self.face(tuple(i+k for i in f),m)
 def poly(self,p,z,m,bot=None):
  p=orient(p);l=len(p);v=[xyz(x,y,z) for x,y in p];f=[tuple(range(l))]
  if bot is not None:
   v += [xyz(x,y,bot) for x,y in p]
   f += [(i,l+i,l+(i+1)%l,(i+1)%l) for i in range(l)]+[tuple(reversed(range(l,2*l)))]
  self.add(v,f,m)
 def box(self,x,y,z,w,h,d,m,t=0):self.poly(rect(x,y,w,h,t),z+d,m,z)
 def line(self,p,w,z,m,loop=False,bot=None):
  A=off(p,w/2,loop);B=off(p,-w/2,loop)
  n=len(A);vs=[xyz(x,y,z) for x,y in A+B]
  fs=[]
  if bot is not None:vs.extend([xyz(x,y,bot) for x,y in A+B])
  for i in range(n if loop else n-1):
   j=(i+1)%n;fs.append((i,j,n+j,n+i))
   if bot is not None:fs.extend([(i,i+2*n,j+2*n,j),(j+n,j+3*n,i+3*n,i+n),(i+2*n,i+3*n,j+3*n,j+2*n)])
  if bot is not None and not loop:fs.extend([(0,n,n*3,2*n),(n-1,3*n-1,4*n-1,2*n-1)])
  self.add(vs,fs,m)
 def finish(self,n,c,at=None,local=False):
  if not len(self.v):return
  a=tuple(at) if at else (0,0,0)
  data=bpy.data.meshes.new(n)
  data.from_pydata(self.v if not at else [(x-a[0],y-a[1],z-a[2]) for x,y,z in self.v],[],self.f)
  for m in self.ms:data.materials.append(m)
  data.polygons.foreach_set('material_index',self.mi);data.update()
  if local:return data
  o=obj(n,data,c);o.location=a;return o
# plan data
foot=[];roads=[];ponds=[];void=[];sites=[]
def mask(x,y,w,h,t=0):void.append(rect(x,y,w,h,t))
def zone(p):void.append(p)
def step(P,spacing):
 rest=spacing*.42
 for (x,y),(a,b) in zip(P,P[1:]):
  d=hypot(a-x,b-y)
  while rest<d:
   yield x+(a-x)*rest/d,y+(b-y)*rest/d,atan2(b-y,a-x)
   rest+=spacing
  rest-=d
# site boundaries and water
boundary=[(122,55),(208,48),(389,35),(445,26),(680,11),(682,276),(817,261),(939,242),(1035,266),(1111,325),(1166,312),(1275,427),(1110,605),(884,854),(756,1101),(622,1059),(538,1024),(462,1003),(342,979),(174,962),(134,763),(127,618),(108,389),(91,226),(99,120)]
g=M();g.box(500,530,-.9,8500,8500,.45,grass);g.finish('城市地面',sur)
g=M();g.poly(boundary,-.075,lawn,-.65);g.finish('中吴校区  /  地块',green)
g=M()
def water(n,coords,sm=2,city=False):
 P=smooth(coords,sm);ponds.append(P)
 m=M();m.poly(P,-.015,river if city else lake,-.32)
 m.line(P,1.65 if city else 1.22,.107,edge,True,-.18)
 m.line(P,.82,.14,walk,True,.104)
 m.finish(n,hydro)
water('凌波湖 · 东支汊与主湖',[(144,406),(239,416),(274,417),(339,423),(351,408),(357,376),(358,338),(444,343),(497,341),(528,310),(553,292),(583,287),(608,301),(616,321),(606,351),(612,387),(590,422),(584,438),(600,464),(612,496),(602,508),(585,462),(555,441),(519,425),(464,422),(432,429),(392,451),(357,463),(314,459),(258,446),(177,438),(157,429)])
water('馆前水道 · 环岛西侧',[(456,685),(456,649),(469,642),(509,638),(548,618),(579,592),(596,569),(601,543),(603,508),(616,506),(622,543),(618,577),(607,600),(577,631),(547,651),(506,671),(491,682)])
water('宿舍区池塘',[(730,535),(756,537),(756,600),(733,597)],1)
water('东侧 · 大通河',[(131,-290),(120,7),(96,102),(86,185),(92,271),(117,391),(135,524),(148,684),(173,831),(202,958),(250,1199),(184,1301),(115,882),(103,759),(98,575),(98,493),(-670,509),(-669,435),(81,463),(47,291),(27,165),(47,17),(54,-303)],3,True)
water('运动场外侧河道',[(684,-160),(678,202),(680,271),(702,280),(796,262),(874,243),(945,238),(1000,250),(1074,291),(1110,322),(1124,315),(1081,278),(1024,245),(963,224),(895,225),(801,244),(703,267),(697,241),(701,-140)],2,True)
for p in [[(369,508),(387,470),(422,440),(472,424),(520,425),(563,440),(586,464),(598,489),(609,517)],[(176,449),(252,460),(311,471),(350,475),(396,460),(432,439)],[(146,396),(265,407),(342,409),(347,366),(350,332),(322,319)],[(514,677),(557,656),(592,631),(620,598),(632,552),(630,519)],[(597,291),(642,322),(622,384),(603,426),(611,460),(628,510)],[(112,115),(112,229),(132,351),(143,441),(154,525),(157,686),(184,836),(210,932)]]:
 q=smooth(p,3,False);g.line(q,3.7,.021,walk);roads.append((q,3.7))
g.finish('环湖步道和河滨小径',street)
# network
m=M();u=M();nroad=0
def road(p,w=7,sm=0,kind=0,mark=False):
 global nroad
 if sm:p=smooth(p,sm,False)
 roads.append((p,w));nroad+=1
 z=.047+nroad*.00035
 if kind==2:
  u.line(p,w+5,-.039,walk);u.line(p,w,.012,ash)
  for d in [-w*.34,-w*.17,0,w*.17,w*.34]:
   for x,y,t in step(off(p,d),10):u.box(x,y,.016,5,.20,.014,white,t)
  u.line(p,2.5,.23,grass,False,.015)
 elif kind==1:m.line(p,w,.017+nroad*.00021,walk)
 else:
  m.line(p,w+3.6,.03,walk)
  m.line(p,w,z,ash)
  if mark:
   for x,y,t in step(p,8):m.box(x,y,z+.006,3.9,.13,.008,white,t)
for p,w in [([(-230,65),(100,35),(328,20),(513,4),(907,-26),(1320,-42)],26),([(-300,952),(178,971),(325,989),(435,1012),(543,1044),(703,1102),(840,1190),(982,1364)],36),([(564,1444),(758,1070),(843,930),(944,811),(1100,645),(1283,446),(1430,298)],31)]:road(p,w,3,2)
u.finish('中吴大道 · 东龙路 · 运河路沿线',sur)
for p,w,k in [
 ([(482,1019),(483,985),(483,651),(483,618)],18.4,0),
 ([(405,526),(425,563),(434,585),(458,611),(489,620),(524,611),(548,583),(555,540),(558,510)],7,3),
 ([(405,527),(432,527),(556,527)],5,0),
 ([(555,511),(603,515),(808,521),(1028,526),(1082,531),(1127,574),(1146,592)],11,2),
 ([(557,512),(586,476),(557,443),(521,429),(477,428),(424,439),(390,467),(371,499),(377,529),(418,555)],6,3),
 ([(154,512),(264,514),(376,518)],7,1),
 ([(267,514),(268,320),(269,297)],9,1),
 ([(201,245),(202,269),(211,300),(245,321),(269,325),(300,319),(331,296),(340,266),(340,214)],8,3),
 ([(129,264),(200,264)],5,0),
 ([(339,261),(430,261),(538,257),(566,272),(618,286),(681,288),(760,284),(864,269),(929,252),(1007,272),(1076,311),(1100,337),(1048,462),(1035,526),(1009,602)],7.8,2),
 ([(342,262),(345,46)],7,0), ([(203,248),(205,49)],5,0),
 ([(437,262),(438,30)],6,0), ([(541,258),(545,17)],7,0),
 ([(103,48),(224,41),(483,20),(677,12)],6,1),
 ([(672,13),(674,201),(673,276),(665,322),(668,511)],6,1),
 ([(147,571),(221,571),(268,568),(310,550),(386,550)],5,2),
 ([(266,514),(266,586),(298,686),(305,754),(310,886),(309,945)],7,2),
 ([(382,528),(385,566),(414,622),(421,658),(418,709)],5,2),
 ([(163,737),(235,752),(304,750),(412,739),(477,735)],5,2),
 ([(238,752),(281,714),(319,706),(479,707)],7.5,1),
 ([(185,892),(312,892),(467,900),(484,903)],6,1),
 ([(379,746),(388,891)],5,1),
 ([(304,681),(394,688),(409,700)],4,1),
 ([(483,753),(525,752),(567,750),(641,754),(699,759),(817,769)],6,2),
 ([(480,920),(576,921),(680,918),(781,922),(835,938)],7.6,1),
 ([(814,923),(843,867),(913,792),(963,717),(1000,648),(1032,584)],7,2),
 ([(621,519),(639,532),(657,629),(659,707),(657,758)],6,1),
 ([(718,521),(719,632),(711,685),(710,752)],5.2,1),
 ([(661,631),(804,639),(981,641),(1022,588)],6,1),
 ([(827,641),(827,762),(817,826),(800,918)],6,2),
 ([(660,790),(735,784),(818,789),(884,802)],5,2),
 ([(620,809),(620,918),(610,963),(608,1026)],6,2),
 ([(705,785),(707,912)],5,0),
 ([(658,399),(744,399),(783,402)],5.7,1),
 ([(784,521),(784,412),(783,285)],6.3,0), ([(741,401),(745,513)],4,0),
 ([(846,278),(848,516)],5.3,1), ([(972,278),(971,516)],5.7,1),
 ([(1033,525),(1091,403),(1160,335)],6,1),
 ([(1050,490),(1140,548),(1186,546)],6,1),
 ([(170,755),(185,892),(206,950)],5,2),
 ([(635,921),(671,920),(665,999),(634,1037)],4,2),
 ([(336,125),(203,125)],4.8,0),
 ([(342,142),(437,143)],4.2,0),
 ([(445,89),(542,91)],4.3,0)]:
 road(p,w,k)
for P in [[(213,374),(269,375),(348,375)],[(134,324),(217,323),(268,356)],[(309,708),(301,611),(271,529)],[(565,598),(615,613)],[(434,584),(396,592),(339,604)],[(422,662),(470,669)],[(555,565),(600,570)],[(347,427),(368,457),(376,481)],[(581,473),(607,459)],[(643,374),(789,375)],[(645,474),(783,473)],[(664,558),(719,559)],[(760,607),(849,609)],[(570,751),(571,795),(706,798)],[(313,788),(479,788)],[(310,836),(480,836)],[(737,295),(748,372)],[(176,678),(251,668),(294,668)],[(187,578),(246,578),(246,660)],[(997,310),(1003,487),(1060,485)],[(1003,417),(1058,386),(1014,363),(1003,485)],[(1034,515),(1053,552),(1025,599)],[(561,691),(562,751)],[(337,74),(435,76)],[(488,86),(487,23)],[(210,205),(338,204)],[(201,171),(338,171)],[(265,242),(264,205)]]:
 road(P,3.2,1,1)
m.finish('校内路网  /  主路、巷道、园径',street)
# campuses squares
m=M()
def plaza(P,ma=walk,z=.035):
 m.poly(P,z,ma);zone(P)
def pl(x,y,w,h,ma=walk,z=.035,t=0):plaza(rect(x,y,w,h,t),ma,z)
plaza([(430,993),(438,979),(463,971),(506,971),(534,990),(537,1028),(471,1004),(429,995)],ash,-.006)
plaza([(518,934),(664,934),(664,1040),(611,1040),(518,1010)],walk,.02)
plaza([(284,909),(470,914),(453,982),(300,954)],walk,.018)
plaza([(683,929),(791,930),(761,1013),(660,1027)],walk,.021)
plaza([(403,510),(575,508),(553,540),(437,540),(403,548)],walk,.119)
# load balancer for lawn
P=smooth([(426,535),(549,535),(547,575),(529,599),(503,612),(478,612),(449,600),(433,573)],3)
m.poly(P,.104,meadow,.02);m.line(P,.73,.146,pale,True,.064);zone(P)
pl(482.5,609,23,3.5,tile,.135)
plaza([(207,240),(331,240),(331,275),(316,302),(293,315),(267,320),(239,315),(213,295),(207,270)],tile,.104)
pl(269,202,119,32,walk,.045)
for t in (27,46,57):
 a=[(269+t*cos(i*pi/60),250+t*sin(i*pi/60)) for i in range(61)]
 m.line(a,.9,.118,edge)
for a in [-2,-1,0,1,2]:
 t=pi/2+pi*a/6;m.line([(269,250),(269+61*cos(t),250+61*sin(t))],3.9,.13,walk)
pl(271,305,9,33,tile,.152)
pl(403,294,108,72);pl(445,290,80,42,walk,.072)
pl(395,316,99,38,walk,.083)
pl(609,516,31,24)
m.poly(ellipse(610,515,17.5),.156,ash);m.line(ellipse(610,515,16.8),.54,.163,pale,True)
pl(1008,404,50,190,walk,.026)
pl(709,369,141,31,walk,.039)
pl(559,844,92,49,walk,.04)
pl(676,857,110,93,walk,.044)
pl(617,746,84,94,tile,.039)
pl(265,712,67,57)
pl(700,680,36,65)
pl(613,500,28,11,edge)
m.finish('步行广场  /  馆前草坪、南岸弧形广场与北门',street)
for name,x,y,w,h,t in [('北门中轴桥',483,656,24,64,0),('东侧跨河桥',266,431,12,52,0),('环湖西桥',610,515,15,49,pi/2)]:
 m=M()
 def point(u,v):return (x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t))
 m.box(x,y,.051,w,h,.05,ash,t)
 for side in (-1,1):
  m.box(*point(side*(w/2-1.23),0),.087,2.5,h,.145,walk,t)
  for z in [.47,.74,1,1.26]:m.box(*point(side*(w/2-.17),0),z,.10,h,.09,alu,t)
  for i in range(int(h/2)+1):m.box(*point(side*(w/2-.16),-h/2+2*i),.15,.16,.14,1.22,iron,t)
 mask(x,y,w,h,t);m.finish(name+'  /  桥面及金属栏杆',street,xyz(x,y))
print('SITE READY',flush=True)
# modular building library. Each wing has its own origin
def block(name,x,y,w,d,f=5,style=0,rt=0,a=0,ht=0):
 t=radians(a);st=3.42 if style in (1,2) else 3.73
 h=ht or st*f+.46;st=(h-.46)/f
 wall=walls[[0,5,2,4,1,3,0,5][style]]
 cap=roof[(style+ndx['building'])%4]
 if rt==2:cap=blue
 if rt==1:cap=brick
 if rt==3:cap=slate
 m=M()
 def pos(u,v):return (x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t))
 def b(U,V,Z,W,D,H,A):m.box(*pos(U,V),Z,W,D,H,A,t)
 b(0,0,-.08,w+.42,d+.42,.72,edge);b(0,0,.54,w,d,h-.54,wall)
 b(0,0,h-.35,w+.71,d+.71,.47,pale)
 if rt in [1,3]:
  ridge=min(3.11,d*.17)
  v=[xyz(*pos(u,v),h+.12) for u,v in [(-w/2-.54,-d/2-.54),(w/2+.54,-d/2-.54),(w/2+.54,d/2+.54),(-w/2-.54,d/2+.54)]]
  v+=[xyz(*pos(u,0),h+ridge) for u in (-w*.39,w*.39)]
  m.add(v,[(0,4,5,1),(1,5,2),(2,5,4,3),(3,4,0)],cap)
 else:
  b(0,0,h+.1,w-.38,d-.38,.09,cap)
  m.line(rect(x,y,w-.17,d-.17,t),.31,h+.67,pale,True,h)
  if w>21 and d>9:
   for q in [-.32,.32] if w>47 else [0]:
    b(w*q,-d*.23,h+.18,5.1,4.2,1.68,wall);b(w*q,-d*.23,h+1.83,5.45,4.52,.19,pale)
    b(w*q+1.2,-d*.23,h+2.02,1.51,1.51,.32,alu)
   if style in (1,2):
    for i in range(int(w/5)-1):b(-w*.5+5.1+5*i,d*.23,h+.21,3.1,2.2,.35,glass[1])
   if style==4:
    for i in range(int(w/6)-1):b(-w/2+5+6*i,0,h+.23,2.55,d*.6,.17,glass[2])
  if rt==2:
   for u in range(int(w//2)):b(1-w/2+u*2,0,h+.2,.12,d-.2,.12,alu)
 # Use planar windows on all four faces, projecting sills and stair towers
 for side in range(4):
  length,depth=(w,d) if side<2 else (d,w)
  sg=-1 if side%2 else 1
  def uv(u,v):return pos(u,sg*(depth/2+v)) if side<2 else pos(sg*(depth/2+v),u)
  def strip(v,z,H,A,L=None,u=0,th=.13):
   L=L or length
   m.box(*uv(u,v),z,L if side<2 else th,th if side<2 else L,H,A,t)
  count=max(1,round(length/(3.64 if side<2 else 5.09)))
  stepw=length/count;ww=stepw*(.69 if side<2 else .44)
  if style==4:ww=stepw*.94
  for j in range(f):
   z=.45+j*st
   if side<2:strip(.14,z+st-.32,.18,pale,length+.27,th=.46)
   if side<2 and style in (0,4,6):strip(.046,z+.86,1.86,slate,length-.82,th=.09)
   for k in range(count):
    u=-length/2+(k+.5)*stepw
    if side>=2 and count>2 and k%3==1:continue
    gl=R.choice(glass)
    ht1=st*.527
    def pane(x1,x2,z0,z1,ma,v=.154):
     coords=[xyz(*uv(i,v),j) for i,j in [(x1,z0),(x2,z0),(x2,z1),(x1,z1)]]
     m.add(coords,[(0,1,2,3) if side in (0,3) else (3,2,1,0)],ma)
    pane(u-ww*.5,u+ww*.5,z+.84,z+.84+ht1,gl)
    if side<2:
     pane(u-.045,u+.045,z+.84,z+.84+ht1,alu,.17)
     pane(u-ww*.5,u+ww*.5,z+.76,z+.86,pale,.17)
     if style in [1,2] and j>0 and side==0:
      strip(.39,z+.57,.43,pale,stepw-.16,u,th=.84)
      strip(.74,z+1,.35,glass[3],stepw-.21,u,th=.06)
  if side<2 and length>25:
   for fac in ([-.33,.33] if length>64 else [0]):
    u=fac*length
    if style in (0,4,6):
     strip(.38,.1,h+.9,wall,5.3,u,th=1.13);strip(.98,3.36,h-3.4,glass[1],3.6,u,th=.16)
     for j in range(1,f):strip(1.1,j*st,.39,pale,4.22,u,th=.24)
    strip(1.19,.07,3,glass[0],3.58,u,th=.12)
    strip(1.06,3.1,.29,pale,5.82,u,th=2.88)
    strip(1.23,.04,.22,edge,5.92,u,th=3.48)
    for off1 in (-2.25,2.25):strip(2.06,0,3.15,pale,.29,u+off1,th=.32)
 ndx['building']+=1
 key=('%03d'%ndx['building'])+'  '+name
 ob=m.finish(key,sector,xyz(x,y))
 ob['依据']='卫星屋顶轮廓和校园平面图估排，楼层、开窗、檐口为示意';ob['示意层数']=f
 p=rect(x,y,w,d,t);foot.append((key,p));zone(rect(x,y,w+1.6,d+1.6,t))
 apr.poly(rect(x,y,w+5,d+5,t),-.011,walk)
 return ob
apr=M()
def series(n,rows):
 global sector
 sector=C(n,bld)
 for row in rows:block(*row)
series('A   北门两侧与钢笔楼后区',[
 ('北入口 · 低层主楼',409,943,64,21,3,2,3),('北入口 · 门厅',413,957,31,12,2,5,3),
 ('北入口 · 附楼',354,928,23,21,3,0),('北入口 · 东翼',320,927,31,16,3,2),('北入口 · 院楼',345,946,22,10,2,1,2),
 ('大道东侧 · 横楼',434,866,59,17,5,0),('大道西侧 · 红楼',553,888,67,20,4,3,3,-3),
 ('北侧 · 斜屋面小楼',741,889,43,12,3,0,0,15),('钢笔楼 · 西侧附楼',636,942,43,13,4,1),
 ('北区院落 · 一',718,941,65,14,4,2),('北区院落 · 二',718,968,65,13,4,2),('院落连楼',690,955,8,14,3,2),('院落连楼',746,955,8,14,3,2),
 ('沿街综合楼',704,994,73,19,5,0),('北门西侧 · 临街楼',587,1033,56,12,3,1,3,4)])
series('B   东北宿舍与生活区',[
 ('东侧围合宿舍 · 南',247,775,96,15,6,1),('东侧围合宿舍 · 中',251,819,86,14,6,1),('东侧围合宿舍 · 北',247,859,96,15,6,1),
 ('内廊 · 东',202,817,10,72,5,1),('内廊 · 西南',286,797,9,29,4,1),('内廊 · 西北',286,839,9,27,4,1),
 ('东苑餐厅',242,713,42,46,3,0),('餐厅配楼',211,712,20,25,3,6),('河畔楼',177,619,15,69,4,5,3),
 ('河畔楼 · 西翼',214,625,12,54,3,5,3),('河畔楼 · 连楼',197,652,35,10,3,5,3),
 ('主路东侧 · 平屋面',426,768,52,11,4,6,3),('主路东侧 · 平屋面北翼',426,789,49,10,4,6,0)])
for k,(x,y,w) in enumerate([(354,789,55),(355,828,54),(354,859,54),(432,826,56)]):
 block('锯齿宿舍 '+str(k+1),x,y,w,12,6,2)
 for i in (-1,0,1):block('宿舍突出间',x+i*w*.336,y+8,w*.226,5,6,1)
series('C   报告厅东侧与河畔教学组团',[
 ('东河 · 场馆',201,492,84,29,3,0),('东河 · 院落南',200,530,82,12,4,4,3),('东河 · 院落北',198,555,73,12,4,4,3),
 ('东河 · 短翼',236,542,11,27,4,4,3),('东河 · 回廊',165,542,9,17,3,4),
 ('报告厅东 · 主楼',335,525,57,19,5,6),('报告厅东 · 塔楼',296,523,19,29,5,2,3),
 ('组团一',346,585,49,18,5,2,3,2),('组团二',365,629,48,18,5,2,3,3),('组团三',351,677,45,21,5,2,3,-3),
 ('组团三 · 边楼',391,668,27,33,4,4,3,3),('组团一 · 梯间',313,574,15,15,5,5,3,32),('组团二 · 梯间',331,614,16,15,5,5,3,32),
 ('东侧滨水 · 长楼',188,385,101,15,4,3,3,9),('滨水小楼',220,394,21,12,4,3,3,9)])
series('D   南岸与南苑教学组团',[
 ('临河宿舍一',170,63,54,15,6,1),('临河宿舍二',168,99,61,13,6,1),('临河宿舍三',158,134,75,17,6,1),
 ('临河宿舍四',154,188,76,17,6,1),('临河宿舍五',157,248,71,18,6,1),('临河连廊',182,218,9,44,4,1),
 ('临河南组团 · 核心',273,66,116,21,6,2,1),('核心东',227,78,19,11,6,2,1),('核心西',319,78,19,11,6,2,1),
 ('59号楼后区 · 南翼',272,117,112,18,5,0),('59号楼后区 · 北翼',272,155,110,16,5,0),('后区东侧连楼',223,137,14,22,5,0),('后区西侧连楼',321,137,14,22,5,0),
 ('南门东 · 配套',388,62,59,29,3,4,3),('南门东 · 教学楼',393,113,57,18,5,2),('南门宿舍 A',491,39,90,13,6,1),('南门宿舍 B',491,79,90,12,6,1),
 ('南门宿舍东翼',452,58,10,27,5,1),('南门宿舍西翼',530,58,10,27,5,1),
 ('南苑沿路宿舍',612,39,105,17,6,1),('南苑沿路宿舍裙房',614,54,74,13,3,1),
 ('体育馆南 · 四合院南',393,171,65,15,5,0),('体育馆南 · 四合院北',393,227,65,15,5,0),
 ('体育馆南 · 西翼',418,199,13,41,5,0),('体育馆南 · 东翼',368,199,13,41,5,0),
 ('体育馆旁 · 临湖连接楼',473,330,51,13,3,6,3),('体育馆旁 · 斜向教学楼',519,311,51,25,3,6,3,-43)])
for j in range(3):
 for i in range(3 if j else 2):block('河东红瓦小楼',144+i*23+j*5,283+24*j+i*2,17,11,2,3,1,8)
for i in range(3):block('东岸附楼',153+i*30,355+i*4,18,11,2,3,1,9)
series('E   西侧宿舍、食堂与教学区',[
 ('馆前西侧 · 组团一',690,558,46,12,4,6,3,4),('馆前西侧 · 组团二',691,581,47,14,4,2,3,3),
 ('池畔 · 蓝顶场馆',796,566,48,19,2,1,2,2),('池畔 · 文体楼',796,592,44,13,3,0),
 ('西北学生公寓 · 南',774,656,97,16,6,1),('西北学生公寓 · 中',774,703,97,15,6,1),('西北学生公寓 · 北',774,748,97,15,6,1),
 ('西北学生公寓 · 东廊',729,703,10,85,5,1),('西北学生公寓 · 西廊',818,703,9,85,5,1),
 ('西北生活区 · 餐厅',693,671,46,34,3,1,2),('折角宿舍 · 南',894,657,113,16,6,2),('折角宿舍 · 中',875,704,78,15,6,2),
 ('折角宿舍 · 北',859,746,45,14,6,2),('折角宿舍 · 西廊',909,681,10,35,5,1),('折角宿舍 · 东廊',841,703,10,86,5,1),('折角宿舍 · 连楼',876,724,11,30,5,1),
 ('西门前厅组团',868,604,48,42,3,4,3),('西门前厅附楼',914,605,34,39,3,0),('路口小楼',958,602,26,38,2,2),
 ('红瓦组团 · 南',598,712,42,20,3,5,1,-4),('红瓦组团 · 西',646,736,15,32,3,5,1,-3),('红瓦组团 · 北',616,796,74,12,2,5,1,-3),
 ('红瓦组团 · 中',598,767,39,12,2,5,1,-5),('红瓦组团 · 东',566,776,9,44,2,5,3),('西北附属院',629,708,15,16,2,2,2),
 ('湖西教学 · 南',692,439,41,26,4,6,3),('湖西教学 · 中',750,439,48,25,4,6),('湖西教学 · 北',729,490,97,16,4,6),
 ('湖西 · 院落南',756,411,45,11,4,2),('湖西 · 院落西',774,426,10,20,4,2)])
for i in range(3):block('池北宿舍 '+str(i+1),691+i*53,616+i*2,48,16,5,2)
# rotated west campus
series('F   西门斜向实训区',[])
def west(n,u,v,w,h,f,st=4,rt=0):
 t=radians(43);block(n,1163+u*cos(t)-v*sin(t),337+u*sin(t)+v*cos(t),w,h,f,st,rt,43)
west('实训区 · 南向长楼',66,18,122,35,4)
west('实训区 · 中间楼',54,91,82,31,4)
west('实训区 · 西侧连廊',110,69,21,83,4)
west('实训区 · 东翼',23,69,17,64,3,0)
west('实训区 · 门楼',69,131,88,21,4,0)
west('实训区 · 北组团',102,164,85,29,4,0)
west('实训区 · 西翼',139,126,20,75,4)
west('实训区 · 东侧连楼',28,122,24,43,3,6)
apr.finish('建筑散水和出入口硬铺地',street)
for x,y,w,h in [(483,986,68,18),(566,950,59,26),(269,222,127,58),(405,309,92,57),(490,478,118,47),(492,466,81,29),(415,495,27,25),(565,495,28,24),(409,531,41,44),(489,526,102,22),(483,841,41,291)]:
 mask(x,y,w,h)
print('BUILDINGS',ndx,flush=True)
