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
leaves=[[mat('树冠 %d · %d'%(j,i),tuple(k*v for v in col),.82,0,(2.3,.42,.19)) for i,k in enumerate([.61,.82,1.04,1.36])] for j,col in enumerate([(.089,.209,.039),(.108,.235,.031),(.041,.129,.053),(.155,.262,.034),(.047,.162,.072),(.206,.319,.046),(.36,.139,.036)])]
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
 o=obj('绿化 · 乔木',variants[i],c);o.location=xyz(x,y,-.056)
 o.scale=(scale,scale*R.uniform(.88,1.06),scale*R.uniform(.86,1.27));o.rotation_euler.z=R.random()*tau
can=C('A   林荫道与岸边行道树',green)
patch=C('B   院落与成片绿化',green)
occupied=set()
def plant(c,x,y,f):
 if not(0<=x<W-1 and 0<=y<H-1):return
 ix=int(x);iy=int(y)
 if not frees[2][iy,ix]:return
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
for x,y in [(442,489),(553,508),(432,508),(568,518),(574,526),(449,639),(436,638),(451,548),(540,615),(452,604),(459,625),(518,621),(229,272),(314,272),(334,275),(360,276),(606,450),(291,356)]:
 if 440<x<545 and 530<y<620:continue
 tree(can,x,y,R.uniform(.79,1.18))
# context in adjacent plots. Boundary kept separate in outliner.
ctx=C('背景街区  /  简化体量',sur)
m=M()
def city(x,y,w,d,h,t=0):
 if abs(y-500)<360 and x<100:return
 t=radians(t)
 m.box(x,y,-.44,w,d,h,R.choice([walls[0],walls[1],walls[2]]),t)
 for j in range(1,max(2,int(h/3.3))):
  m.box(x,y,j*3.3-1,w+.1,d+.1,1.34,glass[3],t)
  m.box(x,y,j*3.3+.3,w+.35,d+.35,.19,pale,t)
 m.box(x,y,h-.5,w+.73,d+.73,.38,R.choice([roof[2],slate,brick]),t)
for j in range(7):
 for i in range(6):
  x=737+i*69;y=15+j*31-i*3.4
  city(x,y,56,15,10 if i<4 else 14,-4)
for j in range(9):
 for i in range(5):city(1197+i*94+j*3,23+j*35,75,16,R.choice([17,22,29]),-3)
for j in range(5):
 for i in range(21):city(72+i*73,-67-j*62-i*4,57,19,R.choice([17,21,28,44]),-3)
for j in range(4):
 for i in range(9):city(1325-i*55+j*51,562+i*62+j*48,60,26,R.choice([14,19,24,26]),42)
for j in range(6):
 for i in range(12):city(-186+47*j,74+i*72,29,46,R.choice([20,32,42]))
for j in range(4):
 for i in range(7):city(258+i*71,1065+i*i*2.4+j*55,55,18,R.choice([18,23,33]),10)
m.finish('周边街坊 · 远景示意',ctx)
for p in [[(712,236),(840,214),(965,214),(1046,228),(1123,280)],[(1150,8),(1142,226),(1160,289)],[(207,1011),(387,1037),(532,1073),(697,1151)],[(154,7),(995,-52)],[(854,1031),(961,868),(1323,484)],[(715,1179),(979,1385)]]:
 for x,y,t in step(p,7.3):tree(ctx,x,y,R.uniform(.83,1.26))
print('TREES',len(occupied),flush=True)
