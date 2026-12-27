# Modelo 3D del tren NM-02 (Línea 2)

Modelo educativo del único tren de pasajeros que hoy circula por la Línea 2, hecho en Blender con un script y exportado a GLB. Desde la revisión 314 los coches con cabina y motriz se cargan en el patio y el taller del simulador, con despiece propio (ver docs/nm02-taller314.md). La Línea 2 ya está en la red (revisión 313), pero el tren todavía no se dibuja en la escena de andén.

Historial corto: la primera versión salió toda naranja, con el piso a 1.00 m y tres tipos de coche. La segunda se corrigió con descripciones escritas (carrocería blanca con franja delgada, piso a 1.20 m, cuatro tipos de coche) y tampoco se parecía al tren real. La tercera se rehízo con fotos y capturas que aportó la persona que lleva el proyecto, pero el reparto de ventanas y puertas, los colores y el frente seguían sin coincidir y el modelo era de bloques, sin el nivel de detalle de los trenes del simulador. La cuarta corrige el reparto con medidas tomadas sobre las fotos y se construye con el mismo método que los trenes NM-22, NM-79 y MP-82 del simulador (ver "Método de modelado"). La quinta pule el frente y los acabados y sube el brillo (ver "Acabados y brillo"). La sexta revisó de cerca con cinco vistas nuevas y corrigió lo que salió mal: los faros quedaban hundidos en los óvalos, el gris plata salía casi blanco y los blancos se teñían de azul por la luz del cielo. La séptima atendió el comentario de que la pintura se veía lisa y el frente con poco detalle: texturas de pintura, matriz LED en la pantalla de destino, luna semitransparente con la cabina por dentro y más piezas en el enganche y la defensa. La octava vuelve a comparar contra las fotos aportadas (la de Tasqueña, la de Wikipedia y las capturas de modelos de terceros, usadas solo como referencia de forma y color) y corrige lo que más se apartaba: el labio del frente, las ventanas, las rejillas, el tono del naranja y el borde de la franja naranja. La novena, la actual, rehace las ventanas, ajusta la pintura, lleva el interior a las fotos del interior renovado que se compartieron después y añade el despiece del coche (ver "Despiece").

## Qué se modeló

El NM-02 se arma con 9 coches. La fuente de CAF y Bombardier lo escribe Mc-R-M-M-R-M-M-R-Mc, y Wikipedia en español M-R-N-N-PR-N-N-R-M. Las dos coinciden en la posición de la cabina y de los remolques. La segunda marca el coche 5 como PR, un remolque distinto. Por eso hay cuatro tipos de coche, cada uno con su archivo:

| Archivo | Contenido |
| --- | --- |
| `NM02_Mc.glb` | Coche motriz con cabina |
| `NM02_M.glb` | Coche motriz sin cabina |
| `NM02_R.glb` | Coche remolque |
| `NM02_PR.glb` | Remolque del centro del tren (coche 5) |
| `NM02_tren_9_coches.glb` | Los 9 coches armados, con el coche trasero girado 180 grados |
| `NM02_Mc_despiece.glb` y `NM02_M_despiece.glb` | Vista explotada de esos dos coches: 22 o 23 piezas funcionales por coche (23 el Mc, 22 el M), cada una un nodo `Pieza_<id>` con su desplazamiento |
| `NM02_linea2.blend` | Escena de Blender con colecciones por tipo, el tren armado y una fila aparte con los cuatro coches sueltos |
| `texturas/` | Mapas procedurales que usan los GLB: normales de acero cepillado y piso antideslizante, tres pinturas (color, metal-rugosidad) con una normal de ondulación compartida, y la matriz de puntos de la pantalla de destino; desde la duodécima pasada, tres mapas de normales más (grano de goma, tejido de butaca y piel de naranja de paneles y techo) |
| `NM02_modelo.json` | Medidas del modelo, supuestos y fuentes |
| `renders/` | 33 imágenes: exterior, costados, interior, bogie, detalle del frente, seis vistas de control cercanas (techo desde arriba, puerta de cabina, unión entre coches, trasera del tren, parte baja del frente y cabina vista por la luna), cuatro despieces, el interior del Mc, la ventana y la puerta de cerca, la calcomanía del piso y, desde la décima pasada, cuatro vistas del bogie (costado, desde arriba, llanta con rin, motor con cardán) dos de las paredes (faldón exterior e interior) y, desde la undécima pasada, tres de la cabina del conductor por dentro (tablero y butaca, extintor y botiquín, gabinete eléctrico) y una de la puerta vista desde el salón |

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

