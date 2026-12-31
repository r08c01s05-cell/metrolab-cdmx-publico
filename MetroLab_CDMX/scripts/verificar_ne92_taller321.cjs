/* Optional live-browser regression for the NE-92 (Línea 3) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_ne92_taller321.cjs [baseURL]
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

// 1. Depot: six trains, NE-92 last and selectable by name, with its line.
await page.evaluate(()=>metroGame.choose('explore'));
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({id:b.id,text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.slice(0,6).map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92']);
assert(/NE-92/.test(labels[5].text)&&/Línea 3/.test(labels[5].text),'NE-92 label shows model and line: '+labels[5].text);
console.log('321 PASS depot lists six trains, NE-92 with Línea 3');

// 2. Workshop: same sets as the NM-79 except the L8 testero locks, which are removed and disabled.
await page.locator('#train-label-NE92').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'NE-92');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the NE-92');
assert.equal(info.disabled.locks,true,'locks button disabled');
assert.equal(info.disabled.body,false);
const names=()=>page.evaluate(()=>{const out=[];inspection314.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const own=await names();
for(const piece of['Laca bermellon carroceria NE92','Banda baja de carroceria NE92','Suciedad leve NE92','Rotulo lateral NE92','Juntas del techo NE92','Destino Universidad NE92','Pintura gris oxford del techo NE92','Piel del frente NE92','Panel frontal gris NE92','Faros NE92','Numero del frente NE92','Parabrisas oscuro NE92','Vidrio del parabrisas NE92','Burlete del parabrisas NE92','Limpiaparabrisas NE92','Rejilla y bandera del frente NE92','Puerta de cabina NE92','Rejillas laterales NE92','Ventanas NE92','Marcos de puerta NE92'])assert(own.some(n=>n.includes(piece)),'NE-92 own piece present: '+piece);
assert(!own.some(n=>/Bandera blanco/.test(n)),'the L8 flag box is gone');
// 325: the NM-79 straight console is replaced by a curved NE-92 console with a blue dash, blue walls and a grey operator seat.
assert(own.some(n=>n.includes('Pupitre curvo y tablero NE92')),'NE-92 curved console present');
assert(!own.some(n=>/Chapa inclinada pupitre|Faldon pupitre|Panel instrumentos|Palanca de mando/.test(n)),'NM-79 straight console pieces are gone');
const cabMats=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,hasMap:!!m.map,w:m.map?.image?.width||0};});return out;});
for(const name of['Mesa del pupitre NE92','Tablero de instrumentos NE92','Pared azul de cabina NE92','Pupitre gris azulado NE92','Asiento operador gris NE92','Palanca negra NE92'])assert(cabMats[name],'NE-92 cab material present: '+name);
assert(cabMats['Mesa del pupitre NE92'].hasMap&&cabMats['Tablero de instrumentos NE92'].w>=1000,'console top and dash carry their drawn panels');
assert(cabMats['Pared azul de cabina NE92'].b>cabMats['Pared azul de cabina NE92'].r*2,'cab walls are blue: '+JSON.stringify(cabMats['Pared azul de cabina NE92']));
assert(!cabMats['Pintura negra pupitre147'],'the black NM-79 console paint is no longer used');
console.log('325 PASS cab: curved console, blue dash and walls, grey operator seat');
// 326: blue door lining with a rounded window, ribbed rubber cab floor and perforated driver's seat.
for(const piece of['Forro azul de puerta de cabina NE92','Alfombra acanalada de cabina NE92','Tapizado perforado del operador NE92'])assert(own.filter(n=>n.includes(piece)).length>=(piece.startsWith('Forro')?2:1),'NE-92 cab detail present: '+piece);
for(const name of['Marco de ventana de cabina NE92','Hule acanalado de cabina NE92','Tapizado perforado NE92'])assert(cabMats[name],'NE-92 cab detail material present: '+name);
assert(cabMats['Hule acanalado de cabina NE92'].hasMap&&cabMats['Tapizado perforado NE92'].hasMap,'rubber floor and seat upholstery carry their textures');
const ribRepeat=await page.evaluate(()=>{let wrap=null;inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))if(m.name==='Hule acanalado de cabina NE92')wrap=m.map?.wrapS;});return wrap;});
assert(ribRepeat===1000,'the rib texture repeats (RepeatWrapping): '+ribRepeat);
assert(own.filter(n=>/interior__Piso/i.test(n)).every(n=>/Piso gris antideslizante/.test(n)),'only the real floor answers to the seat-fit check name: '+own.filter(n=>/interior__Piso/i.test(n)).join(' | '));
console.log('326 PASS cab details: blue door lining, rubber floor, perforated seat');
assert(!own.some(n=>/Cerradura_testero_L8/.test(n)),'no lock nodes survive');
assert(!own.some(n=>/NM83A/.test(n)),'no NM83A-named piece leaks into the NE-92');
const finish=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,metal:m.metalness,rough:m.roughness,coat:m.clearcoat||0,map:!!m.map,user:o.name};}});return out;});
const find=re=>Object.entries(finish).find(([k])=>re.test(k));
const roof=find(/^Pintura gris oxford del techo NE92/),seat=find(/^Asiento polimero azul/),floor=find(/^Piso verde antideslizante/),body=find(/^Laca bermellon de carroceria NE92/),glass=find(/^Tinte oscuro de ventana NE92/),windshield=find(/^Tinte oscuro de parabrisas NE92/);
assert(roof&&Math.abs(roof[1].r-roof[1].b)<.12&&roof[1].r<.5,'roof is a dark neutral gray (gris oxford): '+JSON.stringify(roof));
assert(body&&body[1].r>.8&&body[1].g<.3,'body keeps the orange lacquer: '+JSON.stringify(body));
assert(body[1].map&&body[1].coat>.1&&body[1].coat<.4&&body[1].rough>.35&&body[1].rough<.7,'the lacquer carries a texture and is a semi-gloss enamel with a light clear coat (336): '+JSON.stringify(body));
assert(!Object.keys(finish).some(k=>/^Pintura naranja exterior|^Franja del color de la carrocer/.test(k)&&/Laca|Banda baja/.test(finish[k].user)),'wall paint and lower band share the single lacquer material');
assert(windshield&&windshield[1].transparent&&windshield[1].opacity<.8&&windshield[1].opacity>.05,'the windshield glass is tinted and translucent: '+JSON.stringify(windshield));
assert(seat&&seat[1].b>seat[1].r*2&&seat[1].b>seat[1].g*1.5,'seats are blue: '+JSON.stringify(seat));
assert(floor&&floor[1].g>floor[1].r&&floor[1].g>floor[1].b*.9,'floor tint is green as in the interior photo: '+JSON.stringify(floor));
assert(glass&&glass[1].transparent&&glass[1].opacity>.45,'side windows carry dark tinted glass: '+JSON.stringify(glass));
assert(!Object.keys(finish).some(k=>/Verde Línea 8|Franja verde limón|verde moldeado|lima NM83A/.test(k)),'no L8 green material is left');
console.log('321 PASS NE-92 groups',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection314.explosion172,out={units:e.units.length,tri:inspection314.root.userData.explosion172};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10,'cabin car has exploded units: '+ex.units);
assert(ex.moved>0,'some units move when exploding');
assert(ex.rest.every(v=>v<1e-6),'reassembly returns every unit');
if(ex.tri)assert.equal(ex.tri.triangleCountBefore,ex.tri.triangleCountAfter,'exploding does not add or drop triangles');
console.log('321 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car loads without cab; its interior carries the blue seats.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection314.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);assert.equal(info.groups.locks||0,0);
const seats=await page.evaluate(()=>{let n=0;inspection314.root.traverse(o=>{if(o.isMesh&&[].concat(o.material).some(m=>/^Asiento polimero azul/.test(m.name)))n++;});return n;});
assert(seats>0,'intermediate car has blue seat meshes: '+seats);
console.log('321 PASS intermediate car without cab or locks, blue seats:',seats);
// 4b. Interior (323): chrome arches replace the NM-79 seat-back bars, worn yellow marks on the floor, silver poles, warm light and round grilles.
const inner=await names();
for(const piece of['Arcos cromados de respaldo NE92','Marcas del piso NE92','Rejillas circulares de ventilacion NE92','Rejillas rectangulares de ventilacion NE92'])assert(inner.some(n=>n.includes(piece)),'NE-92 interior piece present: '+piece);
assert(!inner.some(n=>/^Barra respaldo/.test(n)),'NM-79 seat-back bars are gone');
const mats=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,metal:m.metalness,opacity:m.opacity,transparent:m.transparent,emissive:m.emissive?m.emissive.r:0,user:o.name};});return out;});
for(const name of['Arco cromado de respaldo NE92','Tubo lustroso de pasillo NE92','Marcas amarillas de piso NE92','Rejilla circular de ventilacion NE92','Rejilla rectangular de ventilacion NE92','Caja gris de difusor NE92'])assert(mats[name],'NE-92 interior material present: '+name);
assert(mats['Arco cromado de respaldo NE92'].metal>0.3,'arches read as chrome: '+mats['Arco cromado de respaldo NE92'].metal);
assert(mats['Tubo lustroso de pasillo NE92'].r>0.45,'poles are light stainless, not black: '+mats['Tubo lustroso de pasillo NE92'].r);
assert(mats['Marcas amarillas de piso NE92'].transparent,'floor marks are blended over the floor');
assert(mats['Difusor opalino estriado141'].emissive>0.3&&mats['Difusor opalino estriado141'].g<mats['Difusor opalino estriado141'].r+0.02,'luminaires are warm');
assert(!mats['Pasamanos acero referencia39 PBR41'],'the dark NM-79 handrail material is no longer used');
const floorTex=await page.evaluate(()=>{let found=null;inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))if(m.name==='Marcas amarillas de piso NE92'&&m.map?.image)found={w:m.map.image.width,h:m.map.image.height};});return found;});
assert(floorTex&&floorTex.w>=2000&&floorTex.h>=300,'floor decal covers the whole floor width with fine speckle: '+JSON.stringify(floorTex));
console.log('323/324 PASS interior: arches, floor marks and speckle, silver poles, warm lights, round and rectangular grilles');

// 5. Driving and observing are declined with a message that names Line 3 and the NE-92; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/Línea 3 todavía no está en la red/.test(now.loading)&&/NE-92/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail','observing the network stays in the workshop');assert(/Línea 3 todavía no está en la red/.test(now.loading),now.loading);
console.log('321 PASS driving and observing declined with a message');

// 6. NM-79 and NM-83A stay untouched when switching models.
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM79"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-79'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.locks?.length>0);await page.waitForTimeout(300);
info=await parts();assert(info.groups.locks>0,'NM-79 still has its L8 locks');
const base79=await names();assert(!base79.some(n=>/NE92|NM83A/.test(n)),'NM-79 has none of the NE-92 or NM-83A pieces');assert(base79.some(n=>/Bandera/.test(n)),'NM-79 keeps its flag');
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM83A"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-83A'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
const n83=await names();assert(n83.some(n=>/Panel de focos NM83A/.test(n))&&!n83.some(n=>/NE92/.test(n)),'NM-83A keeps its own pieces and none of the NE-92');
await page.evaluate(()=>document.querySelector('[data-workshop-model="NE92"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NE-92'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.locks||0,0);assert.equal(info.disabled.locks,true,'locks disabled again for NE-92');
console.log('321 PASS switching NM-79 / NM-83A / NE-92 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('321 PASS NE-92 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1)});
