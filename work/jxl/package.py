import base64,sys,shutil,re,io,json
from pathlib import Path
from PIL import Image, ImageOps
d=Path(__file__).resolve().parent
w=d.parent
o=w.parent/'outputs'
campus=Path(sys.argv[1])/'JUST image'
html=(d/'character.html').read_text(encoding='utf-8-sig')
runtime=(d/'runtime.js').read_text(encoding='utf-8-sig')
def enc(p):return base64.b64encode(p.read_bytes()).decode()
def stream(f,typ='image/jpeg'):return f'data:{typ};base64,'+enc(f)
def thumbnail(num):
 src=next(campus.glob(f'*/*_{num}_72.jpg'))
 with Image.open(src) as im:
  im=ImageOps.exif_transpose(im)
  im.thumbnail((1440,1080),Image.Resampling.LANCZOS)
  path=d/f'thumb{num}.jpg'
  im.convert('RGB').save(path,quality=89,optimize=True)
  print(src.parent.name,num,im.size)
 return stream(path)
values={'RUNTIME':runtime,'GLB':enc(o/'江小狸-互动角色.glb'),'HERO':stream(d/'clear.png','image/png'),'VIDEO':stream(d/'JiangXiaoLi.mp4','video/mp4'),'MAP':stream(w/'plan.jpg')}
for k,fn,num in [('GATE','gate.jpg',141),('LIB','Library.jpg',161),('HALL','building.jpg',229),('GYM','gym.jpg',236)]:
 values[k]=stream(w/fn)
 values['REAL_'+k]=thumbnail(num)
assert set(values)==set(re.findall('@@([A-Z_]+)@@',html))
html=html.replace("!viewer?'立绘预览'","!viewer?'动作短片'").replace('width:100%;height:100%;object-fit:contain;pointer-events:auto','position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:auto')
html=html.replace('font-size:clamp(37px,3.34vw,54px)','font-size:clamp(34px,3.05vw,44px)')
html=html.replace('if(key!==\'Walk\'){angle(0);dx=dy=0;locate()}',"if(key!=='Walk')angle(0);dx=dy=0;locate();")
html=html.replace('function info(){','function info(){').replace('const [name,,, ,image,desc]', 'const [name,,,,,desc]')
html=html.replace('if(moving){pause(false);arrive()}', 'if(moving){pause(false);arrive()}')
html=re.sub('@@([A-Z_]+)@@',lambda m:values[m[1]],html)
assert '@@' not in html
dest=o/'江小狸-互动与校园试走.html'
dest.write_text(html,encoding='utf8')
print('page size',dest.stat().st_size)
for n,script in enumerate(re.findall(r'<script>(.*?)</script>',html,re.S)):
 (d/f'bundle{n}.js').write_text(script,encoding='utf8')
for file,name in [('hero.png','形象渲染'),('clear.png','透明底'),('JiangXiaoLi.mp4','动作预览'),('wink.png','眨眼'),('wave.png','挥手')]:
 shutil.copyfile(d/file,o/('江小狸-'+name+Path(file).suffix))
print('Done')