Después llegaron cuatro capturas del interior renovado (de YouTube, Instagram, El Universal y Chilango): paredes y techo blanco crema, bancas de acero pulido colgadas de la pared con tinas y respaldos redondeados naranjas, piso claro con calcomanías circulares de colores, un panel de ventilación naranja con difusor de anillos concéntricos en el centro del techo, lámparas largas a ambos lados, postes y pasamanos de acero, y topes naranjas al pie de las jambas. De ahí salen el interior y los asientos de la novena pasada. Las capturas son referencia de forma y color; no se copió geometría ni dibujos.

## Lo que es suposición

Estos puntos no salieron de una cota publicada y están marcados en `NM02_modelo.json`. Si hay planos o medidas, aquí es donde conviene corregir:

- Pintura: la ficha de Wikipedia en español describe el tren blanco con franja naranja, y esa variante queda como `--librea blanca`. Con `--librea naranja` el script saca el tren todo naranja. Una nota de prensa de 2026 dice que un tren NM-02 "dejó de ser anaranjado" al estrenar la imagen de Quetzalcóatl, lo que coincide con las fotos. El tono exacto del naranja y del gris plata es aproximado.
- Largo por coche: 150.9 / 9, igual para todos, con 0.30 m de fuelle entre cajas.
- Cantidad de puertas: 4 por lado en M, R y PR, 3 por lado en la cabina motriz más la puerta de cabina. En las fotos se ven puertas dobles y una puerta angosta de cabina, pero no se pudo contar cuántas hay por coche. Tampoco se sabe cuántas ventanas tiene el tramo trasero largo de la cabina motriz (el modelo pone dos).
- Posición de la puerta de cabina y forma exacta de la franja naranja en el costado de la cabina.
- Equipo bajo caja y bogies (separación de 11.4 m, base de ejes de 2.0 m, llanta de 0.88 m). El equipo del PR es ilustrativo: las fuentes no dicen qué lleva.
- Forma del frente: radios de las esquinas, inclinación (unos 9 grados), largo de la cabina (unos 2.7 m), tamaño del parabrisas, de los faros y de las rejillas de la defensa. Sin numeración.
- Interior tomado de las fotos del interior renovado que se compartieron (solo forma y color): bancas de acero pulido con una tina y un respaldo naranjas por plaza, piso claro con una calcomanía circular por puerta, paneles de ventilación naranjas con difusor de anillos, lámparas largas a los lados, postes y pasamanos de acero, topes naranjas al pie de las jambas y paredes blanco crema. Las bancas suman unas 36 plazas por coche M, R y PR, que es la cifra publicada, a 0.45 m por plaza (ancho supuesto); la cabina lleva menos. Las calcomanías son un dibujo propio de celdas de colores, no copian ningún diseño real. No incluye el tren con imagen de Quetzalcóatl.
- Sin textos, logotipos ni numeración.
- Una tesis de la UNAM sobre el MP-82 habla de 4 puertas por lado y 3 ventanas por coche, pero son datos de ese tren y no se aplicaron al NM-02.

## Método de modelado

Se revisaron los GLB de NM-79, NM-22 y MP-82 del simulador (cada coche tiene entre 164 mil y 190 mil triángulos, unos 70 materiales, texturas PBR y alrededor de 2000 nodos) y el script `scripts/build-rolling147.py`. Del NM-02 se tomó la misma forma de trabajar, no la geometría:

