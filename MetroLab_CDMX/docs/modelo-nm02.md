# Modelo 3D del tren NM-02 (Línea 2)

Modelo educativo del único tren de pasajeros que hoy circula por la Línea 2, hecho en Blender con un script y exportado a GLB. No está conectado al simulador: es material de partida para cuando se integre la Línea 2.

Historial corto: la primera versión salió toda naranja, con el piso a 1.00 m y tres tipos de coche. La segunda se corrigió con descripciones escritas (carrocería blanca con franja delgada, piso a 1.20 m, cuatro tipos de coche) y tampoco se parecía al tren real. La tercera se rehízo con fotos y capturas que aportó la persona que lleva el proyecto, pero el reparto de ventanas y puertas, los colores y el frente seguían sin coincidir y el modelo era de bloques, sin el nivel de detalle de los trenes del simulador. La cuarta corrige el reparto con medidas tomadas sobre las fotos y se construye con el mismo método que los trenes NM-22, NM-79 y MP-82 del simulador (ver "Método de modelado"). La quinta pule el frente y los acabados y sube el brillo (ver "Acabados y brillo"). La sexta revisó de cerca con cinco vistas nuevas y corrigió lo que salió mal: los faros quedaban hundidos en los óvalos, el gris plata salía casi blanco y los blancos se teñían de azul por la luz del cielo. La séptima atendió el comentario de que la pintura se veía lisa y el frente con poco detalle: texturas de pintura, matriz LED en la pantalla de destino, luna semitransparente con la cabina por dentro y más piezas en el enganche y la defensa. La octava, la actual, vuelve a comparar contra las fotos aportadas (la de Tasqueña, la de Wikipedia y las capturas de modelos de terceros, usadas solo como referencia de forma y color) y corrige lo que más se apartaba: el labio del frente, las ventanas, las rejillas, el tono del naranja y el borde de la franja naranja.

## Qué se modeló

El NM-02 se arma con 9 coches. La fuente de CAF y Bombardier lo escribe Mc-R-M-M-R-M-M-R-Mc, y Wikipedia en español M-R-N-N-PR-N-N-R-M. Las dos coinciden en la posición de la cabina y de los remolques. La segunda marca el coche 5 como PR, un remolque distinto. Por eso hay cuatro tipos de coche, cada uno con su archivo:

| Archivo | Contenido |
| --- | --- |
| `NM02_Mc.glb` | Coche motriz con cabina |
| `NM02_M.glb` | Coche motriz sin cabina |
| `NM02_R.glb` | Coche remolque |
| `NM02_PR.glb` | Remolque del centro del tren (coche 5) |
| `NM02_tren_9_coches.glb` | Los 9 coches armados, con el coche trasero girado 180 grados |
| `NM02_linea2.blend` | Escena de Blender con colecciones por tipo, el tren armado y una fila aparte con los cuatro coches sueltos |
| `texturas/` | Mapas procedurales que usan los GLB: normales de acero cepillado y piso antideslizante, tres pinturas (color, metal-rugosidad) con una normal de ondulación compartida, y la matriz de puntos de la pantalla de destino |
| `NM02_modelo.json` | Medidas del modelo, supuestos y fuentes |
| `renders/` | 16 imágenes: exterior, costados, interior, bogie, detalle del frente y seis vistas de control cercanas (techo desde arriba, puerta de cabina, unión entre coches, trasera del tren, parte baja del frente y cabina vista por la luna) |

Los trenes anteriores de la línea (MP-68, NM-73, NM-79, MP-82 y NC-82) se retiraron entre 2005 y 2007 según la ficha de la Línea 2 en Wikipedia. No se modelaron. El proyecto ya tiene sus propios GLB de NM-79 y MP-82.

## Cotas públicas usadas

| Dato | Valor | Fuente |
| --- | --- | --- |
| Coches por tren | 9 | Wikipedia en inglés, Vía Libre |
| Largo del tren | 150.9 m (Vía Libre dice 150 m) | Wikipedia en inglés |
| Ancho de caja | 2.52 m (Wikipedia en inglés redondea a 2.5 m) | Vía Libre |
| Alto | 3.6 m | Wikipedia en inglés |
| Piso sobre el carril | 1.20 m | Vía Libre |
| Altura interior | 2.14 m | Vía Libre |
| Puertas | 1.9 m de alto y 1.3 m de paso libre | Vía Libre |
| Bogies | 2 por coche (810 bogies para 405 coches) | Nota de Bombardier, 2002 |
| Frente de cabina | Luna muy amplia, luces integradas en el carenado que cubre anticabalgamiento y enganche | Vía Libre |

