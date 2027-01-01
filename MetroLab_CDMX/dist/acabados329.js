import * as THREE from 'three';
import {bindWeather336} from './desgaste336.js?v=363';
import {metalPolish352,glassPolish352} from './pulido352.js?v=367';
// Acabados de los trenes (329, pintura semibrillante con desgaste desde la 336). Solo se aplica a modelos de tren (los que pasan por enhanceMetroMaterials y marcan userData.trainFinish329),
// no a andenes, personajes ni equipos. Cada regla busca parecerse a lo que se ve en un tren real:
//  - Pintura de carrocería: esmalte semibrillante (poca capa transparente, rugosidad media, sin metal) con el desgaste de desgaste336.js.
//  - Acero cepillado, cromo y molduras pulidas: más reflejo del entorno y rugosidad más baja; el acero oscuro no se queda negro.
//  - Vidrios: translúcidos de frente y más reflectantes en ángulos rasantes (efecto Fresnel), con tinte propio.
// Los valores son puntos de partida ajustados a ojo; la verificación es en software (sin GPU) y no mide fotorrealismo ni fluidez.

const strip=s=>(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const BODY_PAINT=/laca|esmalte|naranja|bermellon|pintura (?:gris|plata|blanca|de puerta)|pintura exterior|chapa/;
const GLASS_TINT=/tinte|parabrisas|vidrio|cristal|glass/;
const SHINY_TRIM=/cromad|pulid|pasamanos/;
const LUSTROUS=/lustros/;   // molduras de pintura o satín brillante: conservan su metal propio y solo ganan reflejo

// Nombre -> categoría del pipeline de realismo para los materiales que la regla general no reconoce (laca, tintes, molduras lustrosas).
export function trainKind329(material){
 const n=strip(material.name);
 if(/^cinta|hule|burlete/.test(n))return null;
 if(/neumatico|llanta/.test(n))return'rubber';
 if(/butaca/.test(n))return'seat';
 if(/aislador|ceramic|porcelana/.test(n))return'ceramic';
 if(/^faro|lente de|pulsador|^luz (?:roja|verde|ambar)/.test(n)&&!material.transparent)return'ceramic';   // lentes y botones: plástico liso y brillante
 if(SHINY_TRIM.test(n)&&!material.transparent)return'polished';
 if(/laca|esmalte/.test(n))return'paint';
 return null;
}
// Los materiales con capa transparente o índice de refracción necesitan la clase física.
export function trainNeedsPhysical329(material,kind){
 const n=strip(material.name);
 return kind==='paint'||kind==='glass'||(material.transparent&&GLASS_TINT.test(n))||(BODY_PAINT.test(n)&&kind!=='panel');
}

// Vidrio: la opacidad sube con el ángulo de visión. De frente se ve a través; de lado refleja el entorno.
const bound=new WeakSet();
function fresnelGlass(material){
 if(bound.has(material))return;bound.add(material);
 const prior=material.onBeforeCompile,priorKey=material.customProgramCacheKey;
 material.onBeforeCompile=function(shader,renderer){
  prior.call(this,shader,renderer);
  shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
   {
    float cosView329=clamp(dot(normal,normalize(vViewPosition)),0.0,1.0);
    float fres329=pow(1.0-cosView329,4.0);
    diffuseColor.a=clamp(diffuseColor.a+(1.0-diffuseColor.a)*(0.04+0.78*fres329),0.0,1.0);
   }
   #include <opaque_fragment>`);
 };
 material.customProgramCacheKey=function(){return priorKey.call(this)+'|glass329';};
}

const luminance=c=>.2126*c.r+.7152*c.g+.0722*c.b;
// Ajuste final de un material ya refinado por refineMaterials110. Devuelve el mismo material.
function trainFinishBase329(m,kind,original){
 const n=strip(m.name||original?.name);
 const t=m.userData||(m.userData={});
 // Piezas que el modelo trae con metal propio (marcos de ventana, puertas metálicas, rejillas) y que la regla general dejó en plástico liso.
 if(original&&original.metalness>=.35&&!m.transparent&&(kind==='panel'||kind==='mineral'||kind==='preserved'||!kind)&&!/pupitre|consola/.test(n)){
  m.metalness=original.metalness;m.roughness=m.roughnessMap?Math.max(.3,Math.min(1,(original.roughness||.35)/.54)):Math.min(original.roughness||.35,.4);
  if(m.isMeshPhysicalMaterial)m.clearcoat=0;m.envMapIntensity=1.05;t.finish329='authored-metal';m.needsUpdate=true;return m;
 }
 if(m.transparent&&GLASS_TINT.test(n)&&!m.map){
  m.metalness=0;m.roughness=Math.min(m.roughness,.06);m.envMapIntensity=1.35;
  if(m.isMeshPhysicalMaterial){m.ior=1.52;m.specularIntensity=1;}
  m.depthWrite=false;fresnelGlass(m);t.finish329='glass';m.needsUpdate=true;return m;
 }
 if(/plata|aluminio/.test(n)&&!m.transparent&&m.isMeshPhysicalMaterial){   // carrocería de acero inoxidable o aluminio sin pintar (NM-02)
  m.metalness=.58;m.roughnessMap=null;m.roughness=.36;m.clearcoat=.15;m.clearcoatRoughness=.2;m.envMapIntensity=1.15;t.finish329='silver-body';m.needsUpdate=true;return m;
 }
 if(LUSTROUS.test(n)&&!m.transparent){m.envMapIntensity=1.3;if(!m.roughnessMap)m.roughness=Math.min(m.roughness,.22);t.finish329='lustrous';m.needsUpdate=true;return m;}
 if(SHINY_TRIM.test(n)&&!m.transparent&&m.metalness>.3){
  m.metalness=Math.max(m.metalness,.92);m.roughness=m.roughnessMap?.55:Math.min(m.roughness,.16);m.envMapIntensity=1.45;t.finish329='trim';m.needsUpdate=true;return m;
 }
 if(kind==='polished'){m.roughness=m.roughnessMap?.62:Math.min(m.roughness,.14);m.envMapIntensity=1.4;t.finish329='chrome';m.needsUpdate=true;return m;}
 if(kind==='brushed'){m.roughness=m.roughnessMap?.78:Math.min(m.roughness,.3);m.envMapIntensity=1.05;t.finish329='brushed';m.needsUpdate=true;return m;}
 if(kind==='steel'){
  m.roughness=m.roughnessMap?.78:Math.min(m.roughness,.3);m.envMapIntensity=.95;
  if(luminance(m.color)<.3)m.color.multiplyScalar(Math.min(1.7,.3/Math.max(.05,luminance(m.color))));   // el acero oscuro refleja poco y se veía negro
  t.finish329='steel';m.needsUpdate=true;return m;
 }
 if(kind==='cast'){m.envMapIntensity=.8;t.finish329='cast';m.needsUpdate=true;return m;}
 if(kind==='copper'){m.roughness=m.roughnessMap?.72:Math.min(m.roughness,.26);m.envMapIntensity=1.1;t.finish329='copper';m.needsUpdate=true;return m;}
 if((kind==='paint'||BODY_PAINT.test(n))&&kind!=='seat'&&!/asiento|butaca|banca/.test(n)&&m.isMeshPhysicalMaterial&&!/pupitre|alarma|equipo|cabina147|luminaria/.test(n)){
  // 336: la laca salía como plástico (capa transparente casi total, rugosidad baja, pigmento metálico y el mismo tono en todo el costado).
  // Esmalte semibrillante: poca capa transparente, rugosidad media, sin metal; el desgaste (desgaste336.js) rompe la uniformidad.
  const body=/laca|naranja|bermellon|esmalte|pintura exterior|pintura (?:plata|blanca)/.test(n),roof=/techo/.test(n);
  if(body){m.clearcoat=.24;m.clearcoatRoughness=.22;m.roughnessMap=null;m.roughness=.46;m.metalness=0;m.envMapIntensity=.8;}
  else{m.clearcoat=roof?.05:.10;m.clearcoatRoughness=.34;if(m.roughnessMap)m.roughness=.85;else m.roughness=roof?.62:.55;m.metalness=roof?.02:.05;m.envMapIntensity=roof?.7:.78;}
  m.clearcoatNormalScale?.setScalar(.012);if(m.normalMap&&!t.grain329){m.normalScale.multiplyScalar(.4);t.grain329=true;}   // la pintura de tren es lisa: se baja el grano de cáscara de naranja
  bindWeather336(m,roof?'roof':body?'body':'door',{light:/fm86|fm95a|fe10/.test(n)});   // el techo se ensucia por arriba (coordenadas x, z), no por altura
  t.finish329=body?'body-paint':'paint';m.needsUpdate=true;return m;
 }
 return m;
}

// 352: pulido de metal y vidrio sobre lo que la función anterior ya clasificó (userData.finish329).
export function trainFinish329(m,kind,original){
 const r=trainFinishBase329(m,kind,original),f=r?.userData?.finish329;
 if(f==='glass')return glassPolish352(r);
 return metalPolish352(r,f);
}
