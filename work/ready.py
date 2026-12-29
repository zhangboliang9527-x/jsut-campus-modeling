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
lawn=mat('草坪 / 春夏混色',(.123,.262,.058),.92,0,(.108,.46,.108))
grass=mat('河岸 / 苔绿',(.11,.18,.107),.95,0,(.06,.26,.15))
meadow=mat('修剪草地',(.169,.301,.059),.96,0,(.39,.18,.079))
lake=mat('凌波湖 / 青碧波纹',(.016,.095,.108),.168,.18,(1.21,.11,.034))
river=mat('河道 / 灰绿',(.043,.136,.116),.27,.2,(.55,.18,.058))
ash=mat('灰黑沥青',(.082,.091,.107),.91,0,(.46,.15,.027))
walk=mat('暖灰石板',(.401,.386,.355),.88,0,(.65,.11,.03))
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
 m.line(P,1.65 if city else 1.22,.01 if city else .107,edge,True,-.18)
 m.line(P,.82,.14,walk,True,.104) if not city else None
 m.finish(n,hydro)
water('凌波湖 · 东支汊与主湖',[(144,406),(239,416),(274,417),(339,423),(351,408),(357,376),(358,338),(444,346),(508,349),(537,320),(563,292),(583,287),(608,301),(616,321),(606,351),(612,387),(590,422),(584,438),(608,476),(616,512),(603,514),(584,468),(555,441),(519,425),(464,422),(432,429),(392,451),(357,463),(314,459),(258,446),(177,438),(157,429)])
water('馆前水道 · 环岛西侧',[(456,685),(456,649),(469,642),(509,638),(548,618),(579,592),(596,569),(601,543),(603,508),(616,506),(622,543),(618,577),(607,600),(577,631),(547,651),(506,671),(491,682)])
water('宿舍区池塘',[(730,535),(756,537),(756,600),(733,597)],1)
water('东侧 · 大通河',[(143,-980),(120,7),(96,102),(86,185),(92,271),(117,391),(135,524),(148,684),(173,831),(202,958),(337,1760),(244,1820),(115,882),(103,759),(98,575),(98,493),(-1310,507),(-1310,442),(81,463),(47,291),(27,165),(47,17),(76,-990)],3,True)
water('运动场外侧河道',[(684,-160),(678,202),(680,271),(702,280),(796,262),(874,243),(945,238),(1000,250),(1074,291),(1110,322),(1124,315),(1081,278),(1024,245),(963,224),(895,225),(801,244),(703,267),(697,241),(701,-140)],2,True)
for p in [[(369,508),(387,470),(426,442),(472,429),(520,432),(558,445),(580,469),(593,492),(596,513)],[(176,449),(252,460),(311,471),(350,475),(396,460),(432,439)],[(146,396),(265,407),(342,409),(347,366),(350,332),(322,319)],[(514,677),(557,656),(592,631),(620,598),(632,552),(630,519)],[(597,291),(642,322),(622,384),(603,426),(611,460),(628,510)],[(112,115),(112,229),(127,351),(139,441),(154,525),(157,686),(184,836),(210,932)]]:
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
  u.line(p,w+5,.018,walk);u.line(p,w,.033,ash)
  for d in [-w*.34,-w*.17,0,w*.17,w*.34]:
   for x,y,t in step(off(p,d),10):u.box(x,y,.04,5,.20,.014,white,t)
  u.line(p,2.5,.19,grass,False,.037)
 elif kind==1:m.line(p,w,.017+nroad*.00021,walk)
 else:
  m.line(p,w+3.6,.029+nroad*.00007,walk)
  m.line(p,w,z,ash)
  if mark:
   for x,y,t in step(p,8):m.box(x,y,z+.006,3.9,.13,.008,white,t)
