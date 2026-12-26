/* WebGL por software (SwiftShader): compila los shaders de los efectos 312 y compara imágenes. No mide fotorrealismo ni fluidez en GPU. */
const assert=require('node:assert/strict'),http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
const dist=path.resolve(__dirname,'..','dist'),mime={'.js':'text/javascript','.html':'text/html','.css':'text/css'};
const page=`<!doctype html><html><head><base href="/"><style>body{margin:0}canvas{display:block}</style><script type="importmap">{"imports":{"three":"./vendor/three.module.js"}}</script></head><body><script type="module">
import * as T from 'three';
import {photographicRenderer130} from './photographic130.js?v=312';
import {applyMaterialFx312,fxStatus312,setFx312} from './visual-effects312.js?v=312';
import {setVisual105} from './visual-settings105.js?v=105';
const W=640,H=360,r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(W,H);document.body.append(r.domElement);photographicRenderer130(r);
const scene=new T.Scene();scene.background=new T.Color('#cbd9e4');scene.fog=new T.Fog(0xcbd9e4,60,500);
scene.add(new T.HemisphereLight(0xeff2ee,0x343b38,.9));const sun=new T.DirectionalLight(0xfff1df,1.75);sun.position.set(30,40,20);scene.add(sun,sun.target);
const second=new T.DirectionalLight(0xdde8ff,.6);second.position.set(-20,10,-10);scene.add(second);
const floor=new T.Mesh(new T.PlaneGeometry(400,400),new T.MeshStandardMaterial({color:'#8c9094',roughness:.9}));floor.rotation.x=-Math.PI/2;scene.add(floor);
function part(geo,kind,color){const mesh=new T.Mesh(geo,null),m=new T.MeshPhysicalMaterial({color,roughness:.5});m.userData.realism110=kind;mesh.material=m;applyMaterialFx312(mesh,m);return mesh;}
const orange=part(new T.BoxGeometry(2.4,2.4,6),'paint','#F28C28');orange.position.set(-3,1.2,-6);scene.add(orange);
const ball=part(new T.SphereGeometry(1.4,48,32),'skin','#d9a98f');ball.position.set(-3,1.4,2);scene.add(ball);
const lamp=new T.Mesh(new T.BoxGeometry(14,.2,.3),new T.MeshStandardMaterial({color:'#fff',emissive:'#fff',emissiveIntensity:6}));lamp.position.set(0,4.6,-5.5);scene.add(lamp);
const cam=new T.PerspectiveCamera(38,W/H,.1,5000);cam.position.set(9,3.5,13);cam.lookAt(-2,1.6,-8);
const read=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');x.drawImage(r.domElement,0,0);return x.getImageData(0,0,W,H).data;};
const at=(d,px,py)=>{const i=(py*W+px)*4;return[d[i],d[i+1],d[i+2]];};
window.run=async(quality,opts)=>{setVisual105({quality});setFx312({post:true,ao:true,bloom:true,fog:true,rim:true,sss:true,...opts});await r.compileAsync(scene,cam);r.render(scene,cam);r.render(scene,cam);
 const data=read();window.snap(quality+JSON.stringify(opts));return{status:fxStatus312(r),valid:r.info.programs.every(p=>p.diagnostics?.runnable!==false),calls:r.info.render.calls,sample:{sky:at(data,320,30),orange:at(data,235,250),wall:at(data,330,150),floor:at(data,250,330),under:at(data,98,290),lamp:at(data,330,102),halo:at(data,330,116)},hash:Array.from(data.slice(0,W*H*4)).reduce((a,v,i)=>i%97===0?(a*31+v)>>>0:a,7)};};
const snaps={};window.snap=name=>{snaps[name]=read();};
window.extreme=(a,b,x0,y0,x1,y1)=>{let dark=0,bright=0;for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){const i=(y*W+x)*4,d=(snaps[b][i]+snaps[b][i+1]+snaps[b][i+2])-(snaps[a][i]+snaps[a][i+1]+snaps[a][i+2]);if(d<dark)dark=d;if(d>bright)bright=d;}return{dark,bright};};
window.ready=true;
</script></body></html>`;
(async()=>{
 const server=http.createServer((req,res)=>{const url=new URL(req.url,'http://x');if(url.pathname==='/favicon.ico'){res.writeHead(204);return res.end();}if(url.pathname==='/__efectos312'){res.writeHead(200,{'content-type':'text/html'});return res.end(page);}const file=path.join(dist,decodeURIComponent(url.pathname));if(!file.startsWith(dist)||!fs.existsSync(file)||fs.statSync(file).isDirectory()){res.writeHead(404);return res.end();}res.writeHead(200,{'content-type':mime[path.extname(file)]||'application/octet-stream'});fs.createReadStream(file).pipe(res);});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port+'/';
 const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROME||'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 try{
  const p=await browser.newPage({viewport:{width:640,height:360}}),errors=[];p.setDefaultTimeout(240000);
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'||/Efectos 312|Shader Error|INVALID_OPERATION|VALIDATE_STATUS/.test(m.text()))errors.push(m.text().slice(0,200));});
  await p.goto(base+'__efectos312');await p.waitForFunction(()=>window.ready===true);
  const off=await p.evaluate(()=>run('balanced',{post:false})),tone=await p.evaluate(()=>run('balanced',{ao:false,bloom:false,fog:false})),all=await p.evaluate(()=>run('balanced',{})),aoOnly=await p.evaluate(()=>run('balanced',{bloom:false,fog:false})),bloomOnly=await p.evaluate(()=>run('balanced',{ao:false,fog:false})),cine=await p.evaluate(()=>run('cinematic',{})),perf=await p.evaluate(()=>run('performance',{}));
  for(const [name,res] of Object.entries({off,tone,all,cine,perf}))assert(res.valid,'Shaders ejecutables en '+name);
  assert.equal(off.status.frames,0,'Sin posproceso cuando se desactiva');assert(tone.status.frames>0&&all.status.frames>tone.status.frames&&cine.status.level==='cinematic');
  assert.equal(perf.status.frames,cine.status.frames,'En rendimiento no se ejecuta el posproceso');
  assert.deepEqual(tone.sample,off.sample,'Con solo el tono, la imagen coincide con la vista sin posproceso (ACES por muestra antes del MSAA)');
  assert.deepEqual(perf.sample,off.sample,'Rendimiento = vista sin posproceso');
  const key=(q,o)=>q+JSON.stringify(o);
  const toneKey=key('balanced',{ao:false,bloom:false,fog:false}),aoKey=key('balanced',{bloom:false,fog:false}),bloomKey=key('balanced',{ao:false,fog:false});
  const ao=await p.evaluate(([a,b])=>extreme(a,b,0,200,640,360),[toneKey,aoKey]),bloom=await p.evaluate(([a,b])=>extreme(a,b,150,80,520,150),[toneKey,bloomKey]);
  assert(ao.dark<=-20&&ao.bright<=3,'La oclusión ambiental solo oscurece (contacto con el suelo): '+JSON.stringify(ao));
  assert(bloom.bright>=20&&bloom.dark>=-3,'El bloom solo aclara (halo de la lámpara): '+JSON.stringify(bloom));
  assert.deepEqual(all.sample.sky,tone.sample.sky,'El cielo no cambia');
  assert(Math.abs(all.calls-tone.calls)<=12&&all.calls>tone.calls,'El posproceso añade pocas llamadas de dibujo: '+tone.calls+' -> '+all.calls);
  const bad=errors.filter(e=>!/KHR_parallel_shader_compile|ReadPixels/.test(e));assert.deepEqual(bad,[],bad.join(' // '));
  console.log('312 PASS WebGL por software:',JSON.stringify({llamadas:[off.calls,all.calls,cine.calls],ao,bloom}),'Sin medición de GPU.');
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exit(1);});