Vía Libre es una nota de prensa ferroviaria de la época de la entrega de los trenes, basada en datos de CAF y Bombardier. Las medidas del modelo salen con 150.9 x 2.52 x 3.6 m y se comprobaron leyendo el propio GLB, no solo la escena de Blender.

## Lo que salió de las fotos de referencia

La persona que lleva el proyecto pasó cinco capturas de pantalla: dos de resultados de Google Imágenes con fotos del NM-02 (una de ellas en Tasqueña, de frente y de costado), una de un modelo 3D de SketchUp 3D Warehouse y dos de un modelo 3D que se vende en Free3D. Se usaron solo para ver forma y colores. No se copió geometría ni texturas de ninguna de ellas, y las imágenes no están en el repositorio. Lo que se tomó de ahí:

- Reparto del costado: puerta doble, una ventana, puerta doble, una ventana. Entre dos puertas hay una sola ventana fija de poco más de un metro, con el alféizar a unos 2.05 m del piso de la vía. Las hojas de puerta llevan una ventana alta y angosta. Antes el modelo tenía dos ventanas por tramo y las puertas mal repartidas en la cabina.
- Pintura: cabina blanca, mentón naranja bajo el frente que sube en diagonal por el costado y se une a una banda naranja desde el alféizar hasta el techo. Debajo de esa banda el costado es gris plata hasta el alféizar (antes se había cortado demasiado abajo). Puertas gris oscuro, faldón gris oscuro.
- Rejillas: dos grupos de lamas bajo cada ventana y dos arriba, cerca del techo.
- Frente: nariz redondeada y cabina corta, máscara negra con parabrisas amplio y pantalla de destino roja, dos limpiaparabrisas, dos óvalos blancos con dos faros redondos cada uno, placa blanca, mentón naranja, defensa oscura con rejillas grandes, enganche con triángulo amarillo y mangueras de aire.
- Costado de la cabina: puerta de cabina de una hoja detrás del frente y una franja naranja entre esa puerta y la primera puerta de pasajeros.

Todas las proporciones se midieron a ojo sobre esas imágenes, sin cotas ni escala. Por eso quedan en la lista de suposiciones.

## Lo que es suposición

Estos puntos no salieron de una cota publicada y están marcados en `NM02_modelo.json`. Si hay planos o medidas, aquí es donde conviene corregir:

- Pintura: la ficha de Wikipedia en español describe el tren blanco con franja naranja, y esa variante queda como `--librea blanca`. Con `--librea naranja` el script saca el tren todo naranja. Una nota de prensa de 2026 dice que un tren NM-02 "dejó de ser anaranjado" al estrenar la imagen de Quetzalcóatl, lo que coincide con las fotos. El tono exacto del naranja y del gris plata es aproximado.
- Largo por coche: 150.9 / 9, igual para todos, con 0.30 m de fuelle entre cajas.
- Cantidad de puertas: 4 por lado en M, R y PR, 3 por lado en la cabina motriz más la puerta de cabina. En las fotos se ven puertas dobles y una puerta angosta de cabina, pero no se pudo contar cuántas hay por coche. Tampoco se sabe cuántas ventanas tiene el tramo trasero largo de la cabina motriz (el modelo pone dos).
- Posición de la puerta de cabina y forma exacta de la franja naranja en el costado de la cabina.
- Equipo bajo caja y bogies (separación de 11.4 m, base de ejes de 2.0 m, llanta de 0.88 m). El equipo del PR es ilustrativo: las fuentes no dicen qué lleva.
- Forma del frente: radios de las esquinas, inclinación (unos 9 grados), largo de la cabina (unos 2.7 m), tamaño del parabrisas, de los faros y de las rejillas de la defensa. Sin numeración.
- Interior con bancas corridas de acero inoxidable sin respaldo, pasamanos, piso gris y paneles blanco crema (así lo describe la ficha en español). Las bancas suman unas 36 plazas por coche M, R y PR, que es la cifra publicada, a 0.45 m por plaza (ancho supuesto); la cabina lleva menos. No incluye la remodelación de 2026 ni el tren con imagen de Quetzalcóatl.
- Sin textos, logotipos ni numeración.
- Una tesis de la UNAM sobre el MP-82 habla de 4 puertas por lado y 3 ventanas por coche, pero son datos de ese tren y no se aplicaron al NM-02.

## Método de modelado

Se revisaron los GLB de NM-79, NM-22 y MP-82 del simulador (cada coche tiene entre 164 mil y 190 mil triángulos, unos 70 materiales, texturas PBR y alrededor de 2000 nodos) y el script `scripts/build-rolling147.py`. Del NM-02 se tomó la misma forma de trabajar, no la geometría:

- Estructura de nodos: un nodo raíz por coche (`NM02_Coche_con_cabina_Mc`, `NM02_Coche_motriz_M`, `NM02_Coche_remolque_R`, `NM02_Coche_remolque_PR`) con hijos `grupo__Material`, y grupos `exterior`, `wallPos`, `wallNeg`, `roof`, `interior` y `mecanica`.
- Puertas como nodos animables: `Puerta_S{1|-1}_{n}_Hoja_{1|-1}`, con el origen en el centro de cada hoja, y una malla hija por material (acero, cristal, goma, puerta gris). La puerta de cabina es `Puerta_cabina_S{1|-1}`. Marco, umbral y jambas quedan fijos en la caja.
- Materiales con nombres en español como los del simulador (`Pintura naranja exterior`, `Acero inoxidable cepillado`, `Cristal azul gris transparente`, `Goma y juntas`, `Bastidor y equipos gris carbón`).
- Piezas duras con bisel por ángulo y normales ponderadas, y superficies curvas con sombreado suave, en vez de cajas de aristas vivas.
- Mecánica más completa: llantas torneadas con rin y tornillos, discos y pinzas de freno, eje con diferencial, suspensión neumática, amortiguadores, motor con aletas, ruedas guía, zapatas, mangueras y cables, fuelles con pliegues, cajas de equipo con lamas y tanques.
- Interior: una cubeta de acero por plaza, pasamanos con soportes, difusores de ventilación, piso con botones.
- Texturas: mapas de normales para acero cepillado y piso antideslizante, y mapas de color, metal-rugosidad y normal para las tres pinturas, todos generados por el propio script con numpy. Ninguno sale de fotos ni de modelos de terceros. El simulador usa más juegos de texturas PBR, así que aquí siguen siendo pocos.

Resultado: unos 134 mil triángulos para el coche con cabina, entre 122 mil y 126 mil para los demás y 1.13 millones para el tren de nueve coches, contra los 164 mil a 190 mil por coche de los trenes del simulador. Sigue habiendo menos detalle que en ellos (por ejemplo, el interior de la cabina es una maqueta y los equipos del techo son simples).

## Acabados y brillo

La quinta pasada pulió el frente y los acabados y subió el brillo.

- Frente: faros con bisel de acero, aro oscuro, lente abombada y reflector (los grandes con ocho puntos LED); óvalos blancos salientes que bajan hasta el mentón; marco gris saliente alrededor de la luna y de la pantalla de destino; limpiaparabrisas en 3D con pivote, brazo de acero y escobilla de goma; placa con marco y tornillos; defensa con tornillería, funda del enganche acanalada y orejas de remolque.
- Costado: caja de guía de acero sobre cada puerta, manija embutida en la hoja de la puerta de cabina, dos nervaduras de canaleta en el techo. Todo cabe en los 2.52 m de ancho publicados.
- Brillo: la pintura lleva barniz de 0.5 a 0.65 con rugosidad base de 0.30 y capa casi espejo, el acero pasó de 0.32 a 0.24 de rugosidad, los pasamanos a 0.14 y los cristales y la lente de los faros quedaron casi lisos. Los trenes del simulador usan barniz de 0.26 con rugosidad de 0.32, así que este modelo queda más brillante que ellos. Si en el simulador se ve demasiado, basta bajar `clearcoatFactor` en esos materiales.
- Faros (sexta pasada): se arman sobre el óvalo y se inclinan con la cara del frente. Antes quedaban casi hundidos y solo asomaba la punta de la lente.
- Color (sexta pasada): la luz difusa del cielo se desatura para que blanco y plata no salgan azulados (la cámara sigue viendo el cielo azul), el gris plata se oscureció de 0.70 a 0.50 y la exposición bajó a -1.15 para acercarse a las fotos.
- Render: el cielo liso no mostraba ningún brillo, así que el script añade cajas de luz de estudio (invisibles a la cámara, solo para los renders) y hace que los rayos de reflejo vean un cielo más oscuro que los de iluminación. Sin eso el barniz velaba el naranja.

- Pintura (séptima pasada): las tres pinturas pasan a llevar textura. Una normal de ondulación suave da a la chapa pequeñas inclinaciones que deforman los reflejos, el color base lleva un moteado de 1 o 2 por ciento, vetas verticales de lluvia y un oscurecimiento hacia abajo, y la rugosidad sube un poco donde hay suciedad. Un mosaico cubre 4 x 4 m, así que el ensuciado de abajo no se repite en la altura de la caja. En los GLB salen como textura de color base, de metal-rugosidad y de normal.
- Frente (séptima pasada): borde negro serigrafiado en la luna, junta de goma bajo cada óvalo, topes de goma con aro de acero a los lados del enganche, brida con cuatro tornillos, tira de acero sobre la defensa, cabeza en cada manguera de aire y un cable eléctrico, triángulo amarillo con borde negro y boquillas del lavaparabrisas. La pantalla de destino pasó a ser una matriz de puntos LED (pitch de 12 mm) sin texto.
- Cabina (séptima pasada): el frente ahora tiene hueco en la luna y la luna es semitransparente (alfa 0.5). Detrás hay paredes y techo claros, un tablero con consola, dos pantallas, pulsadores, una palanca y la butaca del conductor, y al fondo la mampara con la puerta de paso hacia el salón. Es una maqueta sin cotas: se ve en la vista 16.

