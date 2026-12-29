import json
import math
from PIL import Image,ImageDraw
from pathlib import Path
info=json.load(open('work/plan.json',encoding='utf-8'))
def layer():
 a=Image.new('I',(1460,1240));return a,ImageDraw.Draw(a)
water,wd=layer();roads,rd=layer();build,bd=layer()
for p in info['water']:wd.polygon(list(map(tuple,p)),1)
for i,(p,w) in enumerate(info['roads']):rd.line(list(map(tuple,p)),i+1,width=round(w))
for i,(n,p) in enumerate(info['foot']):
 f=set()
 for u,v in zip(p,p[1:]+p[:1]):
  for j in range(30):
   x,y=[round(a+(b-a)*j/30) for a,b in zip(u,v)]
   if water.getpixel((x,y)):f.add('water')
   if (j1:=roads.getpixel((x,y))):f.add('rd'+str(j1))
   if (b:=build.getpixel((x,y))):f.add('b'+str(b))
 if f:print(n,f)
 bd.polygon(list(map(tuple,p)),i+1)
for i,(p,w) in enumerate(info['roads']):
 if any(water.getpixel(tuple(map(round,q))) for q in p if 0<q[0]<1459 and 0<q[1]<1239):print('rd',i+1,'water',p[0],p[-1])