for p,w in [([(-905,110),(100,35),(328,20),(513,4),(907,-26),(2140,-97)],26),([(-1250,949),(178,971),(325,989),(435,1012),(543,1044),(703,1102),(840,1190),(1433,1905)],36),([(316,1960),(758,1070),(843,930),(944,811),(1100,645),(1283,446),(1430,298),(1840,-143)],31)]:road(p,w,3,2)
u.finish('中吴大道 · 东龙路 · 运河路沿线',sur)
for p,w,k in [
 ([(482,1019),(483,985),(483,651),(483,618)],18.4,0),
 ([(424,534),(425,563),(434,585),(458,611),(489,620),(524,611),(548,583),(555,540),(558,510)],7,3),
 ([(405,527),(432,527),(556,527)],5,0),
 ([(555,511),(603,515),(808,521),(1028,526),(1082,531),(1127,574),(1146,592)],11,2),
 ([(558,513),(590,478),(557,446),(521,433),(477,431),(424,443),(390,467),(373,499),(375,547),(399,563),(426,569)],6,3),
 ([(154,511),(264,511),(286,502),(344,505),(376,510)],7,1),
 ([(267,514),(268,320),(269,297)],9,1),
 ([(201,245),(202,269),(211,300),(245,321),(269,325),(300,319),(331,296),(340,266),(340,214)],8,3),
 ([(129,264),(200,264)],5,0),
 ([(339,261),(430,261),(538,257),(566,272),(618,286),(681,288),(760,284),(864,269),(929,252),(1007,272),(1076,311),(1100,337),(1048,462),(1035,526),(1009,602)],7.8,2),
 ([(342,262),(345,46)],7,0), ([(203,248),(205,49)],5,0),
 ([(437,262),(438,30)],6,0), ([(541,258),(545,17)],7,0),
 ([(120,48),(224,41),(483,20),(677,12)],6,1),
 ([(672,13),(674,201),(673,276),(665,322),(668,511)],6,1),
 ([(147,571),(221,571),(268,568),(310,550),(386,550)],5,2),
 ([(266,514),(266,586),(298,686),(305,754),(310,886),(296,902),(296,950)],7,2),
 ([(382,528),(385,566),(414,622),(421,658),(418,709)],5,2),
 ([(163,737),(235,752),(304,750),(412,739),(477,735)],5,2),
 ([(267,751),(279,714),(319,706),(479,707)],7.5,1),
 ([(194,892),(312,892),(467,900),(484,903)],6,1),
 ([(389,746),(388,891)],5,1),
 ([(304,697),(385,696),(416,700)],4,1),
 ([(483,753),(530,751),(567,747),(610,747),(629,753),(652,758),(699,759),(817,769)],6,2),
 ([(480,920),(576,921),(680,918),(781,922),(835,938)],7.6,1),
 ([(814,923),(843,867),(913,792),(963,717),(1000,648),(1032,584)],7,2),
 ([(621,519),(639,532),(657,629),(659,707),(657,758)],6,1),
 ([(720,521),(720,602),(713,609),(713,637),(719,690),(716,753)],5.2,1),
 ([(661,631),(804,639),(981,641),(1022,588)],6,1),
 ([(827,641),(827,762),(817,826),(800,918)],6,2),
 ([(660,790),(735,784),(818,789),(884,802)],5,2),
 ([(620,809),(620,918),(607,924),(613,963),(625,1025)],6,2),
 ([(705,785),(707,912)],5,0),
 ([(658,399),(744,399),(783,402)],5.7,1),
 ([(784,521),(784,412),(783,285)],6.3,0), ([(720,402),(720,473)],4,0),
 ([(846,278),(848,516)],5.3,1), ([(972,278),(971,516)],5.7,1),
 ([(1033,525),(1091,403),(1160,335)],6,1),
 ([(1050,490),(1115,560),(1153,577)],6,1),
 ([(170,755),(185,892),(206,950)],5,2),
 ([(635,921),(671,920),(665,999),(634,1037)],4,2),
 ([(338,93),(204,93)],4.8,0),
 ([(342,142),(437,143)],4.2,0),
 ([(445,89),(542,91)],4.3,0)]:
 road(p,w,k)
for P in [[(213,374),(269,375),(348,375)],[(153,320),(194,322),(221,330),(268,356)],[(309,708),(301,611),(271,529)],[(557,583),(569,589)],[(434,584),(396,592),(339,604)],[(422,662),(452,669)],[(554,565),(588,570)],[(321,469),(354,472),(376,481)],[(581,473),(594,500)],[(643,374),(789,375)],[(645,474),(783,473)],[(664,546),(719,546)],[(821,607),(837,609)],[(545,751),(545,811),(621,812),(705,804)],[(313,775),(389,775)],[(310,844),(480,844)],[(737,295),(748,372)],[(176,678),(251,668),(294,668)],[(187,578),(246,578),(246,660)],[(997,310),(1003,487),(1060,485)],[(1003,417),(1058,386),(1014,363),(1003,485)],[(1034,515),(1053,552),(1025,599)],[(561,691),(562,751)],[(342,86),(437,86)],[(488,70),(487,49)],[(210,176),(338,176)],[(201,171),(338,171)],[(265,185),(264,165)]]:
 road(P,3.2,1,1)
m.finish('校内路网  /  主路、巷道、园径',street)
# campuses squares
m=M()
def plaza(P,ma=walk,z=.035):
 m.poly(P,z,ma);zone(P)
def pl(x,y,w,h,ma=walk,z=.035,t=0):plaza(rect(x,y,w,h,t),ma,z)
plaza([(430,993),(438,979),(463,971),(506,971),(534,990),(537,1028),(471,1004),(429,995)],ash,-.006)
plaza([(518,934),(664,934),(664,1040),(611,1040),(518,1010)],walk,.02)
plaza([(300,908),(470,914),(453,982),(300,954)],walk,.018)
plaza([(683,929),(791,930),(761,1013),(660,1027)],walk,.021)
plaza([(408,505),(552,505),(555,533),(437,535),(418,550)],walk,.119)
# load balancer for lawn
P=smooth([(425,534),(550,533),(547,575),(529,599),(503,612),(478,612),(449,600),(433,573)],3)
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
m.poly(ellipse(610,515,17.5),.191,ash);m.line(ellipse(610,515,16.8),.54,.207,pale,True)
pl(1008,404,49,187,walk,.026)
pl(709,369,141,31,walk,.039)
pl(559,844,92,49,walk,.04)
pl(676,857,110,93,walk,.044)
pl(617,746,84,94,tile,.039)
pl(265,712,67,57)
pl(700,680,36,65)

