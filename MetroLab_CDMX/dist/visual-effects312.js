import * as THREE from 'three';
import {visualState105} from './visual-settings105.js?v=105';
// Efectos visuales 312. Un solo módulo para todas las vistas 3D.
//  - Tono ACES filmic con mezcla que conserva el matiz (los colores de línea y la señalética no viran).
//  - Posproceso propio con three de base (sin addons): oclusión ambiental en pantalla, bloom emisivo y niebla de altura.
//    La escena se dibuja en un destino que three trata como pantalla (isXRRenderTarget, igual que hace su propio WebXRManager):
//    el tono ACES y la conversión sRGB ocurren en cada muestra antes del suavizado MSAA, como en el camino sin posproceso, así que no
//    aparecen puntos blancos por promediar valores HDR y el color coincide píxel a píxel con la vista sin efectos.
//  - Luz de borde Fresnel y translucidez envolvente (aproximación de dispersión subsuperficial) por material.
// Ruido procedural, mapas de normales y de rugosidad ya existen en surface-detail205 y material-realism110 y no se duplican.
// Los parámetros son valores de partida: la verificación hecha es en software (sin GPU) y no mide fotorrealismo ni fluidez.
const SETTINGS_KEY='metro-fx312';
const defaults={post:true,ao:true,bloom:true,fog:true,rim:true,sss:true,aces:true};
const params=new URLSearchParams(globalThis.location?.search||'');
let stored={};try{stored=JSON.parse(globalThis.localStorage?.getItem(SETTINGS_KEY)||'{}');}catch{}
const settings={...defaults,...stored};
if(params.get('efectos')==='0')Object.assign(settings,{post:false,rim:false,sss:false});
if(params.get('tono')==='neutral')settings.aces=false;
let settingsRevision=0;
export const fxSettings312=()=>({...settings,revision:settingsRevision});
export function setFx312(patch){for(const key of Object.keys(defaults))if(key in patch)settings[key]=Boolean(patch[key]);settingsRevision++;materialUniforms.fxRimOn312.value=settings.rim?1:0;materialUniforms.fxSssOn312.value=settings.sss?1:0;try{globalThis.localStorage?.setItem(SETTINGS_KEY,JSON.stringify(settings));}catch{}return fxSettings312();}

// ---------- ACES filmic con conservación parcial del matiz ----------
// ACES puro aclara el rosa de la línea 1 y vira el naranja hacia amarillo. Se mezcla 50 % con una versión que aplica la misma
// curva sobre la luminancia y mantiene las proporciones de color, y se sube la saturación 5 %.
const status={aces:false};
function patchAcesChunk(){
 const chunk=THREE.ShaderChunk.tonemapping_pars_fragment;
 if(typeof chunk!=='string')return false;
 if(chunk.includes('src312'))return true;
 const head=/color \*= toneMappingExposure \/ 0\.6;/,tail=/(color = ACESOutputMat \* color;\s*)return saturate\( color \);/;
 if(!head.test(chunk)||!tail.test(chunk))return false;
 THREE.ShaderChunk.tonemapping_pars_fragment=chunk.replace(head,'color *= toneMappingExposure / 0.6;\n\tvec3 src312 = color;').replace(tail,`$1vec3 filmic312 = saturate( color );
	float y312 = max( dot( src312, vec3( 0.2126, 0.7152, 0.0722 ) ), 1e-5 );
	vec3 hue312 = saturate( src312 * ( RRTAndODTFit( vec3( y312 ) ).x / y312 ) );
	vec3 mixed312 = mix( filmic312, hue312, 0.5 );
	float l312 = dot( mixed312, vec3( 0.2126, 0.7152, 0.0722 ) );
	return saturate( mix( vec3( l312 ), mixed312, 1.05 ) );`);
 return true;
}
status.aces=patchAcesChunk();
export const toneMapping312=()=>settings.aces?THREE.ACESFilmicToneMapping:THREE.NeutralToneMapping;
// Los ajustes de luz de las vistas se hicieron con tono Neutral; ACES con este factor deja los grises medios en el mismo nivel.
export const ACES_GAIN312=0.85;

