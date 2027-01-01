/* Optional live-browser regression for the FM-86 (Línea A, CNCF/Concarril) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_fm86_taller347.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection347=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent}));
const parts=()=>page.evaluate(()=>{const v=inspection347;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled]))};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection347?.ready);
const names=()=>page.evaluate(()=>{const out=[];inspection347.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const materials=()=>page.evaluate(()=>{const out={};inspection347.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,map:!!m.map,emissive:m.emissive?m.emissive.r:0};});return out;});

// 1. Depot: twelve trains, FM-86 last, with its line.
await page.evaluate(()=>metroGame.choose('explore'));await page.waitForFunction(()=>document.querySelectorAll('#game-train-labels button:not([hidden])').length===14,null,{timeout:200000});
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10']);
assert(/FM-86/.test(labels[11].text)&&/Línea A/.test(labels[11].text),'FM-86 label shows model and lines: '+labels[11].text);
console.log('347 PASS depot lists twelve trains, FM-86 last with Línea A');

// 2. Workshop, cab car.
await page.locator('#train-label-FM86').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'FM-86');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the FM-86');
const own=await names();
for(const piece of['Frente crema FM86','Hueco bajo el frente FM86','Faldon del frente FM86','Parabrisas oscuro FM86','Vidrio del parabrisas FM86','Reflejo del parabrisas FM86','Limpiaparabrisas FM86','Sombreado del frente FM86','Numero del frente FM86','Bandera del frente FM86','Faros FM86','Acoplador FM86','Ruedas de acero FM86','Ejes y cajas de grasa FM86','Pantografo plegado FM86','Franjas naranjas FM86','Ventilador del cielo FM86'])
 assert(own.some(n=>n.includes(piece)),'FM-86 piece present: '+piece);
for(const gone of['Detalles verdes','Caja de ventilacion del frente','Rejillas del frente','Tapa del enganche','Franja verde','Faros FE07'])assert(!own.some(n=>n.includes(gone)),'no FE-07 leftover: '+gone);
assert(own.filter(n=>n.includes('Pilares de ventana FM86')).length>=2,'window pillars on both sides');
assert(!own.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|FE07|Cintas grises|Cerradura testero L8|Cerradura_testero_L8/.test(n)),'no foreign piece, grey stripe or lock leaks into the FM-86');
assert(!own.some(n=>/Aro llanta|Guia |Captador /.test(n)),'no rubber-tire wheel rims, guide wheels or current collectors remain');
const mats=await materials();
const cream=Object.entries(mats).find(([k])=>/^Laca crema/.test(k));assert(cream,'cream body paint material exists: '+Object.keys(mats).filter(k=>/Laca/.test(k)).join('|'));
assert(cream[1].r>=cream[1].g&&cream[1].g>=cream[1].b&&cream[1].r>.25&&cream[1].r<cream[1].b*1.8,'body paint is cream, not orange: '+JSON.stringify(cream[1]));
for(const k of['Franjas naranjas laterales FM86','Faldon naranja del frente FM86']){const m=mats[k];assert(m,k+' exists');assert(m.r>m.g*2&&m.r>m.b*5,k+' is orange: '+JSON.stringify(m));}
assert(!Object.keys(mats).some(k=>/verde limon|Franja verde/.test(k)),'no lime material');
for(const k of['Aisladores del pantografo FM86','Trenza de cobre del pantografo FM86','Cabezal de aluminio del pantografo FM86','Pletina de carbon FM86','Cable de alta tension del pantografo FM86'])assert(mats[k],'348 pantograph detail material: '+k);
console.log('347 PASS FM-86 cab car: pieces, cream paint, orange stripes, pantograph and steel wheels',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection347.explosion172,out={units:e.units.length};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10&&ex.moved>0&&ex.rest.every(v=>v<1e-6),JSON.stringify(ex));
console.log('347 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car: no cab.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection347.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);
const inner=await names();assert(!inner.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|FE07|Cintas grises/.test(n)),'no foreign piece in the intermediate car');
assert(!inner.some(n=>/Pantografo/.test(n)),'the intermediate car carries no pantograph (photos show it on the cab car)');
assert(inner.some(n=>n.includes('Ruedas de acero FM86')),'the intermediate car has steel wheels');
console.log('347 PASS intermediate car without cab');

// 5. Driving and observing are declined with a message that names the FM-86; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/FM-86 solo se puede revisar en el taller/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail');assert(/FM-86 solo se puede revisar en el taller/.test(now.loading),now.loading);
console.log('347 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
for(const [id,title] of[['NM73','NM-73'],['FE07','FE-07']]){
 await page.evaluate(id=>document.querySelector('[data-workshop-model="'+id+'"]').click(),id);
 await page.waitForFunction(t=>document.getElementById('workshop-title').textContent===t&&document.body.dataset.gameScreen==='detail'&&inspection347.ready&&inspection347.meshes.cab?.length>0,title);await page.waitForTimeout(300);
 const other=await names();assert(!other.some(n=>/FM86/.test(n)),title+' has none of the FM-86 pieces');}
console.log('347 PASS switching NM-73 / FE-07 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('347 PASS FM-86 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1);});