# Bridge aprons above embankment
for xx,yy,tw,th in [(483,656,18.73,72),(266,431,9.29,53),(610,515,47,11.1)]:m.box(xx,yy,.043,tw,th,.131,ash)
for nn in ('间断中线','中心虚线','横道标线','车道短线','地面导向箭头'):
 if bpy.data.objects.get(nn):get(nn).location.z+=.091
m.finish('步行广场  /  馆前草坪、南岸弧形广场与北门',street)
for name,x,y,w,h,t in [('北门中轴桥',483,656,24,64,0),('东侧跨河桥',266,431,12,52,0),('环湖西桥',610,515,15,49,pi/2)]:
 m=M()
 def point(u,v):return (x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t))
 m.box(x,y,.051,w,h,.115,ash,t)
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
 ('沿街综合楼',704,994,73,19,5,0),('北门西侧 · 临街楼',587,1022,56,12,3,1,3,7)])
series('B   东北宿舍与生活区',[
 ('东侧围合宿舍 · 南',247,775,96,15,6,1),('东侧围合宿舍 · 中',251,819,86,14,6,1),('东侧围合宿舍 · 北',247,859,96,15,6,1),
 ('内廊 · 东',202,817,10,72,5,1),('内廊 · 西南',286,797,9,29,4,1),('内廊 · 西北',286,839,9,27,4,1),
 ('东苑餐厅',242,713,42,46,3,0),('餐厅配楼',211,712,20,25,3,6),('河畔楼',177,619,15,69,4,5,3),
 ('河畔楼 · 西翼',214,625,12,54,3,5,3),('河畔楼 · 连楼',197,652,35,10,3,5,3),
 ('主路东侧 · 平屋面',426,768,52,11,4,6,3),('主路东侧 · 平屋面北翼',426,789,49,10,4,6,0)])
for k,(x,y,w) in enumerate([(354,791,55),(355,825,54),(354,859,54),(432,825,56)]):
 block('锯齿宿舍 '+str(k+1),x,y,w,12,6,2)
 for i in (-1,0,1):block('宿舍突出间',x+i*w*.336,y+8,w*.226,5,6,1)
series('C   报告厅东侧与河畔教学组团',[
 ('东河 · 场馆',201,492,84,29,3,0),('东河 · 院落南',200,530,82,12,4,4,3),('东河 · 院落北',198,555,73,12,4,4,3),
 ('东河 · 短翼',236,542,11,27,4,4,3),('东河 · 回廊',165,542,9,17,3,4),
 ('报告厅东 · 主楼',335,525,57,19,5,6),('报告厅东 · 塔楼',296,527,19,28,5,2,3),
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
 ('西北生活区 · 餐厅',689.5,671,42,34,3,1,2),('折角宿舍 · 南',894,657,113,16,6,2),('折角宿舍 · 中',875,704,78,15,6,2),
 ('折角宿舍 · 北',859,746,45,14,6,2),('折角宿舍 · 西廊',909,681,10,35,5,1),('折角宿舍 · 东廊',841,703,10,86,5,1),('折角宿舍 · 连楼',876,724,11,30,5,1),
 ('西门前厅组团',868,604,48,42,3,4,3),('西门前厅附楼',914,605,34,39,3,0),('路口小楼',958,602,26,38,2,2),
 ('红瓦组团 · 南',598,712,42,20,3,5,1,-4),('红瓦组团 · 西',646,733,15,30,3,5,1,-3),('红瓦组团 · 北',616,796,74,12,2,5,1,-3),
 ('红瓦组团 · 中',598,767,39,12,2,5,1,-5),('红瓦组团 · 东',566,776,9,44,2,5,3),('西北附属院',629,708,15,16,2,2,2),
 ('湖西教学 · 南',692,439,41,26,4,6,3),('湖西教学 · 中',750,439,48,25,4,6),('湖西教学 · 北',729,490,97,16,4,6),
 ('湖西 · 院落南',756,411,45,11,4,2),('湖西 · 院落西',774,426,10,20,4,2)])
for i in range(3):block('池北宿舍 '+str(i+1),688+i*54,616+i*2,44,16,5,2)
# rotated west campus
series('F   西门斜向实训区',[])
def west(n,u,v,w,h,f,st=4,rt=0):
 t=radians(43);block(n,1163+u*cos(t)-v*sin(t),337+u*sin(t)+v*cos(t),w,h,f,st,rt,43)
west('实训区 · 南向长楼',66,18,122,35,4)
west('实训区 · 中间楼',54,91,82,31,4)
west('实训区 · 西侧连廊',110,69,21,83,4)
west('实训区 · 东翼',23,69,17,64,3,0)
west('实训区 · 门楼',69,131,88,21,4,0)
west('实训区 · 北组团',96,163,78,24,4,0)
west('实训区 · 西翼',131,126,13,75,4)
west('实训区 · 东侧连楼',28,122,24,43,3,6)
apr.finish('建筑散水和出入口硬铺地',street)
for x,y,w,h in [(483,986,68,18),(566,950,59,26),(269,222,127,58),(405,309,92,57),(490,478,118,47),(492,466,81,29),(415,495,27,25),(565,495,28,24),(409,531,41,44),(489,526,102,22),(483,841,41,291)]:
 mask(x,y,w,h)
