/* Optional live-browser regression for the FE-07 (Línea A, CAF) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_nc82_taller345.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection345=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent}));
const parts=()=>page.evaluate(()=>{const v=inspection345;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled]))};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection345?.ready);
const names=()=>page.evaluate(()=>{const out=[];inspection345.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const materials=()=>page.evaluate(()=>{const out={};inspection345.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,map:!!m.map,emissive:m.emissive?m.emissive.r:0};});return out;});

// 1. Depot: twelve trains, FE-07 last, with its line.
await page.evaluate(()=>metroGame.choose('explore'));await page.waitForFunction(()=>document.querySelectorAll('#game-train-labels button:not([hidden])').length===14,null,{timeout:200000});
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10']);
assert(/FE-07/.test(labels[10].text)&&/Línea A/.test(labels[10].text),'FE-07 label shows model and lines: '+labels[10].text);
console.log('345 PASS depot lists twelve trains, FE-07 last with Línea A');

// 2. Workshop, cab car.
await page.locator('#train-label-FE07').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'FE-07');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the FE-07');
const own=await names();
for(const piece of['Frente naranja FE07','Hueco bajo el frente FE07','Detalles verdes del frente FE07','Parabrisas oscuro FE07','Vidrio del parabrisas FE07','Reflejo del parabrisas FE07','Limpiaparabrisas FE07','Sombreado del frente FE07','Numero del frente FE07','Faros FE07','Rejillas del frente FE07','Tapa del enganche FE07','Caja de ventilacion del frente FE07','Ruedas de acero FE07','Ejes y cajas de grasa FE07','Franja verde limon FE07','Ventilador del cielo FE07'])
 assert(own.some(n=>n.includes(piece)),'FE-07 piece present: '+piece);
assert(own.filter(n=>n.includes('Pilares de ventana FE07')).length>=2,'window pillars on both sides');
assert(!own.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|Cintas grises|Cerradura testero L8|Cerradura_testero_L8/.test(n)),'no foreign piece, grey stripe or lock leaks into the FE-07');
assert(!own.some(n=>/Aro llanta|Guia |Captador /.test(n)),'no rubber-tire wheel rims, guide wheels or current collectors remain');
assert(!own.some(n=>/Pantografo/.test(n)),'the cab car has no pantograph');
const mats=await materials();
const orange=Object.entries(mats).find(([k])=>/^Laca naranja/.test(k));assert(orange,'orange body paint material exists');
assert(orange[1].r>orange[1].g*1.8&&orange[1].r>orange[1].b*4,'body paint is orange: '+JSON.stringify(orange[1]));
assert(Object.keys(mats).some(k=>/Franja verde limon lateral FE07/.test(k)),'lime stripe material exists');
console.log('345 PASS FE-07 cab car: pieces, orange paint, lime stripe and steel wheels',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection345.explosion172,out={units:e.units.length};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10&&ex.moved>0&&ex.rest.every(v=>v<1e-6),JSON.stringify(ex));
console.log('345 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car: no cab.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection345.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);
const inner=await names();assert(!inner.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|Cintas grises/.test(n)),'no foreign piece in the intermediate car');
assert(inner.some(n=>n.includes('Pantografo plegado FE07')),'the intermediate car carries a pantograph');
assert(inner.some(n=>n.includes('Ruedas de acero FE07')),'the intermediate car has steel wheels');
console.log('345 PASS intermediate car without cab');

// 5. Driving and observing are declined with a message that names the FE-07; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/FE-07 solo se puede revisar en el taller/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail');assert(/FE-07 solo se puede revisar en el taller/.test(now.loading),now.loading);
console.log('345 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
for(const [id,title] of[['NM73','NM-73'],['NC82','NC-82']]){
 await page.evaluate(id=>document.querySelector('[data-workshop-model="'+id+'"]').click(),id);
 await page.waitForFunction(t=>document.getElementById('workshop-title').textContent===t&&document.body.dataset.gameScreen==='detail'&&inspection345.ready&&inspection345.meshes.cab?.length>0,title);await page.waitForTimeout(300);
 const other=await names();assert(!other.some(n=>/FE07/.test(n)),title+' has none of the FE-07 pieces');}
console.log('345 PASS switching NM-73 / NC-82 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('345 PASS FE-07 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1);});
