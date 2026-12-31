# Relevo técnico · revisión 181

## Objetivo
Simulador Metro CDMX L1/L8, trenes NM-22/NM-79/MP-82, taller/inspección, conducción, seguimiento, mantenimiento de trenes y subestación. El usuario busca experiencia de videojuego, modelos/materiales realistas y controles fluidos sin carteles que tapen la vista.

## Último cambio completado
WASD caminar; arrastre con botón derecho orientar; Shift paso rápido; Ctrl agacharse mientras se mantiene; C alternativo; E interactuar; F enfocar; Tab bolsa física; Q guardar herramienta; números seleccionar herramientas preparadas; H ayuda; Esc cancelar. Cruceta oculta en escritorio, recuperable desde ayuda. No reconstruir esto desde cero.

## Módulos clave
- game-keys181.js/css: bindings compartidos y ayuda contextual.
- walk176.js: locomoción de mantenimiento y colisiones de mallas.
- platform-person178.js + person-navigation180.js: observador a altura humana y colisión con pasajeros.
- tool-bag156.js: preparación física, bolsa de suelo y selección de herramientas.
- instrument-placement180.js: colocación manual de instrumento sobre superficie y toma/colocación de puntas; cancelación restaura transformaciones.
- substation-play136.js, substation-maintenance128.js: misiones de subestación.
- maintenance-checklist179.js: checklist basado en estado real, sin botones de completar ficticios.
- station-scene.js: estaciones/pasajeros/cámaras.
- passenger-realism180.js: adultos femeninos Kamala y refinamiento de geometría infantil existente, conserva rig/animaciones.
- cockpit149.js, cab-finish180.js: cabina, brazos y etiquetas.
- home180.js + experience180.css: portada actual de cinco modos. home114.js es histórico y no es la portada montada.

## Comportamientos que preservar
Mantenimiento sobre piezas montadas en tren/tablero. Guantes puestos, no inventario como herramienta. Bolsa ya instalada en suelo; instrumentos no precolocados sobre tablero. Personas no atraviesan modelos. Andén fijo sin cortes; seguir tren activa cortes. Cámara Persona en andén se mantiene en estación. Cierre de puertas con advertencia de 5 segundos. Anuncio de próxima estación una vez durante aproximación.

## Verificaciones de la base
Requieren Node.js moderno (se usa loader propio, sin instalación de paquetes):

```sh
node scripts/verificar_imports122.mjs
node --experimental-loader ./scripts/test-loader.mjs scripts/verificar_controles181.mjs
node --experimental-loader ./scripts/test-loader.mjs scripts/verificar_anden181.mjs
node --experimental-loader ./scripts/test-loader.mjs scripts/verificar_tren_montado156.mjs
node --experimental-loader ./scripts/test-loader.mjs scripts/verificar_conduccion177.mjs
```
La base pasó estos checks: 165 módulos, 6 misiones de subestación/155 acciones proyectadas, 4 misiones de tren/175 acciones y 3 modelos de conducción. Son pruebas CPU/DOM/geometría; falta validar visualmente escenas 3D con GPU en la máquina de destino. No ejecutar todas las pruebas históricas indiscriminadamente: varias corresponden a revisiones anteriores.

## Limitaciones conocidas
No se garantiza fotorrealismo. El entorno anterior no tenía WebGL para QA visual; hay que revisar en navegador local con GPU. Los scripts Blender y fuentes son históricos: inspeccionar rutas y versiones antes de exportar. No todos los adjuntos originales están disponibles; usar solo inventario y referencias reales. No se ha auditado aquí cada plano/afluencia contra una fuente externa actual. El proyecto contiene muchas revisiones heredadas; optimizar con medición y sin borrar recursos por intuición.

Web publicada de referencia: https://metro-cdmx-simulador.santiagogonzal331575.chatgpt.site/

## Actualización 197
Selector L1/L8 previo a conducción/observación (teclas 1/8), misiones independientes con recolocación de bolsa, respuestas y bolsa por números. Garibaldi ya trae .gz: normalizar antes de añadir la extensión. Cabina restaura el frente tras cada pase con caché de superficies. Véase docs/revision197.md y scripts/verificar_misiones197.cjs.

## Actualización 198
MP82_cabina.glb.gz tenía ausente el cierre exterior de la cabina (+X). Se añade el frente al GLB conservando todos los datos previos. No invertir la carrocería: el otro extremo es el testero. Script reproducible reparar_frente198.py; prueba verificar_frente198.mjs; carga/cache 198. Véase docs/revision198.md.

## Actualización 201
Documentos y fuentes restringido al catálogo gubernamental public-sources201.js. No restaurar manuales, planos, láminas, adjuntos ni OCR: se retiraron 542 archivos de dist/docs, dist/tecnica y el archivo documental. El resguardo local está fuera del repositorio y del servidor. Las otras ramas y el historial conservan versiones anteriores; no reescribir historial sin coordinar con los colaboradores. Los lectores históricos ya no cargan esos documentos. La selección de equipos de subestación no dibuja contorno. Ayuda de mantenimiento tras cinco segundos sin acción/progreso, en idle-guide201.js, con teclas y acciones del estado actual. Se oculta al actuar, pausar, abrir plan/bolsa o salir. Sin cambios al render ni a física.

## Integración compartida 204
Recuperadas las mejoras locales 199–203 conservando Biblioteca/portal/HTML original, menú de siete opciones, catálogo gubernamental, retirada documental y ayuda por inactividad. Taller con WorkshopPlay199, puertas manipulables, bolsa acostada y agarres; conexiones/acabados e interior de ventilación; nuevo frente MP82; TrainBoarding200 permite subir, caminar y bajar; personas y Presentation203 con resolución adaptativa. Subestación mantiene contorno oculto. Cache de módulos afectados y modelos 204. Ver docs/revision204.md. Las notas locales 199/201 se renombran para conservar las notas compartidas. verificar_colaboracion añade las regresiones nuevas; pruebas navegador biblioteca204/camaras203/taller199.