// ---------- Luz de borde y translucidez por material ----------
const materialUniforms={fxRimOn312:{value:settings.rim?1:0},fxSssOn312:{value:settings.sss?1:0}};
// rim: intensidad de la luz de borde (relativa a la luz ambiente de la escena). sss: translucidez en la banda del terminador.
const MATERIAL_FX={
 paint:{rim:.30,sss:0},cloth:{rim:.22,sss:.16,tint:'albedo'},seat:{rim:.22,sss:.16,tint:'albedo'},canvas:{rim:.20,sss:.18,tint:'albedo'},
 rubber:{rim:.12,sss:.05,tint:'albedo'},skin:{rim:.32,sss:.55,tint:'skin'},hair:{rim:.28,sss:0},leather:{rim:.20,sss:.06,tint:'albedo'},panel:{rim:.10,sss:0}
};
const bound=new WeakSet();
function bindMaterial(material,kind){
 const fx=MATERIAL_FX[kind];if(!fx||bound.has(material))return material;
 const prior=material.onBeforeCompile,priorKey=material.customProgramCacheKey;
 const tint=fx.tint==='skin'?'vec3(1.0,0.46,0.32)':fx.tint==='albedo'?'normalize(diffuseColor.rgb+vec3(0.05))*1.2':'vec3(0.0)';
 material.onBeforeCompile=function(shader,renderer){
  prior.call(this,shader,renderer);
  shader.uniforms.fxRimOn312=materialUniforms.fxRimOn312;shader.uniforms.fxSssOn312=materialUniforms.fxSssOn312;
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
   uniform float fxRimOn312;
   uniform float fxSssOn312;`).replace('#include <opaque_fragment>',`
   #if defined( RE_IndirectDiffuse )
   {
    vec3 view312=normalize(vViewPosition);
    float facing312=clamp(dot(normal,view312),0.0,1.0);
    vec3 ambient312=(irradiance+iblIrradiance)*RECIPROCAL_PI;
    float fresnel312=pow(1.0-facing312,3.0);
    outgoingLight+=fxRimOn312*${fx.rim.toFixed(3)}*fresnel312*ambient312*vec3(0.82,0.92,1.0)*(1.0-metalnessFactor);
    #if ${fx.sss>0?1:0} && NUM_DIR_LIGHTS > 0
    {
     vec3 sss312=vec3(0.0);
     float ndl312=0.0;
     #pragma unroll_loop_start
     for(int i=0;i<NUM_DIR_LIGHTS;i++){
      ndl312=dot(normal,directionalLights[i].direction);
      sss312+=directionalLights[i].color*exp(-ndl312*ndl312/0.125);
     }
     #pragma unroll_loop_end
     outgoingLight+=fxSssOn312*${fx.sss.toFixed(3)}*sss312*diffuseColor.rgb*${tint}*RECIPROCAL_PI*(1.0-metalnessFactor);
    }
    #endif
   }
   #endif
   #include <opaque_fragment>`);
 };
 material.customProgramCacheKey=function(){return priorKey.call(this)+'|fx312:'+kind;};
 material.userData={...material.userData,fx312:kind};
 material.needsUpdate=true;bound.add(material);return material;
}
export function applyMaterialFx312(mesh,material,kind=material?.userData?.realism110){
 if(!material?.isMeshStandardMaterial||material.transparent||!MATERIAL_FX[kind])return material;
 return bindMaterial(material,kind);
}
// Material.clone() no copia onBeforeCompile; se llama junto con inheritSurfaceDetail205.
export function inheritMaterialFx312(source,clone){const kind=source?.userData?.fx312;return kind?bindMaterial(clone,kind):clone;}