- Estructura de nodos: un nodo raíz por coche (`NM02_Coche_con_cabina_Mc`, `NM02_Coche_motriz_M`, `NM02_Coche_remolque_R`, `NM02_Coche_remolque_PR`) con hijos `grupo__Material`, y los grupos `exterior`, `wallPos`, `wallNeg`, `roof`, `interior` y `mecanica` del simulador. Desde la novena pasada `mecanica` se reparte en `bastidor`, `equipoBajoCaja`, `bogieTrasero` y `bogieDelantero`, y salen grupos propios para las ventanas (`ventanasPos`, `ventanasNeg`), las rejillas (`rejillasPos`, `rejillasNeg`), los marcos de puerta (`marcosPuertaPos`, `marcosPuertaNeg`), los umbrales, el cielo interior (`techoInterior`), los asientos, los pasamanos, la cabina por dentro (`cabinaInterior`), los fuelles (`fuelleTrasero`, `fuelleDelantero`) y el frente (`frenteCabina`). Si el simulador espera solo los seis grupos originales, hay que volver a juntarlos al integrar.
- Puertas como nodos animables: `Puerta_S{1|-1}_{n}_Hoja_{1|-1}`, con el origen en el centro de cada hoja, y una malla hija por material (acero, cristal, goma, puerta gris). La puerta de cabina es `Puerta_cabina_S{1|-1}`. Marco, umbral y jambas quedan fijos en la caja.
- Materiales con nombres en español como los del simulador (`Pintura naranja exterior`, `Acero inoxidable cepillado`, `Cristal azul gris transparente`, `Goma y juntas`, `Bastidor y equipos gris carbón`).
- Piezas duras con bisel por ángulo y normales ponderadas, y superficies curvas con sombreado suave, en vez de cajas de aristas vivas.
- Mecánica más completa: llantas con flancos, hombros y taco en la banda de rodadura, rin con tornillos y válvula, rueda de seguridad de acero, discos y pinzas de freno, eje con diferencial, reductores, cardán corto y motor con aletas, suspensión neumática de doble fuelle, amortiguadores, barra estabilizadora, ruedas guía, zapatas con aislador, mangueras y cables, fuelles con pliegues, cajas de equipo con lamas y tanques.
- Interior: bancas de acero pulido con tina y respaldo naranjas por plaza, pasamanos con soportes y postes, paneles de ventilación naranjas, lámparas laterales, piso claro con calcomanías circulares.
- Texturas: mapas de normales para acero cepillado y piso antideslizante, y mapas de color, metal-rugosidad y normal para las tres pinturas, todos generados por el propio script con numpy. Ninguno sale de fotos ni de modelos de terceros. El simulador usa más juegos de texturas PBR, así que aquí siguen siendo pocos.

Resultado (undécima pasada): unos 201 mil triángulos para el coche con cabina, entre 194 mil y 196 mil para los demás y 1.77 millones para el tren de nueve coches, en el rango alto de los 164 mil a 190 mil por coche de los trenes del simulador. Más de la cuarta parte de cada coche son los dos bogies (unos 53 mil triángulos cada uno). Sigue habiendo menos detalle que en ellos en otras zonas (por ejemplo, los equipos del techo son simples).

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

- Ventanas (novena pasada): el marco es un anillo de esquinas redondeadas por fuera y por dentro (antes eran cuatro tiras con rellenos en las esquinas), de 4.5 cm, con un travesaño a un 42 % de la altura contado desde arriba, una junta de goma oscura de 1.4 cm por fuera, una moldura oscura por dentro y el cristal hundido 1.8 cm. El cristal pasó de 0.80 a 0.66 de opacidad para que se vea el interior (bancas, paredes, lámparas). La ventana de las hojas de puerta también lleva esquinas redondeadas y su junta.
- Pintura (novena pasada): barniz algo más fuerte en el naranja (0.55) y rugosidad base de 0.28. La ondulación de la chapa tiene más amplitud, pero repartida en ondas largas, porque una primera prueba con ondas cortas dejó la parte plata arrugada como papel de aluminio. Cada mosaico de 4 m lleva tres tramos de chapa con un tono apenas distinto (1.4 %).
- Interior (novena pasada): bancas de acero pulido con una tina y un respaldo naranjas por plaza, tubo curvo de acero en cada extremo, patas laterales, un poste central y dos laterales junto a cada puerta, asideros empotrados, topes naranjas en las jambas, piso claro con una calcomanía circular por puerta, tres paneles de ventilación naranjas con cinco anillos y dos lámparas largas. El umbral de las puertas dejó de cubrir todo el pasillo y quedó como una tira de acero junto a cada hoja. Se ve en las vistas 6 y 21 (interior) y 23 (calcomanía).

