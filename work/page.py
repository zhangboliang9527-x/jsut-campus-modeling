from pathlib import Path
import base64,sys,shutil
from PIL import Image
out=Path('outputs')
def embed(p):
 with Image.open(p) as im:
  print(p.name,im.size);im.verify()
 return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
def pic(n):return embed(Path('work',n+'.jpg'))
sat=embed(next(Path(sys.argv[1]).glob('JUST image/location/*171_72.jpg')))
gallery=[('main','01','全校鸟瞰'),('ax','03','图书馆与凌波湖'),('core','12','湖区与两处运动场'),('gate','07','中吴大道北门'),('avenue','14','林荫大道'),('library','08','图书馆正面'),('back','04','临湖幕墙'),('building','05','59 号楼与体育馆'),('gym','13','体育馆入口'),('sports','06','西侧运动场')]
shots=''.join(f'<button class="shot" data-name="{n}"><img src="{pic(k)}" alt="{n}" loading="lazy"><span><b>{i}</b>{n}</span></button>' for k,i,n in gallery)
template=Path('work/ui.html').read_text(encoding='utf8')
(out/'中吴校区-卫星对照与晴天图集.html').write_text(template.replace('@@SAT@@',sat).replace('@@PLAN@@',pic('plan')).replace('@@SHOTS@@',shots),encoding='utf8')
for src,dst in [('main','01-中吴校区全景'),('plan','02-全校俯视'),('ax','03-图书馆与凌波湖')]:
 shutil.copyfile(Path('work',src+'.jpg'),out/(dst+'.jpg'))

