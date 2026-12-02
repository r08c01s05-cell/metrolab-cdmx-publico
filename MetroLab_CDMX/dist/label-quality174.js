import * as T from 'three';
const cache=new Map();
const numbers=Array.from({length:20},(_,i)=>String(i+1).padStart(2,'0'));
function canvasTexture(key,width,height,paint){if(cache.has(key))return cache.get(key);const c=document.createElement('canvas');if(!c.getContext)return null;c.width=width;c.height=height;const x=c.getContext('2d');if(!x?.fillText)return null;x.fillStyle='#f6f5ef';x.fillRect(0,0,width,height);paint(x,width,height);const map=new T.CanvasTexture(c);map.name='Impresión nítida174 '+key;map.colorSpace=T.SRGBColorSpace;map.minFilter=T.LinearMipmapLinearFilter;map.magFilter=T.LinearFilter;map.anisotropy=8;map.userData.quality100Shared=true;cache.set(key,map);return map;}
export function improveLabels174(root){
 if(root.userData.labels174)return;
 root.userData.labels174=true;
 const identifiers=[];
 root.traverse(o=>{if(o.isMesh&&/^exterior__Bandera[ _]blanco/i.test(o.name))identifiers.push(o);});
 for(const o of identifiers)o.removeFromParent();
 if(typeof document==='undefined')return;
 const mats=new Map();
 root.traverse(o=>{if(!o.isMesh||Array.isArray(o.material))return;const original=o.material,n=original.name||'';if(!/mapa movilidad interior53|recorrido superior L153|asientos preferentes53|rotulo interfono53|panel lateral mapa53/i.test(n+' '+o.name))return;
 let m=mats.get(original);if(!m){m=original.clone();m.name=/panel lateral mapa53/i.test(o.name)?'Marco mate de cartel174':n;m.metalness=0;m.roughness=.74;m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-1;
 if(/Recorrido superior L153/.test(n))m.map=canvasTexture('linea1',2560,320,(x,w,h)=>{x.fillStyle='#242b2d';x.font='500 32px Arial';x.fillText('LÍNEA 1',55,40);x.strokeStyle='#d92d8b';x.lineWidth=12;x.beginPath();x.moveTo(65,90);x.lineTo(w-215,90);x.stroke();numbers.forEach((s,i)=>{const px=65+i*(w-280)/(numbers.length-1);x.fillStyle='#d92d8b';x.beginPath();x.arc(px,90,10,0,Math.PI*2);x.fill();x.save();x.translate(px-3,117);x.fillStyle='#202426';x.font='bold 33px Arial';x.fillText(s,0,0);x.restore();});})||m.map;
 if(/Mapa movilidad interior53/.test(n)&&m.map?.image){m.map=canvasTexture('mapa-red',768,960,(x,w)=>{
  x.fillStyle='#25323a';x.font='bold 42px Arial';x.fillText('RECORRIDO · LÍNEA 1',44,83);
  for(const [i,station] of numbers.entries()){const col=Math.floor(i/10),row=i%10,px=74+col*365,py=173+row*73;
   x.fillStyle='#aa286e';x.fillRect(px,py-20,20,20);x.fillStyle='#25323a';x.font='bold 38px Arial';x.fillText(station,px+42,py);}
 })||m.map;}
 if(m.map){m.map.anisotropy=8;m.map.minFilter=T.LinearMipmapLinearFilter;m.map.magFilter=T.LinearFilter;m.map.colorSpace=T.SRGBColorSpace;}m.userData.print174=true;mats.set(original,m);}o.material=m;
 });
}