print('BUILDINGS',ndx,flush=True)

track=mat('聚氨酯跑道',(.505,.079,.051),.88,0,(1.4,.1,.026))
track2=mat('跑道缓冲区',(.37,.069,.052))
court=mat('球场 / 灰蓝',(.068,.251,.371))
court2=mat('球场 / 青绿',(.03,.242,.19))
court3=mat('球场 / 橘红',(.508,.217,.118))
field=[mat('人工草坪 '+str(i),v,.88,0,(2,.14,.06)) for i,v in enumerate([(.054,.262,.093),(.069,.314,.124)])]
gold=mat('标识黄',(.99,.56,.082))
for k,(x,y,title) in enumerate([(614,171,'南苑田径场'),(908,383,'西侧田径场')]):
 xorig=x
 m=M();mask(x+4,y,114,197)
 def trackpath(r):
  return [(x+r*cos(a),y+sg*46+r*sin(a)) for sg in (1,-1) for a in [i*pi/74+(pi if sg==-1 else 0) for i in range(75)]]
 def mark(p,w=.185,loop=False):m.line(p,w,.203,white,loop)
 m.box(x,y,-.028,100.1,164,.11,track2)
 m.poly(trackpath(50.6),.10,track,.04);m.poly(trackpath(39.6),.114,track2)
 for j in range(9):mark(trackpath(39.6+j*1.315),.138,True)
 for sgn in (-1,1):
  for i in range(8):
   a=sgn*(i*.078)
   l=39.6+1.315*i
   mark([(x+sgn*r*cos(a),y-46-r*sin(a)) for r in (l,l+1.315)])
  mark([(x+sgn*39.6,y+44),(x+sgn*50.1,y+44)])
  for j in range(4):
   m.box(x+sgn*(42+j*2.12),y+60,.125,.24,23,.02,white)
 m.box(x,y,.119,72.8,114,.015,field[0])
 for i in range(7):m.box(x,y-57+114/14*(2*i+.5),.135,72.8,114/14,.009,field[1])
 mark(rect(x,y,70,110),.17,True);mark([(x-35,y),(x+35,y)])
 mark(ellipse(x,y,9.85),.17,True)
 for sg in [-1,1]:
  for w,d in [(44,18),(20,6)]:
   mark([(x-w/2,y+55*sg),(x-w/2,y+(55-d)*sg),(x+w/2,y+(55-d)*sg),(x+w/2,y+55*sg)])
  mark([(x+9.7*sin(a),y+sg*(43-9.7*cos(a))) for a in [i*.045 for i in range(-20,21)]])
  m.poly(ellipse(x,y+43*sg,.28),.213,white)
  for dx in (-4,4):m.box(x+dx,y+55*sg,.14,.16,.16,2.65,white)
  m.box(x,y+55*sg,2.73,8.2,.16,.16,white)
  m.box(x,y+56*sg,.16,8.2,.18,.15,white)
  for j in range(20):m.box(x-4+j*.419,y+56*sg,.16,.029,.028,2.46,pale)
 for i in range(7):
  m.box(x+51.1+i*.82,y,.06,.83,118,.47*i+.37,walk)
  for j in [-1,0,1]:m.box(x+51.1+i*.82,y+j*38,.47*i+.427,.61,35,.21,[court,court2,blue][j],0)
 for sx in [-1,1]:
  for sy in [-1,1]:
   u=x+sx*45;v=y+sy*81
   m.box(u,v,.06,.51,.51,18,alu);m.box(u,v,17.2,4.2,.44,1.89,iron)
   for i in range(5):
    for j in range(2):m.box(u+(.77*i-1.54),v-sy*.26,17.37+j*.82,.65,.26,.66,pale)
 m.finish(title+'  /  八道环形跑道和球门',sport,xyz(x,y))
