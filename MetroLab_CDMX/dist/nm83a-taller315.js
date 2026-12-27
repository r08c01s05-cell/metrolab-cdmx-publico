// NM-83A (Línea 3) en el patio y el taller.
// Por ahora comparte los archivos de coche del NM-79 (misma familia Concarril, 2.50 m de ancho y 3.60 m de alto
// según la ficha del STC). Cada tren carga su propia copia de materiales, de modo que el NM-83A se pueda afinar
// con fotografías sin tocar al NM-79.
export const NM83A_ID='NM83A';
export const ASSET_BASE315={NM83A:'NM79'};
// Trenes sin las cerraduras de testero (equipo observado en la Línea 8).
export const NO_LOCKS315=new Set(['NM22','NM83A']);
export const NM83A_DESCRIPTION='Línea 3 · Indios Verdes a Universidad. Modelo visual derivado del NM-79, de la misma familia Concarril. El frente y los detalles propios del NM-83A todavía no se han verificado con fotografías. Sin las cerraduras de testero de la Línea 8.';

export function assetBase315(id){return ASSET_BASE315[id]||id;}

// Quita del coche lo que pertenece a otra línea (las cerraduras de testero L8).
export function prepareAsset315(scene,id){
  if(!NO_LOCKS315.has(id)||id==='NM22')return scene;
  const doomed=[];
  scene.traverse(node=>{if(node.userData?.familia_visual==='lock92'||/^Cerradura_testero_L8/.test(node.name||''))doomed.push(node);});
  for(const node of doomed)node.removeFromParent();
  return scene;
}

// Mensaje cuando el tren todavía no se puede conducir u observar en la red; cadena vacía si sí se puede.
export function entryBlock315(model,mode){
  if(model==='NM02'&&mode==='operator')return 'El NM-02 todavía no tiene cabina de conducción. Para conducir, elige NM-22, NM-79 o MP-82.';
  if(model===NM83A_ID)return 'La Línea 3 todavía no está en la red del simulador, así que el NM-83A solo se puede revisar en el taller. Para conducir u observar la red, elige NM-22, NM-79, MP-82 o NM-02.';
  return '';
}