- Bogie (décima pasada): se rehizo entero. La llanta es un sólido de revolución con flancos en relieve, hombros, bandas de rodadura con una acanaladura central fina y 40 tacos por banda (material `Neumático`). El rin lleva faldón oscuro, plato, cubo, tapa abombada, diez tuercas hexagonales con arandela y válvula con tapón. Detrás va la rueda de seguridad de acero con pestaña (radio de 0.44 m, igual que la llanta) y nervaduras. El freno tiene disco, campana, pinza con pistones, purgador y manguera. El eje lleva cajas de rodamiento y soportes, el diferencial es un sólido de revolución con aros de enfriamiento y los reductores tienen tapa de inspección con tornillos, respiradero, tapón de drenaje y mirilla de aceite. El motor lleva 14 aletas, escudos, tapas de rodamiento con tornillos, ejes cortos, cardán corto hacia cada reductor, patas atornilladas, caja de bornes con tapa, prensaestopas, dos cables y caja de sensor. Los largueros son perfiles en doble T con nervaduras, los cuatro resortes neumáticos tienen dos convoluciones con placas, anillo central y manguera, y hay amortiguadores inclinados, barra estabilizadora con soportes, ruedas guía con neumático y zapatas colectoras con aislador cerámico, placa de desgaste y cable. Para no pasar de unos 53 mil triángulos por bogie, las piezas pequeñas (tornillos, arandelas, bridas, aletas, nervaduras y tubos) van sin biselar, con los materiales `Tornillería` y `Fundicion lisa`. La distribución de motor, reductores y cardán es una decisión de modelado ilustrativa, no un plano del bogie real. Se ve en las vistas 7 y 24 a 27.
- Paredes (décima pasada): junta oscura de 2.8 mm entre paneles cada 1.3333 m por fuera, y por dentro una tira de cubrejunta metálica de 3 cm con dos tornillos en cada una. En el faldón hay dos cordones horizontales (z 0.855 y 0.925), un borde inferior de acero y una canaleta blanca bajo el techo con su junta. Por dentro hay un zócalo protector de 22 cm sobre el piso. En cada bahía de rejillas hay dos tapas de servicio de 0.40 x 0.13 m con pestillo y cuatro tornillos, y cada jamba lleva sus propios tornillos. Todo cabe dentro de los 7 mm que los marcos ya sobresalen de la pared, así que el coche sigue midiendo 2.52 m de ancho. Las tapas, las juntas y el zócalo son decisiones de modelado, no datos publicados. Se ve en las vistas 22, 28 y 29.

- Cabina del conductor (undécima pasada): era una maqueta de 252 triángulos y ahora tiene unos 5 mil. El tablero lleva dos pantallas con marco y fila de pulsadores, una botonera de puertas a la derecha del conductor, dos filas de interruptores con luces a la izquierda, un controlador de marcha con palanca y empuñadura, una seta de emergencia y una moldura de acero en el borde. Por el lado del conductor el tablero tiene dos paneles de servicio con tornillos y un zócalo. Bajo la luna hay una rejilla del desempañador de 41 lamas y una cortinilla enrollada con sus soportes. La butaca tiene pedestal, cojín y respaldo con alas y apoyacabezas de bordes redondeados, reposabrazos y un pedal de hombre muerto. Las paredes laterales (que se abren de 0.89 a 1.15 m de la luna a la mampara) llevan un gabinete de interruptores con cinco franjas y cuarenta interruptores, un extintor con soporte, correas, manguera y válvula, y un botiquín con cruz verde, y se cerró el hueco triangular que quedaba bajo su borde inclinado. La mampara tiene marco en la puerta de paso, un gabinete con persiana, una cartelera sin texto y un poste, y el techo lleva un altavoz y una rejilla. Se ve en las vistas 16, 30, 31 y 32.
- Interiores de pasajeros (undécima pasada): sobre cada puerta, por dentro, una pantalla de aviso de 1.12 m con una matriz de 24 puntos ámbar sin texto y dos lámparas rojas de cierre; una línea amarilla de seguridad de 5.5 cm en el piso a lo largo de cada hueco de puerta y dos altavoces redondos en el techo por puerta. Se ve en las vistas 6, 21 y 33.

