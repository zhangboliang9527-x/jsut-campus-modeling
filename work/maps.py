from PIL import Image,ImageDraw
import sys
from pathlib import Path
for f in (Path(sys.argv[1])/'JUST image').glob('*/*.jpg'):
 if f.parent.name!='location' and '135_72' not in f.name:continue
 no=int(f.stem.split('_')[-2])
 a=Image.open(f)
 if no!=135:
  a=a.transpose(Image.Transpose.ROTATE_270).crop((0,0,2350,1200))
  if no==171:a=a.crop((730,45,2050,1155))
  else:a=a.crop((60,45,2330,1155)).resize((1135,555))
 a.save(f'work/m{no}.jpg',quality=96)