def courts(name,x,y,n,h,a,b,ten=False):
 m=M();mask(x,y,n*a,h*b)
 m.box(x,y,.012,n*a,h*b,.065,court2 if not ten else court)
 for i in range(n):
  for j in range(h):
   u=x+a*(i-(n-1)/2);v=y+b*(j-(h-1)/2)
   l=a*.403;r=b*.418
   def line(p,cl=False):m.line(p,.132,.118,white,cl)
   m.box(u,v,.076,l*2,r*2,.018,(track2 if ten else court))
   line(rect(u,v,l*2,r*2),True);line([(u-l,v),(u+l,v)])
   if ten:
    line(rect(u,v,1.51*l,r*2),True);line(rect(u,v,1.51*l,r),True)
    line([(u,v-r/2),(u,v+r/2)])
    m.box(u,v,.1,l*2,.08,.9,iron);m.box(u,v,1,l*2,.08,.08,white)
   else:
    line(ellipse(u,v,1.9,n=32),True)
    for sg in (-1,1):
     c=v+sg*r
     m.box(u,c-sg*3,.096,5.2,6,.013,court3)
     line(rect(u,c-sg*3,5.2,6),True);line(ellipse(u,c-sg*6,1.89,n=32),True)
     line([(u+6.85*cos(i*pi/32),c-sg*(1.46+6.85*sin(i*pi/32))) for i in range(33)])
     m.box(u,c+sg*.95,.08,.23,.27,3.27,iron);m.box(u,c,3.2,.22,2.12,.2,iron)
     m.box(u,c-sg*1.05,3,2,.12,1.22,pale)
     m.line(ellipse(u,c-sg*1.43,.32,n=12),.079,3.15,track,True,3.04)
 p=rect(x,y,n*a,h*b)
 for z in [1.6,3.7]:m.line(p,.084,z,iron,True,z-.09)
 for u,v,_ in step(p+p[:1],4):m.box(u,v,.06,.122,.122,3.8,iron)
 m.finish(name,sport,xyz(x,y))
courts('南苑室外球场',491,168,4,4,20,35)
courts('西侧室外球场',815,439,3,4,19,32)
courts('西侧网球场',817,337,3,2,18,37,True)
courts('东苑球场',247,926,4,2,20,28)
# Parking areas and representative vehicles
cars=[mat('车漆 '+str(i),v,.29,.32) for i,v in enumerate([(.73,.71,.63),(.072,.104,.15),(.28,.305,.332),(.4,.041,.021),(.11,.194,.261)])]
q=M()
for x,y,num,rows,t in [(478,289,13,3,0),(556,844,19,2,0),(676,857,21,5,0),(705,368,30,2,.06),(1007,403,49,3,pi/2),(270,713,7,2,pi/2),(626,965,9,2,pi/2)]:
 for j in range(rows):
  for i in range(num):
   u=(i-num/2)*3.03;v=(j-rows/2+.5)*14.4
   def a(b,c):return (x+b*cos(t)-c*sin(t),y+b*sin(t)+c*cos(t))
   q.box(*a(u,v),.09,.1,5.7,.023,white,t)
   if R.random()<.64:
    l=a(u+1.49,v);q.box(*l,.23,2.04,4.56,.74,R.choice(cars),t);q.box(*l,.97,1.84,2.87,.52,glass[0],t);q.box(*l,1.491,1.76,2.6,.07,R.choice(cars[:3]),t)
q.finish('停车位和车辆  /  数量示意',street)

# Approximate gym lake-side elevation, separate and parented to the hall
m=M()
for zz in [3.01,7.19,11.33,15.47,19.61]:
 m.box(405,331.9,zz-.42,73.4,.86,.38,pale)
 if zz<19:
  for i in range(36):
   x=370+2*i
   m.box(x,331.67,zz+.1,1.96,.371,2.83,glass[R.randrange(4)])
   m.box(x+.974,332,zz+.1,.1,.21,2.87,alu)
   m.box(x,332,zz+2.24,1.96,.16,.09,alu)
for i in range(10):
 m.box(369+8*i,332.15,.19,.63,1.08,21.2,edge)
for i in [-1,1]:
 m.box(405+i*24,332.3,.15,5.12,1.43,20.87,walls[1])
 for j in range(4):m.box(405+i*24,333.09,4+j*4.15,3.46,.29,1,glass[1])
m.box(405,331.39,.23,74,.44,2.66,edge)
m.box(405,332.2,.23,11,.45,3.22,glass[0]);m.box(405,333,3.65,15,3.24,.24,pale)
for i in range(28):m.box(365.1+i*2.95,309,23.62,.084,57.7,.13,alu)
for i in range(2):m.box(405,294+i*30,23.66,84,.21,.11,pale)
m.box(405,337.3,.01,83,3.2,.13,walk)
u=m.finish('体育馆  /  临湖面和屋顶折边 · 推估，可隐藏',bpy.data.collections['01 | 体育馆主体'],xyz(405,309))
ob=get('01 | 体育馆主体 | 校园定位（可整体调整）');u.parent=ob;u.matrix_parent_inverse=ob.matrix_world.inverted()
# planters, bollards and entrance courtyard
m=M()
plinth=mat('景观石 / 赭色',(.39,.148,.05))
brass=mat('广场雕塑 / 铜',(.679,.34,.071),.27,.65)
def planter(x,y,w,d,t,ang=0):
 m.box(x,y,.07,w,d,.37,edge,ang);m.box(x,y,.43,w-.57,d-.55,.46,t,ang)
for i in [-1,1]:
 for j in [0,1]:
  planter(269+i*(44-j*16),273+j*25,17,5,meadow,i*(.93-j*.34))
for x1,y1 in [(532,992),(644,980),(539,966),(515,1001),(638,1015)]:
 planter(x1,y1,23,7,grass)
