/* Optional live-browser regression for the NM-83A (Línea 3) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_nm83a_taller315.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
const EMPTY=['powerPack','collectors','locks','motors'];
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection314=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,mode:document.body.dataset.workshopMode,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent,line:window.metroViewState?.().currentLine}));
const parts=()=>page.evaluate(()=>{const v=inspection314;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled])),units:v.explosion172.units.length};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection314?.ready);

// 1. Depot: the five trains of this stage come first; NM-83A is selectable by name, with its line.
await page.evaluate(()=>metroGame.choose('explore'));
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({id:b.id,text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.slice(0,5).map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A']);
assert(/NM-83A/.test(labels[4].text)&&/Línea 3/.test(labels[4].text),'NM-83A label shows model and line: '+labels[4].text);
console.log('315 PASS depot lists five trains, NM-83A with Línea 3');

// 2. Workshop: same sets as the NM-79 except the L8 testero locks, which are removed and disabled.
await page.locator('#train-label-NM83A').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'NM-83A');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the NM-83A');
assert.equal(info.disabled.locks,true,'locks button disabled');
assert.equal(info.disabled.body,false);
const lockNames=await page.evaluate(()=>{const names=[];inspection314.root.traverse(n=>{if(n.userData?.familia_visual==='lock92'||/Cerradura_testero_L8/.test(n.name||''))names.push(n.name);});return names;});
assert.deepEqual(lockNames,[],'no lock nodes survive in the scene');
const names315=()=>page.evaluate(()=>{const out=[];inspection314.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const own=await names315();
for(const piece of['Panel de focos NM83A','Destino Universidad NM83A','Rotulos del frente NM83A','Puerta de cabina y franja NM83A','Ventanas NM83A','Marco del parabrisas NM83A','Parabrisas oscuro NM83A','Faldon frontal NM83A','Aros de focos NM83A','Tapa de enganche NM83A','Fascia lateral NM83A','Marcos de puerta NM83A','Cierre de ventana NM83A'])assert(own.some(n=>n.includes(piece)),'NM-83A own piece present: '+piece);
assert(!own.some(n=>/Bandera/.test(n)),'the L8 flag is gone');
const leaf=await page.evaluate(()=>{let m=null;inspection314.root.traverse(o=>{if(!m&&o.isMesh&&/Puerta_S1_1_Hoja_-1__Acero/.test(o.name.replace(/ /g,'_')))m=o.material;});return m&&{metal:m.metalness,name:m.name,r:m.color.r};});
assert(leaf&&leaf.metal<.3&&leaf.r>.3,'door leaf stays light painted gray, not brushed steel: '+JSON.stringify(leaf));
const finish318=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){if(/^(Tinte oscuro de ventana|Moldura lustrosa de ventana|Moldura lustrosa de parabrisas|Pintura naranja exterior)/.test(m.name))out[m.name.replace(/ NM83A$/,'')]={opacity:m.opacity,transparent:m.transparent,metal:m.metalness,rough:m.roughness,r:m.color.r};}});return out;});
assert(finish318['Tinte oscuro de ventana']?.transparent&&finish318['Tinte oscuro de ventana'].opacity>.45,'side windows carry dark tinted glass, not the 0.18 clear one: '+JSON.stringify(finish318));
assert(finish318['Moldura lustrosa de ventana']&&finish318['Moldura lustrosa de ventana'].metal<.6&&finish318['Moldura lustrosa de ventana'].rough<.4,'window frames keep their own satin metal (not reclassified by name to dark steel or matte panel): '+JSON.stringify(finish318));
assert(finish318['Moldura lustrosa de parabrisas']&&finish318['Moldura lustrosa de parabrisas'].r>.5,'windshield bezel stays light silver: '+JSON.stringify(finish318));
assert(!own.some(n=>/Pintura gris del techo/.test(n)),'the roof is no longer gray');
const doors320=await page.evaluate(()=>{const o={glass:null,names:[]};inspection314.root.traverse(x=>{if(!x.isMesh)return;const n=x.name.replace(/_/g,' ');o.names.push(n);if(/Hoja -1 +Tinte oscuro de puerta NM83A/.test(n)&&!o.glass){const m=[].concat(x.material)[0];o.glass={opacity:m.opacity,transparent:m.transparent};}});return o;});
assert(doors320.glass&&doors320.glass.transparent&&doors320.glass.opacity>.4,'door glass stays dark tinted (the mesh name must not say Cristal, or the viewer makes it clear): '+JSON.stringify(doors320.glass));
assert(doors320.names.some(n=>/Cierre interior de ventana NM83A/.test(n)),'doors carry the inner plate with the narrow window');
assert(!doors320.names.some(n=>/Sello metalico puerta45|Junta inferior vidrio45/.test(n)),'NM-79 wide-window seal and gasket pieces are gone from the NM-83A leaves');
const roofMat=await page.evaluate(()=>{let m=null;inspection314.root.traverse(o=>{if(!m&&o.isMesh&&/^roof\s*Pintura naranja del techo NM83A/.test(o.name.replace(/_/g,' ')))m=o.material;});const body=(()=>{let b=null;inspection314.root.traverse(o=>{if(!b&&o.isMesh&&/^wallPos\s*Pintura naranja exterior/.test(o.name.replace(/_/g,' ')))b=o.material;});return b;})();return m&&{name:m.name,sameAsBody:Boolean(body)&&body.color.getHex()===m.color.getHex(),r:m.color.r,g:m.color.g};});
assert(roofMat&&/Pintura naranja exterior/.test(roofMat.name)&&roofMat.sameAsBody&&roofMat.r>.8&&roofMat.g<.3,'roof is the same orange paint as the body (photo of unit 498): '+JSON.stringify(roofMat));
console.log('315 PASS NM-83A groups',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection314.explosion172,out={units:e.units.length,tri:inspection314.root.userData.explosion172};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10,'cabin car has exploded units: '+ex.units);
assert(ex.moved>0,'some units move when exploding');
assert(ex.rest.every(v=>v<1e-6),'reassembly returns every unit');
if(ex.tri)assert.equal(ex.tri.triangleCountBefore,ex.tri.triangleCountAfter,'exploding does not add or drop triangles');
console.log('315 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car loads without cab.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection314.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);assert.equal(info.groups.locks||0,0);
console.log('315 PASS intermediate car without cab or locks');

// 5. Driving and observing are declined with a message that names Line 3; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/Línea 3 todavía no está en la red/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail','observing the network stays in the workshop');assert(/Línea 3 todavía no está en la red/.test(now.loading),now.loading);
console.log('315 PASS driving and observing declined with a message');

// 6. Switching to NM-79 keeps its locks; coming back to the NM-83A removes them again. NM-79 is untouched.
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM79"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-79'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.locks?.length>0);await page.waitForTimeout(300);
info=await parts();assert(info.groups.locks>0,'NM-79 still has its L8 locks');
const base79=await names315();assert(!base79.some(n=>/NM83A/.test(n)),'NM-79 has none of the NM-83A pieces');assert(base79.some(n=>/Bandera/.test(n)),'NM-79 keeps its flag');assert.equal(info.disabled.locks,false,'lock button enabled for NM-79');
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM83A"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-83A'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.locks||0,0);assert.equal(info.disabled.locks,true,'locks disabled again for NM-83A');
console.log('315 PASS switching NM-79 <-> NM-83A keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('315 PASS NM-83A depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1)});
