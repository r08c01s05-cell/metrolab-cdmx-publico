// Read both generations of passenger catalog; never request retired asset files.
// Elenco 296: los pasajeros son ahora el elenco propio (elenco296.js); los modelos anteriores quedan
// en el repositorio para las pruebas históricas pero ya no se cargan.
import {ELENCO296} from './elenco296.js?v=296';
// Realismo 224: the bald man in a suit (hitman_walk138) is retired: it reads as a well-known
// video game character rather than an ordinary commuter. Old catalogs that list it are skipped.
const RETIRED224=new Set(['pasajero_hitman138','hombre_joe137','mujer_aprobada137','estudiante_hombre137','estudiante_mujer137','nino_hoodie138','madre_infante138','pasajera_kamala138']);
export const PASSENGERS145=ELENCO296.map(r=>({...r}));
const legacy={personaje_metro_rig:0,personaje_femenino119:1,personaje_metro_adolescente:2,personaje_metro_madre_nino:3};
export function passengerManifest145(records){if(!Array.isArray(records)||!records.length)throw Error('Catálogo vacío');const seen=new Set(),out=[];for(const r of records){if(!r||!r.name||RETIRED224.has(r.name)||/hitman_walk138/.test(r.url||''))continue;const current=PASSENGERS145.find(p=>p.name===r.name);const n=current?{...current}:Object.hasOwn(legacy,r.name)?{...PASSENGERS145[legacy[r.name]]}:{...r};if(n.url==='./models/personajes/mujer_walk137.glb.gz'&&n.kind137!=='child'){n.url='./models/personajes/kamala_walk138.glb.gz';delete n.newFemale119;}if(!/^\.\/models\/personajes\/[^/?]+\.glb(?:\.gz)?$/.test(n.url||'')||seen.has(n.name))continue;seen.add(n.name);out.push(n);}if(!out.length)throw Error('Catálogo sin modelos compatibles');return out;}