m.poly(ellipse(269,310,3.1),1.55,plinth,.13)
for k in range(2):
 p=[]
 for i in range(19):
  f=i/18;ang=f*2.53+k*pi
  p.append(xyz(269+cos(ang)*(2.5-2.3*f),310+sin(ang)*1.23,1.55+6*f))
  p.append(xyz(269+cos(ang+.94)*(2-1.93*f),310+sin(ang+.94)*1.21,1.55+6*f))
 m.add(p,[(i,i+1,i+3,i+2) for i in range(0,36,2)],brass)
for X0,Y0,dx,dy in [(571,978,0,1),(424,958,1,0),(402,555,1,0),(336,277,0,1)]:
 for j in range(15):
  x=X0+dx*(j-7)*2.8;y=Y0+dy*(j-7)*2.8
  m.box(x,y,.09,.25,.25,.91,iron);m.box(x,y,.87,.26,.26,.09,white)
for x in [425,556]:
 for j in range(5):
  m.box(x,535+j*6,.12,.22,.22,.64,iron);m.box(x,535+j*6,.76,.23,.23,.18,white)
m.finish('北门与广场 · 种植池、矮灯与雕塑示意',street)

import numpy as np
# local exclusion grid, one satellite pixel per cell
H,W=1230,1460
def raster(img,P,val):
 y0=max(0,int(min(y for x,y in P)));y1=min(H,int(max(y for x,y in P))+1)
 for row in range(y0,y1):
  yy=row+.5
  inter=sorted(x+(yy-y)*(u-x)/(v-y) for (x,y),(u,v) in zip(P,P[1:]+P[:1]) if (v>yy)!=(y>yy))
  for aa,bb in zip(inter[::2],inter[1::2]):img[row,max(0,round(aa)):max(0,round(bb))]=val
img=np.zeros((H,W),np.uint8);raster(img,boundary,1)
for P in ponds+void:raster(img,P,0)
for P,w in roads:
 for (x,y),(u,v) in zip(P,P[1:]):
  raster(img,rect((x+u)/2,(y+v)/2,hypot(x-u,y-v)+1,w+3,atan2(v-y,u-x)),0)
# Exclude traffic and natural openings
for P in [rect(411,522,44,53),rect(493,488,124,38),rect(477,598,78,28),rect(269,310,20,33),rect(483,850,34,315),rect(487,624,30,57),rect(1164,436,152,204,radians(43)),rect(1090,560,36,34),rect(269,338,23,47),rect(391,646,23,28),rect(496,517,155,34),rect(470,693,20,20),rect(394,541,29,36),rect(580,988,53,58)]:
 raster(img,P,0)
frees=[img]
for k in range(6):
 a1=frees[-1]
 frees.append(np.minimum.reduce([a1]+[np.roll(a1,k,axis=j) for j in (0,1) for k in (1,-1)]))
# Clustered tree meshes / shared data
bark=mat('树干 / 深褐',(.109,.067,.038))
leaves=[[mat('树冠 %d · %d'%(j,i),tuple(k*v for v in col),.82,0,(2.3,.42,.19)) for i,k in enumerate([.53,.71,.94,1.17])] for j,col in enumerate([(.062,.149,.032),(.078,.16,.026),(.041,.129,.053),(.11,.207,.038),(.047,.162,.072),(.141,.239,.041),(.249,.117,.027)])]
def treeprototype(j):
 m=M();rng=random.Random(399+j)
 cl=leaves[j%7]
 def ball(x,y,z,a,b,h,n,k):
  vs=[];fs=[]
  for l in range(5):
   u=pi*(l+.16)/4.32
   for i in range(n):
    w=tau*(i+.24*(l%2))/n
    t=sin(u)*rng.uniform(.81,1.19)
    vs.append((x+a*t*cos(w),y+b*t*sin(w),z+h*cos(u)*rng.uniform(.88,1.12)))
    if l:
     r=(l-1)*n+i;o=(l-1)*n+(i+1)%n
     fs.append((r,r+n,o+n,o))
  fs += [tuple(range(n)),tuple(reversed(range(4*n,5*n)))]
  m.add(vs,fs,cl[k])
 m.poly(ellipse(X,Y,.23,n=7),6.4,bark,-.13)
 for h in range(9):
  w=h*2.39;r=rng.uniform(1,2.6);z=rng.uniform(4.6,7.8)
  x=r*cos(w);y=r*sin(w)
  m.line([(X,Y),(X+x/.92,Y-y/.92)],.23,5.17,bark,False,4.83)
  ball(x,y,z,1.92,1.88,2.17,9,rng.randrange(0,3))
  for i in range(7):
   w=i*2.39;r=rng.uniform(.65,1.89)
   ball(x+r*cos(w),y+r*sin(w),z+rng.uniform(-.45,1.59),1.04,1.11,1.29,6,rng.choice([1,2,2,3]))
 ball(0,0,8.58,2.1,2.3,2.05,10,2)
 return m.finish('乔木 · 母株 %02d'%j,None,local=True)
