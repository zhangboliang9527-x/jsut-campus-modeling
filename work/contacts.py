from PIL import Image,ImageDraw,ImageOps
from pathlib import Path
import sys
a,b,c=map(Path,sys.argv[1:4])
def contact(files,name,n=4,w=340,h=214):
 files=list(files)
 im=Image.new('RGB',(w*n,(h+21)*((len(files)+n-1)//n)),'#293344')
 d=ImageDraw.Draw(im)
 lines=[]
 for i,f in enumerate(files):
  s=Image.open(f)
  s.draft('RGB',(w,h))
  s=ImageOps.exif_transpose(s)
  s.thumbnail((w-3,h))
  x,y=i%n*w,i//n*(h+21)
  im.paste(s,(x+(w-s.width)//2,y+(h-s.height)//2))
  title=f.stem.split('_')[-2] if '_' in f.stem else str(i)
  lines.append(title+' '+f.stem)
  d.text((x+3,y+h+2),title,fill='white',font_size=16)
 im.save('work/'+name+'.jpg',quality=88)
 if name=='models':print('\n'.join(lines),flush=True)
contact(sorted((c/'image').glob('*')),'ref',3,340,375)
contact(sorted(a.glob('*.png')),'models',5,308,178)
for folder in (b/'JUST image').iterdir():
 contact(sorted(folder.glob('*.jpg')),folder.name,4,320,250 if folder.name=='location' else 203)