- Ajuste a las fotos (octava pasada): en las fotos los óvalos de los faros y la franja baja forman una sola pieza gris plata con una ranura oscura alrededor y sin placa de número, así que el frente ahora lleva un labio gris plata continuo en vez de dos óvalos blancos y una placa. Las ventanas llevan marco gris plata de 5 cm con esquinas interiores redondeadas y vidrio tintado semitransparente, y el vidrio de las hojas de puerta usa el mismo material. Las rejillas de arriba van pintadas de naranja (las de abajo siguen plata con fondo oscuro, como en las fotos).
- Colores medidos (octava pasada): en la foto mejor iluminada el naranja da aproximadamente (251, 122, 5), el gris plata (186, 191, 196) y el blanco casi (255, 255, 255). El naranja base subió a (0.95, 0.18, 0.0) lineal con menos barniz, el blanco a 0.88 y el gris plata se hizo menos azulado. Los reflejos de los renders ven ahora un cielo casi gris, para que el barniz no tiña de azul el naranja. Aun así los renders salen con un velo claro (el naranja da unos (243, 129, 62)) porque la luz de estudio no es la de las fotos.
- Borde de la franja naranja (octava pasada): el borde inclinado y la curva trasera de la franja que sube por el costado de la cabina eran columnas de 1 cm y se veían escalonados de cerca. Ahora son láminas de pintura de 1.5 mm con borde liso sobre una base de bordes rectos, y se quitó un escalón de 1 cm entre el mentón de la nariz y el del costado.

Lo que las fotos muestran y el modelo no lleva a propósito: texto y número de línea en la pantalla de destino, el logotipo del Metro en el costado y la numeración del coche. Son marcas y datos que el modelo deja fuera.

El brillo de los renders sale de esa iluminación. El GLB solo guarda rugosidad, metal y barniz, así que cómo se vea en el simulador depende de su luz y de su mapa de entorno, y no se probó allí.

## Límites

- Los renders son de Cycles en CPU, en un entorno sin GPU. No se probó el GLB en WebGL ni en un visor con GPU.
- No es fotorrealista ni se promete que lo sea. Tiene detalle alto para un modelo hecho con un script (1.14 millones de triángulos el tren completo), pero menos que los trenes del simulador y menos que las fotos de referencia.
- El suelo, los rieles y la barra guía de las imágenes son contexto de render, no van en los GLB.
- Las imágenes del repositorio están en JPG calidad 90. El script las escribe en PNG.
- El color de los renders depende del aspecto de color de Blender (Khronos PBR Neutral con exposición reducida, porque AgX desteñía el naranja). El GLB solo guarda el color base de cada material, así que en el simulador el tono final dependerá de la iluminación de allí. El naranja, el gris plata y el gris de las puertas se ajustaron a ojo.
- Los nombres y la estructura siguen el patrón del simulador, pero el modelo no está integrado ni probado dentro de él: falta ajustar rutas, escala de carga y animación de puertas cuando se integre la Línea 2.

## Cómo regenerarlo

Hace falta `bpy` instalado como módulo de Python. No se debe usar `python -I`, porque `bpy` agrega `bmesh` y `mathutils` al path al importarse.

```
python3 scripts/build-nm02-linea2.py --salida assets-source/nm02_linea2 --muestras 32
```

Opciones: `--vistas 1,3,6` para elegir imágenes (hay 16), `--librea referencia|blanca|naranja` para la pintura (por defecto `referencia`), `--sin-render` para solo exportar, `--sin-blend` para no guardar la escena. Con 2 núcleos y sin GPU, cada imagen de 1400 x 800 tarda entre uno y dos minutos y las dieciséis juntas pasan de los veinte minutos, así que conviene repartirlas en tres tandas de cinco o seis.

## Qué ayudaría para afinar el modelo

Medidas o planos del frente de la cabina y del costado, la cantidad real de puertas por coche, y fotos del interior de la cabina, del interior de pasajeros y de los bogies. Con eso se pueden cambiar las suposiciones de arriba por datos.