// ---------- Posproceso ----------
const TRIANGLE=new THREE.BufferGeometry();
TRIANGLE.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));
TRIANGLE.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,2,0,0,2],2));
const PASS_CAMERA=new THREE.Camera();
const VERT='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.0,1.0);}';
const DEPTH_GLSL=`
 uniform mat4 pInv312;
 vec3 viewPos312(vec2 uv,float d){vec4 c=pInv312*vec4(uv*2.0-1.0,d*2.0-1.0,1.0);return c.xyz/c.w;}
 float isSky312(float d){return step(0.9999999,d);}
`;
const AO_FRAG=`
 uniform sampler2D tDepth;uniform mat4 proj312;uniform vec2 res312;uniform float radius312;uniform float strength312;uniform float fade312;
 varying vec2 vUv;
 ${DEPTH_GLSL}
 float noise312(vec2 p){return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715))));}
 void main(){
  float d=texture2D(tDepth,vUv).x;
  if(isSky312(d)>0.5){gl_FragColor=vec4(1.0);return;}
  vec3 P=viewPos312(vUv,d);
  float dist=-P.z;
  float distFade=1.0-smoothstep(fade312*0.55,fade312,dist);
  float rpx=radius312*proj312[1][1]*0.5*res312.y/max(dist,1e-3);
  if(distFade<=0.001||rpx<1.5){gl_FragColor=vec4(1.0);return;}
  rpx=min(rpx,res312.y*0.10);
  vec2 tx=1.0/res312;
  vec3 pr=viewPos312(vUv+vec2(tx.x,0.0),texture2D(tDepth,vUv+vec2(tx.x,0.0)).x),pl=viewPos312(vUv-vec2(tx.x,0.0),texture2D(tDepth,vUv-vec2(tx.x,0.0)).x);
  vec3 pu=viewPos312(vUv+vec2(0.0,tx.y),texture2D(tDepth,vUv+vec2(0.0,tx.y)).x),pd=viewPos312(vUv-vec2(0.0,tx.y),texture2D(tDepth,vUv-vec2(0.0,tx.y)).x);
  vec3 dx=abs(pr.z-P.z)<abs(P.z-pl.z)?pr-P:P-pl;
  vec3 dy=abs(pu.z-P.z)<abs(P.z-pd.z)?pu-P:P-pd;
  vec3 N=normalize(cross(dx,dy));
  float angle=noise312(gl_FragCoord.xy)*6.2831853;
  float occ=0.0;
  for(int i=0;i<AO_SAMPLES;i++){
   float t=(float(i)+0.5)/float(AO_SAMPLES);
   float a=angle+float(i)*2.399963;
   vec2 offset=vec2(cos(a),sin(a))*rpx*(0.2+0.8*t);
   vec2 uv2=vUv+offset*tx;
   float d2=texture2D(tDepth,uv2).x;
   if(isSky312(d2)>0.5)continue;
   vec3 v=viewPos312(uv2,d2)-P;
   float len=length(v);
   float facing=dot(N,v)/max(len,1e-4);
   float range=1.0-smoothstep(0.6*radius312,1.6*radius312,len);
   occ+=max(facing-0.12,0.0)*range;
  }
  float ao=1.0-strength312*distFade*occ/float(AO_SAMPLES)*2.2;
  gl_FragColor=vec4(vec3(clamp(ao,0.0,1.0)),1.0);
 }`;
const BLUR_FRAG=`
 uniform sampler2D tAO;uniform sampler2D tDepth;uniform vec2 step312;
 varying vec2 vUv;
 ${DEPTH_GLSL}
 float linearZ312(vec2 uv){float d=texture2D(tDepth,uv).x;return -viewPos312(uv,min(d,0.9999999)).z;}
 void main(){
  float zc=linearZ312(vUv);
  float sum=texture2D(tAO,vUv).r*0.30,weight=0.30;
  for(int i=1;i<=3;i++){
   float w0=0.30-0.08*float(i);
   for(int s=-1;s<=1;s+=2){
    vec2 uv2=vUv+step312*float(i)*float(s);
    float z=linearZ312(uv2);
    float w=w0*exp(-abs(z-zc)/max(0.08*zc,0.05));
    sum+=texture2D(tAO,uv2).r*w;weight+=w;
   }
  }
  gl_FragColor=vec4(vec3(sum/weight),1.0);
 }`;
const BLOOM_PRE_FRAG=`
 uniform sampler2D tScene;uniform sampler2D tDepth;uniform vec2 texel312;uniform float spread312;uniform float threshold312;uniform float knee312;
 varying vec2 vUv;
 vec3 tap312(vec2 uv){
  if(texture2D(tDepth,uv).x>=0.9999999)return vec3(0.0);
  vec3 c=texture2D(tScene,uv).rgb;
  float l=dot(c,vec3(0.2126,0.7152,0.0722));
  // Los valores ya son de pantalla: solo los píxeles casi saturados (emisivos, destellos) alimentan el bloom.
  return c*smoothstep(threshold312-knee312,threshold312+knee312,l);
 }
 void main(){
  vec3 a=tap312(vUv+texel312*vec2(-1.0,-1.0)*spread312),b=tap312(vUv+texel312*vec2(1.0,-1.0)*spread312),c=tap312(vUv+texel312*vec2(-1.0,1.0)*spread312),d=tap312(vUv+texel312*vec2(1.0,1.0)*spread312);
  gl_FragColor=vec4((a+b+c+d)*0.25,1.0);
 }`;
