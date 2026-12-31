# MP-68 en el patio y el taller (revisión 332)

El MP-68 es el tren de rodadura neumática de la Línea 5 (Politécnico a Pantitlán) que Alstom entregó en 1968. Ahora ocupa el octavo carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás.

## De dónde sale

El modelo se hizo con cinco capturas que mandó el usuario: tres exteriores de las unidades 120 (Politécnico), 069 (Líneas 5 y B) y 098 (Línea B, rehabilitada), una de la unidad 045 con otra pintura y una del interior de un MP-68 de la Línea 6. Las fotos no están en el repositorio. No se buscaron planos ni fichas técnicas: las medidas salen del modelo del NM-79 y de lo que se ve en las fotos. Para saber qué trenes corren en la Línea 5 se consultó la página de Wikipedia sobre la línea, que menciona al MP-68 y al NM-73.

Los archivos propios son `dist/models/MP68_cabina.glb.gz` y `dist/models/MP68_intermedio.glb.gz`. Se generan con `python3 scripts/build-mp68-taller332.py`, sin Blender. El script carga el constructor del NM-73 (`scripts/build-nm73-taller327.py`), le cambia las constantes y sustituye los pasos que son distintos (costados, frente, interior y nombres). No lee ni modifica el NM-79 ni los demás trenes. Necesita numpy, Pillow y scipy.

## Qué sale de las fotos

- Carrocería naranja rojiza con laca brillante, sin franjas grises ni pilares en las ventanas. Techo gris claro.
- Ventanas altas de esquinas redondeadas con marco plateado, rejilla de lamas debajo de cada una y otra más angosta arriba.
- Puertas de pasajeros gris plateado con ventana alta y angosta. La puerta de cabina es cerrada, gris y con ventana angosta, como en el NM-73.
- Frente casi vertical y naranja, con el parabrisas grande dentro de un marco plateado ancho. Los cuatro faros redondos van en la franja baja del marco (rojos en los extremos, blancos hacia el centro). Arriba, dentro del vidrio, está la pantalla de destino (muestra "05"). Abajo a la izquierda va la placa blanca con el número 120, a los lados hay dos luces de posición oscuras y el faldón es azul grisáceo muy oscuro. No se dibujó ningún logotipo.
- Interior: paredes y cielo azul grisáceo claro, difusores blanco azulado, asientos azul verdoso oscuro con el respaldo crema por la cara de atrás, arco cromado sobre cada respaldo, postes de acero claro y piso azul grisáceo.

## Qué se agregó

- Un octavo carril en el patio con etiqueta amarilla (Línea 5). El patio mide 99 m de ancho, la cámara se aleja un poco más y la distancia máxima del control orbital sube de 175 a 195. La niebla va de 150 a 340.
- `dist/nm83a-taller315.js`: el MP-68 usa el ajuste de asientos del NM-79, va sin cerraduras de testero y tiene su propio aviso al conducir o al observar la red (la Línea 5 no está en la red del simulador). Lleva la descripción de lo que está y de lo que no está modelado.
- `dist/workshop-core.js`: entrada `MP68` en el catálogo.
- `dist/depot86.js`: carril nuevo y versión de activos `?v=332`. `dist/compressed-assets89.js` acepta los nombres nuevos.
- `dist/maintenance179.css`: la fila de etiquetas pasa a ocho columnas (tres por debajo de 1100 px y dos por debajo de 760 px, como antes) y la Línea 5 tiene su color.
- Módulos con sufijo `?v=351` (`scripts/sync-runtime351.py`).

## Lo que todavía no hay

- Las variantes de pintura (la rosa de la unidad 045 y las rotulaciones de las capturas) no están modeladas, ni los letreros de las capturas.
- El número lateral grande de las fotos no se dibujó.
- La inclinación del parabrisas y el perfil del mentón son aproximados.
- Bogies, motores, equipo bajo caja, la cabina del conductor por dentro, la puerta de cabina vista por dentro y el testero trasero son los del NM-79. No hay fotos de esas partes del MP-68.
- Los asientos parten de las carcasas del NM-79. La foto del interior es de la Línea 6, no de la 5.
- Las ventanas y las rejillas se acomodan a la separación de ventanas del NM-79. Las cotas son aproximadas, no de un plano de fabricante.
- La Línea 5 no está en la red del simulador: "Conducir" y "Observar la red" avisan y el taller sigue abierto.

## Pruebas