## Realismo 205
Surface-detail205 añade acabado multiescala sobre los mapas originales: ocho texturas compartidas de 256 px, 2 MiB antes de mipmaps, UV3 independiente, una muestra de shader omitida en Rendimiento. No aplicar a rostros, letreros ni vidrio; vidrio físico sin transmisión extra. Las clonaciones de materiales deben usar inheritSurfaceDetail205 para conservar callbacks (Material.clone no los copia). Normales de terrazo/podotáctil independientes del albedo; preservan normales originales. Depot-detail205 añade siete lotes instanciados de fijaciones/juntas/canalizaciones/carcasa de luces, sin raycast ni nuevas colisiones, también en el taller. Sombras de inspección 2048 Cinemático/1024 Equilibrado. Cache de módulos afectados 205; modelos siguen en 204. Ver docs/revision205.md y verificar_realismo205.mjs/verificar_render205.cjs. Mantener límite de esqueletos, resolución adaptativa y todos los modos existentes.

## Controles y agarres 206
Taller permite E/F mientras Ctrl pertenece al controlador de postura; pasarela z mínimo .40 y agachado profundo .84 en la retirada de obstrucción, alcance sin ampliar. Guía por superficie real y Ctrl/W/E explícitos. Palanca sigue el pivote, dedos/pulgar opuestos, sin aplastar guante, mando .11 local más cerca. Material-grip206 usa asa/bordes/aro/pinza y centra piezas grandes; InteractionHand117 acepta perfil de contacto/opción de orientación, también en filtro de subestación. Aviso_cierre206.wav contiene cinco segundos de tono grabado audible (extracto previo tenía ambiente al inicio/final), manifiesto 206; mensaje hablado sin cambios. Ver revision206.md y verificar_audio206/palanca206; conducción177/taller199/transporte188 amplían regresiones reales. Sigue pendiente rediseñar refrigeración conforme al grupo ventilador/cámara compartida documentado, no afirmar que ese modelo ya está corregido.

## Previa 208 de Coyuya
Rama revision/coyuya-anden-central, pendiente de revisión del usuario; no integrar a main. Solo L8-10 usa isla central procedural, nuevos bordes/vías, puertas hacia la isla, población y cámara con límites centrales. Entrada ?previa=coyuya o botón del menú. Ver docs/revision208.md. Preservar los otros modelos y el trabajo de subestación que permanece en otro checkout.

## Ampliación 209 de andenes aprobada
El 31 de octubre el usuario aprobó Coyuya y pidió extender a las estaciones correspondientes. Rama revision/andenes-superficie-l1-l8. Coyuya/Iztacalco/Apatlaco/Aculco usan isla única; Constitución dos islas y tres vías, con vía central visual sin servicio automático. Observatorio conserva laterales del GLB y corrige franjas verdes heredadas a rosa. Selector local de seis estaciones, circulación opcional y cambio de andén. Las medidas y accesos son aproximados. Véase docs/revision209.md. La nota 208 de no ampliar ya fue superada por esta autorización. No mezclar el trabajo pendiente de ventilación de subestación del checkout original.

## Corrección 210 de afluencia en islas
Rama revision/andenes-superficie-l1-l8: reserva de espacio para evitar apilar pasajeros al resolver escaleras/pilares; reparto en profundidad y encuadre Detalle de andenes. Conteos y flujos de embarque conservados. Ver docs/revision210.md y verificar_afluencia210.mjs. El usuario identificó la captura como probablemente Constitución de 1917 en cámara libre. Sin integrar a main.

## Corrección 211 de pasajeros en curva
La nueva captura corresponde a ocupantes que se separan del carro, no a esperas en andén. passenger-car211 transforma figuras detalladas, instancias lejanas y apoyos con la misma referencia rígida de cada carro y sincroniza el avance visual. cabinPlacement conserva carAnchor211, también tras el embarque; no eliminarlo. Cámaras de interior/alumno usan la misma referencia. Ver docs/revision211.md y verificar_pasajeros_curva211.mjs (24 casos, ambos sentidos, tres modelos). Suite completa pasada; revisión visual de salida de Constitución. Rama revision/andenes-superficie-l1-l8, sin integrar en main.

## Corrección 212 de apoyo sobre vías
car-support212 sustituye la tangente central por dos apoyos de bogie a distancia rígida. Carrocería, viajeros y cámaras comparten esa referencia; los bogies articulan en su tangente local. bogie-batching212 conserva los triángulos/materiales/UV y agrupa dos bogies durante batchTrainStatics opcional; no modificar los GLB fuente. Distancias derivadas de modelos (.965 × 5.7 m NM22/NM79; .965 × 5.35 m MP82), no cotas certificadas. Ver docs/revision212.md y verificar_apoyos212.mjs; conserva la regresión de pasajeros211. Rama revision/andenes-superficie-l1-l8, sin integrar en main.

## Acabados fotográficos 213
Perfiles de las 39 estaciones en station-reference213; station-finish213 aplica materiales/UV sin cambiar vías, plataformas o escaleras y conserva arte original. Superficies: perfiles/muretes y malla romboidal; Constitución soportes blancos. Pavimentos/plafones de caras visibles, rebote hemisférico solo en estación. El visor ofrece las 39 estaciones y fotografía local. scripts/protegidos213.json protege doce módulos de movimiento respecto a f0587b3. Ver docs/revision213.md: contraste visual confirmado en Doctores; L1/superficies pendientes de QA WebGL por navegador sin respuesta, sin afirmar réplica integral. Primera suite completa pasó; repetición posterior agotó memoria en embarque sin fallo de aserción, se retomó con semiespacio Node de 2 MiB y todos los controles restantes pasaron; validación final completada por bloques. Rama revision/andenes-superficie-l1-l8, sin integrar en main.