const BLOOM_DOWN_FRAG=`
 uniform sampler2D tSrc;uniform vec2 texel312;varying vec2 vUv;
 void main(){
  vec3 c=texture2D(tSrc,vUv).rgb*4.0;
  c+=texture2D(tSrc,vUv+texel312*vec2(-1.0,-1.0)).rgb+texture2D(tSrc,vUv+texel312*vec2(1.0,-1.0)).rgb+texture2D(tSrc,vUv+texel312*vec2(-1.0,1.0)).rgb+texture2D(tSrc,vUv+texel312*vec2(1.0,1.0)).rgb;
  gl_FragColor=vec4(c/8.0,1.0);
 }`;
const BLOOM_UP_FRAG=`
 uniform sampler2D tLow;uniform sampler2D tHigh;uniform vec2 texel312;varying vec2 vUv;
 void main(){
  vec3 c=texture2D(tLow,vUv+texel312*vec2(-2.0,0.0)).rgb+texture2D(tLow,vUv+texel312*vec2(2.0,0.0)).rgb+texture2D(tLow,vUv+texel312*vec2(0.0,-2.0)).rgb+texture2D(tLow,vUv+texel312*vec2(0.0,2.0)).rgb;
  c+=2.0*(texture2D(tLow,vUv+texel312*vec2(-1.0,-1.0)).rgb+texture2D(tLow,vUv+texel312*vec2(1.0,-1.0)).rgb+texture2D(tLow,vUv+texel312*vec2(-1.0,1.0)).rgb+texture2D(tLow,vUv+texel312*vec2(1.0,1.0)).rgb);
  gl_FragColor=vec4(c/12.0+texture2D(tHigh,vUv).rgb,1.0);
 }`;
const COMPOSITE_FRAG=`
 uniform sampler2D tScene;uniform sampler2D tDepth;uniform sampler2D tAO;uniform sampler2D tBloom;
 uniform float aoOn312;uniform float bloomOn312;uniform float bloomStrength312;uniform float fogOn312;
 uniform mat4 camWorld312;uniform vec3 camPos312;uniform vec3 fogColor312;uniform float fogK312;uniform float fogG312;uniform float fogBase312;uniform float fogAmount312;
 uniform vec3 sunDir312;uniform float sunGlow312;
 varying vec2 vUv;
 ${DEPTH_GLSL}
 float heightDepth312(float yc,float yp,float dist){
  float hc=clamp(yc-fogBase312,-3.0,400.0),hp=clamp(yp-fogBase312,-3.0,400.0),dh=hp-hc;
  float ec=exp(-fogG312*hc),ep=exp(-fogG312*hp);
  float k=abs(dh)>1e-3?(ec-ep)/(fogG312*dh):ec;
  return fogK312*dist*k;
 }
 void main(){
  // La escena llega ya con tono ACES y codificación sRGB (valores de pantalla). Las operaciones siguientes se hacen en ese espacio.
  vec3 col=texture2D(tScene,vUv).rgb;
  float d=texture2D(tDepth,vUv).x;
  float sky=isSky312(d);
  if(aoOn312>0.5&&sky<0.5){
   float ao=texture2D(tAO,vUv).r;
   float lum=dot(col,vec3(0.2126,0.7152,0.0722));
   col*=mix(pow(ao,0.4545),1.0,smoothstep(0.80,1.0,lum));
  }
  if(fogOn312>0.5&&sky<0.5){
   vec3 p=viewPos312(vUv,d);float dist=length(p);
   vec3 dirW=normalize((camWorld312*vec4(p/dist,0.0)).xyz);
   float od=heightDepth312(camPos312.y,camPos312.y+dirW.y*dist,dist);
   float f=(1.0-exp(-od))*fogAmount312;
   vec3 fc=min(fogColor312*(1.0+sunGlow312*pow(max(dot(dirW,sunDir312),0.0),8.0)),vec3(1.0));
   col=mix(col,fc,clamp(f,0.0,0.85));
  }
  if(bloomOn312>0.5)col+=texture2D(tBloom,vUv).rgb*bloomStrength312;
  gl_FragColor=vec4(min(col,vec3(1.0)),1.0);
 }`;
