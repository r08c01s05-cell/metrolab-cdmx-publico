import * as THREE from 'three';
// Desgaste de pintura 336. La laca de los trenes salía lisa y uniforme, con el mismo tono en todo el costado: eso es lo que la hacía
// parecer plástico. Aquí se le agrega, solo a la pintura de carrocería, techo y puertas de los modelos de tren:
//  - variación de tono por paneles y por zonas (pintura repasada, descolorida por el sol en la parte alta),
//  - vetas verticales de agua sucia bajo el techo y las ventanas,
//  - mugre de la parte baja, más fuerte cerca de los bogies,
//  - rugosidad que cambia con el desgaste (la pintura sucia o descolorida brilla menos).
// El patrón se calcula en el shader con ruido procedural a partir de la posición del vértice en el marco del coche (atributo carPos336),
// así que queda fijo sobre la pieza aunque el tren se mueva, gire o se abra en despiece. A distancia el detalle fino se desvanece.
// Los valores son puntos de partida ajustados a ojo; la verificación es en software (sin GPU) y no mide fotorrealismo ni fluidez.

const PROFILES={
 body:'#define W336_BODY\n#define W_TONE 1.0\n#define W_STREAK 1.0\n#define W_GRIME 1.0\n',
 door:'#define W336_BODY\n#define W_TONE 0.55\n#define W_STREAK 0.75\n#define W_GRIME 1.15\n',
 roof:'#define W336_ROOF\n#define W_TONE 1.0\n#define W_STREAK 1.0\n#define W_GRIME 1.0\n#define W_DARK 1.0\n'
};
// Desgaste ligero (FM-86): la misma pintura con mucha menos mugre, vetas y oscurecimiento del techo. Se pide con bindWeather336(m,perfil,{light:true}).
const LIGHT={
 body:'#define W336_BODY\n#define W_TONE 0.6\n#define W_STREAK 0.3\n#define W_GRIME 0.26\n',
 door:'#define W336_BODY\n#define W_TONE 0.4\n#define W_STREAK 0.3\n#define W_GRIME 0.32\n',
 roof:'#define W336_ROOF\n#define W_TONE 0.6\n#define W_STREAK 0.3\n#define W_GRIME 0.3\n#define W_DARK 0.3\n'
};

const VERTEX_DECL=`
 attribute vec3 carPos336;
 attribute vec3 carNrm336;
 varying vec3 vCar336;
 varying vec3 vCarN336;`;

const FRAGMENT_DECL=`
 varying vec3 vCar336;
 varying vec3 vCarN336;
 float wRough336=0.0;
 float h336(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 float n336(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(h336(i),h336(i+vec2(1.0,0.0)),f.x),mix(h336(i+vec2(0.0,1.0)),h336(i+vec2(1.0,1.0)),f.x),f.y);}
 float f336(vec2 p){float a=0.5,s=0.0;for(int i=0;i<3;i++){s+=a*n336(p);p=p*2.07+vec2(17.3,9.1);a*=0.5;}return s*1.14;}
 vec3 weather336(vec3 base,float viewDist){
  vec3 c=vCar336;
  vec3 an=abs(normalize(vCarN336+vec3(1e-5)));
  float lod=1.0-smoothstep(18.0,55.0,viewDist);
  float lum=dot(base,vec3(0.2126,0.7152,0.0722));
  #ifdef W336_ROOF
   vec2 uv=vec2(c.x,c.z)+vec2(3.1,0.0);
   float tone=f336(uv*vec2(0.5,1.1)+9.0);
   float blot=smoothstep(0.48,0.76,f336(uv*vec2(0.9,2.3)+31.0));
   float edge=smoothstep(0.65,1.25,abs(c.z));
   float streak=smoothstep(0.50,0.85,f336(vec2(uv.x*8.0,uv.y*0.7)+2.0))*lod;
   vec3 col=base*(1.0-W_DARK*(0.34-0.24*tone));
   float dirty=clamp((0.34*blot+0.42*edge+0.28*streak*W_STREAK)*W_GRIME,0.0,0.8);
   col=mix(col,col*0.42+vec3(0.05,0.045,0.04),dirty);
   wRough336=0.22+0.22*blot+0.16*edge+(f336(uv*vec2(45.0,30.0))-0.5)*0.12*lod;
   return col;
  #else
   float side=step(0.0,c.z);
   vec2 uv=vec2(c.x*an.z+c.z*an.x+side*7.3,c.y);
   float up=c.y;
   float tone=f336(uv*vec2(0.55,0.9)+3.7);
   float tone2=f336(uv*vec2(2.3,3.2)+11.0);
   float fade=smoothstep(2.2,3.4,up);
   float streakN=f336(vec2(uv.x*15.0,uv.y*0.55)+5.0);
   float streak=smoothstep(0.50,0.80,streakN)*smoothstep(1.7,3.3,up)*lod*W_STREAK;
   float g=1.0-smoothstep(1.30,2.30,up);
   g*=0.45+0.95*f336(uv*vec2(2.5,5.0)+21.0);
   float bogie=exp(-pow((abs(c.x)-5.7)/1.7,2.0))*(1.0-smoothstep(1.3,1.95,up));
   g=clamp((g+bogie*0.5)*W_GRIME,0.0,1.0);
   vec3 col=base*(1.0+((tone-0.5)*0.17+(tone2-0.5)*0.07)*W_TONE);
   col=mix(col,vec3(lum)*vec3(1.05,1.0,0.92),0.10);
   col=mix(col,col*vec3(1.07,1.05,1.0)+0.02,fade*0.32*(0.4+tone)*W_TONE);
   col*=1.0-0.20*streak;
   col=mix(col,col*0.30+vec3(0.16,0.145,0.125)*0.55,clamp(g*0.70,0.0,0.80));
   wRough336=(0.10*(tone-0.5)+0.20*fade)*W_TONE+0.24*streak+0.36*g+(f336(uv*vec2(60.0,35.0))-0.5)*0.14*lod;
   return col;
  #endif
 }`;

