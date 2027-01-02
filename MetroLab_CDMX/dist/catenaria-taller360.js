// Catenaria en la vista del taller (revisión 360) para los trenes con pantógrafo: FE-07, FM-86, FM-95A (Línea A) y FE-10 (Línea 12).
// Es un tramo corto de la catenaria del patio (catenaria351.js) que se mueve junto con el coche, de modo que al girar la vista el hilo sigue sobre el pantógrafo.
// Sólo se dibuja en el coche que lleva el pantógrafo, y se oculta al despiezar, aislar una pieza o mirar el interior.
import * as THREE from 'three';
import {catenary351,CATENARY_LINES351} from './catenaria351.js?v=366';

const LINE360=Object.freeze({FE07:'A',FM86:'A',FM95A:'A',FE10:'12'});
const SPAN360=Object.freeze({zStart:12,zEnd:-12});

export function removeCatenary360(viewer){
  const g=viewer?.catenary360;if(!g)return;
  viewer.scene.remove(g);g.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose();}});viewer.catenary360=null;
}

export function mountCatenary360(viewer,source,model){
  removeCatenary360(viewer);
  const line=LINE360[model];if(!line)return null;
  let hasPantograph=false;source.traverse(o=>{if(o.isMesh&&/pantografo/i.test(o.name))hasPantograph=true;});
  if(!hasPantograph)return null;
  const wires=CATENARY_LINES351[line].wires,inner=catenary351({x:0,zStart:SPAN360.zStart,zEnd:SPAN360.zEnd,wires});
  inner.rotation.y=Math.PI/2; // el tramo corre a lo largo del coche (eje x del modelo)
  const g=new THREE.Group();g.name='Catenaria taller 360';g.add(inner);g.matrixAutoUpdate=false;
  viewer.scene.add(g);viewer.catenary360=g;return g;
}

export function followCatenary360(viewer,{hidden=false}={}){
  const g=viewer.catenary360;if(!g)return;
  g.matrix.copy(viewer.root.matrixWorld);g.matrixWorldNeedsUpdate=true;g.visible=viewer.root.visible&&!hidden;
}