## Revisión 214 de carga y comparación
ready142 comparte preparación pendiente para evitar compilaciones simultáneas con materiales eliminados. La previa espera el fin de la carga y evita reseleccionar la línea activa. Pruebas carga214/imports122/cargas197/referencias213 pasadas. QA WebGL de Gómez Farías y cambio a Iztacalco completado, sin errores de consola. Pendiente afinar contraste/patrón del pavimento, detalle de muros L1 y plafón de Iztacalco; no afirmar fidelidad completa. Ver docs/revision214.md. Misma rama de revisión, sin integrar en main.

## Acabados extendidos 215
Pisos de contraste moderado, losas L1 de escala visual .60 x .30 m, variación determinista sin damero y geometría de incrustaciones conservada en pavimentos de superficie. Veta pétrea reforzada; cubiertas superficiales con juntas lineales, Aculco cálido. Veinticinco mapas compartidos de 512 px, sin nuevas luces/objetos. Calidad y límite de 60 FPS intactos. Imports122/referencias213/carga214 pasados; QA WebGL Gómez Farías, Pino Suárez y Aculco. Las 39 estaciones usan los perfiles actualizados, pero no se declara fidelidad exacta ni QA GPU individual. Ver docs/revision215.md. Misma rama de revisión, main intacto.

## Controles y alimentación 216
C alterna agachado/de pie en mantenimiento de tren/subestación; se elimina Ctrl de esos controladores y guías. Lista de mandos de conducción visible por defecto, seis explicaciones y acciones nativas; ocultable. Botón Corte de alimentación junto a Centrar vista en explorar flota, con visor detallado recuperado de entrega local: energy-section160/energy-assets162 y energy216.css; no requiere nuevos GLB. Comparación aérea didáctica sin atribuir tecnología al modelo. Suite compartida completa pasada, incluido alimentacion216; QA WebGL de corte, cabina/lista y briefing/postura C. Ver docs/revision216.md. Rama revision/controles-y-corte-alimentacion, main todavía no actualizado con esta revisión.

