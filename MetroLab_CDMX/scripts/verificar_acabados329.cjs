/* Optional live-browser regression for the train finishes (329): glossy body paint, metal that reflects, glass with a Fresnel edge.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_acabados329.cjs [baseURL]
 * Draw calls are skipped: this checks material parameters, not how the result looks on a GPU.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
const IDS=['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10'];
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection314=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
for(const id of IDS){
 await page.evaluate(()=>metroGame.choose('explore'));await page.waitForSelector('#train-label-'+id);
 await page.locator('#train-label-'+id).click();await page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection314?.ready);await page.waitForTimeout(250);
 const mats=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;const tri=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;for(const m of[].concat(o.material)){const e=out[m.name]||(out[m.name]={tri:0,finish:m.userData?.finish329||'',metal:m.metalness,rough:m.roughness,coat:m.clearcoat||0,coatR:m.clearcoatRoughness||0,op:m.opacity,tr:m.transparent,env:m.envMapIntensity,lum:.2126*m.color.r+.7152*m.color.g+.0722*m.color.b,hasFresnel:/glass329/.test(m.customProgramCacheKey?.()||''),weather:m.userData?.weather336||'',light:!!m.userData?.weatherLight336,frame:0});e.tri+=tri;if(o.geometry.attributes.carPos336&&o.geometry.attributes.carNrm336)e.frame++;}});return out;});
 const list=Object.entries(mats);
 const body=list.filter(([k,v])=>v.finish==='body-paint'&&!/asiento|butaca|banca/i.test(k)).sort((a,b)=>b[1].tri-a[1].tri)[0];
 assert(!list.some(([k,v])=>/asiento|butaca|banca/i.test(k)&&v.coat>.5),id+': seats keep their own soft finish, not lacquer');
 assert(body,id+': the body paint gets the glossy finish: '+list.filter(([,v])=>v.tri>8000).map(([k,v])=>k+':'+v.finish).join(' | '));
 assert(body[1].coat>.1&&body[1].coat<=.4&&body[1].coatR>=.15&&body[1].rough>=.35&&body[1].rough<=.7&&body[1].metal===0&&body[1].env<=1,id+': body paint is a semi-gloss enamel (a mirror-like clear coat reads as plastic): '+JSON.stringify(body));
 assert(body[1].weather==='body'&&body[1].frame>0,id+': body paint is weathered (tone, streaks, grime) from the car-frame position attribute: '+JSON.stringify(body));
 assert(body[1].light===((id==='FM86'||id==='FM95A'||id==='FE10')),id+': only the FM-86, FM-95A and FE-10 use the light weathering profile: '+JSON.stringify(body));
 const roof=list.filter(([k,v])=>/techo/i.test(k)&&['paint','body-paint'].includes(v.finish)&&v.tri>50);
 assert(roof.every(([,v])=>v.weather&&v.frame>0&&v.coat<=.4),id+': roof paint, where it exists, is weathered: '+JSON.stringify(roof));
 const metals=list.filter(([,v])=>['brushed','steel','chrome','trim','copper'].includes(v.finish)&&v.tri>500);
 assert(metals.length>=2,id+': metal parts carry the reflective finish: '+metals.length);
 for(const [name,v] of metals)assert(v.metal>=.8&&v.env>=.9,id+': '+name+' stays metallic with environment reflection: '+JSON.stringify(v));
 const glass=list.filter(([,v])=>v.finish==='glass'&&v.tri>=10);
 assert(glass.length>=1,id+': there is glazing with the Fresnel finish');
 for(const [name,v] of glass){assert(v.tr&&v.op>.05&&v.op<.85&&v.hasFresnel&&v.rough<=.08&&v.metal===0,id+': '+name+' is translucent, smooth and reflects more at grazing angles: '+JSON.stringify(v));}
 for(const [name,v] of list)assert([v.metal,v.rough,v.coat,v.op,v.env].every(Number.isFinite)&&v.rough>=0&&v.rough<=1&&v.op>=0&&v.op<=1,id+': '+name+' has valid parameters');
 console.log('329/336 PASS '+id+' finishes: '+body[0]+' coat '+body[1].coat+' rough '+body[1].rough+' weather '+body[1].weather+', '+metals.length+' metal materials, '+glass.length+' glass materials');
}
assert.deepEqual(errors,[],'no page errors: '+errors.join(' | '));
console.log('329 PASS train finishes (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1);});
