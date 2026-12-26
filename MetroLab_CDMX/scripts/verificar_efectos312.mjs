/* Lógica de los efectos 312 sin WebGL: tono, encadenado de shaders, bucles desenrollables, respaldo y exposición. */
import assert from 'node:assert/strict';
import * as THREE from 'three';
import {setVisual105} from '../dist/visual-settings105.js?v=105';
import {installFx312,applyMaterialFx312,inheritMaterialFx312,fxStatus312,fxSettings312,setFx312,toneMapping312,ACES_GAIN312} from '../dist/visual-effects312.js?v=312';

// 1. ACES con conservación de matiz: la función de three quedó parcheada una sola vez.
const chunk=THREE.ShaderChunk.tonemapping_pars_fragment;
assert(fxStatus312().aces,'El fragmento ACES se parcheó');
assert.equal(chunk.split('src312 = color').length-1,1,'Un solo parche');
assert(/mix\( filmic312, hue312, 0\.5 \)/.test(chunk)&&/RRTAndODTFit\( vec3\( y312 \) \)/.test(chunk));
assert.equal(toneMapping312(),THREE.ACESFilmicToneMapping);

// 2. Material: luz de borde y translucidez se encadenan detrás del detalle de superficie y comparten programa entre clones.
const make=()=>{const m=new THREE.MeshPhysicalMaterial({color:'#F04E98'});m.userData.realism110='paint';return m;};
const plain=make(),fx=make();
const priorKey=fx.customProgramCacheKey();
applyMaterialFx312(null,fx);
assert.notEqual(fx.customProgramCacheKey(),priorKey,'La clave de programa cambia con los efectos');
const skin=new THREE.MeshPhysicalMaterial();skin.userData.realism110='skin';applyMaterialFx312(null,skin);
for(const material of[fx,skin]){
 const shader={uniforms:{},vertexShader:'#include <common>',fragmentShader:'#include <common>\nvoid main(){\n#include <opaque_fragment>\n}'};
 material.onBeforeCompile(shader,{});
 assert(shader.uniforms.fxRimOn312&&shader.uniforms.fxSssOn312,'Uniformes compartidos');
 assert(shader.fragmentShader.includes('uniform float fxRimOn312;')&&shader.fragmentShader.includes('#include <opaque_fragment>'));
 assert(shader.fragmentShader.includes('RE_IndirectDiffuse'),'Protegido para materiales sin difuso indirecto');
}
const sss=skin.onBeforeCompile.toString();
const shaderSkin={uniforms:{},vertexShader:'#include <common>',fragmentShader:'#include <common>\n#include <opaque_fragment>'};skin.onBeforeCompile(shaderSkin,{});
const loop=shaderSkin.fragmentShader.split('#pragma unroll_loop_start')[1].split('#pragma unroll_loop_end')[0];
assert(/for\(int i=0;i<NUM_DIR_LIGHTS;i\+\+\)\{/.test(loop),'Bucle compatible con el desenrollado de three');
assert(!/\b(float|vec3|vec2|int)\s+\w+\s*=/.test(loop.slice(loop.indexOf('{')+1)),'El cuerpo del bucle no declara variables (three lo desenrolla sin llaves)');
const noSss=fx.onBeforeCompile.toString();assert(noSss&&sss);
const clone=fx.clone();assert.equal(clone.userData.fx312,'paint');
assert.notEqual(clone.onBeforeCompile,fx.onBeforeCompile);inheritMaterialFx312(fx,clone);
assert.equal(clone.customProgramCacheKey(),fx.customProgramCacheKey(),'El clon comparte programa con su origen');
assert.equal(applyMaterialFx312(null,fx),fx);assert.equal(fx.userData.fx312,'paint','Idempotente');
const glass=new THREE.MeshPhysicalMaterial({transparent:true});glass.userData.realism110='paint';
const before=glass.customProgramCacheKey();applyMaterialFx312(null,glass);assert.equal(glass.customProgramCacheKey(),before,'Sin efectos en materiales transparentes');
const floor=new THREE.MeshStandardMaterial();floor.userData.realism110='floor';const floorKey=floor.customProgramCacheKey();applyMaterialFx312(null,floor);assert.equal(floor.customProgramCacheKey(),floorKey,'Sin efectos en pisos');

// 3. Renderizadores que no son WebGLRenderer (maquetas de otras pruebas) se dejan intactos.
const mock={shadowMap:{},toneMappingExposure:1};const render=()=>1;mock.render=render;assert.equal(installFx312(mock),mock);assert.equal(mock.render,render);assert.equal(mock.fx312,undefined);

// 4. Con un renderizador WebGL simulado: en rendimiento no hay posproceso, pero la exposición compensada se aplica y se restaura.
const calls=[];
const renderer={isWebGLRenderer:true,toneMappingExposure:1.2,toneMapping:THREE.ACESFilmicToneMapping,autoClear:true,xr:{},extensions:{has:()=>true},render(scene,camera){calls.push(this.toneMappingExposure);},dispose(){calls.push('dispose');},getRenderTarget:()=>null,getScissorTest:()=>false,getClearAlpha:()=>1,getDrawingBufferSize:v=>v.set(1280,720),info:{autoReset:true,reset(){},programs:[]},capabilities:{maxSamples:4}};
installFx312(renderer,{gain:ACES_GAIN312});
assert(renderer.fx312&&renderer.render!==undefined);
setVisual105({quality:'performance'});
renderer.render({},new THREE.PerspectiveCamera());
assert.equal(calls.length,1);assert(Math.abs(calls[0]-1.2*ACES_GAIN312)<1e-9,'Exposición compensada durante el dibujo');assert.equal(renderer.toneMappingExposure,1.2,'Exposición restaurada');
assert.equal(fxStatus312(renderer).frames,0,'Rendimiento: sin posproceso');
renderer.render({},new THREE.OrthographicCamera());assert.equal(fxStatus312(renderer).frames,0,'Cámaras ortográficas: sin posproceso');
renderer.getClearAlpha=()=>0;setVisual105({quality:'balanced'});renderer.render({},new THREE.PerspectiveCamera());assert.equal(fxStatus312(renderer).frames,0,'Lienzo transparente: sin posproceso');
const second=installFx312(renderer);assert.equal(second,renderer,'Instalar dos veces no encadena de nuevo');
renderer.dispose();assert(calls.includes('dispose'));

// 5. Ajustes: interruptores individuales y persistencia tolerante a falta de localStorage.
assert.equal(setFx312({ao:false,bloom:false}).ao,false);assert.equal(fxSettings312().bloom,false);setFx312({ao:true,bloom:true});assert(fxSettings312().ao&&fxSettings312().bloom);
console.log('312 PASS: ACES con matiz parcheado una vez; luz de borde y translucidez encadenadas, idempotentes y compatibles con clones y con el desenrollado de bucles; sin efectos en vidrio ni pisos; respaldo sin posproceso en rendimiento, cámara ortográfica y lienzo transparente; exposición compensada y restaurada. Sin WebGL.');
