import * as THREE from 'three';

export function stationIdFromModel292(path) {
 const match = path.match(/\/L([18])_(\d{2})_/);
 return match ? `L${match[1]}-${match[2]}` : null;
}

// GLB station names are meshes, not DOM labels. Replace the lettering at its
// authored location before batching so each sign follows the wall cutaway.
export function neutralStationSigns292(root, id) {
 const number = id?.match(/^L[18]-(\d{2})$/)?.[1];
 if (!number || root.userData.neutralSigns292) return;
 root.userData.neutralSigns292 = true;
 root.updateMatrixWorld(true);

 const signs = [];
 const obsolete = [];
 root.traverse(mesh => {
  if (!mesh.isMesh) return;
  const {name, userData} = mesh;
  const original = userData.texto_original?.trim() || '';
  if (/L[IÍ]NEA\s+\d+|SALIDA|INCENDIO/i.test(original)) return;
  if (original && (userData.cartel_despejado_revision || /^Rotulo_/i.test(name))) {
   const first = /^(PANTITL[AÁ]N|GARIBALDI)$/i.test(original);
   const last = /^(OBSERVATORIO|CONSTITUCI[OÓ]N (DE )?1917)$/i.test(original);
   const destination = !userData.cartel_despejado_revision && (first || last);
   signs.push({
    bounds: new THREE.Box3().setFromObject(mesh),
    caption: destination ? `HACIA ${first ? '01' : id[1] === '1' ? '20' : '19'}` : number,
    destination
   });
   obsolete.push(mesh);
  } else if (/^(Pictograma|Cartel[_ ]|Letrero[_ ](?:exclusivo|superior)|Marca_piso_VIAJA|Fragmento[_ ]mural|Mural[_ ]de[_ ]estacion)/i.test(name)) {
   obsolete.push(mesh);
  }
 });

 for (const mesh of obsolete) mesh.removeFromParent();
 if (!signs.length || typeof document === 'undefined') return;
 const materials = new Map();
 const numberGeometry = new THREE.PlaneGeometry(1.28, .64);
 const directionGeometry = new THREE.PlaneGeometry(1.28, .36);
 for (const {bounds, caption, destination} of signs) {
  if (!materials.has(caption)) {
   const canvas = document.createElement('canvas');
   canvas.width = 256;
   canvas.height = destination ? 72 : 128;
   const ctx = canvas.getContext('2d');
   ctx.fillStyle = '#20313a';
   ctx.fillRect(0, 0, canvas.width, canvas.height);
   ctx.fillStyle = '#f5f6f3';
   ctx.textAlign = 'center';
   ctx.textBaseline = 'middle';
   ctx.font = `bold ${destination ? 40 : 91}px system-ui, sans-serif`;
   ctx.fillText(caption, canvas.width / 2, canvas.height / 2);
   const map = new THREE.CanvasTexture(canvas);
   map.colorSpace = THREE.SRGBColorSpace;
   materials.set(caption, new THREE.MeshBasicMaterial({map, name: 'Numeración de andén'}));
  }
  const center = bounds.getCenter(new THREE.Vector3());
  const side = center.z < 0 ? -1 : 1;
  center.z = side < 0 ? bounds.max.z + .015 : bounds.min.z - .015;
  const sign = new THREE.Mesh(destination ? directionGeometry : numberGeometry, materials.get(caption));
  sign.name = 'Número de estación';
  sign.position.copy(root.worldToLocal(center));
  sign.rotation.y = side > 0 ? Math.PI : 0;
  sign.userData.componente = 'pared';
  root.add(sign);
 }
}
