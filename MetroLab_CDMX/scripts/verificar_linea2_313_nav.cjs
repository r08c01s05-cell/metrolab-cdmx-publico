/* Línea 2 en la página completa (Chrome con SwiftShader, sin GPU): entra por "Observar la red", abre el mapa esquemático
   y comprueba que L1 y L8 siguen disponibles. No mide fluidez ni valida el aspecto en una tarjeta gráfica real. */
const assert=require('node:assert/strict'),http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
const dist=path.resolve(__dirname,'..','dist'),mime={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json','.glb':'model/gltf-binary','.png':'image/png','.jpg':'image/jpeg','.svg':'image/svg+xml','.webp':'image/webp','.mp3':'audio/mpeg','.ogg':'audio/ogg','.wav':'audio/wav'};
(async()=>{
 const server=http.createServer((req,res)=>{const url=new URL(req.url,'http://x');let f=path.join(dist,decodeURIComponent(url.pathname));if(url.pathname==='/')f=path.join(dist,'index.html');if(!f.startsWith(dist)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){res.writeHead(url.pathname==='/favicon.ico'?204:404);return res.end();}res.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(res);});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port+'/';
 const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROME||'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 try{
  const p=await browser.newPage({viewport:{width:1366,height:900}}),errors=[];p.setDefaultTimeout(240000);
  p.on('pageerror',e=>errors.push('PAGEERR '+e.message.slice(0,240)));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,240));});
  p.on('response',r=>{if(r.status()>=400&&!/demand-summary\.json/.test(r.url()))errors.push('HTTP '+r.status()+' '+r.url());});
  await p.goto(base,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>typeof window.metroViewState==='function'&&document.querySelector('[data-game-mode="automatic"]'));
  const start=await p.evaluate(()=>{const s=window.metroViewState();return{lines:Object.keys(s.engine.lines),trains:s.engine.trains.filter(t=>t.line===2).length,button:getComputedStyle(document.getElementById('line2')).display!=='none'}});
  assert.deepEqual(start.lines,['1','2','8']);assert(start.trains>0&&start.button);
  await p.waitForTimeout(1500);
  await p.click('[data-game-mode="automatic"]');await p.waitForSelector('button[data-route197="2"]');
  const options=await p.evaluate(()=>[...document.querySelectorAll('[data-route197]')].map(b=>b.dataset.route197));
  assert.deepEqual(options,['1','8','2','cancel']);
  await p.click('button[data-route197="2"]');
  await p.waitForFunction(()=>document.body.dataset.gameScreen==='simulation'&&window.metroViewState().currentLine===2,null,{timeout:240000});
  await p.waitForTimeout(3000);
  const s=await p.evaluate(()=>{const v=window.metroViewState(),sc=window.stationScene;return{line:v.currentLine,station:v.selectedStation,model:document.getElementById('model').textContent,badge:document.getElementById('station-line').className,list:document.querySelectorAll('.station-row').length,scene:!!sc,stationErrors:[...(sc?.stations?.children||[])].filter(c=>c.userData?.error).length,gate:document.getElementById('game-loading-message')?.textContent||'',loadingShown:document.body.dataset.gameScreen,status:document.getElementById('model-status')?.textContent}});
  assert.equal(s.line,2);assert.equal(s.model,'NM-02');assert.equal(s.list,24);assert(/blue/.test(s.badge));assert(s.scene);assert.equal(s.stationErrors,0);assert.equal(s.loadingShown,'simulation');
  assert(/Línea 2/.test(s.status),'la escena avisa que L2 no tiene tren ni andenes modelados: '+s.status);
  await p.evaluate(()=>{[...document.querySelectorAll('button')].find(b=>/Mapa/.test(b.textContent)&&b.offsetParent)?.click();});
  await p.waitForTimeout(2000);
  const map=await p.evaluate(()=>{const m=document.getElementById('map').getBoundingClientRect();return{w:m.width,h:m.height,tag:document.getElementById('map-tag').textContent,note:document.getElementById('map-footnote').textContent}});
  assert(map.w>300&&Math.abs(map.w-map.h)<2,'mapa cuadrado visible');assert.equal(map.tag,'ESQUEMA');assert(/no medida/.test(map.note));
  await p.evaluate(()=>window.pinSceneStation('L2-18'));await p.waitForTimeout(1500);
  assert.equal(await p.evaluate(()=>window.metroViewState().selectedStation),'L2-18');
  // L1 y L8 siguen respondiendo desde la barra de línea
  for(const [id,line,tag] of [['line1',1,'TRAZADO CAD'],['line8',8,'TRAZADO CAD'],['line2',2,'ESQUEMA']]){
   await p.evaluate(id=>document.getElementById(id).click(),id);await p.waitForTimeout(1200);
   const r=await p.evaluate(()=>({line:window.metroViewState().currentLine,tag:document.getElementById('map-tag').textContent,count:document.getElementById('station-count').textContent}));
   assert.equal(r.line,line,id);assert.equal(r.tag,tag,id);assert.equal(r.count,String({1:20,2:24,8:19}[line]),id);
  }
  const known=/KHR_parallel_shader_compile|ReadPixels|GL Driver|sigmaRadians|Failed to load resource: the server responded with a status of 404/;
  const bad=errors.filter(e=>!known.test(e));assert.deepEqual(bad,[],bad.join(' // '));
  console.log('313 PASS navegador (software): L2 entra por Observar la red, mapa esquemático, 24 estaciones y cambio L1/L2/L8; sin 3D de tren NM-02. Sin medición de GPU.');
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exit(1);});