Lo que las fotos muestran y el modelo no lleva a propósito: texto y número de línea en la pantalla de destino, el logotipo del Metro en el costado y la numeración del coche. Son marcas y datos que el modelo deja fuera.

El brillo de los renders sale de esa iluminación. El GLB solo guarda rugosidad, metal y barniz, así que cómo se vea en el simulador depende de su luz y de su mapa de entorno, y no se probó allí.

## Efectos de render (duodécima pasada)

Se pidieron doce efectos y se aplicaron diez a los renders de Blender. El reflejo plano y las cáusticas de agua se omitieron a propósito: el modelo no tiene agua ni un piso espejo donde se noten. Los efectos viven en el generador (`efectos_materiales` y `efectos_escena`) y se aplican después de exportar los GLB, así que los GLB solo cambian por los tres mapas de normales nuevos. Con `--sin-efectos` los renders salen como antes (Khronos PBR Neutral con exposición de -1.15, luz de sol de 2 grados y sin niebla ni bloom).

- Ruido procedural: tres ruidos 3D por material (tono por zonas, rugosidad y grano fino) en coordenadas de mundo, así cada coche tiene su propia variación. La amplitud del tono va del 2 % en las pinturas, que ya traen ensuciado horneado, al 12 % en la goma.
- Normal mapping: tres mapas de normales horneados de 256 px y sin costuras (grano de goma, tejido de butaca y piel de naranja para paneles y techo) que se suman a los de acero, piso y pintura. Van dentro de los GLB. Encima va un bump procedural fino que se apaga entre 7 y 26 m de la cámara, para que no chispee en las vistas lejanas.
- Mapa de rugosidad: la rugosidad de cada material se multiplica por un ruido de entre 7 % y 25 % según el material; en las pinturas se aplica sobre el mapa metal-rugosidad que ya existía. A los cristales se les suman manchas de hasta 0.10.
- Oclusión ambiental: nodo AO de Cycles con 0.12 m de distancia y 2 muestras, mezclado del 20 al 70 % con el color base. Marca las juntas, los bajos de los coches y los rincones de los interiores.
- Sombras direccionales suaves: el disco del sol pasa de 2 a 4.5 grados, lo que da una penumbra de unos 30 cm bajo un coche de 3.6 m.
- Subsurface scattering: Principled con Random Walk en butacas, goma, paneles marfil, rejillas naranja y lentes de faro, con pesos de 0.06 a 0.25. En la goma negra casi no se nota; se aprecia sobre todo en el cojín naranja y en la butaca de cabina.
- Borde de Fresnel: emisión tenue (de 1.5 % a 10 %) con el tono propio de cada material, solo en ángulos muy rasantes. Perfila el techo, los óvalos del frente y los bordes de los neumáticos. No se aplicó a los metales.
- Niebla volumétrica: una caja de aire de 340 x 120 x 25 m con Principled Volume de densidad 0.0014 por metro. A 100 m deja pasar un 87 % de la luz directa, así que solo da perspectiva aérea. Se enciende en las vistas exteriores lejanas (1 a 5, 8, 9, 11 y 13 a 15); en las demás cuesta tiempo y no se ve. Un volumen de mundo no sirvió porque, al ser infinito, tapaba el cielo por completo, y una niebla que baja con la altura multiplicó el tiempo de render por más de diez en CPU, por eso es homogénea. Las cajas de luz de estudio no la iluminan.
- Bloom emisivo: nodo Glare de tipo Bloom en el compositor, con umbral de 1.0 en luz lineal. Solo actúa sobre lo que emite (pantallas, lámparas y pilotos, con emisión de 4 a 8).
- ACES: transformación de vista ACES 2.0 con exposición de -0.7 y una saturación previa de 1.10 en el compositor; las vistas interiores (6, 21, 29 a 33) llevan medio paso menos para que los interiores claros no queden quemados. ACES desatura los naranjas intensos: con ACES 1.3 y exposición de -1.0 el naranja de la banda salía amarillo pálido (232, 163, 101 en un punto de la vista 3, contra 244, 130, 67 con Neutral) y con ACES 2.0 más la saturación quedó en 245, 133, 59. El plata queda un poco más oscuro (174 contra 186 en rojo). El cielo que ve la cámara se satura un poco, porque ACES lo blanqueaba.

