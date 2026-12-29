from PIL import Image,ImageDraw
from pathlib import Path
import sys
a=Image.open(next(Path(sys.argv[1]).glob('JUST image/location/*171_72.jpg')))
a.crop((0,300,1200,540)).save('work/scale.jpg',quality=97)
a=a.transpose(Image.Transpose.ROTATE_270)
a.crop((730,0,2050,220)).save('work/south.jpg',quality=97)
a=a.crop((730,45,2050,1155))
d=ImageDraw.Draw(a,'RGBA')
for x in range(0,1320,25):
 for y in range(0,1110,25):
  if x%100==0 and y%100==0:d.text((x+1,y+1),f'{x},{y}',fill=(255,255,120,255),font_size=11,stroke_width=1,stroke_fill=(0,0,0,200))
  d.line((x-3,y,x+3,y),fill=(255,255,235,150))
  d.line((x,y-3,x,y+3),fill=(255,255,235,150))
a.save('work/refgrid.jpg',quality=97)