variants=[treeprototype(j) for j in range(14)]
def tree(c,x,y,scale,idx=None):
 i=R.choice([0,0,1,2,2,3,4,4,5,7,7,8,9,10,11,11,12,13]) if idx is None else idx
 near=(370<x<585 and 433<y<690) or (395<x<547 and 953<y<1008) or (345<x<554 and 326<y<452)
 if near:
  mesh=bpy.data.meshes.get('枝叶原型 '+R.choice(['7349','9482'])) or variants[i]
  scale*=1.12
 else:mesh=variants[i]
 o=obj('绿化 · 乔木',mesh,c);o.location=xyz(x,y,-.056)
 o.scale=(scale,scale*R.uniform(.88,1.06),scale*R.uniform(.86,1.27));o.rotation_euler.z=R.random()*tau
can=C('A   林荫道与岸边行道树',green)
patch=C('B   院落与成片绿化',green)
occupied=set()
def plant(c,x,y,f):
 if not(0<=x<W-1 and 0<=y<H-1):return
 ix=int(x);iy=int(y)
 if not frees[2][iy,ix] or (213<x<325 and 239<y<311) or (957<x<973 and 304<y<468) or (665<x<683 and 110<y<232):return
 key=(int(x//5),int(y//5))
 if key in occupied:return
 if frees[4][iy,ix]==0:f*=.64
 occupied.add(key);tree(c,x,y,f)
for p,w in roads:
 if w>16 or 3.4>w:continue
 for sg in [-1,1]:
  for x,y,t in step(off(p,(w/2+5.29)*sg),9.32):
   if R.random()<.91:plant(can,x,y,R.uniform(.78,1.26))
for P in ponds:
 for x,y,t in step(P+P[:1],6.4):
  for d in [-5.2,5.2]:
   if R.random()<.72:plant(can,x+d*sin(t),y-d*cos(t),R.uniform(.74,1.23))
for y in range(20,1080,7):
 for x in range(95,1245,7):
  f=.56+.17*sin(x*.039)*cos(y*.066)+.15*cos(y*.089-x*.021)
  if R.random()<f:plant(patch,x+R.uniform(-3,3),y+R.uniform(-3,3),R.uniform(.63,1.32))
for x,y in [(568,518),(574,526),(449,639),(436,638),(540,615),(452,604),(459,625),(518,621),(229,272),(314,272),(334,275),(360,276),(606,450),(291,356)]:
 if 440<x<545 and 530<y<620:continue
 tree(can,x,y,R.uniform(.79,1.18))
# context in adjacent plots. Boundary kept separate in outliner.
ctx=C('背景街区  /  简化体量',sur)
m=M()
bgwall=mat('远景 / 白灰',(.421,.429,.408))
bgwall2=mat('远景 / 米灰',(.411,.376,.329))
bgwin=mat('远景 / 低饱和窗带',(.179,.212,.227))
bgroof=mat('远景 / 暗红瓦',(.234,.11,.077))
bgmat=mat('远景 / 浅灰硬地',(.248,.268,.252))
def city(x,y,w,d,h,t=0):
 if 0<x<143 or (abs(y-462)<96 and x<130) or (y>982 and x<256) or (667<x<712 and y<0) or (y<0 and y>-42 and x<965) or (x>1160 and y>310 and y<443):return
 t=radians(t)
 m.box(x,y,-.46,w+6,d+6,.12,bgmat,t)
 wall=R.choice([bgwall,bgwall2,walls[1]])
 m.box(x,y,-.44,w,d,h,wall,t)
 for j in range(1,max(2,int(h/3.3))):
  m.box(x,y,j*3.3-1,w+.1,d+.1,1.34,bgwin,t)
  m.box(x,y,j*3.3+.3,w+.35,d+.35,.19,wall,t)
 m.box(x,y,h-.5,w+.73,d+.73,.38,R.choice([roof[1],roof[2],roof[3],bgroof]),t)
 for v1 in range(-int(w/2)+3,int(w/2),7):
  m.box(x+cos(t)*v1,y+sin(t)*v1,-.4,.83,d+.4,h,wall,t)
 m.box(x,y,h-.12,w*.15,d*.46,1.71,wall,t)
 if (-125<x<1490 and -273<y<1200):
  for k in range(int(w/9)):
   u=k*9-w*.44;v=d*.54+R.uniform(2.1,6)
   a1=x+u*cos(t)-v*sin(t);b1=y+u*sin(t)+v*cos(t)
   if (0<a1<140 and b1>0) or (230<x<720 and 990<b1<1082 and x<553):continue
   tree(ctx,a1,b1,R.uniform(.72,1.18))

for j in range(7):
 for i in range(6):
  x=737+i*69;y=14+j*31-i*3.4
  city(x,y,R.uniform(41,55),15,R.choice([9,12,16]) if i<4 else 14,-4)
for j in range(9):
 for i in range(5):city(1197+i*94+j*3,23+j*35,75,16,R.choice([17,22,29]),-3)
for j in range(5):
 for i in range(21):city(72+i*73,-67-j*62-i*4,57,19,R.choice([17,21,28,44]),-3)
for j in range(4):
 for i in range(9):city(1325-i*55+j*51,562+i*62+j*48,60,26,R.choice([14,19,24,26]),42)
for j in range(7):
 for i in range(16):city(-417+62*j,74+i*66,45,21,R.choice([17,22,31,46]))
for j in range(4):
 for i in range(7):city(258+i*71,1065+i*i*2.4+j*55,55,18,R.choice([18,23,33]),10)
m.finish('周边街坊 · 远景示意',ctx)
for p in [[(712,236),(840,214),(965,214),(1046,228),(1123,280)],[(1150,8),(1142,226),(1160,289)],[(217,1010),(386,1032),(539,1079),(696,1158)],[(154,7),(995,-52)],[(854,1031),(961,868),(1323,484)],[(715,1179),(979,1385)]]:
 for x,y,t in step(p,7.3):
  if 413<x<546 and y>990:continue
  tree(ctx,x,y,R.uniform(.83,1.26))
for x,y in [(523,987),(533,1000),(431,985),(425,988),(417,981),(516,974),(524,970),(538,993),(544,991),(613,987),(639,986),(647,975),(653,984),(639,1002),(450,978),(510,979),(531,979)]:
 tree(can,x,y,R.uniform(.81,1.44))
print('TREES',len(occupied),flush=True)

# fine relief for the outer streets. All within context collection.
m=M()
def verge(p,w):
 p=smooth(p,2,False)
 m.line(p,w+3.9,-.21,bgmat);m.line(p,w,-.186,ash)
 for side in [-1,1]:
  for x,y,r in step(off(p,side*(w/2+2.6)),9.7):
   if R.random()<.65 and not (0<x<126 and y<45 or 666<x<711 or x<141 and 915<y<986):tree(ctx,x,y,R.uniform(.8,1.21))
for u in [-400,-330,-276,-214,-152,-90,-27]:
 verge([(u-4,-143),(u-4,376)],6)
 verge([(u+7,540),(u+7,1240)],6)
for y in (107,230,360,548,703,903):verge([(-530,y),(0,y)],7.5)
for y in [-39,-98,-156,-226,-284,-352]:verge([(-95,y+13),(1705,y-101)],8)
for x in [703,771,841,910,979,1047,1118]:verge([(x,1),(x,218)],5)
for y in range(29,200,62):verge([(703,y+2),(1125,y-18)],4.8)
for k in range(4):verge([(1331+47*k,504+41*k),(770+47*k,1136+41*k)],9)
for y in [1041,1100,1155,1211]:verge([(246,y-3),(532,y+25),(727,y+94)],6.7)
m.finish('街坊道路  /  远景示意',ctx)

# Sky, cameras, and composition
sunData=bpy.data.lights.new('晴天 / 斜射太阳','SUN')
sun=obj('日光  /  暖白',sunData,cameraC)
sun.rotation_euler=Vector((.76,.65,-1.05)).to_track_quat('-Z','Y').to_euler()
sunData.energy=5.1;sunData.angle=radians(3.6);sunData.color=(1,.89,.755)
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
nt.links.new(r.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.63
s.render.engine='CYCLES'
s.cycles.samples=40;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.038
s.render.resolution_percentage=100;s.render.resolution_x=2400;s.render.resolution_y=1500
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
s.view_settings.exposure=-.28
cams=[]
def lens(n,eye,aim,mm,ortho=0):
 cam=bpy.data.cameras.new(n);o=obj(n,cam,cameraC);o.location=xyz(*eye)
 o.rotation_euler=(Vector(xyz(*aim))-o.location).to_track_quat('-Z','Y').to_euler()
 if ortho:cam.type='ORTHO';cam.ortho_scale=ortho*SC
 cam.clip_start=.15;cam.clip_end=8000;cam.lens=mm;cam.dof.use_dof=False;cam.sensor_fit='HORIZONTAL'
 cams.append(o);return o
lens('01   中吴校区  /  全景',(226,1880,1154),(615,551,0),36,1420)
lens('02   卫星图核对  /  北门在下 · 44比37',(660,555,1730),(660,555,0),38,1320)
lens('03   图书馆  /  飞越主轴',(317,851,178),(492,477,10),42)
lens('04   凌波湖  /  回望图书馆',(550,330,105),(477,470,14),27)
lens('05   南岸  /  59号楼与体育馆',(198,538,148),(340,279,10),34)
lens('06   西侧运动区',(735,678,152),(886,407,0),36)
lens('07   校门  /  中吴大道',(470,1054,5.8),(487,981,10.3),26)
lens('08   广场  /  图书馆',(483,651,6),(491,472,13),31)
lens('09   南苑  /  体育馆和田径场',(226,27,192),(476,223,0),34)
lens('10   总平面  /  上北下南',(660,555,1730),(660,555,0),38,1320).rotation_euler.z=pi
lens('11   北门  /  中轴线',(448,1690,1050),(585,528,0),34)
lens('12   凌波湖  /  空中视角',(145,766,305),(469,438,0),37)
lens('13   南苑  /  体育馆正门',(457,224,23),(404,301,11),30)
lens('14   林荫大道  /  校内',(482,856,4.6),(483,596,9),38)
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
 s.render.filepath=str(f/(name+'.png'))
 print('RENDER',k,name,flush=True)
 bpy.ops.render.render(write_still=True)