Costo: con efectos cada vista tarda entre 1.5 y 3 veces más que antes. A 24 muestras y con 2 núcleos, las exteriores tardaron de uno y medio a dos minutos y medio, y los interiores entre cinco y seis. Las 33 juntas pasaron de hora y media. El .blend guarda los materiales con efectos, el compositor y la caja de niebla.

## Límites

- Los renders son de Cycles en CPU, en un entorno sin GPU. No se probó el GLB en WebGL ni en un visor con GPU. Los efectos de la duodécima pasada (ruido, bump, AO, subsurface, borde de Fresnel, niebla y bloom) solo existen en Blender: en el simulador habría que reproducirlos con sus propios recursos.
- No es fotorrealista ni se promete que lo sea. Tiene detalle alto para un modelo hecho con un script (1.77 millones de triángulos el tren completo), pero menos que los trenes del simulador y menos que las fotos de referencia.
- El suelo, los rieles y la barra guía de las imágenes son contexto de render, no van en los GLB.
- Las imágenes del repositorio están en JPG calidad 90. El script las escribe en PNG.
- Pesos de los archivos tras la duodécima pasada: cada coche en GLB pesa entre 8.0 y 8.6 MB (el Mc es el más pesado), el tren de nueve coches 28.2 MB y la escena de Blender 10.6 MB; los tres mapas de normales nuevos y sus coordenadas UV añadieron cerca de 1.2 MB por coche. Si se carga el tren completo en el simulador conviene usar un solo bogie compartido o instancias, porque cada coche lleva dos bogies de unos 53 mil triángulos.
- La distribución del motor, los reductores y el cardán del bogie, las tapas de servicio, las juntas de panel, el zócalo interior, todo lo que lleva la cabina del conductor por dentro y las pantallas de aviso, la línea amarilla y los altavoces del salón no salen de planos ni de fotos: son decisiones de modelado.
- El color de los renders depende del aspecto de color de Blender (desde la duodécima pasada, ACES 2.0 con saturación previa de 1.10 y exposición de -0.7; antes Khronos PBR Neutral con exposición reducida, porque AgX y ACES 1.3 desteñían el naranja). El GLB solo guarda el color base de cada material, así que en el simulador el tono final dependerá de la iluminación de allí. El naranja, el gris plata y el gris de las puertas se ajustaron a ojo.
- Los nombres y la estructura siguen el patrón del simulador. En la revisión 314 se probó la carga en el patio y el taller (solo con render por software). Siguen pendientes la animación de puertas, la escena de andén y la cabina de conducción.

## Cómo regenerarlo

Hace falta `bpy` instalado como módulo de Python. No se debe usar `python -I`, porque `bpy` agrega `bmesh` y `mathutils` al path al importarse.

```
python3 scripts/build-nm02-linea2.py --salida assets-source/nm02_linea2 --muestras 32
```

Opciones: `--vistas 1,3,6` para elegir imágenes (hay 33; la 23 solo se hace si se pide con `--vistas 23`; con `--vistas ""` no se renderiza ninguna y solo se exporta y se guarda el .blend ya preparado), `--librea referencia|blanca|naranja` para la pintura (por defecto `referencia`), `--sin-render` para solo exportar, `--sin-blend` para no guardar la escena y `--sin-efectos` para renderizar sin la pasada de efectos. Con 2 núcleos y sin GPU y con efectos, cada imagen tarda de uno y medio a seis minutos (los interiores son los más lentos) y las treinta y tres juntas toman casi dos horas, así que conviene lanzar cada vista por separado y repartirlas en tandas de menos de diez minutos. Generar y exportar los GLB tarda unos diez segundos.

## Despiece