const LEVELS={
 balanced:{aoSamples:10,aoScale:.5,bloomBase:.25,bloomLevels:3,aoRadius:.9,aoStrength:.9,bloomStrength:.55,msaa:4},
 cinematic:{aoSamples:16,aoScale:.5,bloomBase:.5,bloomLevels:4,aoRadius:1.1,aoStrength:1,bloomStrength:.7,msaa:4}
};
const tmpMat=new THREE.Matrix4(),tmpSize=new THREE.Vector2(),tmpVec=new THREE.Vector3(),tmpVec2=new THREE.Vector3(),tmpColor=new THREE.Color();
function pass(material){material.depthTest=false;material.depthWrite=false;material.toneMapped=false;const mesh=new THREE.Mesh(TRIANGLE,material);mesh.frustumCulled=false;const scene=new THREE.Scene();scene.add(mesh);return{material,scene};}
function target(w,h,{depth=false,half=false,samples=0,display=false}={}){
 const rt=new THREE.WebGLRenderTarget(Math.max(1,w|0),Math.max(1,h|0),{type:half?THREE.HalfFloatType:THREE.UnsignedByteType,format:THREE.RGBAFormat,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:depth,samples,generateMipmaps:false});
 if(display){rt.isXRRenderTarget=true;rt.texture.colorSpace=THREE.SRGBColorSpace;rt.texture.internalFormat='RGBA8';}else rt.texture.colorSpace=THREE.NoColorSpace;
 if(depth){rt.depthTexture=new THREE.DepthTexture(Math.max(1,w|0),Math.max(1,h|0));rt.depthTexture.minFilter=rt.depthTexture.magFilter=THREE.NearestFilter;}
 return rt;
}
class Pipeline{
 constructor(renderer){
  this.renderer=renderer;this.level=null;this.size='';this.busy=false;this.failed=false;this.frames=0;this.fallbacks=0;this.checked=false;this.sunCache=new WeakMap();this.gain=1;this.radiusScale=1;this.bloomTexture=null;
  this.original=null;this.targets=null;this.passes=null;
 }
 supported(){
  if(this.supportedCache===undefined){const ext=this.renderer.extensions;try{this.half=Boolean(ext.has('EXT_color_buffer_float')||ext.has('EXT_color_buffer_half_float'));}catch{this.half=false;}this.supportedCache=true;}
  return this.supportedCache;
 }
 build(levelName,w,h){
  this.dispose();
  const L=LEVELS[levelName],samples=Math.min(L.msaa,this.renderer.capabilities.maxSamples||0);
  const aw=Math.max(2,Math.round(w*L.aoScale)),ah=Math.max(2,Math.round(h*L.aoScale));
  const t={scene:target(w,h,{depth:true,samples,display:true}),ao:target(aw,ah),aoBlur:target(aw,ah),down:[],up:[]};
  for(let i=0;i<L.bloomLevels;i++){const f=L.bloomBase*Math.pow(.5,i);t.down.push(target(Math.max(2,Math.round(w*f)),Math.max(2,Math.round(h*f)),{half:this.half}));if(i<L.bloomLevels-1)t.up.push(target(t.down[i].width,t.down[i].height,{half:this.half}));}
  const shader=(frag,uniforms,defines)=>new THREE.ShaderMaterial({vertexShader:VERT,fragmentShader:frag,uniforms,...(defines?{defines}:{})});
  const depthUniforms=()=>({pInv312:{value:new THREE.Matrix4()}});
  const p={
   ao:pass(shader(AO_FRAG,{...depthUniforms(),tDepth:{value:null},proj312:{value:new THREE.Matrix4()},res312:{value:new THREE.Vector2(aw,ah)},radius312:{value:L.aoRadius},strength312:{value:L.aoStrength},fade312:{value:90}},{AO_SAMPLES:L.aoSamples})),
   blur:pass(shader(BLUR_FRAG,{...depthUniforms(),tAO:{value:null},tDepth:{value:null},step312:{value:new THREE.Vector2()}})),
   pre:pass(shader(BLOOM_PRE_FRAG,{tScene:{value:null},tDepth:{value:null},texel312:{value:new THREE.Vector2()},spread312:{value:L.bloomBase<.5?1:.5},threshold312:{value:.93},knee312:{value:.05}})),
   down:pass(shader(BLOOM_DOWN_FRAG,{tSrc:{value:null},texel312:{value:new THREE.Vector2()}})),
   up:pass(shader(BLOOM_UP_FRAG,{tLow:{value:null},tHigh:{value:null},texel312:{value:new THREE.Vector2()}})),
   composite:pass(shader(COMPOSITE_FRAG,{...depthUniforms(),tScene:{value:null},tDepth:{value:null},tAO:{value:null},tBloom:{value:null},aoOn312:{value:1},bloomOn312:{value:1},bloomStrength312:{value:L.bloomStrength},fogOn312:{value:0},camWorld312:{value:new THREE.Matrix4()},camPos312:{value:new THREE.Vector3()},fogColor312:{value:new THREE.Color()},fogK312:{value:0},fogG312:{value:.05},fogBase312:{value:0},fogAmount312:{value:.8},sunDir312:{value:new THREE.Vector3(0,1,0)},sunGlow312:{value:0}}))
  };
  this.targets=t;this.passes=p;this.level=levelName;this.size=w+'x'+h;this.config=L;
 }
 dispose(){
  if(this.targets){const t=this.targets;for(const rt of[t.scene,t.ao,t.aoBlur,...t.down,...t.up]){rt.depthTexture?.dispose();rt.dispose();}}
  if(this.passes)for(const p of Object.values(this.passes))p.material.dispose();
  this.targets=this.passes=null;this.level=null;this.size='';this.bloomTexture=null;
 }
 sun(scene){
  let entry=this.sunCache.get(scene);const count=scene.children.length;
  if(!entry||entry.count!==count||this.frames-entry.frame>120){let best=null;for(const o of scene.children)if(o.isDirectionalLight&&o.visible&&o.intensity>.4&&(!best||o.intensity>best.intensity))best=o;entry={light:best,count,frame:this.frames};this.sunCache.set(scene,entry);}
  return entry.light;
 }
 run(scene,camera,original){
  const renderer=this.renderer,t=this.targets,p=this.passes,L=this.config,info=renderer.info;
  const autoReset=info.autoReset;info.autoReset=false;info.reset();
  try{
   camera.updateMatrixWorld();tmpMat.copy(camera.projectionMatrix).invert();
   renderer.setRenderTarget(t.scene);original(scene,camera);
   const depth=t.scene.depthTexture,pInv=tmpMat,proj=camera.projectionMatrix;
   const useAo=settings.ao,useBloom=settings.bloom;
   const run=(entry,rt)=>{renderer.setRenderTarget(rt);original(entry.scene,PASS_CAMERA);};
   if(useAo){
    const u=p.ao.material.uniforms;u.tDepth.value=depth;u.pInv312.value.copy(pInv);u.proj312.value.copy(proj);
    u.radius312.value=L.aoRadius*this.radiusScale;run(p.ao,t.ao);
    const b=p.blur.material.uniforms;b.pInv312.value.copy(pInv);b.tDepth.value=depth;
    b.tAO.value=t.ao.texture;b.step312.value.set(1/t.ao.width,0);run(p.blur,t.aoBlur);
    b.tAO.value=t.aoBlur.texture;b.step312.value.set(0,1/t.ao.height);run(p.blur,t.ao);
   }
   if(useBloom){
    const pre=p.pre.material.uniforms;pre.tScene.value=t.scene.texture;pre.tDepth.value=depth;pre.texel312.value.set(1/t.scene.width,1/t.scene.height);run(p.pre,t.down[0]);
    const down=p.down.material.uniforms;
    for(let i=1;i<t.down.length;i++){down.tSrc.value=t.down[i-1].texture;down.texel312.value.set(1/t.down[i-1].width,1/t.down[i-1].height);run(p.down,t.down[i]);}
    const up=p.up.material.uniforms;let low=t.down[t.down.length-1];
    for(let i=t.down.length-2;i>=0;i--){up.tLow.value=low.texture;up.tHigh.value=t.down[i].texture;up.texel312.value.set(1/low.width,1/low.height);run(p.up,t.up[i]);low=t.up[i];}
    this.bloomTexture=low.texture;
   }
   const c=p.composite.material.uniforms;
   c.tScene.value=t.scene.texture;c.tDepth.value=depth;c.tAO.value=t.ao.texture;c.tBloom.value=this.bloomTexture||t.down[0].texture;
   c.pInv312.value.copy(pInv);c.aoOn312.value=useAo?1:0;c.bloomOn312.value=useBloom?1:0;c.bloomStrength312.value=L.bloomStrength;
   const fog=scene.fog;let fogOn=settings.fog&&Boolean(fog);
   if(fogOn){
    const far=fog.isFogExp2?Math.min(4/Math.max(fog.density,1e-4),2000):fog.far;
    c.fogK312.value=THREE.MathUtils.clamp(.6/Math.max(far,40),.0002,.002);c.fogColor312.value.copy(fog.color).convertLinearToSRGB();
    const sun=this.sun(scene);
    if(sun){sun.getWorldPosition(tmpVec);sun.target.getWorldPosition(tmpVec2);c.sunDir312.value.copy(tmpVec.sub(tmpVec2)).normalize();c.sunGlow312.value=.55*Math.min(1,sun.intensity/1.5);}else c.sunGlow312.value=0;
   }
   c.fogOn312.value=fogOn?1:0;c.camWorld312.value.copy(camera.matrixWorld);c.camPos312.value.setFromMatrixPosition(camera.matrixWorld);
   run(p.composite,null);
   this.frames++;
  }finally{info.autoReset=autoReset;}
 }
}
function usable(renderer,fx,scene,camera){
 if(fx.busy||fx.failed||!settings.post||!fx.supported())return false;
 if(visualState105().quality==='performance')return false;
 if(renderer.getRenderTarget()!==null||!renderer.autoClear||renderer.xr?.isPresenting)return false;
 if(!camera?.isPerspectiveCamera||renderer.getScissorTest()||renderer.getClearAlpha()<1)return false;
 return true;
}
// gain: factor de exposición para las vistas ajustadas con tono Neutral (ver ACES_GAIN312). radius: escala del radio de la oclusión ambiental.
export function installFx312(renderer,{gain=1,radius=1}={}){
 if(!renderer?.isWebGLRenderer||renderer.fx312)return renderer;
 const fx=new Pipeline(renderer),original=renderer.render.bind(renderer),dispose=renderer.dispose.bind(renderer);
 fx.gain=gain;fx.radiusScale=radius;renderer.fx312=fx;
 renderer.render=function(scene,camera){
  if(fx.busy)return original(scene,camera);
  const post=usable(renderer,fx,scene,camera);
  if(!post&&fx.gain===1)return original(scene,camera);
  const exposure=renderer.toneMappingExposure;renderer.toneMappingExposure=exposure*fx.gain;
  try{
   if(!post)return original(scene,camera);
   const size=renderer.getDrawingBufferSize(tmpSize),w=size.x|0,h=size.y|0;
   if(w<64||h<64||w*h>4096*2304)return original(scene,camera);
   const level=visualState105().quality==='cinematic'?'cinematic':'balanced';
   if(!fx.targets||fx.level!==level||fx.size!==w+'x'+h)fx.build(level,w,h);
   fx.busy=true;
   try{fx.run(scene,camera,original);}
   finally{fx.busy=false;renderer.setRenderTarget(null);}
   if(!fx.checked&&fx.frames>=2){fx.checked=true;if(renderer.info.programs?.some(p=>p.diagnostics&&p.diagnostics.runnable===false)){fx.failed=true;fx.dispose();console.warn('Efectos 312 desactivados: un programa de shader no compiló.');}}
  }catch(error){
   fx.busy=false;fx.failed=true;fx.fallbacks++;try{renderer.setRenderTarget(null);}catch{}fx.dispose();
   console.warn('Efectos 312 desactivados en esta vista:',error?.message||error);
   return original(scene,camera);
  }finally{renderer.toneMappingExposure=exposure;}
 };
 renderer.dispose=function(){fx.dispose();return dispose();};
 return renderer;
}
export function fxStatus312(renderer){const fx=renderer?.fx312;return{aces:status.aces,installed:Boolean(fx),frames:fx?.frames||0,failed:Boolean(fx?.failed),level:fx?.level||null,size:fx?.size||'',settings:fxSettings312()};}
