/* Optional live-browser regression for the FE-10 (Línea 12, CAF) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_fe10_taller350.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection350=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent}));
const parts=()=>page.evaluate(()=>{const v=inspection350;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled]))};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection350?.ready);
const names=()=>page.evaluate(()=>{const out=[];inspection350.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const materials=()=>page.evaluate(()=>{const out={};inspection350.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,map:!!m.map,emissive:m.emissive?m.emissive.r:0};});return out;});

// 1. Depot: fourteen trains, FE-10 last, with its line.
await page.evaluate(()=>metroGame.choose('explore'));await page.waitForFunction(()=>document.querySelectorAll('#game-train-labels button:not([hidden])').length===14,null,{timeout:200000});
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10']);
assert(/FE-10/.test(labels[13].text)&&/Línea 12/.test(labels[13].text),'FE-10 label shows model and line: '+labels[13].text);
console.log('350 PASS depot lists fourteen trains, FE-10 last with Línea 12');

// 2. Workshop, cab car.
await page.locator('#train-label-FE10').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'FE-10');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the FE-10');
const own=await names();
for(const piece of['Frente naranja FE10','Hueco bajo el frente FE10','Parabrisas oscuro FE10','Vidrio del parabrisas FE10','Reflejo del parabrisas FE10','Limpiaparabrisas FE10','Sombreado del frente FE10','Numero del frente FE10','Detalles verdes del frente FE10','Faros FE10','Rejillas del frente FE10','Tapa del enganche FE10','Rotulo de destino FE10','Caja de ventilacion del frente FE10','Franja verde limon FE10','Tira verde curva FE10','Ruedas de acero FE10','Ejes y cajas de grasa FE10'])
 assert(own.some(n=>n.includes(piece)),'FE-10 piece present: '+piece);
for(const gone of['Frente azul','Bandera','Cajas de faros','Acoplador','Cintas grises'])assert(!own.some(n=>n.includes(gone)),'no foreign leftover: '+gone);
assert(own.filter(n=>n.includes('Pilares de ventana FE10')).length>=2,'window pillars on both sides');
assert(!own.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|FE07|FM86|FM95A|Cintas grises|Cerradura testero L8|Cerradura_testero_L8/.test(n)),'no foreign piece, grey stripe or lock leaks into the FE-10');
assert(!own.some(n=>/Aro llanta|Guia |Captador /.test(n)),'no rubber-tire wheel rims, guide wheels or current collectors remain');
const mats=await materials();
const orange=Object.entries(mats).find(([k])=>/^Laca naranja de carroceria/.test(k));assert(orange,'orange body paint material exists: '+Object.keys(mats).filter(k=>/Laca/.test(k)).join('|'));
assert(orange[1].r>orange[1].g*3&&orange[1].r>orange[1].b*20,'body paint is orange: '+JSON.stringify(orange[1]));
const lime=mats['Franja verde limon lateral FE10'];assert(lime&&lime.g>lime.b*8&&lime.g>lime.r*1.1,'lime side band exists and is green-yellow: '+JSON.stringify(lime));
assert(!Object.keys(mats).some(k=>/Laca azul|Laca crema/.test(k)),'no blue or cream body paint left');
for(const k of['Faro del frente FE10','Rotulo de destino FE10','Caja negra de rejilla FE10','Rejilla gris oscura FE10'])assert(mats[k],'front detail material: '+k);
assert(!Object.keys(mats).some(k=>/Pantografo/.test(k)),'the cab car carries no pantograph');
console.log('350 PASS FE-10 cab car: pieces, orange paint, lime band and curved strip, and steel wheels',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection350.explosion172,out={units:e.units.length};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10&&ex.moved>0&&ex.rest.every(v=>v<1e-6),JSON.stringify(ex));
console.log('350 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car: no cab.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection350.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);
const inner=await names();assert(!inner.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|FE07|FM86|FM95A|Cintas grises/.test(n)),'no foreign piece in the intermediate car');
assert(inner.some(n=>n.includes('Pantografo plegado FE10')),'the intermediate car carries the folded pantograph');
assert(inner.some(n=>n.includes('Ruedas de acero FE10')),'the intermediate car has steel wheels');
console.log('350 PASS intermediate car without cab');

// 5. Driving and observing are declined with a message that names the FE-10; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/FE-10 solo se puede revisar en el taller/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail');assert(/FE-10 solo se puede revisar en el taller/.test(now.loading),now.loading);
console.log('350 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
for(const [id,title] of[['NM73','NM-73'],['FM95A','FM-95A']]){
 await page.evaluate(id=>document.querySelector('[data-workshop-model="'+id+'"]').click(),id);
 await page.waitForFunction(t=>document.getElementById('workshop-title').textContent===t&&document.body.dataset.gameScreen==='detail'&&inspection350.ready&&inspection350.meshes.cab?.length>0,title);await page.waitForTimeout(300);
 const other=await names();assert(!other.some(n=>/FE10/.test(n)),title+' has none of the FE-10 pieces');}
console.log('350 PASS switching NM-73 / FM-86 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('350 PASS FE-10 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1);});