`scripts/verificar_mp68_taller332.cjs` (navegador, sin dibujar): ocho trenes en el patio con el MP-68 y su línea, grupos de piezas, piezas y materiales propios, ningún nombre del NM-83A, del NE-92 o del NM-73 en el modelo, respaldos crema en los 28 asientos, despiece, coche intermedio sin cabina, aviso al conducir y al observar, y cambio entre modelos. Se ajustaron `verificar_acabados329.cjs` (agrega el MP-68), `verificar_exploracion195.cjs` (nueve cajas en pantalla) y `verificar_nm73_taller327.cjs` (ocho etiquetas). Todo se comprobó con render por software, sin GPU ni medición de cuadros por segundo.

## Revisión 333: más detalle en el frente, el interior y los asientos

Se agregó `scripts/build-mp68-detalles333.py`, que carga el constructor de la 332 y le sustituye el frente, los costados de la cabina y el interior. Escribe los mismos GLB (`MP68_cabina` y `MP68_intermedio`) y la versión de activos pasa a `?v=333` (módulos con sufijo `?v=352`, `scripts/sync-runtime352.py`).

Frente (fotos de las unidades 120 y 069):
- Forma en cuña: cara plana de 1.6 m y dos chaflanes de unos 45° con canto vivo hasta los costados. El perfil vertical sigue siendo el del NM-73.
- Parabrisas más angosto, con un filete plateado delgado y un reflejo tenue. La pantalla de destino es ámbar ("05" y "POLITECNICO", como se lee en la foto de la unidad 120).
- Placa de metal cepillado bajo el vidrio con cuatro faros redondos en aros (rojos afuera, blancos adentro), cuya cavidad se ve oscura.
- Placa blanca con el 120 a la izquierda dentro de un marco negro, y el número pintado en blanco a su derecha. Limpiaparabrisas en reposo, luces de posición con marco y una defensa de hule negra sobre el faldón.
- La tapa oscura de abajo sigue el contorno de la cuña.

Costados de la cabina: marco oscuro alrededor de la puerta, dos pasamanos verticales cromados con soportes, rejilla sobre la ventana, dos bloques de rejilla bajo ella y un canal de lluvia delgado a lo largo del techo (también en el coche intermedio).

Asientos (28 carcasas, sin duplicar la malla: el detalle es una sola malla colgada de cada asiento):
- Por delante, el respaldo y el cojín llevan un borde brillante elevado y un panel acolchado un poco más claro que parece hundido. Las superficies siguen la ligera curvatura de la carcasa.
- Por detrás, el respaldo lleva un marco metálico claro y un panel crema.
- El plástico azul verdoso tiene barniz (clearcoat) y menos rugosidad.
- Cada poste lleva dos abrazaderas cromadas y un travesaño corto hasta el respaldo más cercano.

Interior: piso con brillo suave, zócalo crema bajo las ventanas (el resto de la pared sigue azul grisáceo) y jambas cromadas a los lados de cada puerta de pasajeros.

Lo que sigue sin modelarse tras la 333: las variantes de pintura, el número lateral, la cabina por dentro, bogies y equipo bajo caja (la 334 resuelve parte de la cabina). La forma de los chaflanes, el tamaño de los faros y de las placas son aproximados a partir de las fotos. Las comprobaciones se hicieron con render por software (SwiftShader), sin GPU ni medición de cuadros por segundo.

## Revisión 334: cabina visible por el parabrisas, enganche y lentes

Se agregó `scripts/build-mp68-cabina334.py`, que carga el constructor de la 333 y escribe los mismos GLB (`MP68_cabina` y `MP68_intermedio`; el intermedio no cambia). Uso, desde `MetroLab_CDMX`: `python3 scripts/build-mp68-cabina334.py`.

- Parabrisas abierto: hasta la 333 el vidrio era una capa pegada sobre la piel naranja del frente y un fondo oscuro la escondía. Ahora la piel tiene un hueco exacto (filas y columnas nuevas en el borde del vidrio) y se quitó el fondo oscuro; el vidrio teñido tiene opacidad 0.26. Desde fuera se ve el interior, como en las fotos de las unidades 069 y 098.
- Cabina por dentro (solo el coche con cabina): tabique azul grisáceo detrás del pupitre con ventanilla de marco cromado y hoja de puerta hacia el salón, forro claro de techo y una lámpara encendida. El pupitre sigue siendo el del NM-79; sus cotas no se tocaron.
- Enganche delantero: cabeza de acero con ojal, soporte y dos mangueras de aire. Cubre el bloque negro que traía el modelo base.
- Luces de posición del frente con lente claro dentro del marco oscuro (foto de la unidad 098).
- La prueba `scripts/verificar_mp68_taller332.cjs` revisa las piezas nuevas y que ningún triángulo de la piel quede dentro del hueco del parabrisas.

