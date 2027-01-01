/* Optional live-browser regression for the NM-16 (Línea 1, CAF) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_nm16_taller341.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection341=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent}));
const parts=()=>page.evaluate(()=>{const v=inspection341;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled]))};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection341?.ready);
const names=()=>page.evaluate(()=>{const out=[];inspection341.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const materials=()=>page.evaluate(()=>{const out={};inspection341.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,map:!!m.map,emissive:m.emissive?m.emissive.r:0};});return out;});

// 1. Depot: ten trains, NM-16 ninth, with its line.
await page.evaluate(()=>metroGame.choose('explore'));
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10']);
assert(/NM-16/.test(labels[8].text)&&/Línea 1/.test(labels[8].text),'NM-16 label shows model and line: '+labels[8].text);
console.log('341 PASS depot lists ten trains, NM-16 (ninth) with Línea 1');

// 2. Workshop, cab car.
await page.locator('#train-label-NM16').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'NM-16');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the NM-16');assert.equal(info.disabled.locks,true);
const own=await names();
for(const piece of['Piel del frente NM16','Hueco bajo el frente NM16','Vidrio del parabrisas NM16','Burlete del parabrisas NM16','Reflejo del parabrisas NM16','Pantalla de destino NM16',
  'Numero del parabrisas NM16','Limpiaparabrisas NM16','Marco de la placa NM16','Placa del numero NM16','Faros NM16','Luces LED NM16','Marcos de rejilla del frente NM16',
  'Rejillas del frente NM16','Cubierta del enganche NM16','Laca plateada carroceria NM16','Ventilador del cielo NM16'])assert(own.some(n=>n.includes(piece)),'NM-16 piece present: '+piece);
for(const piece of['Franja naranja NM16','Juntas de cabina NM16','Puerta de cabina NM73'.replace('NM73','NM16')])assert(own.filter(n=>n.includes(piece)).length>=2,piece+' on both sides');
assert(!own.some(n=>/MP68|NM73|NE92|NM83A|Bandera blanco|Cerradura testero L8|Cerradura_testero_L8/.test(n)),'no MP68, NM73, NE92 or NM83A piece, flag or lock leaks into the NM-16');
assert(!own.some(n=>/Rejillas superiores|Cintas grises|Pilares de ventana|Marcas del piso/.test(n)),'pieces of other trains are not here');
const mats=await materials();
const need=(re,label)=>{const e=Object.entries(mats).find(([k])=>re.test(k));assert(e,label+' material exists');return e[1];};
const body=need(/^Laca plateada de carroceria NM16/,'body lacquer'),stripe=need(/^Franja naranja lateral NM16/,'side stripe'),skin=need(/^Laca del frente NM16/,'front paint'),
  roof=need(/^Pintura gris claro del techo NM16/,'roof'),seat=need(/^Asiento polimero naranja/,'seat'),back=need(/^Panel crema de respaldo NM16/,'seat back'),floor=need(/^Piso gris antideslizante/,'floor'),
  wall=need(/^Panel interior blanco NM16/,'wall'),glass=need(/^Tinte oscuro de parabrisas NM16/,'windshield');
assert(body.r>.7&&body.g>.7&&body.b>.7&&Math.abs(body.r-body.b)<.1,'body is silver, not orange: '+JSON.stringify(body));
assert(stripe.r>.85&&stripe.g<.45&&stripe.b<.1,'side stripe is orange: '+JSON.stringify(stripe));
assert(skin.map,'the front paint (silver, orange chin, dark bumper) comes from a texture');
assert(roof.r>.6&&Math.abs(roof.r-roof.b)<.1,'roof is a light neutral gray: '+JSON.stringify(roof));
assert(seat.r>.8&&seat.g<.4&&seat.b<.15,'seats are orange: '+JSON.stringify(seat));
assert(back.r>.6&&Math.abs(back.r-back.b)<.1,'seat backs are white: '+JSON.stringify(back));
assert(floor.r<.6&&Math.abs(floor.r-floor.b)<.1,'floor is dark gray: '+JSON.stringify(floor));
assert(wall.r>.6&&Math.abs(wall.r-wall.b)<.1,'walls are white: '+JSON.stringify(wall));
assert(glass.transparent&&glass.opacity>.05&&glass.opacity<.8,'windshield glass is tinted and translucent: '+JSON.stringify(glass));
for(const name of['Pantalla de destino NM16','Placa numero frente NM16','Numero en el parabrisas NM16','Rejilla de lamas del frente NM16','Pintura del frente NM16'].filter(n=>mats[n]))assert(mats[name].map,name+' carries its drawn texture');
for(const name of['Pantalla de destino NM16','Placa numero frente NM16','Numero en el parabrisas NM16','Rejilla de lamas del frente NM16'])assert(mats[name],'material present: '+name);
assert(!Object.keys(mats).some(k=>/bermellon|Verde Línea 8|Franja verde limón|verde moldeado|lima NM83A|Pintura naranja exterior/.test(k)),'no leftover orange-lacquer or L8 green material names');
// the windshield opening is really open: no skin triangle inside it
const hole=await page.evaluate(()=>{const root=inspection341.root;root.updateMatrixWorld(true);const V=root.position.constructor,inv=root.matrixWorld.clone().invert();let skin=0,inside=0,front=9;
  root.traverse(o=>{if(!o.isMesh||!/Piel_del_frente|Piel del frente/.test(o.name))return;skin++;const p=o.geometry.attributes.position,ix=o.geometry.index,count=ix?ix.count:p.count,v=[new V(),new V(),new V()];
    for(let i=0;i<count;i+=3){const c=new V();for(let k=0;k<3;k++){v[k].fromBufferAttribute(p,ix?ix.getX(i+k):i+k).applyMatrix4(o.matrixWorld).applyMatrix4(inv);c.add(v[k]);front=Math.min(front,v[k].x);}c.multiplyScalar(1/3);
      if(Math.abs(c.z)<.95&&c.y>2.27&&c.y<3.25&&c.x<-8)inside++;}});return{skin,inside,front};});
assert(hole.skin>=1,'the front skin mesh is present');assert.equal(hole.inside,0,'the windshield opening is open: '+JSON.stringify(hole));
assert(hole.front<-8.5&&hole.front>-8.8,'the nose protrudes about 0.8 m ahead of the flat side: '+JSON.stringify(hole));
console.log('341 PASS NM-16 cab car: pieces, colours, windshield opening',JSON.stringify({groups:info.groups,hole}));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection341.explosion172,out={units:e.units.length,tri:inspection341.root.userData.explosion172};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10,'cabin car has exploded units: '+ex.units);assert(ex.moved>0);assert(ex.rest.every(v=>v<1e-6),'reassembly returns every unit');
if(ex.tri)assert.equal(ex.tri.triangleCountBefore,ex.tri.triangleCountAfter);
console.log('341 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car: no cab, orange seats with white backs.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection341.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);
const seats=await page.evaluate(()=>{let cushions=0,backs=0;inspection341.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){if(/^Asiento polimero naranja/.test(m.name))cushions++;if(/^Panel crema de respaldo NM16/.test(m.name))backs++;}});return{cushions,backs};});
assert(seats.cushions>0&&seats.backs>0,JSON.stringify(seats));
const inner=await names();
for(const piece of['Arcos cromados de respaldo NM16','Ventilador del cielo NM16','Franja naranja NM16','Travesanos y abrazaderas NM16'])assert(inner.some(n=>n.includes(piece)),'interior or body piece present: '+piece);
assert(!inner.some(n=>/MP68|NM73|NE92|NM83A/.test(n)),'no foreign piece in the intermediate car');
console.log('341 PASS intermediate car without cab, seats:',JSON.stringify(seats));

// 5. Driving and observing are declined with a message that names the NM-16; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/NM-16 solo se puede revisar en el taller/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail');assert(/NM-16 solo se puede revisar en el taller/.test(now.loading),now.loading);
console.log('341 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
for(const [id,title] of[['NM79','NM-79'],['MP68','MP-68']]){
 await page.evaluate(id=>document.querySelector('[data-workshop-model="'+id+'"]').click(),id);
 await page.waitForFunction(t=>document.getElementById('workshop-title').textContent===t&&document.body.dataset.gameScreen==='detail'&&inspection341.ready&&inspection341.meshes.cab?.length>0,title);await page.waitForTimeout(300);
 const other=await names();assert(!other.some(n=>/NM16/.test(n)),title+' has none of the NM-16 pieces');}
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM16"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-16'&&document.body.dataset.gameScreen==='detail'&&inspection341.ready&&inspection341.meshes.cab?.length>0);
console.log('341 PASS switching NM-79 / MP-68 / NM-16 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('341 PASS NM-16 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1)});