const bound=new WeakSet();
// Agrega el desgaste a un material de pintura. `profile`: 'body' (laca de carrocería), 'door' (hojas de puerta) o 'roof' (techo).
export function bindWeather336(material,profile='body',{light=false}={}){
 if(!PROFILES[profile]||bound.has(material))return material;bound.add(material);
 const prior=material.onBeforeCompile,priorKey=material.customProgramCacheKey;
 material.onBeforeCompile=function(shader,renderer){
  prior.call(this,shader,renderer);
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>'+VERTEX_DECL).replace('#include <begin_vertex>','#include <begin_vertex>\n vCar336=carPos336;\n vCarN336=carNrm336;');
  shader.fragmentShader=(light?LIGHT:PROFILES)[profile]+shader.fragmentShader.replace('#include <common>','#include <common>'+FRAGMENT_DECL)
   .replace('#include <color_fragment>','#include <color_fragment>\n diffuseColor.rgb=weather336(diffuseColor.rgb,length(vViewPosition));')
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n roughnessFactor=clamp(roughnessFactor+wRough336,0.04,1.0);');
 };
 material.customProgramCacheKey=function(){return priorKey.call(this)+'|weather336:'+profile+(light?':light':'');};
 (material.userData||(material.userData={})).weather336=profile;
 if(light)material.userData.weatherLight336=true;   // se escribe en el mismo objeto: quien llama puede tener una referencia a userData
 material.needsUpdate=true;return material;
}
// Material.clone() no copia onBeforeCompile (ver inheritSurfaceDetail205).
export function inheritWeather336(source,clone){const profile=source?.userData?.weather336;return profile?bindWeather336(clone,profile,{light:!!source.userData.weatherLight336}):clone;}

// Atributos de posición y normal en el marco del coche para las mallas con desgaste. Se llama una vez al cargar el modelo de tren.
export function addCarFrame336(root){
 root.updateMatrixWorld(true);
 const inverse=new THREE.Matrix4().copy(root.matrixWorld).invert(),rel=new THREE.Matrix4(),normalMatrix=new THREE.Matrix3(),v=new THREE.Vector3();let meshes=0;
 root.traverse(mesh=>{
  if(!mesh.isMesh||mesh.isInstancedMesh||mesh.isSkinnedMesh)return;
  if(![].concat(mesh.material).some(m=>m?.userData?.weather336))return;
  let geometry=mesh.geometry;
  const position=geometry.attributes.position,normal=geometry.attributes.normal;
  if(!position||!normal)return;
  rel.copy(inverse).multiply(mesh.matrixWorld);
  const key=rel.elements.map(x=>x.toFixed(4)).join(',');
  if(geometry.userData.carFrame336){if(geometry.userData.carFrame336===key)return;geometry=mesh.geometry=geometry.clone();}
  normalMatrix.getNormalMatrix(rel);
  const pos=new Float32Array(position.count*3),nrm=new Float32Array(position.count*3);
  for(let i=0;i<position.count;i++){
   v.fromBufferAttribute(position,i).applyMatrix4(rel);pos[i*3]=v.x;pos[i*3+1]=v.y;pos[i*3+2]=v.z;
   v.fromBufferAttribute(normal,i).applyMatrix3(normalMatrix).normalize();nrm[i*3]=v.x;nrm[i*3+1]=v.y;nrm[i*3+2]=v.z;
  }
  geometry.setAttribute('carPos336',new THREE.BufferAttribute(pos,3));
  geometry.setAttribute('carNrm336',new THREE.BufferAttribute(nrm,3));
  geometry.userData.carFrame336=key;meshes++;
 });
 return meshes;
}
