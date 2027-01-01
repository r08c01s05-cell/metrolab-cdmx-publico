/* Optional live-browser regression for the FM-95A (Línea A, Alstom) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_fm95a_taller349.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection349=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent}));
const parts=()=>page.evaluate(()=>{const v=inspection349;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled]))};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection349?.ready);
const names=()=>page.evaluate(()=>{const out=[];inspection349.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const materials=()=>page.evaluate(()=>{const out={};inspection349.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,map:!!m.map,emissive:m.emissive?m.emissive.r:0};});return out;});

// 1. Depot: fourteen trains, FM-95A before FE-10, with its line.
await page.evaluate(()=>metroGame.choose('explore'));await page.waitForFunction(()=>document.querySelectorAll('#game-train-labels button:not([hidden])').length===14,null,{timeout:200000});
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10']);
assert(/FM-95A/.test(labels[12].text)&&/Línea A/.test(labels[12].text),'FM-95A label shows model and lines: '+labels[12].text);
console.log('349 PASS depot lists fourteen trains, FM-95A with Línea A');

// 2. Workshop, cab car.
await page.locator('#train-label-FM95A').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'FM-95A');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the FM-95A');
const own=await names();
for(const piece of['Frente azul FM95A','Hueco bajo el frente FM95A','Faldon del frente FM95A','Parabrisas oscuro FM95A','Vidrio del parabrisas FM95A','Reflejo del parabrisas FM95A','Limpiaparabrisas FM95A','Sombreado del frente FM95A','Numero del frente FM95A','Bandera del frente FM95A','Faros FM95A','Cajas de faros FM95A','Pilotos y placa FM95A','Ruedas de acero FM95A','Ejes y cajas de grasa FM95A','Pantografo plegado FM95A','Franjas naranjas FM95A','Ventilador del cielo FM95A'])
 assert(own.some(n=>n.includes(piece)),'FM-95A piece present: '+piece);
for(const gone of['Detalles verdes','Rejillas del frente','Tapa del enganche','Franja verde','Faros FE07','Acoplador'])assert(!own.some(n=>n.includes(gone)),'no FE-07 leftover: '+gone);
assert(own.filter(n=>n.includes('Pilares de ventana FM95A')).length>=2,'window pillars on both sides');
assert(!own.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|FE07|FM86|Cintas grises|Cerradura testero L8|Cerradura_testero_L8/.test(n)),'no foreign piece, grey stripe or lock leaks into the FM-95A');
assert(!own.some(n=>/Aro llanta|Guia |Captador /.test(n)),'no rubber-tire wheel rims, guide wheels or current collectors remain');
const mats=await materials();
const blue=Object.entries(mats).find(([k])=>/^Laca azul de carroceria/.test(k));assert(blue,'blue body paint material exists: '+Object.keys(mats).filter(k=>/Laca/.test(k)).join('|'));
assert(blue[1].b>blue[1].r*4&&blue[1].b>blue[1].g*3,'body paint is blue: '+JSON.stringify(blue[1]));
assert(!Object.keys(mats).some(k=>/Laca crema|Laca naranja/.test(k)),'no cream or orange body paint left');
const door=Object.entries(mats).find(([k])=>/^Pintura gris de puerta/.test(k));assert(door&&door[1].r>.3,'door leaves are light silver: '+JSON.stringify(door));
for(const k of['Franjas naranjas laterales FM95A','Faldon naranja del frente FM95A']){const m=mats[k];assert(m,k+' exists');assert(m.r>m.g*2&&m.r>m.b*5,k+' is orange: '+JSON.stringify(m));}
assert(!Object.keys(mats).some(k=>/verde limon|Franja verde/.test(k)),'no lime material');
assert(mats['Faro rojo del frente FM95A']&&mats['Faro blanco del frente FM95A'],'front lamps: one white and one red per housing');
for(const k of['Aisladores del pantografo FM95A','Trenza de cobre del pantografo FM95A','Cabezal de aluminio del pantografo FM95A','Pletina de carbon FM95A','Cable de alta tension del pantografo FM95A'])assert(mats[k],'348 pantograph detail material: '+k);
console.log('349 PASS FM-95A cab car: pieces, blue paint, orange stripes, pantograph and steel wheels',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection349.explosion172,out={units:e.units.length};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10&&ex.moved>0&&ex.rest.every(v=>v<1e-6),JSON.stringify(ex));
console.log('349 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car: no cab.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection349.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);
const inner=await names();assert(!inner.some(n=>/NM73|MP68|NM16|NE92|NM83A|NC82|FE07|FM86|Cintas grises/.test(n)),'no foreign piece in the intermediate car');
assert(!inner.some(n=>/Pantografo/.test(n)),'the intermediate car carries no pantograph');
assert(inner.some(n=>n.includes('Ruedas de acero FM95A')),'the intermediate car has steel wheels');
console.log('349 PASS intermediate car without cab');

// 5. Driving and observing are declined with a message that names the FM-95A; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/FM-95A solo se puede revisar en el taller/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail');assert(/FM-95A solo se puede revisar en el taller/.test(now.loading),now.loading);
console.log('349 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
for(const [id,title] of[['NM73','NM-73'],['FM86','FM-86']]){
 await page.evaluate(id=>document.querySelector('[data-workshop-model="'+id+'"]').click(),id);
 await page.waitForFunction(t=>document.getElementById('workshop-title').textContent===t&&document.body.dataset.gameScreen==='detail'&&inspection349.ready&&inspection349.meshes.cab?.length>0,title);await page.waitForTimeout(300);
 const other=await names();assert(!other.some(n=>/FM95A/.test(n)),title+' has none of the FM-95A pieces');}
console.log('349 PASS switching NM-73 / FM-86 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('349 PASS FM-95A depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1);});