`NM02_Mc_despiece.glb` y `NM02_M_despiece.glb` guardan el coche separado en piezas funcionales. Cada pieza es un nodo `Pieza_<id>` (con su nombre en español y una descripción en los extras del nodo) que contiene copias de los objetos del coche, y el nodo lleva el desplazamiento de la explosión. Con los desplazamientos en cero el coche queda armado, así que se puede animar entre las dos posiciones. Los desplazamientos son una decisión de presentación: techo y cielo hacia arriba, paredes, rejillas, marcos, ventanas y hojas de puerta hacia los lados (cada capa un poco más lejos que la anterior), bastidor, equipo y bogies hacia abajo, y nariz y fuelles a lo largo.

Piezas del coche con cabina (Mc). Los triángulos son de las mallas de cada pieza y el desplazamiento está en metros del sistema de Blender (X largo, Y ancho, Z arriba; en el GLB el eje vertical es Y):

| N.º | Pieza | Grupos del coche | Mallas | Triángulos | Desplazamiento (x, y, z) |
| --- | --- | --- | --- | --- | --- |
| 01 | Techo | `roof` | 1 | 1 244 | 0, 0, +2.7 |
| 02 | Cielo interior | `techoInterior` | 6 | 2 988 | 0, 0, +1.5 |
| 03 | Pasamanos y postes | `pasamanos` | 1 | 8 092 | 0, 0, +0.8 |
| 04 | Asientos | `asientos` | 2 | 13 476 | 0, 0, +0.35 |
| 05 | Piso interior | `interior` | 5 | 3 240 | 0, 0, 0 |
| 06 | Cabina del conductor | `cabinaInterior` | 20 | 5 072 | 0, 0, +1 |
| 07 | Pared lateral (+Y) | `wallPos` | 13 | 7 083 | 0, +2.2, 0 |
| 08 | Pared lateral (-Y) | `wallNeg` | 13 | 7 083 | 0, -2.2, 0 |
| 09 | Rejillas de ventilación (+Y) | `rejillasPos` | 4 | 1 152 | 0, +2.8, 0 |
| 10 | Rejillas de ventilación (-Y) | `rejillasNeg` | 4 | 1 152 | 0, -2.8, 0 |
| 11 | Marcos de puerta (+Y) | `marcosPuertaPos` | 2 | 2 240 | 0, +3.4, 0 |
| 12 | Marcos de puerta (-Y) | `marcosPuertaNeg` | 2 | 2 240 | 0, -3.4, 0 |
| 13 | Ventanas (+Y) | `ventanasPos` | 5 | 3 176 | 0, +4, 0 |
| 14 | Ventanas (-Y) | `ventanasNeg` | 5 | 3 176 | 0, -4, 0 |
| 15 | Hojas de puerta (+Y) | `hojasPos` | 29 | 5 862 | 0, +4.7, 0 |
| 16 | Hojas de puerta (-Y) | `hojasNeg` | 29 | 5 862 | 0, -4.7, 0 |
| 17 | Umbrales | `umbrales` | 1 | 864 | 0, 0, -0.35 |
| 18 | Bastidor | `bastidor` | 1 | 108 | 0, 0, -0.7 |
| 19 | Equipo bajo caja | `equipoBajoCaja` | 6 | 8 224 | 0, 0, -1.3 |
| 20 | Bogie trasero | `bogieTrasero` | 14 | 53 292 | -2.2, 0, -2.1 |
| 21 | Bogie delantero | `bogieDelantero` | 14 | 53 292 | +2.2, 0, -2.1 |
| 22 | Fuelle trasero | `fuelleTrasero` | 2 | 120 | -2, 0, 0 |
| 24 | Nariz y frente de cabina | `frenteCabina` | 22 | 11 878 | +2.6, 0, 0 |

El coche M tiene las mismas piezas menos la cabina interior y la nariz, y con fuelle delantero. La lista completa con materiales por pieza está en `NM02_modelo.json`, bajo `despiece`. Las vistas 17 a 20 muestran el Mc desde los dos lados, el frente explotado y el M. Las vistas 24 a 27 muestran solo el bogie delantero separado (de costado, desde arriba, la llanta con el rin y el motor con el cardán).

## Qué ayudaría para afinar el modelo

Medidas o planos del frente de la cabina y del costado, la cantidad real de puertas por coche, y fotos del interior de la cabina, del interior de pasajeros y de los bogies. Con eso se pueden cambiar las suposiciones de arriba por datos.