## Ensayos visuales de fallos 217
Nuevo catálogo público de ocho escenarios, cuatro de tren y cuatro de subestación, en fault-catalog217.js; evidencias, inferencias, referencias primarias y datos pendientes separados. fault-lab217 ofrece contexto 3D, gráficas normalizadas, secuencia de 16 s, pausa/reinicio/avance; no mantenimiento ni inyección en el motor operativo. fault-model217 reutiliza geometrías en lectura, clona materiales y libera recursos propios al cerrar. Acceso en explorar flota y apartados de subestación. Biblioteca gubernamental y documentos retirados intactos. Tests fallos217/imports122 (195 módulos) pasados; regresión completada por bloques tras OOM de embarque209 acumulativo, sin cambiar aserciones. Ver docs/investigacion-fallos217.md. Rama revision/ensayos-visuales-fallos basada en la 216 pendiente (PR #4), sin integrar aún en main.


## Consecuencias animadas 218
Se amplía el laboratorio217 en revision/ensayos-visuales-fallos. fault-outcomes218 integra posiciones/giros desde avance absoluto, sin acumulación por fotograma; fault-animation218 articula hojas completas, aros/tornillos y marcas testigo de ruedas del clon, añade vía fija de observación y humo suave hipotético. Detalle funcional animado para ventiladores, contactos, batería y compresor; no girar conjuntos eléctricos batidos ni cambiar vías/física del juego. Variantes explícitas: protección térmica que no actúa (daño potencial, no explosión automática) y baja adherencia + bloqueo de ruedas (deslizamiento adicional supuesto). Gráficas y explicaciones coherentes con variantes. Calidad y límite60 conservados. Tests animaciones218/fallos217/imports122 pasados, 197 módulos. Véase docs/revision218.md; pendiente revisión del usuario, mismo PR5 y dependencia PR4, sin integrar en main.

## Fluidez 222
Rama mejora/fluidez-general. cloneCharacter comparte un Skeleton entre las pieles de un mismo personaje con huesos e inversas idénticos (nunca entre personajes): 347→25 actualizaciones/subidas de huesos por cuadro en andén. Vidrio de puertas/testero del tren con forceSinglePass (placas delgadas, opacidad ≤.18). RenderBudget101 añade espera creciente (6–48 s) antes de volver a subir la resolución tras una bajada, para no reasignar el lienzo cada 2 s. Se integran los niveles 221 de pasajeros lejanos (34/78 m) y subidas parciales de instancias/contactos que estaban sin publicar. platform-collision169 protegido: no se tocó. Caché 222 con scripts/sync-runtime222.py. Prueba verificar_fluidez222 en la suite. Medición CPU en SwiftShader sin dibujo, no GPU. Ver docs/revision222.md.


## Flujo de energía 249
Rama revision/flujo-energia-via-captadores. Botón de flujo en recorrido: mapa curvo y offset de vías, captación aproximada de carros motrices, convertidor/carga y retorno, lectura del modelo eléctrico245. Inyección didáctica en estación próxima, no subestaciones/seccionamiento reales. No modifica física ni mapas. Corte de alimentación añade enlace CC y seis posiciones IGBT Q1–Q6 para VVVF comparativo; separables y seleccionables. 10 000 A del tablero es suma indicativa supuesta de motores, no máximo documentado de captación. Fuentes/pendientes y verificación en docs/revision249.md. No trasladar ese valor como dato de placa ni atribuir esquema genérico a cada coche.

## Circuito continuo y pausa250
Misma rama revision/flujo-energia-via-captadores / PR3. Barras completas por ambas vías, SR didácticas independientes de SAF (distribución supuesta cada dos estaciones), derivaciones cortas, pulsos discretos con buffers estáticos y búsqueda binaria. No cálculo de red/seccionamientos. Electrónica comparativa a escala uniforme0,5. Análisis pausa sin modal ni ocultar gráficas; muestreo por engine.time evita integrar consumo durante la pausa. Presentación80 revisada como referencia conceptual, sin copiar símbolos no verificados. Ver docs/revision250.md y prueba energia250.

## Captación bilateral251
SR ilustrativas trasladadas a puntos medios de interestaciones (no ubicaciones reales verificadas). No convertir SAF en rectificadoras. Doce pares de derivaciones para seis motrices, ambos lados y sentidos; ocho barras completas por ambas vías. Corte neumático también bilateral. No duplicar corriente ni atribuir reparto real. Ver docs/revision251.md.

## Posición SR252
Fuente didáctica co-ubicada por cada local real de la maqueta (substations94), anclaje x/z/lado e ID del edificio. Se retira z=13 y distribución independiente. Alimentador desde fachada, gabinete interior, rótulo encima; conservar ambos lados de captación. No cambia clasificación SAF ni certifica función real. Ver revision252.

## Último coche253
Trazos de vía prolongados90 m en terminales y distribución auxiliar esquemática hasta los nueve coches. Anclajes locales por caja; ambos sentidos. Captación motriz y consumos intactos. Ver revision253.

## Intervalos254
Locales L1/L8 distribuidos uniformemente en cada interestación (huecos incluyendo extremos), conservando cantidad/ID/lado/tipo. SR252 los siguen. Posición ilustrativa solicitada, no topografía real. Ver revision254 y verificar_intervalos254.

## Integración255
A petición del usuario, combinar249–254 con main be19ec9 mediante PR3. Conservados mandos de carga, detalles/puertas y flujo eléctrico de subestación nuevos en main. Dos modos de flujo de recorrido mutuamente excluyentes. URLs255. Ver docs/integracion255.md.

## Red y protecciones256
Rama mejora/red-subestacion256. grid-substation256.js: panel «Red y protecciones» en la SR (230 kV SF6 Metro-Energía, FP, anillo 15 kV supuesto, densímetros SF6 3D en celdas MT con fuga, 50/51 IEC, térmico del transformador, pérdidas de diodos). Anclas de densímetros se registran antes del batching (rectifier-assets127). SVG con estilos en línea por el estilo global del CAD171. Ver docs/revision256.md.

## Dinámica y frenado257
Rama mejora/dinamica257. train-dynamics257.js añade pestaña «Dinámica y frenado» al ElectricDashboard245 (esfuerzo-velocidad, resistencia + pendiente, adherencia seca/mojada, freno combinado, energía a barra hasta 900 V EN 50163 o a resistencias, distancia de detención y curva ATP). Lee estado, no toca engine.js. Ver docs/revision257.md.

## Sistemas a bordo258
Rama mejora/a-bordo258. onboard258.js: botón «Sistemas a bordo» en seguimiento con cadena de potencia (VVVF/chopper, convertidor estático), TCMS y freno de urgencia (OR), puertas (AND) y bloque fijo/móvil con distancia real al tren de adelante. Tensiones auxiliares de la presentación marcadas sin fuente. Ver docs/revision258.md.

## Rendimiento y acabado259
Rama mejora/visual-rendimiento259. train-lod259.js (LOD por carro con capas, volúmenes lejanos), passenger-budget259.js (tope de GLB detallados por calidad), weathering259.js (desgaste procedural en mundo: túnel, vía, pisos, muros; barrido cada 90 cuadros desde StationScene.animate). Ver docs/revision259.md.

## Rendimiento260 y guardar instrumento
Rama mejora/rendimiento260. frame-budget260.js (congelar matrices de infraestructura, intervalo de multitud, costado lejano), 4 niveles de pasajeros instanciados, roster260 en caché. Guardar instrumento: ToolBag156.putAway176 + InstrumentPlacement180.store260 + storeInstrument238 con instrumento apoyado. Ver docs/revision260.md.

## S.R. real261
Rama mejora/sr-real261. sr-real261.js: grupos reales de la S.R. (Intersec, transformador 2,750 kVA 15 kV/571 V, rectificador de 168 diodos, D.U.R. 5,000 A, seccionadores, control, ventilador, C.S.), revisión de la maqueta, 17 S.R. de Línea 1 en zonas A–F con 5 C.S. Pestañas «S.R. real» y «Línea 1: zonas y S.R.» en grid-substation256 (sustituyen al anillo de 15 kV; densímetros SF6 virtuales). Letreros de S.R. en vía desde track-current250. Geometría 3D sin remodelar. Ver docs/revision261.md.

## Mando262
Rama mejora/mando262. control262.js: puestos de mando (P.C.C., P.D.C. 5.º piso, sala de interruptores, T.C.D., P.C.L., C.E.E.), equipos telemandados, enclavamientos de 85 kV, telemando por hilo piloto y coordinación de maniobras de una S.R. Pestaña «Mando: P.C.C. y P.D.C.» en grid-substation256; la S.R. en maniobra entra a zones261.out. view.realOnly262 oculta battery y fire en rectifier-view126. Ver docs/revision262.md.

## PCC263
Rama mejora/pcc263. pcc263.js: botón «P.C.C.» (instalado desde driving107), esquema de línea con trenes, zonas y S.R. de Línea 1 (ZONE_STATE261 compartido con grid-substation256), flujos motor/generador/resistencias con snapshot263 y órdenes: HoldBook263 (retención por t.wait de trenes ya detenidos), energía de línea y emergencia por los botones existentes. No toca engine.js. Ver docs/revision263.md.

## Fondo264
Rama mejora/fondo264. El fondo y la niebla de las estaciones cubiertas pasan de #18232a a #5d7482 (visual-quality100.js, palette122.covered) porque el usuario lo veía muy oscuro.

## Edificio PCC265
Rama mejora/edificio-pcc265. Menú «06 · Puestos Centrales de Control» (game86.js, modo 'pcc') carga pcc-building265.js: selector P.C.C. 1 / P.C.C. 2, edificio procedural con fachada, corte, armado animado y ocho niveles con equipo según las diapositivas (FLOORS265). P.C.C. 2 solo con su subestación de alumbrado y fuerza. Medidas y acomodo interno ilustrativos. Ver docs/revision265.md.

## Acabados PCC266
Rama mejora/texturas-pcc266. pcc-building265.js: paint266/kindOf266/dress266 aplican 9 texturas procedurales en gris (concreto, asfalto, metal, gabinete, radiador, celosía, madera, pantalla, porcelana) según el nombre de la pieza, más sombras PCFSoft, ACES, cielo en degradado y contornos. No cambia la geometría. Prueba en verificar_edificio_pcc265.mjs.

## PCC2 267
Rama mejora/pcc2-267. pcc-building265.js: AREAS267 (sala de regulación con tableros de control óptico por línea, cuarto técnico de respaldo telecom/CBTC de la Nueva Línea 1, subestación de alumbrado y fuerza), PCC2_LINES267, PCC2_NOTES267 con discrepancias (Delicias 67 vs Zaragoza; Línea 12 solo en la infografía). Ver docs/revision267.md.

## Entorno PCC268
Rama mejora/entorno-pcc268. pcc-building265.js: surroundings268 (grupo Entorno268, piezas E268_<tipo>_*), structure268/shell268 (estructura por piso, corte del P.C.C. 2) y detail268 (hijos D268_<tipo> en cada equipo). kindOf266 reconoce esos prefijos. Entorno y detalle son ilustrativos. Ver docs/revision268.md.

## Control y energía 279
Rama mejora/control-energia279. balance-reactor279.js (reactor de equilibrio 3D detrás del rectificador, se quita la bobina interna en rectifier-assets127; pestaña 'reactor' en grid-substation256). braking279.js (freno por modelo: NM-79/MP-82 solo reostático) usado por pcc263, train-dynamics257 y track-current250 (partículas regen/reo y bancos de resistencias). regulacion279.js + consola279.js montados en pcc-centro277: regímenes PA/CMC/CML, ATP, hombre muerto, bloque fijo L8 y CBTC L1, restricciones, regulación del intervalo, registrador de eventos, trenes por línea y velocidad. agenda2030-279.js: ODS 7/9/11/13 con FESEN 2024. Sobrescribe speedLimit solo en la instancia del centro. Ver docs/revision279.md.

## Diseño PCC290
Rama mejora/diseno-pcc290. pcc-design290.js: design290(root,id,geo) se llama al final de buildPcc1/buildPcc2 (piezas G290_* y pisos F290_*; interiores en el grupo Interior290_<piso> de cada piso o área). prepareNight290 tras dress266 registra materiales luminosos; setNight290(view,on) cambia día y noche (botón data-pcc290-night). PccView265 guarda hemi y fill. apply() y build() ocultan G290 en corte y armado como D268. Todo es ambientación genérica (NOTE290). Ver docs/revision290.md.

## Elenco 296
Rama mejora/elenco-nuevo296. elenco296.js: 20 pasajeros propios (MakeHuman CC0 + CMU, modelos *296.glb.gz cuantizados) en models/personajes/manifest.json; prepareNative296/createNative296/poseNative296 posan por clips (Walk, Idle, celular, sentado/sentado_celular con IK de piernas, tubo con IK de brazo al tubo real). cabin-characters.js deriva a esas funciones si template.native296; selectPassenger137 agrupa estudiantes con adultos. PersonalSpace296 separa visualmente a quienes se enciman (no toca lógica ni módulos protegidos). personal-pcc296.js pone reguladores, despachador, jefe, vigilante y técnicos en pcc-building265 (models/personal/). Modelos anteriores retirados del catálogo pero conservados. Caché 296 con scripts/sync-runtime296.py. Prueba verificar_elenco296. Ver docs/revision296.md.

## Realismo 297
Materiales con acabado procedural (`finishMaterial297`), texturas de piel y ropa a 1024 px y cuadrícula de UV de 40 en la multitud lejana para modelos propios. Ver docs/revision296.md.

Modelos rehechos en Blender (subdivisión de piel, arrugas, tono de ropa, pelo ondulado, sin cubrebocas). Modelos con ?v=298. Ver docs/revision296.md.

Limpieza de manchas en piel y ropa: fondo del atlas rellenado, piezas de piel igualadas, costuras soldadas. Modelos con ?v=300. Ver docs/revision296.md.

Ropa sin manchas (fondo oscuro mal detectado), mochilas separadas, vida propia en pasajeros cercanos (life297). Sufijo ?v=301. Ver docs/revision296.md.

- 304: toda la ropa del elenco se rehizo desde cero (`ropa_nueva.py` en el flujo de modelos), con pelo por mechones, cejas y pestañas. Pendiente: pliegues, estampados y uniformes con detalle, hombros aún algo cuadrados.
- 305: ropa más fina, complexión por sexo y pelo pegado al cráneo; pendiente manchas naranjas en brazos de la multitud lejana.
- 306: iconos del menú de inicio para PCC, alimentación y electrónica de potencia.
- 307: movil307.css ajusta el HUD del seguimiento de red en pantallas de hasta 640 px.

- v309: se eliminaron todos los modelos de personas (pasajeros y personal P.C.C.); catálogo vacío, el simulador funciona sin gente. Se retiraron del gate `multitud202`, `personas203` y `elenco296` hasta rehacer los personajes. Ver docs/revision296.md.

- v310: personaje piloto `oficinista_hombre296` con cuerpo nuevo (SDF) y ropa interior; catálogo de un solo modelo. Generador en scripts/personajes/. Falta rehacer el resto y la ropa.

- 311: personajes hombre y mujer regenerados con `scripts/personajes/mh_cuerpo.py` + `mh_extras.py` (ropa interior por piezas, pelo con tarjetas). Falta: ropa por capas ajustadas, variantes (niño, adulto mayor, tonos de piel) y afinar peinados largo y chongo.

- 312: efectos visuales en todo el simulador (oclusión ambiental, bloom, niebla por altura, borde Fresnel, dispersión aproximada y tonos ACES) en `dist/visual-effects312.js`, enganchados desde `photographicRenderer130`, `refineMaterials110` e `inheritSurfaceDetail205`. Interruptores: `?efectos=0` y `?tono=neutral`. Sufijo ?v=331 (sync-runtime331.py). Verificado solo por software, sin GPU. Ver docs/revision312.md.

- 313: Línea 2 conectada a la red del simulador (etapa 1): `dist/linea2-313.js` extiende `MetroEngine` sin tocar engine.js, mapa esquemático, 24 estaciones, demanda de julio de 2026 y andenes genéricos en 3D. Falta el NM-02 en la escena y los andenes reales. Sufijo ?v=332 (sync-runtime332.py). Ver docs/linea2-integracion313.md.

- 314: NM-02 en el patio y el taller con despiece propio (23 y 22 piezas, `dist/nm02-taller314.js`, `models/NM02_*.glb.gz`, `scripts/build-nm02-taller314.py`). Sin motores, captadores, cofre ni cabina de conducción; el taller desactiva esos conjuntos y "Conducir" avisa. Mantenimiento con el tren montado en la puerta 2. Sufijo ?v=333 (sync-runtime333.py). Verificado solo por software, sin GPU. Ver docs/nm02-taller314.md.
- 315: NM-83A (Línea 3) en el patio y el taller como modelo derivado del NM-79 (`dist/nm83a-taller315.js`, archivos del NM-79 cargados como entrada propia, sin cerraduras L8). Frente y detalles propios por verificar con fotografías. La Línea 3 no está en la red: "Conducir" y "Observar la red" avisan. Sufijo ?v=334 (sync-runtime334.py). Verificado solo por software, sin GPU. Ver docs/nm83a-taller315.md.
- 316: NM-83A con coches propios (`dist/models/NM83A_cabina.glb.gz` y `NM83A_intermedio.glb.gz`), generados por `scripts/build-nm83a-taller315.py` a partir de los GLB del NM-79 y de cuatro fotografías de referencia (frente plano, panel de cuatro focos, pantalla UNIVERSIDAD, puerta de cabina cerrada, franja lima curva, puertas grises, techo rojizo, rótulos CDMX y 461). Las fotos no están en el repositorio (llevan marca de agua). Interior, bogies, motores y equipo bajo caja siguen siendo los del NM-79 y `ASSET_BASE315` solo indica de qué modelo toma el ajuste de asientos. El número 461 sale de una foto. Sufijo ?v=335 (sync-runtime335.py). Verificado solo por software, sin GPU. Ver docs/nm83a-taller315.md.
- 317: NM-83A con más detalle según las fotos: techo gris, ventanas laterales de 1.18 x 0.98 m con marco claro (reemplazan las de 2.0 m del NM-79), puertas gris claro con ventana angosta (placas hijas de cada hoja) y jambas grises, parabrisas con marco plateado y vidrio oscuro, emblema CDMX, faldón oscuro en lugar del travesaño y enganche del NM-79. Todo en `scripts/build-nm83a-taller315.py`. Los materiales nuevos se llaman "Pintura ..."/"Junta ..." porque `material-realism110.js` clasifica por nombre de material y, si no lo reconoce, por nombre de malla (una hoja gris con malla "Acero..." salía casi negra). `trainAsset` pide `NM83A_*.glb.gz?v=317`. Sufijo ?v=336 (sync-runtime336.py). Verificado solo por software, sin GPU.
- 318: NM-83A con acabado más fino: ventanas de 1.02 x 1.06 m con marco, rebaje y vidrio oscuro tintado (también hojas y puerta de cabina), molduras metálicas propias (los nombres 'lustrosa/lustroso' evitan que `material-realism110.js` las reclasifique por nombre; llevan una textura blanca de un texel), techo con normales suavizadas, realce emisivo bajo en la pintura y tapa del enganche. Activos `?v=318`, módulos `?v=337` (`scripts/sync-runtime337.py`).
- 319: el techo del NM-83A va del mismo naranja que el cuerpo (material `Pintura naranja exterior`), según la foto de la unidad 498; las revisiones 317 y 318 lo habían puesto gris. Activos `?v=319`, módulos `?v=338` (`scripts/sync-runtime338.py`).
- 320: puertas del NM-83A: ventana angosta (0.24 x 0.82 m) con marco fino y vidrio oscuro, placas exterior e interior hijas de cada hoja, sin la junta negra ni las piezas `Sello metalico puerta45` y `Junta inferior vidrio45` del NM-79. El nodo del vidrio de las hojas se renombra `Tinte oscuro de puerta NM83A` porque `material-realism110.js` clasifica también por el nombre de la malla y `Cristal` lo vuelve vidrio claro. Activos `?v=320`, módulos `?v=339` (`scripts/sync-runtime339.py`).
- 321: NE-92 (Línea 3) en el patio y el taller como sexto tren (`dist/models/NE92_cabina.glb.gz` y `NE92_intermedio.glb.gz`, generados por `scripts/build-ne92-taller321.py` a partir del NM-79 y de cuatro fotografías: naranja liso, techo gris oscuro, frente con panel gris, faros y número 542, puertas grises con ventana angosta, asientos azules y piso verde). Bogies, motores, bajos y testero trasero siguen siendo del NM-79; frente plano y aproximado. La Línea 3 no está en la red: "Conducir" y "Observar la red" avisan. Activos `?v=321`, módulos `?v=340` (`scripts/sync-runtime340.py`). Patio de 77 m, etiquetas en 6, 3 y 2 columnas. Verificado solo por software, sin GPU. Ver docs/ne92-taller321.md.
- 322: NE-92 afinado (`scripts/build-ne92-taller321.py`): laca bermellón única con textura y capa transparente, normales aplanadas, banda baja con suciedad, rótulo lateral, juntas del techo; frente con forma (piel paramétrica con esquinas redondeadas, parabrisas inclinado con vidrio, burlete y limpiaparabrisas, faros, bandera y rejilla redonda sobre la curva); cielo interior con rejillas de ventilador. Activos `?v=322`, módulos `?v=341` (`scripts/sync-runtime341.py`). Frente aproximado y bogies, motores y testero trasero siguen siendo del NM-79. Verificado solo por software, sin GPU. Ver docs/ne92-taller321.md.
- 323: interiores del NE-92 (`scripts/build-ne92-taller321.py`): arcos cromados por pareja de respaldos (sustituyen las barras del NM-79), azul de asiento más intenso, piso verde más claro con rayas amarillas gastadas, difusores amarillentos, postes y barras de acero claro (`Tubo lustroso de pasillo NE92`, sin "Pasamanos" en el nombre porque el visor clasifica por nombre), rejillas circulares con emisión y cajas del difusor en gris oscuro. Los asientos siguen siendo los del NM-79. Activos `?v=323`, módulos `?v=342` (`scripts/sync-runtime342.py`). Verificado solo por software, sin GPU. Ver docs/ne92-taller321.md.
- 324: NE-92 piso moteado con suciedad junto a las paredes (calcomanía de 2368 x 380 px en paleta de 64 colores, `Marcas del piso NE92`) y dos rejillas rectangulares de lamas en el cielo (`Rejillas rectangulares de ventilacion NE92`). Sin cambios en bajos, bogies ni cabina: no hay fotos. Activos `?v=324`, módulos `?v=343` (`scripts/sync-runtime343.py`). Verificado solo por software, sin GPU. Ver docs/ne92-taller321.md.
- 325: cabina del conductor del NE-92 rehecha (`scripts/build-ne92-taller321.py`, `cab_rebuild`): pupitre curvo gris azulado con textura de teclado, pantalla e interruptores y dos palancas, tablero azul con relojes y luces, paredes del frente azules, asiento gris, y fondo del parabrisas de una sola cara. Quita las ~100 piezas del pupitre del NM-79 solo en este GLB. Activos `?v=325`, módulos `?v=344` (`scripts/sync-runtime344.py`). Verificado solo por software, sin GPU. Ver docs/ne92-taller321.md.
- 326: detalles de la cabina del NE-92 (`scripts/build-ne92-taller321.py`, `cab_details`): forro azul de la puerta de cabina y de la pared con ventana de esquinas redondeadas, hule acanalado en el piso de la cabina y tapizado perforado del asiento del operador. Ojo: `interior-clearance174.js` mide el piso con cualquier malla llamada `interior__Piso*`; el hule se llama `interior__Alfombra…` para no romper el ajuste de asientos. Activos `?v=326`, módulos `?v=345` (`scripts/sync-runtime345.py`). Verificado solo por software, sin GPU. Ver docs/ne92-taller321.md.
- 327: NM-73 (Línea 4) como séptimo tren del patio y del taller (`scripts/build-nm73-taller327.py`, parte de los coches del NM-79 y de `build-ne92-taller321.py`): frente tipo cabina modernizada con marco gris claro, parabrisas oscuro, placa 581 y faldón naranja rojizo; costados con laca naranja rojiza, dos franjas grises y pilares en las ventanas; puertas gris oscuro; interior crema con asientos azul grisáceo. No está el frente clásico facetado ni hay fotos de bogies, cabina por dentro y testero trasero (siguen siendo los del NM-79). Patio de 88 m, `maxDistance` de 175 y niebla 140 a 330. Activos `?v=327`, módulos `?v=346` (`scripts/sync-runtime346.py`). Verificado solo por software, sin GPU. Ver docs/nm73-taller327.md.
- 328: detalles del NM-73 (`scripts/build-nm73-taller327.py`): pilares de ventana de 22 cm con filete de hule y placa crema por dentro, ventana 1.10 x 1.04 m, marco frontal gris más oscuro, parabrisas con unos 6° de inclinación, junta oscura bajo el marco, cinta azul con degradado y forro azul en la puerta de cabina. Activos del NM-73 con `?v=328`; módulos con `?v=347` (`scripts/sync-runtime347.py`). Detalle en `docs/nm73-taller327.md`.
- 329: acabados de todos los trenes (`dist/acabados329.js`, enganchado en `dist/material-realism110.js` y marcado desde `enhanceMetroMaterials` en `dist/metro-render.js`): laca con capa transparente, metal con más reflejo, vidrio con efecto Fresnel y franjas de luz de estudio en el entorno del taller (`dist/render-environment122.js`). Solo trenes; módulos con `?v=348` (`scripts/sync-runtime348.py`); prueba `scripts/verificar_acabados329.cjs`. Detalle y límites en `docs/acabados-trenes329.md`.
- 330: curvas de los trenes de conducción (`scripts/build-curvas330.py`, `docs/curvas-trenes330.md`): techo del NM-22, NM-79 y MP-82 y frente del NM-22 con normales por esquina suavizadas (arista viva 45° a 55°), sin mover posiciones, UV ni nombres. Versión de caché de esos modelos 330 (`depot86.js`, `station-scene.js`, `recorrido-escenas275.js`), sufijos con `scripts/sync-runtime349.py`. Prueba: `python3 scripts/verificar_curvas330.py`. Siluetas sin cambio por falta de fotos de referencia.
- 331: cierre lateral de la cabina del MP-82 (`scripts/build-cabinas331.py`, `docs/curvas-trenes330.md`): dos paneles `Cierre lateral de cabina MP82 -1/+1` en esmalte naranja cierran el hueco triangular entre la puerta de cabina y el frente inclinado, con la esquina redondeada (cuarto de círculo de 4.4 cm). Caché de modelos de conducción 331, sufijos con `scripts/sync-runtime350.py`. Prueba: `python3 scripts/verificar_cabinas331.py`.
- 332: MP-68 (Línea 5) como octavo tren del patio y del taller (`scripts/build-mp68-taller332.py`, carga `build-nm73-taller327.py` y le sustituye costados, frente, interior y nombres): laca naranja rojiza, techo gris claro, ventanas altas con marco plateado y rejillas arriba y abajo, puertas gris plateado, frente casi vertical con parabrisas en marco plateado, cuatro faros en la franja baja, pantalla de destino, placa 120 y faldón oscuro; interior azul grisáceo con asientos azul verdoso, respaldos crema y arcos cromados. No están las variantes de pintura ni hay fotos de bogies, cabina por dentro y testero trasero (siguen siendo los del NM-79). Patio de 99 m, `maxDistance` de 195 y niebla 150 a 340. Activos `?v=332`, módulos `?v=351` (`scripts/sync-runtime351.py`). Verificado solo por software, sin GPU. Ver docs/mp68-taller332.md.
- 333: más detalle en el MP-68 (`scripts/build-mp68-detalles333.py`, carga `build-mp68-taller332.py` y le sustituye frente, costados de la cabina e interior): frente en cuña con chaflanes, filete plateado, pantalla ámbar, placa de metal con cuatro faros en aros, placa y número pintado, limpiaparabrisas y defensa; costados de cabina con marco, pasamanos y rejillas; asientos con borde y panel por delante, marco metálico y panel crema por detrás, abrazaderas en los postes, zócalo crema y jambas cromadas en las puertas. Activos `?v=333`, módulos `?v=352` (sync-runtime352.py). Detalle en docs/mp68-taller332.md.
- 334: cabina del MP-68 visible (`scripts/build-mp68-cabina334.py`, carga `build-mp68-detalles333.py`): hueco real en la piel del parabrisas (sin fondo oscuro; `Front.skin` se sustituye por una versión con filas y columnas en el borde del vidrio), tabique con ventanilla y puerta, forro de techo y lámpara en el coche con cabina, enganche delantero con ojal y mangueras y lentes en las luces de posición. Datos de línea del compendio 7EV1 en la descripción del taller. Activo `MP68` versión 334; sufijos `?v=353` con `scripts/sync-runtime353.py`. Detalle en `docs/mp68-taller332.md`.
- 335: frentes continuos en MP-68, NM-73 y NE-92 (`scripts/build-mp68-frente335.py` y `scripts/build-frentes-nm73-ne92-335.py`, `docs/mp68-taller332.md`): la parte alta de la piel del frente sigue la corona del techo (antes era un arco mucho más angosto y el techo sobresalía como tapa), la cuña llega hasta arriba y el techo gris empieza en x = -7.77, se recortan los paneles interiores que asomaban por fuera de la cuña y se quita el par de tubos cromados `Pasamanos acero pulido` que flotaba junto al frente; en el NE-92 además se hunden los extremos del panel frontal gris para que no sobresalga en la esquina. Activos con `?v=335`, módulos con `?v=354` (`scripts/sync-runtime354.py`). Prueba: `scripts/verificar_mp68_taller332.cjs` (`335 PASS continuous front`). NM-83A y NM-02 no cambian. Solo se comprobó por software (SwiftShader), sin GPU ni FPS.
- 336: acabado de pintura menos plástico en todos los trenes con `trainFinish329` (`dist/acabados329.js`, `dist/desgaste336.js`, `docs/mp68-taller332.md`): la laca de carrocería pasa de barniz casi espejo (clearcoat .95, rugosidad .26) a esmalte semibrillante (clearcoat .24, rugosidad base .46, metalness 0, envMap .8); puertas y techo quedan más mates. `desgaste336.js` añade por shader (`onBeforeCompile` encadenado) variación de tono por zona, decoloración en la parte alta, vetas verticales de lluvia, suciedad en el zócalo y cerca de los bogies, techo más sucio y variación de rugosidad; el patrón usa atributos por vértice en el marco del coche (`carPos336`, `carNrm336`, calculados una vez en `refineMaterials110`), así que se mueve con el tren y sobrevive al despiece, y se atenúa con la distancia. `inheritWeather336` se llama desde `inheritSurfaceDetail205` para que los clones de materiales (depósito) conserven el desgaste. La luz de borde de la pintura baja de .30 a .16 en `visual-effects312.js`. Módulos con `?v=355` (`scripts/sync-runtime355.py`); los GLB no cambian. Pruebas: `scripts/verificar_acabados329.cjs` (`329/336 PASS`), las de taller de MP-68, NM-73, NE-92, NM-83A y NM-02, y `verificar_realismo205.mjs` / `verificar_efectos312.mjs` con el sufijo nuevo. Verificación solo por software (SwiftShader, sin GPU): no se mide fotorrealismo ni fotogramas por segundo.
