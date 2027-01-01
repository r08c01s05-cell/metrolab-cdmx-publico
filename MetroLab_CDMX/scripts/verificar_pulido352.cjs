/* Optional live-browser regression for the metal and glass polish (352).
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_pulido352.cjs [baseURL]
 * Phase 1 skips draw calls and checks material parameters in the 14 trains. Phase 2 draws one train for real so a shader that fails to compile shows up as a console error.
 * It does not measure how the result looks on a GPU.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
const IDS=['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10'];
const base=process.argv[2]||'http://127.0.0.1:8100/';
async function open(browser,skipDraw,errors){
 const page=await browser.newPage({viewport:{width:1200,height:800}});page.setDefaultTimeout(200000);
 page.on('pageerror',e=>errors.push(e.message));
 page.on('console',m=>{if(m.type()==='error'&&!/demand-summary\.json|status of 404|accounts\.google|ERR_/.test(m.text()))errors.push(m.text());});
 if(skipDraw)await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const n of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[n])C.prototype[n]=()=>{};});
 await page.route('**/workshop.js?*',async route=>{const r=await route.fetch();await route.fulfill({response:r,body:(await r.text()).replace('this.groups={};','this.groups={};window.inspection352=this;')});});
 await page.goto(base,{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
 return page;
}
async function choose(page,id){
 await page.evaluate(()=>metroGame.choose('explore'));await page.waitForSelector('#train-label-'+id);
 await page.locator('#train-label-'+id).click();await page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection352?.ready);await page.waitForTimeout(250);
}
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const errors=[];
try{
 const page=await open(browser,true,errors);
 for(const id of IDS){
  await choose(page,id);
  const mats=await page.evaluate(()=>{const out={};inspection352.root.traverse(o=>{if(!o.isMesh)return;const tri=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;for(const m of[].concat(o.material)){const e=out[m.name]||(out[m.name]={tri:0,finish:m.userData?.finish329||null,polish:m.userData?.polish352||null,metal:m.metalness,rough:m.roughness,env:m.envMapIntensity,hook:!!m.onBeforeCompile&&/352/.test(String(m.customProgramCacheKey?.()))});e.tri+=tri;}});return out;});
  const list=Object.entries(mats);
  const metals=list.filter(([,v])=>['brushed','steel','chrome','trim','copper','cast','authored-metal'].includes(v.finish)&&v.tri>200);
  assert(metals.length>=2,id+': metal parts found: '+metals.length);
  for(const [n,v] of metals){
   assert(v.polish===v.finish,id+': '+n+' gets the 352 polish ('+v.finish+' vs '+v.polish+')');
   assert(v.hook,id+': '+n+' carries the 352 shader hook');
   assert(v.metal>=.7&&v.env>=1&&v.rough>=.05&&v.rough<=1,id+': '+n+' stays metallic and in range: '+JSON.stringify(v));
  }
  const glass=list.filter(([,v])=>v.finish==='glass'&&v.tri>=10);
  assert(glass.length>=1&&glass.every(([,v])=>v.polish==='glass'&&v.hook),id+': glazing carries the 352 finish');
  const wrong=list.filter(([,v])=>v.polish&&!['brushed','steel','chrome','trim','copper','cast','authored-metal','glass'].includes(v.polish));
  assert(wrong.length===0,id+': only metal and glass get the polish: '+wrong.map(w=>w[0]).join(','));
  console.log('352 PASS '+id+': '+metals.length+' polished metal materials, '+glass.length+' glass');
 }
 await page.close();
 const real=await open(browser,false,errors);
 for(const id of['NM83A','FE10']){await choose(real,id);await real.waitForTimeout(3000);}
 await real.close();
 assert.deepEqual(errors,[],'no page or shader errors: '+errors.join(' | ').slice(0,600));
 console.log('352 PASS metal and glass polish (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1);});