Datos de línea (compendio de la clase 7EV1, informe de las Líneas 4 y 5, pp. 74 a 78, trabajo de alumnos y no ficha del fabricante): en la Línea 5 el MP-68 va en trenes de nueve carros, con cuatro motores de 110 kW por carro motriz y 2 640 kW por tren. El mismo informe da 17.18 m para el carro con cabina y 16.18 m para los demás (147.6 m en total), mientras que el simulador usa un paso de 16.7 m por carro (unos 150 m). No se cambió: las cotas de los andenes dependen de ese paso.

Sin modelar todavía: asiento del conductor, bogies y equipo bajo caja propios del MP-68, variantes de pintura, número lateral. La cabina es aproximada: sale de fotos y de la geometría del modelo base, no de un plano. Comprobado con render por software (SwiftShader), sin GPU ni medición de cuadros por segundo.

## Revisión 335: frente continuo

El frente de la revisión 334 se veía como una pieza puesta encima del coche. Había tres causas, medidas sobre el modelo:

- La parte alta de la piel naranja seguía un arco más angosto que la corona del techo (hasta 0.4 m menos a media altura de la curva), así que el techo gris sobresalía como una tapa y la cuña de los chaflanes terminaba a la altura de la cornisa.
- Los paneles interiores de pared (`wallPos/wallNeg__Panel interior marfil`) llegaban hasta x = -8.2 y asomaban por fuera de la cuña como un pilar gris con líneas.
- Dos tubos cromados del modelo base (`exterior__Pasamanos acero pulido`) quedaban flotando junto al frente.

`scripts/build-mp68-frente335.py` carga el constructor de la 334 y cambia: el ancho de la piel por encima de z = 3.412 sale de la corona del techo (puntos medidos en el borde delantero del techo, interpolados con PCHIP, con filas extra para que la curva salga redonda y la cima cerrada); el costado plano termina en x = -7.77 a todas las alturas, de modo que la cuña llega hasta arriba; el techo arranca ahí (se adelantan sus vértices delanteros de x = -8.18 a -7.77); se quitan los triángulos de los paneles interiores con centro en x < -7.79 y el nodo de los tubos. Uso, desde MetroLab_CDMX: `python3 scripts/build-mp68-frente335.py`.

`scripts/build-frentes-nm73-ne92-335.py NM73|NE92` aplica los mismos cambios a la cabina del NM-73 y a la del NE-92 (el coche intermedio no cambia). En el NE-92 también se hunden 3 cm los extremos laterales de `Panel frontal gris NE92` para que no sobresalga como lengüeta en la esquina redondeada. El NM-83A y el NM-02 conservan el frente del modelo base y no se tocaron.

Prueba: `scripts/verificar_mp68_taller332.cjs` imprime `335 PASS continuous front` (techo desde x = -7.77, paneles interiores sin pasar de la cuña, sin tubos, piel alta con semiancho mayor de 0.6 m). Las imágenes se revisaron con render por software (SwiftShader); no hay verificación de GPU ni de fotogramas por segundo, y las cotas salen de fotografías, no de planos.

## Revisión 336: pintura semibrillante con desgaste

Los trenes se veían de plástico porque la laca tenía barniz casi espejo (clearcoat .95, rugosidad .26), color saturado y uniforme, luz de borde .30 y tiras de luz de estudio muy marcadas. En `dist/acabados329.js` la carrocería pasa a esmalte semibrillante (clearcoat .24, clearcoatRoughness .22, rugosidad .46, metalness 0, envMap .8) y puertas y techo a un acabado más mate. `dist/desgaste336.js` agrega el desgaste en el shader: tono por zona, decoloración alta, vetas de lluvia, suciedad baja y junto a los bogies, techo sucio y rugosidad variable. El patrón está fijo a la pieza (atributos por vértice en el marco del coche), no a la pantalla, y se desvanece con la distancia. Se aplica a NM-22, NM-79, MP-82, NM-02, NM-83A, NE-92, NM-73 y MP-68. Las imágenes se revisaron con render por software; no se verificó en GPU. Si todavía brilla de más, el siguiente paso sería suavizar las tiras de luz de `render-environment122.js`.
