import * as THREE from 'three';
// Pulido 352: acabado de metal y vidrio de todos los trenes.
// Hasta la 351 el acero salía con una rugosidad uniforme: reflejaba igual en toda la pieza y se veía como plástico gris. Aquí se le suma,
// solo en los materiales que acabados329.js ya clasificó como metal:
//  - vetas de cepillado finas (acero cepillado, inoxidable, satinado) o casi nulas (cromo y pasamanos pulidos),
//  - manchas anchas de rugosidad y un leve oscurecimiento donde el metal se opaca (fundición, bogies, enganches),
//  - un piso de luminosidad para que el acero oscuro conserve reflejo y no se vea negro,
//  - en el vidrio, una segunda capa de brillo y una película de polvo muy tenue.
// El patrón se calcula en el shader con la posición local del vértice, así que queda fijo sobre la pieza aunque el tren gire o se abra en despiece,
// y se desvanece con la distancia para que no parpadee. Los valores son puntos de partida ajustados a ojo;
// la verificación es en software (sin GPU) y no mide fotorrealismo ni fluidez.

// perfil: [amplitud de vetas, amplitud de manchas, oscurecimiento, rugosidad mínima, rugosidad máxima, metal mínimo, luminosidad mínima, reflejo del entorno]
const PROFILES={
 'brushed':[.30,.10,.07,.20,.52,.93,.42,1.35],
 'steel':[.24,.12,.09,.22,.56,.92,.38,1.25],
 'authored-metal':[.22,.10,.06,.22,.55,.88,.36,1.2],
 'chrome':[.05,.04,.03,.06,.22,.98,.62,1.6],
 'trim':[.06,.05,.03,.08,.24,.97,.6,1.55],
 'cast':[.26,.20,.16,.38,.78,.70,.22,1.0],
 'copper':[.16,.10,.10,.22,.46,.90,.40,1.3]
};
const VERTEX_DECL=`
 varying vec3 vP352;
 varying vec3 vN352;`;
const FRAGMENT_DECL=`
 varying vec3 vP352;
 varying vec3 vN352;
 float h352(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 float n352(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(h352(i),h352(i+vec2(1.0,0.0)),f.x),mix(h352(i+vec2(0.0,1.0)),h352(i+vec2(1.0,1.0)),f.x),f.y);}`;

function shaderBlock(p){
 const f=v=>v.toFixed(3);
 return `
  {
   vec3 an352=abs(normalize(vN352+vec3(1e-5)));
   vec2 uv352=(an352.y>=an352.x&&an352.y>=an352.z)?vP352.xz:((an352.x>=an352.z)?vP352.zy:vP352.xy);
   float lod352=1.0-smoothstep(7.0,30.0,length(vViewPosition));
   float lines352=n352(vec2(uv352.x*3.0,uv352.y*260.0))*0.6+n352(vec2(uv352.x*9.0,uv352.y*620.0))*0.4;
   float blot352=n352(uv352*2.3+vec2(3.7,1.9))*0.65+n352(uv352*7.1+vec2(8.2,4.4))*0.35;
   roughnessFactor=clamp(roughnessFactor+(lines352-0.5)*${f(p[0])}*lod352+(blot352-0.5)*${f(p[1])},${f(p[3])},${f(p[4])});
   diffuseColor.rgb*=1.0-${f(p[2])}*smoothstep(0.5,0.85,blot352);
  }`;
}

const bound=new WeakSet();
function bindMetal(material,kind){
 if(bound.has(material))return;bound.add(material);
 const p=PROFILES[kind];
 const prior=material.onBeforeCompile,priorKey=material.customProgramCacheKey;
 material.onBeforeCompile=function(shader,renderer){
  prior.call(this,shader,renderer);
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>'+VERTEX_DECL).replace('#include <begin_vertex>','#include <begin_vertex>\n vP352=position;vN352=normal;');
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>'+FRAGMENT_DECL).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>'+shaderBlock(p));
 };
 material.customProgramCacheKey=function(){return priorKey.call(this)+'|metal352-'+kind;};
}

const luminance=c=>.2126*c.r+.7152*c.g+.0722*c.b;

// Se llama desde trainFinish329 con la categoría que esa función ya puso en userData.finish329. Devuelve el mismo material.
export function metalPolish352(m,kind){
 const p=PROFILES[kind];
 if(!p||m.transparent)return m;
 const t=m.userData||(m.userData={});
 if(t.polish352)return m;
 t.polish352=kind;
 m.metalness=Math.max(m.metalness,p[5]);
 if(!m.roughnessMap)m.roughness=Math.min(Math.max(m.roughness,p[3]),p[4]);
 const lum=luminance(m.color);
 if(lum<p[6]&&lum>.001)m.color.multiplyScalar(Math.min(2.2,p[6]/lum));
 m.envMapIntensity=Math.max(m.envMapIntensity||1,p[7]);
 if(m.isMeshPhysicalMaterial&&(kind==='chrome'||kind==='trim')){m.clearcoat=Math.max(m.clearcoat||0,.18);m.clearcoatRoughness=.08;}
 bindMetal(m,kind);
 m.needsUpdate=true;
 return m;
}

// Vidrio: segunda capa de brillo (capa transparente casi lisa) y polvo tenue. Se llama desde trainFinish329 cuando la categoría es 'glass'.
const glassBound=new WeakSet();
export function glassPolish352(m){
 const t=m.userData||(m.userData={});
 if(t.polish352)return m;
 t.polish352='glass';
 if(m.isMeshPhysicalMaterial){m.clearcoat=Math.max(m.clearcoat||0,.55);m.clearcoatRoughness=.035;m.specularIntensity=1;m.envMapIntensity=Math.max(m.envMapIntensity||1,1.5);}
 if(!glassBound.has(m)){
  glassBound.add(m);
  const prior=m.onBeforeCompile,priorKey=m.customProgramCacheKey;
  m.onBeforeCompile=function(shader,renderer){
   prior.call(this,shader,renderer);
   shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>'+VERTEX_DECL).replace('#include <begin_vertex>','#include <begin_vertex>\n vP352=position;vN352=normal;');
   shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>'+FRAGMENT_DECL).replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
    {
     vec3 an352=abs(normalize(vN352+vec3(1e-5)));
     vec2 uv352=(an352.y>=an352.x&&an352.y>=an352.z)?vP352.xz:((an352.x>=an352.z)?vP352.zy:vP352.xy);
     float dust352=n352(uv352*9.0)*0.6+n352(uv352*31.0)*0.4;
     float lod352=1.0-smoothstep(5.0,22.0,length(vViewPosition));
     diffuseColor.a=clamp(diffuseColor.a+0.035*dust352*lod352,0.0,1.0);
    }`);
  };
  m.customProgramCacheKey=function(){return priorKey.call(this)+'|glass352';};
 }
 m.needsUpdate=true;
 return m;
}

export const POLISH352=Object.freeze({kinds:Object.keys(PROFILES)});
