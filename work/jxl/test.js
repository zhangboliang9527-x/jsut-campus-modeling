const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const app=fs.readFileSync(__dirname+'/bundle1.js','utf8'),base=fs.readFileSync(__dirname+'/bundle0.js','utf8');
const source=fs.readFileSync(__dirname+'/character.html','utf8');
let glcalls=0,unique=0,vert=0,shaders=[],records=[],matrices=new Set();
const gl=new Proxy({
  getShaderParameter(){return true},getProgramParameter(){return true},
  isContextLost(){return false},checkFramebufferStatus(){return gl.FRAMEBUFFER_COMPLETE},
  shaderSource(obj,src){shaders.push(src);assert.ok(src.startsWith('#version 300 es'))},
  getUniformLocation(p,key){return key},
  uniformMatrix4fv(key,tr,mat){assert(mat.every(Number.isFinite));matrices.add(mat.slice(0,4).join(','))},
  bufferData(t,arr){assert(arr.length>0);vert+=arr.length},
  drawElements(t,c){glcalls++;assert(c>0)},
  drawArrays(t,a,c){assert(c>0)}
},{get(obj,key){return obj[key]??=(key.toUpperCase()===key?++unique:(()=>({})))}})
function execute(ok){
 let listeners={},cb=[],now=0,els={},timings=[];
 function elem(id){
   const obj={id,children:[],classList:{toggle(k,v){this[k]=v},add(k){this[k]=true}},dataset:{},attrs:{},style:{},hidden:false,
    querySelector(){return elem()},clientWidth:721,clientHeight:520,firstElementChild:{nextElementSibling:{style:{}}},
    getBoundingClientRect(){return {left:0,top:0,width:80,height:80}},setPointerCapture(){},
    getContext(){return ok?gl:null},setAttribute(k,v){this.attrs[k]=v},removeAttribute(k){this[k]={}},
    append(b){this.children.push(b);if(b.id)els[b.id]=b},
    click(){this.onclick({target:this})},addEventListener(){},pause(){},play(){return Promise.resolve()},
    showModal(){this.open=true},close(){this.open=false}};
   if(id)els[id]=obj;
   return obj
 }
 for(let m of source.matchAll(/\sid="([a-zA-Z0-9_-]+)"/g)){elem(m[1])}
 const $=id=>els[id]||null, pins=()=>$('map').children.filter(x=>x.className==='pin');
 const document={body:elem('body'),createElement:()=>elem(),getElementById:$,querySelector:()=>elem(),querySelectorAll:k=>k==='[data-place]'?[...pins(),...$('places').children]:$('moves').children};
 const win={document,console:{warn(msg,e){if(ok)throw e}},TextDecoder,atob,Event,performance:{now(){return 0}},requestAnimationFrame(f){cb.push(f);return cb.length},cancelAnimationFrame(){},addEventListener(name,f){listeners[name]=f},dispatchEvent(){},scrollTo(){}};
 win.window=win;
 vm.createContext(win);vm.runInContext(base,win);vm.runInContext(app,win);
 const frames=(n)=>{for(let i=0;i<n;i++){now+=50;let q=cb;cb=[];for(const f of q)f(now)}};
 const click=id=>$(id).click(),status=()=>$('status').textContent;
 frames(6);assert.equal($('moves').children.length,6);assert.equal(pins().length,4);
 if(ok){
  assert($('hero').hidden);assert.equal(status(),'呼吸待机');
  assert(glcalls>15);assert.equal(shaders.length,6);
  for(const b of $('moves').children){b.click();frames(5);timings.push(status());frames(49);if(!['Idle','Walk'].includes(b.dataset.key))assert.equal(status(),'呼吸待机')}
  click('toggle');frames(2);const old=glcalls;frames(3);assert.equal(glcalls,old);click('toggle');
  click('closer');click('farther');click('reset');frames(2);
  listeners.keydown({code:'ArrowUp',preventDefault(){}});frames(7);assert.equal(status(),'自由行走');
  listeners.keyup({code:'ArrowUp'});frames(2);assert.equal(status(),'呼吸待机');
  $('stick').onpointerdown({pointerId:1,clientX:67,clientY:35});frames(3);assert.equal(status(),'自由行走');
  $('stick').onlostpointercapture();frames(4);assert.equal(status(),'呼吸待机');click('reset')
  $('space').onpointerdown({button:0,pointerId:5,clientX:100,clientY:200});
  $('space').onpointermove({pointerId:5,clientX:210,clientY:230});frames(4);$('space').onlostpointercapture();
  assert(matrices.size>100);console.log('PASS: action loop & single plays, keyboard, stick, drag, pause, reset, zoom',timings)
 }else{assert($('movie'));assert($('model').hidden);assert($('movie').src.startsWith('data:video/mp4;base64,'));assert.equal(status(),'动作短片')}
 click('tour');frames(2);assert.equal(status(),'已到达 北门');
 for(const [i,b] of pins().entries()){
   b.click();frames(204);assert.equal(status(),'已到达 '+b.textContent);assert.equal($('title').textContent,b.textContent);
   assert($('summary').textContent.length>10);assert(!$('trail').attrs.points.includes('NaN'));
   click('real');const old=$('placephoto').src;assert(old.length>20000);
   click('enlarge');assert($('bigview').open);click('compare');assert($('detail').src!==old);click('closeview');assert(!$('bigview').open)
 }
 click('go');frames(15);assert.equal(status(),'前往 北门');
 $('places').children[1].click();frames(2);click('go');assert.equal(status(),'已到达 图书馆');
 $('map').children.filter(b=>b.className==='hotspot')[2].click();frames(3);click('home');frames(2);
 assert.equal(status(),ok?'呼吸待机':'动作短片');
 console.log('PASS: navigation to four stops, photo views, dialog, reroute, return',ok?'WebGL simulated':'video fallback');
}
try{execute(true);execute(false);console.log({glcalls,vert,matrices:matrices.size});fs.writeFileSync(__dirname+'/shaders.json',JSON.stringify(shaders))}catch(e){console.error(e.message.slice(0,200),e.stack.split('\n').map(l=>l.slice(0,200)).join('\n'));process.exitCode=1}
