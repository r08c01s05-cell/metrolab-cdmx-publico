// 339: los trenes que circulan en dos líneas muestran ambas en su título (MP-68 en 5 y B, NM-73 en 4 y 6, NM-02 en 2 y 7).
import assert from 'node:assert/strict';
import {MODELS} from '../dist/workshop-core.js';
import {TRAIN_LINES315,lineLabel315,trainLines315,entryBlock315} from '../dist/nm83a-taller315.js';
assert.equal(lineLabel315([8]),'Línea 8');assert.equal(lineLabel315([4,6]),'Líneas 4 y 6');assert.equal(lineLabel315([5,'B']),'Líneas 5 y B');assert.equal(lineLabel315([5,6,7]),'Líneas 5, 6 y 7');
const expected={NM22:'Línea 1',NM79:'Línea 8',MP82:'Línea 8',NM02:'Líneas 2 y 7',NM83A:'Línea 3',NE92:'Línea 3',NM73:'Líneas 4 y 6',MP68:'Líneas 5 y B',NM16:'Línea 1',NC82:'Líneas 6 y 9',FE07:'Línea A',FM86:'Línea A',FM95A:'Línea A',FE10:'Línea 12'};
assert.deepEqual(Object.keys(MODELS),Object.keys(expected));
for(const [key,label] of Object.entries(expected)){assert.equal(MODELS[key].label,label,key);assert.deepEqual(MODELS[key].lines,TRAIN_LINES315[key],key);assert(MODELS[key].lines.includes(MODELS[key].line),key+': la línea principal está entre las líneas del tren');assert(MODELS[key].description.length>20);}
for(const key of ['NM02','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10'])assert(MODELS[key].description.startsWith(MODELS[key].label+' ·'),key+' description starts with the same title');
assert.deepEqual(trainLines315('NM99',3),[3]);
assert(/Las Líneas 4 y 6 todavía no están en la red/.test(entryBlock315('NM73','operator')));assert(/Las Líneas 5 y B todavía no están en la red/.test(entryBlock315('MP68','network')));assert.equal(entryBlock315('NM79','operator'),'');
console.log('339 PASS two-line titles:',Object.entries(expected).filter(([,l])=>l.startsWith('Líneas')).map(([k,l])=>k+' '+l).join(', '));
