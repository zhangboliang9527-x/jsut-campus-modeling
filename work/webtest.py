import re
from pathlib import Path
src=next(Path('outputs').glob('*.html')).read_text(encoding='utf8')
assert src.count('data:image/jpeg;base64,')==12
assert not '@@' in src
js=re.search('<script>(.*?)</script>',src,re.S)[1]
Path('work/ui-test.js').write_text("""
const assert = require('node:assert')
const one=()=>({style:{setProperty(k,v){this[k]=v}},classList:{toggle(k,v){this[k]=v}},append(b){areas.push(b)},click(){this.onclick()},showModal(){this.open=true},close(){this.open=false},getBoundingClientRect(){return {width:800,left:50}}})
const populated={},areas=[],planes=[one(),one()],modes=[100,50,0].map(c=>({...one(),dataset:{cut:c}})), shots=Array.from({length:10},(_,i)=>({...one(),dataset:{name:'a'+i},firstChild:{src:'img'+i}}))
const document={getElementById:id=>populated[id]??=one(),createElement:one,querySelectorAll(k){return {'.plane':planes,'#areas button':areas,'.shot':shots,'[data-cut]':modes}[k]}}
"""+js+"""
assert.equal(areas.length,8)
for (const item of areas) {item.click();assert.equal(planes[0].style.transform,planes[1].style.transform);assert(!planes[0].style.transform.includes('NaN'))}
modes[2].click();assert.equal(pct.value,0);loc({clientX:650});assert.equal(pct.value,75);modes[0].click();assert.equal(pct.value,100)
shots[9].click();assert(dlg.open);$('next').click();assert.equal($('big').src,'img0');dlg.onkeydown({key:'ArrowLeft'});assert.equal($('big').src,'img9');$('closeBtn').click();assert(!dlg.open)
console.log('passed: 8 regions, image sync, sliding divider, modes, gallery navigation')
""",encoding='utf8')
