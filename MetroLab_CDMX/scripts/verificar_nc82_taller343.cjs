/* Optional live-browser regression for the NC-82 (Líneas 6 y 9, Bombardier) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_nc82_taller343.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection343=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent}));
const parts=()=>page.evaluate(()=>{const v=inspection343;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled]))};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection343?.ready);
const names=()=>page.evaluate(()=>{const out=[];inspection343.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const materials=()=>page.evaluate(()=>{const out={};inspection343.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,map:!!m.map,emissive:m.emissive?m.emissive.r:0};});return out;});

// 1. Depot: ten trains, NC-82 last, with its lines.
await page.evaluate(()=>metroGame.choose('explore'));await page.waitForFunction(()=>document.querySelectorAll('#game-train-labels button:not([hidden])').length===14,null,{timeout:200000});
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10']);
assert(/NC-82/.test(labels[9].text)&&/Líneas 6 y 9/.test(labels[9].text),'NC-82 label shows model and lines: '+labels[9].text);
console.log('343 PASS depot lists ten trains, NC-82 last with Líneas 6 y 9');

// 2. Workshop, cab car.
await page.locator('#train-label-NC82').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'NC-82');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the NC-82');
const own=await names();
for(const piece of['Frente rojo NC82','Hueco bajo el frente NC82','Banda gris de luces NC82','Biseles de la banda NC82','Reflejo del parabrisas NC82','Faros NC82','Numero del frente NC82','Parabrisas oscuro NC82','Vidrio del parabrisas NC82','Burlete del parabrisas NC82','Pantalla de destino NC82','Ventilador del cielo NC82'])
 assert(own.some(n=>n.includes(piece)),'NC-82 piece present: '+piece);
assert(own.filter(n=>n.includes('Pilares de ventana NC82')).length>=2,'window pillars on both sides');
assert(!own.some(n=>/NM73|MP68|NM16|NE92|NM83A|Cintas grises|Cerradura testero L8|Cerradura_testero_L8/.test(n)),'no foreign piece, grey stripe or lock leaks into the NC-82');
const mats=await materials();
const red=Object.entries(mats).find(([k])=>/^Pintura bermellon exterior|^Laca bermellon/.test(k));assert(red,'red body paint material exists');
assert(red[1].r>red[1].g*2&&red[1].r>red[1].b*2,'body paint is red: '+JSON.stringify(red[1]));
console.log('343 PASS NC-82 cab car: pieces and red paint',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection343.explosion172,out={units:e.units.length};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10&&ex.moved>0&&ex.rest.every(v=>v<1e-6),JSON.stringify(ex));
console.log('343 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car: no cab.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection343.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);
const inner=await names();assert(!inner.some(n=>/NM73|MP68|NM16|NE92|NM83A|Cintas grises/.test(n)),'no foreign piece in the intermediate car');
console.log('343 PASS intermediate car without cab');

// 5. Driving and observing are declined with a message that names the NC-82; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/NC-82 solo se puede revisar en el taller/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail');assert(/NC-82 solo se puede revisar en el taller/.test(now.loading),now.loading);
console.log('343 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
for(const [id,title] of[['NM73','NM-73'],['NM16','NM-16']]){
 await page.evaluate(id=>document.querySelector('[data-workshop-model="'+id+'"]').click(),id);
 await page.waitForFunction(t=>document.getElementById('workshop-title').textContent===t&&document.body.dataset.gameScreen==='detail'&&inspection343.ready&&inspection343.meshes.cab?.length>0,title);await page.waitForTimeout(300);
 const other=await names();assert(!other.some(n=>/NC82/.test(n)),title+' has none of the NC-82 pieces');}
console.log('343 PASS switching NM-73 / NM-16 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('343 PASS NC-82 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1);});
