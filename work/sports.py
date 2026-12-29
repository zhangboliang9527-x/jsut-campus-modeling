track=mat('聚氨酯跑道',(.505,.079,.051),.88,0,(1.4,.1,.026))
track2=mat('跑道缓冲区',(.37,.069,.052))
court=mat('球场 / 灰蓝',(.068,.251,.371))
court2=mat('球场 / 青绿',(.03,.242,.19))
court3=mat('球场 / 橘红',(.508,.217,.118))
field=[mat('人工草坪 '+str(i),v,.88,0,(2,.14,.06)) for i,v in enumerate([(.054,.262,.093),(.069,.314,.124)])]
gold=mat('标识黄',(.99,.56,.082))
for k,(x,y,title) in enumerate([(614,171,'南苑田径场'),(908,383,'西侧田径场')]):
 xorig=x
 m=M();mask(x,y,104,191)
 def trackpath(r):
  return [(x+r*cos(a),y+sg*46+r*sin(a)) for sg in (1,-1) for a in [i*pi/74+(pi if sg==-1 else 0) for i in range(75)]]
 def mark(p,w=.158,loop=False):m.line(p,w,.203,white,loop)
 m.box(x,y,-.028,100.1,164,.11,track2)
 m.poly(trackpath(50.6),.10,track,.04);m.poly(trackpath(39.6),.114,track2)
 for j in range(9):mark(trackpath(39.6+j*1.315),.109,True)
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
for x,y,num,rows,t in [(478,289,13,3,0),(556,844,19,2,0),(676,857,21,5,0),(705,368,30,2,.06),(1007,403,44,2,pi/2),(270,713,7,2,pi/2),(626,965,9,2,pi/2)]:
 for j in range(rows):
  for i in range(num):
   u=(i-num/2)*3.03;v=(j-rows/2+.5)*14.4
   def a(b,c):return (x+b*cos(t)-c*sin(t),y+b*sin(t)+c*cos(t))
   q.box(*a(u,v),.09,.1,5.7,.023,white,t)
   if R.random()<.64:
    l=a(u+1.49,v);q.box(*l,.23,2.04,4.56,.74,R.choice(cars),t);q.box(*l,.97,1.84,2.87,.52,glass[0],t);q.box(*l,1.491,1.76,2.6,.07,R.choice(cars[:3]),t)
q.finish('停车位和车辆  /  数量示意',street)
