/* Jiang Xiao Li | self-contained WebGL 2 player for the supplied TRS-only GLB */
(function () {
  "use strict";
  function parse(source) {
    let bytes;
    if (source instanceof ArrayBuffer) bytes = new Uint8Array(source);
    else if (source instanceof Uint8Array) bytes = source;
    else {
      const raw = atob(source.slice(source.indexOf(",") + 1));
      bytes = new Uint8Array(raw.length);
      for (let i=0; i<raw.length; ++i) bytes[i]=raw.charCodeAt(i);
    }
    const dv=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
    const u32=i=>dv.getUint32(i,true);
    if (u32(0)!==0x46546c67 || u32(4)!==2 || u32(16)!==0x4e4f534a) throw Error("GLB 头部无效");
    const offset=20+u32(12);
    const g=JSON.parse(new TextDecoder().decode(bytes.subarray(20,offset)));
    if (u32(offset+4)!==0x004e4942) throw Error("GLB 缺少二进制数据");
    const cache=[];
    function read(i) {
      if (cache[i]) return cache[i];
      const a=g.accessors[i], v=g.bufferViews[a.bufferView];
      const Type=({5120:Int8Array,5121:Uint8Array,5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType];
      const size=({SCALAR:1,VEC2:2,VEC3:3,VEC4:4})[a.type];
      const start=bytes.byteOffset+offset+8+(v.byteOffset||0)+(a.byteOffset||0);
      const n=size*Type.BYTES_PER_ELEMENT;
      if (!v.byteStride || v.byteStride===n) return cache[i]=new Type(bytes.buffer,start,a.count*size);
      const flat=new Type(a.count*size);
      for(let k=0;k<a.count;k++) flat.set(new Type(bytes.buffer,start+k*v.byteStride,size),k*size);
      return cache[i]=flat;
    }
    const clips=new Map();
    for (const a of g.animations||[]) {
      let end=0;
      const tracks=a.channels.map(c=>{
        const s=a.samplers[c.sampler],times=read(s.input),values=read(s.output);
        end=Math.max(end,times[times.length-1]);
        return {times,values,path:c.target.path,node:c.target.node,step:s.interpolation==="STEP"};
      });
      clips.set(a.name,{end,tracks});
    }
    return {g,read,clips};
  }
  function sample(tr,t,o) {
    const {times,values,step}=tr;
    let lo=0,hi=times.length-1;
    while (lo<hi) {
      const mid=(lo+hi+1)>>1;
      if(times[mid]<=t) lo=mid; else hi=mid-1;
    }
    const n=o.length,id=lo*n;
    if(step || t<=times[lo] || lo+1===times.length) {
      for(let i=0;i<n;i++) o[i]=values[id+i];
      return;
    }
    const f=(t-times[lo])/(times[lo+1]-times[lo]);
    let a=1-f,b=f;
    if (n===4) {
      let d=0;
      for(let i=0;i<4;i++) d+=values[id+i]*values[id+n+i];
      const sign=d<0?-1:1;
      d=Math.abs(d);
      if(d<0.9995) {
        const w=Math.acos(d),inv=1/Math.sin(w);
        a=Math.sin(w*(1-f))*inv; b=Math.sin(w*f)*inv;
      }
      b*=sign;
    }
    for(let i=0;i<n;i++) o[i]=values[id+i]*a+values[id+n+i]*b;
    if(n===4) {
      const k=1/Math.hypot(o[0],o[1],o[2],o[3]);
      for(let i=0;i<4;i++) o[i]*=k;
    }
  }
  function trs(m,p,q,s) {
    const [x,y,z,w]=q;
    m[0]=(1-2*(y*y+z*z))*s[0]; m[1]=2*(x*y+w*z)*s[0]; m[2]=2*(x*z-w*y)*s[0]; m[3]=0;
    m[4]=2*(x*y-w*z)*s[1]; m[5]=(1-2*(x*x+z*z))*s[1]; m[6]=2*(y*z+w*x)*s[1]; m[7]=0;
    m[8]=2*(x*z+w*y)*s[2]; m[9]=2*(y*z-w*x)*s[2]; m[10]=(1-2*(x*x+y*y))*s[2]; m[11]=0;
    m[12]=p[0]; m[13]=p[1]; m[14]=p[2]; m[15]=1;
    return m;
  }
  function mul(dst,l,r) {
    for(let j=0;j<16;j+=4) {
      const x=r[j],y=r[j+1],z=r[j+2],w=r[j+3];
      for(let i=0;i<4;i++) dst[i+j]=l[i]*x+l[i+4]*y+l[i+8]*z+l[i+12]*w;
    }
  }
  function projection(x,y,z,px,py,pz,cy) {
    return new Float32Array([
      x[0]*px, y[0]*py, -z[0]*pz, 0,
      x[1]*px, y[1]*py, -z[1]*pz, 0,
      x[2]*px, y[2]*py, -z[2]*pz, 0,
      -cy*x[1]*px,-cy*y[1]*py,cy*z[1]*pz,1
    ]);
  }
  const common="#version 300 es\nprecision highp float;\n";
  const vbody=common+`
    layout(location=0) in vec3 p;
    layout(location=1) in vec3 n;
    layout(location=2) in vec4 tint;
    uniform mat4 model,clip,lamp;
    out vec3 vn;
    out vec4 vc,shadow;
    void main(){
      vec4 pos=model*vec4(p,1.);
      gl_Position=clip*pos;
      vn=normalize(transpose(inverse(mat3(model)))*n);
      vc=tint;
      shadow=lamp*pos;
    }`;
  const fbody=common+`
    precision highp sampler2DShadow;
    in vec3 vn;
    in vec4 vc,shadow;
    uniform vec4 base;
    uniform vec3 eye,emission;
    uniform float rough,metal;
    uniform sampler2DShadow sm;
    out vec4 pixel;
    float keyVisibility(float nl) {
      vec3 s=shadow.xyz*.5+.5;
      s.z-=.0008+.0018*(1.-nl);
      if(any(lessThan(s,vec3(0.)))||any(greaterThan(s,vec3(1.))))return 1.;
      float v=0.;
      for(int i=0;i<12;i++) {
        float a=float(i)*2.39996;
        vec2 uv=vec2(sin(a),cos(a))*.00114*sqrt(.5+float(i));
        v+=texture(sm,vec3(s.xy+uv,s.z));
      }
      return v/12.;
    }
    float glint(vec3 n,vec3 l,float focus) {
      return pow(max(dot(n,normalize(l+eye)),0.),focus);
    }
    void main(){
      vec3 n=normalize(vn);
      if(dot(n,eye)<0.) n=-n;
      vec3 c=vc.rgb*base.rgb;
      vec3 l=normalize(vec3(-.51,.71,.62));
      vec3 f=normalize(vec3(.84,.19,.5));
      float nl=dot(n,l),vis=keyVisibility(max(nl,0.));
      float rim=pow(1.-max(0.,dot(n,eye)),2.);
      vec3 hemi=mix(vec3(.314,.267,.224),vec3(.598,.624,.66),n.y*.5+.5);
      vec3 key=vec3(1.14,1.005,.889)*max(0.,(nl+.12)/1.12)*vis;
      vec3 fill=vec3(.298,.353,.44)*max(0.,dot(n,f));
      vec3 back=vec3(1.03,.87,.64)*max(0.,dot(n,normalize(vec3(.57,.79,-.67))));
      vec3 light=hemi*(.80+.20*vis)+key+fill+back*.48;
      vec3 col=c*light*(1.-.53*metal);
      vec3 fres=mix(vec3(.039),c,metal);
      float expn=clamp(1.8/pow(max(.19,rough),3.4),5.,360.);
      col+=fres*(glint(n,l,expn)*vis*2.25+glint(n,f,.56*expn)*1.35)*pow(1.-rough,1.65);
      col+=(vec3(.103,.134,.16)+back*.35)*rim*(1.-rough*.49);
      col+=emission;
      col=max(col,vec3(0.));
      col=col*(vec3(1.)+.115*col)/(vec3(1.)+.365*col);
      col=mix(12.92*col,1.055*pow(col,vec3(1./2.4))-.055,step(.0031308,col));
      pixel=vec4(col,1.);
    }`;
  const vdepth=common+`
    layout(location=0) in vec3 p;
    uniform mat4 model,lamp;
    void main(){gl_Position=lamp*model*vec4(p,1.);}`;
  const fdepth=common+"void main(){}";
  const vfloor=common+`
    out vec2 coord;
    void main(){
      coord=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
      gl_Position=vec4(coord,.998,1.);
    }`;
  const ffloor=common+`
    in vec2 coord;
    uniform vec4 view;
    uniform vec3 contactA,contactB;
    out vec4 pixel;
    float blob(vec2 xy,vec2 wh){vec2 p=xy/wh;return exp(-dot(p,p));}
    float foot(vec3 f,vec2 xy,float axis) {
      float blur=1.+f.y*4.;
      return .38*blob(xy-vec2(f.x,-f.z*view.z),vec2(.146,.024+.103*abs(view.z))*blur)*exp(-7.*f.y);
    }
    void main(){
      vec2 q=coord/view.xy+vec2(0.,view.w);
      float a=.172*blob(q-vec2(.032,.004),vec2(.36,.05+.235*abs(view.z)));
      a+=foot(contactA,q,view.z)+foot(contactB,q,view.z);
      a*=smoothstep(-.20,.04,view.z);
      pixel=vec4(vec3(.10,.158,.203)*a,a);
    }`;
  function JXLViewer(canvas,source) {
    const {g,read,clips}=parse(source);
    const gl=canvas.getContext("webgl2",{alpha:true,antialias:true,premultipliedAlpha:true,preserveDrawingBuffer:false});
    if(!gl) throw Error("此浏览器无法启动 WebGL 2");
    const nodes=g.nodes.map(n=>({
      translation:(n.translation||[0,0,0]).slice(),rotation:(n.rotation||[0,0,0,1]).slice(),
      scale:(n.scale||[1,1,1]).slice(),local:new Float32Array(16),world:new Float32Array(16)
    }));
    const roots=g.scenes[g.scene||0].nodes,zero=[0,0,0],one=[1,1,1],identity=[0,0,0,1],rot=new Float32Array(16);
    const L=[-.51,.71,.62],d=Math.hypot(...L);for(let i=0;i<3;i++)L[i]/=d;
    const d2=Math.hypot(L[0],L[2]),lx=[L[2]/d2,0,-L[0]/d2];
    const lamp=projection(lx,[L[1]*lx[2],d2,-L[1]*lx[0]],L,1.07,1.07,.81,.7);
    let buf=[],all=[],body,depth,floor,tex,fb,meshes;
    function program(vs,fs,keys) {
      const p=gl.createProgram();
      for(const [t,code] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
        const sh=gl.createShader(t);
        gl.shaderSource(sh,code);gl.compileShader(sh);
        if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
        gl.attachShader(p,sh);gl.deleteShader(sh);
      }
      gl.linkProgram(p);
      if(!gl.getProgramParameter(p,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
      const item={p};all.push(()=>gl.deleteProgram(p));
      for(const key of keys.split(" "))item[key]=gl.getUniformLocation(p,key);
      return item;
    }
    function buffer(i,t) {
      if(!buf[i]){
        const b=buf[i]=gl.createBuffer();all.push(()=>gl.deleteBuffer(b));
        gl.bindBuffer(t,b);gl.bufferData(t,read(i),gl.STATIC_DRAW);
      }else gl.bindBuffer(t,buf[i]);
    }
    function setup() {
      buf=[];all=[];
      body=program(vbody,fbody,"model clip lamp eye base emission rough metal sm");
      depth=program(vdepth,fdepth,"model lamp");
      floor=program(vfloor,ffloor,"view contactA contactB");
      meshes=g.meshes.map(m=>m.primitives.map(pr=>{
        const vao=gl.createVertexArray();
        gl.bindVertexArray(vao);all.push(()=>gl.deleteVertexArray(vao));
        ["POSITION","NORMAL","COLOR_0"].forEach((key,j)=>{
          const i=pr.attributes[key]; if(i==null)return;
          const a=g.accessors[i];buffer(i,gl.ARRAY_BUFFER);
          gl.enableVertexAttribArray(j);gl.vertexAttribPointer(j,a.type==="VEC4"?4:3,a.componentType,!!a.normalized,0,0);
        });
        const idx=pr.indices,acc=g.accessors[idx??pr.attributes.POSITION];
        if(idx!=null)buffer(idx,gl.ELEMENT_ARRAY_BUFFER);
        gl.bindVertexArray(null);
        const ma=g.materials?.[pr.material]||{},pp=ma.pbrMetallicRoughness||{};
        return {vao,count:acc.count,type:idx==null?0:acc.componentType,base:pp.baseColorFactor||[1,1,1,1],
          rough:pp.roughnessFactor??.54,metal:pp.metallicFactor??0,emission:ma.emissiveFactor||zero};
      }));
      gl.vertexAttrib4f(2,1,1,1,1);
      tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
      gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,1024,1024);
      for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
        [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],
        [gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL]])gl.texParameteri(gl.TEXTURE_2D,k,v);
      fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex,0);
      gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
      if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error("阴影缓冲区不可用");
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      all.push(()=>{gl.deleteTexture(tex);gl.deleteFramebuffer(fb)});
    }
    let yaw=0,pitch=.075,zoom=1,speed=1,paused=false,dirty=true,stopped=false,
        clip=clips.get("Idle")||clips.values().next().value,repeat=true,after=null,ended=false,
        t=0,prev=0,raf=0;
    const queue=[],feet=[];
    function visit(i,parent) {
      const n=nodes[i],cfg=g.nodes[i];
      if(Math.max(...n.scale.map(Math.abs))<.0002)return;
      mul(n.world,parent,trs(n.local,n.translation,n.rotation,n.scale));
      if(cfg.mesh!=null)queue.push(i);
      if(/^foot[LR]$/i.test(cfg.name||""))feet.push([n.world[12],Math.max(0,n.world[13]-.078),n.world[14]]);
      for(const ch of cfg.children||[])visit(ch,n.world);
    }
    function draw(p,lit) {
      for(const i of queue) {
        gl.uniformMatrix4fv(p.model,false,nodes[i].world);
        for(const a of meshes[g.nodes[i].mesh]) {
          if(lit) {
            gl.uniform4fv(p.base,a.base);gl.uniform3fv(p.emission,a.emission);
            gl.uniform1f(p.rough,a.rough);gl.uniform1f(p.metal,a.metal);
          }
          gl.bindVertexArray(a.vao);
          if(a.type)gl.drawElements(gl.TRIANGLES,a.count,a.type,0);else gl.drawArrays(gl.TRIANGLES,0,a.count);
        }
      }
      gl.bindVertexArray(null);
    }
    function render() {
      if (clip)for(const ch of clip.tracks)sample(ch,t,nodes[ch.node][ch.path]);
      trs(rot,zero,[0,Math.sin(.5*yaw),0,Math.cos(.5*yaw)],one);
      queue.length=feet.length=0;
      for(const i of roots)visit(i,rot);
      const w=canvas.width,h=canvas.height,a=w/h,py=zoom*Math.min(1.255,1.57*a),px=py/a;
      const co=Math.cos(pitch),si=Math.sin(pitch);
      const eye=[0,si,co],cy=.675;
      const clipM=projection([1,0,0],[0,co,-si],eye,px,py,.65,cy);
      gl.bindTexture(gl.TEXTURE_2D,null);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,1024,1024);
      gl.enable(gl.DEPTH_TEST);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(depth.p);
      gl.uniformMatrix4fv(depth.lamp,false,lamp);draw(depth,false);
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,w,h);
      gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      gl.disable(gl.DEPTH_TEST);gl.useProgram(floor.p);gl.uniform4f(floor.view,px,py,si,co*cy);
      gl.uniform3fv(floor.contactA,feet[0]||[-.16,0,0]);gl.uniform3fv(floor.contactB,feet[1]||[.16,0,0]);
      gl.drawArrays(gl.TRIANGLES,0,3);gl.enable(gl.DEPTH_TEST);
      gl.useProgram(body.p);gl.uniformMatrix4fv(body.clip,false,clipM);
      gl.uniformMatrix4fv(body.lamp,false,lamp);gl.uniform3fv(body.eye,eye);
      gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(body.sm,0);draw(body,true);
    }
    function tick(now) {
      if(stopped)return;
      raf=requestAnimationFrame(tick);
      const dt=prev?Math.min(.12,(now-prev)/1000):0;prev=now;
      const cw=canvas.clientWidth,ch=canvas.clientHeight;
      if(cw<1||ch<1||gl.isContextLost())return;
      const dpr=Math.min(window.devicePixelRatio||1,2.5,2360/Math.max(cw,ch));
      const w=Math.max(1,Math.round(cw*dpr)),h=Math.max(1,Math.round(ch*dpr));
      if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h;dirty=true}
      let done=null;
      if(clip&&!paused&&!ended&&speed>0) {
        t+=dt*speed;dirty=true;
        if(t>=clip.end) {
          if(repeat&&clip.end>0)t%=clip.end;
          else {ended=true;t=clip.end;done=after;after=null}
        }
      }
      if(dirty){render();dirty=false}
      if(done)done();
    }
    const lost=e=>e.preventDefault(),restored=()=>{setup();dirty=true};
    setup();
    canvas.addEventListener("webglcontextlost",lost);
    canvas.addEventListener("webglcontextrestored",restored);
    raf=requestAnimationFrame(tick);
    return {
      clips:Array.from(clips.keys()),
      play(name,loop=true,onEnd) {
        const next=clips.get(name);if(!next)return false;
        nodes.forEach((n,i)=>{
          n.translation=(g.nodes[i].translation||zero).slice();
          n.rotation=(g.nodes[i].rotation||identity).slice();
          n.scale=(g.nodes[i].scale||one).slice();
        });
        clip=next;repeat=loop;after=onEnd;t=0;prev=0;ended=false;paused=false;dirty=true;return true;
      },
      angle(y,p=pitch){yaw=y;pitch=p;dirty=true},
      zoom(f){zoom=Math.min(4,Math.max(.1,f));dirty=true},
      speed(f){speed=Math.max(0,f)},
      pause(b=true){paused=b;prev=0;dirty=true},
      dispose(){if(stopped)return;stopped=true;cancelAnimationFrame(raf);canvas.removeEventListener("webglcontextlost",lost);canvas.removeEventListener("webglcontextrestored",restored);all.forEach(f=>f());all=[];buf=[];meshes=[]}
    };
  }
  window.JXLViewer=JXLViewer;
})();
