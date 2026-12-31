/* Optional live-browser regression for the NM-02 in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_nm02_taller314.cjs [baseURL]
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

// 1. Depot: four trains, NM-02 last and selectable by name.
await page.evaluate(()=>metroGame.choose('explore'));
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({id:b.id,text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert(labels.length>=4,'depot lists the four trains of the first stage');
assert.deepEqual(labels.slice(0,4).map(l=>l.bay),['NM22','NM79','MP82','NM02']);
assert(/NM-02/.test(labels[3].text)&&/Líneas 2 y 7/.test(labels[3].text),'NM-02 label shows model and both lines: '+labels[3].text);
console.log('314 PASS depot lists NM-22, NM-79, MP-82 and NM-02');

// 2. Workshop: the exterior is grouped by the workshop families and the missing sets are disabled with an honest note.
await page.locator('#train-label-NM02').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'NM-02');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
for(const key of EMPTY){assert.equal(info.groups[key]||0,0,key+' is empty for NM-02');assert.equal(info.disabled[key],true,key+' button is disabled');}
assert.equal(info.disabled.body,false);
console.log('314 PASS NM-02 groups',JSON.stringify(info.groups));

// 3. Exploded view: one rigid unit per authored piece, moved by the piece offset, triangles preserved.
const ex=await page.evaluate(()=>{const e=inspection314.explosion172,out={units:e.units.length,routes:e.units.map(u=>u.userData.route172),tri:inspection314.root.userData.explosion172};e.apply(1);out.moved=e.units.map(u=>({route:u.userData.route172,x:u.position.x,y:u.position.y,z:u.position.z}));e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert.equal(ex.units,23,'cabin car has 23 authored pieces');
assert(ex.routes.every(r=>r.startsWith('pieza|')),'every unit comes from an authored piece');
assert.equal(new Set(ex.routes).size,23,'one unit per piece');
assert.equal(ex.tri.triangleCountBefore,ex.tri.triangleCountAfter,'exploding does not add or drop triangles');
for(const u of ex.moved){const[,,x,y,z]=u.route.split('|').map((v,i)=>i<2?v:Number(v));assert(Math.abs(u.x-x)<1e-6&&Math.abs(u.y-y)<1e-6&&Math.abs(u.z-z)<1e-6,'piece '+u.route+' reaches its offset');}
assert(ex.moved.some(u=>u.y>.3),'roof lifts');assert(ex.moved.some(u=>u.y<-.3),'underframe drops');assert(ex.moved.some(u=>Math.abs(u.z)>.3),'walls open sideways');
assert(ex.rest.every(v=>v<1e-9),'reassembly returns every piece');
console.log('314 PASS despiece: 23 pieces, offsets reached, triangles',ex.tri.triangleCountAfter);

// 4. Intermediate car: 22 pieces and no cab.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection314.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.units,22,'intermediate car has 22 pieces');assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);
console.log('314 PASS intermediate car: 22 pieces, no cab');

// 5. Driving is declined politely while the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/todavía no tiene cabina/.test(now.loading),now.loading);
console.log('314 PASS driving declined with a message');

// 6. Switching to another model re-enables its sets; coming back disables them again.
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM79"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-79'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.motors?.length>0);await page.waitForTimeout(300);
info=await parts();for(const key of EMPTY)assert.equal(info.disabled[key],false,key+' is enabled again for NM-79');
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM02"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-02'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.motors?.length===0&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
info=await parts();for(const key of EMPTY)assert.equal(info.disabled[key],true,key+' disabled again for NM-02');
console.log('314 PASS switching NM-79 <-> NM-02 toggles the unavailable sets');

// 7. Observe the network from the workshop goes to Line 2.
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(6000);
now=await state();assert.equal(now.screen,'simulation');assert.equal(now.line,2);
assert.deepEqual(errors,[],'no console or page errors');
console.log('314 PASS NM-02 depot, workshop, despiece and Line 2 link (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1)});
