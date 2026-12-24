# Revisión 296: elenco propio de pasajeros y personal del P.C.C.

Rama `mejora/elenco-nuevo296`. Sustituye a los pasajeros por el elenco hecho para el concurso y pone al personal en los dos edificios de los P.C.C. El conductor y los técnicos de mantenimiento de trenes no cambian.

## De dónde salen los modelos

- Base humana MakeHuman (CC0) armada en Blender con esqueleto de 63 huesos: dedos, párpados, mandíbula, cejas, pelo con dos huesos y, en faldas y vestidos, un anillo de huesos.
- Movimientos capturados de la base CMU, retocados: postura por segmentos, peso en una pierna, braceo contrario a la pierna, respiración, mirada, parpadeo y mandíbula al hablar.
- Ropa y peinados propios; algunas prendas se tomaron de fotos de referencia del usuario, sin copiar a ninguna persona.
- Para ejecución cada modelo lleva solo los movimientos que usa la simulación, texturas a 512 px y geometría cuantizada. Pesa cerca de 1 MB comprimido: 20 pasajeros suman 23 MB y el personal 7 MB.

## Pasajeros (`elenco296.js`)

- `models/personajes/manifest.json` lista 20 modelos: siete hombres, ocho mujeres, tres estudiantes, un niño y una mamá. Los modelos anteriores quedan en el repositorio para las pruebas históricas; el catálogo los marca como retirados.
- Para elegir, los estudiantes y los adultos del mismo sexo forman un solo grupo, así casi no se repiten caras. El niño solo se usa para niños; la mamá, para quien viaja con bebé, aunque no lleva un bebé en brazos.
- Cada estado usa su movimiento:
  - Caminar avanza con la distancia recorrida, para que los pies no patinen.
  - De pie: espera normal o con el celular.
  - Sentado: normal o con celular. El movimiento se capturó en un asiento más bajo, así que el cuerpo sube a la altura del asiento del coche (50.7 cm) y las piernas se ajustan con cinemática inversa para que los pies sigan en el piso.
  - Junto a un tubo: la mano libre lo rodea. El brazo se ajusta con cinemática inversa hasta que el puño queda en el tubo real del coche, y el puño gira con el brazo.
- Entre estados se mezcla con los pesos que da la simulación (`seatBlend`, `gripBlend`, velocidad).
- En la multitud lejana, la que se dibuja agrupada, se ocultan los mechones finos y queda la capa de pelo. Las posiciones se pasan a flotantes al cargar, porque esa multitud reescribe la malla deformada en metros.

## Acabado de realismo (297)

- Los modelos se rehicieron desde los originales de 2048 px: piel y ropa pasan de 512 a 1024 px, el pelo se queda en 512. La carga inicial de pasajeros sube de unos 23 MB a 25 MB.
- `finishMaterial297` (en `elenco296.js`) ajusta los materiales al cargar, sin tocar geometría ni animación:
  - Piel: poros finos con un mapa de normales procedural, un poco de luz que la atraviesa (las sombras toman el tono de la piel) y vello fino.
  - Ojos: brillo húmedo.
  - Ropa: trama fina y brillo suave en los bordes de la tela.
  - Pelo: menos brillo plástico.
- La multitud lejana agrupaba vértices con una cuadrícula de UV de 2×2, pensada para texturas sin atlas. Con los atlas de estos modelos mezclaba islas distintas y producía manchas oscuras y caras partidas. Ahora usa una cuadrícula de 40×40 para los modelos propios (`instanced-passengers121.js`).
- Los modelos se piden con `?v=297` para no recibir copias antiguas de la caché.
- Segunda pasada: piel y pelo más mates, tela sin brillo con arrugas y trama, y simplificación más fina de la multitud intermedia (la ropa ya no deja ver la piel). Quedan motas pequeñas en algunas caras a 2–3 m.
- Límite: se comprobó con render por software, no en GPU real; el brillo de tela añade algo de costo por pixel.

## Rehechura en Blender (298)

Los modelos se volvieron a procesar con Blender sin interfaz (`bpy`) desde los originales de 2048 px:
- Piel con una subdivisión: cuerpo, cara y manos pasan de ~6 mil a ~22 mil vértices y dejan de verse facetados.
- Arrugas modeladas en la ropa (codos, rodillas, hombros y cintura), con una onda fina de tela.
- Tono uniforme por tela: las piezas del atlas de una misma prenda tenían tonos distintos (delante claro, atrás café) y parecían camuflaje; ahora se igualan y se atenúan las bandas anchas. Los estampados conservan su dibujo.
- Pelo: cada mechón se ondula y se separa del cráneo con raíz fija, para que deje de ser una cartulina plana. Las texturas de pelo pasan a paleta reducida para no pesar.
- Se quitaron los cubrebocas y sus ligas de la malla de la ropa: se veían como una malla azul pegada a la cara.
- Tonos de piel: los 27 modelos tenían casi el mismo matiz y saturación (solo cambiaba un poco el brillo). Cada personaje tiene ahora un tono objetivo propio, de piel clara a morena oscura, con matices distintos; se recolorea solo la piel de la textura y se conservan cejas, labios y sombras (`texfix.py`, usado al preparar los modelos).
- La carga inicial de pasajeros sube de unos 25 MB a unos 30 MB.
- Límites: algunas caras (niño, señora de falda) conservan manchas pequeñas que vienen de la textura original; las puntas del pelo aún se ven algo escalonadas de cerca; sin tela ni pelo simulados en tiempo real.
- Limpieza de manchas (300): se rellenó el fondo oscuro del atlas que se filtraba en los bordes de cada pieza, se igualó el tono de las piezas de piel que quedaban más claras u oscuras que la cara, se soldaron las costuras abiertas que dejaba la subdivisión y se suavizaron los bordes rasgados de la ropa donde estaba el cubrebocas. Se revisaron las 20 caras con luz neutra y ya no se ven manchas. Modelos con ?v=300. Sigue sin verificarse en GPU real, solo con render por software.
- Multitud lejana menos rígida (301): los pasajeros parados ya no eran clones congelados. Ahora cada uno toma una de cuatro posturas de espera, gira un poco, varía su estatura (±5 %) y su ancho (±4 %) y se balancea apenas sobre los pies. Los sentados no cambian. Es un cambio de la multitud instanciada, no de los modelos.
- Ropa, mochilas y vida propia (301): se encontró que el filtro de fondo de las texturas de ropa tomaba los pantalones y prendas oscuras como fondo y los rellenaba con el color de la playera; ahora solo cuenta como fondo el negro puro. La tela queda siempre por fuera de la piel (sin arrugas hacia adentro, 4 mm de holgura), con lo que ya no se ve la piel a través de la ropa. Las mochilas se detectan por su volumen detrás de la columna y se separan 3 cm de la espalda. Los pasajeros cercanos respiran, mueven la cabeza, pasan el peso de una pierna a otra y, al caminar, el torso acompaña el paso (`life297` en elenco296.js). Modelos y módulos con ?v=301. El flujo de caminata e interacción entre personas (módulos protegidos) no se tocó.
- Bordes de ropa (302): el recorte del borde de cada pieza de la textura de ropa pasó de 2 a 4 px para quitar el contorno oscuro que dejaban las prendas claras. Modelos con ?v=302. Quedan marcas menores: una franja azul oscuro en el hombro de algunas camisas y un parche de piel más oscuro en la sien de algunos personajes.
- Caras y mangas (303): la multitud instanciada agrupaba los vértices de la cabeza a 1.6 cm y deformaba ojos y cejas en manchas oscuras; ahora agrupa a 7 mm. En la textura de ropa lisa se aplanaron también las ondas medias que dejaban manchas en las mangas. Modelos con ?v=303. Pendiente: el pelo se ve como gorro de cerca y hay una franja oscura en el hombro de algunas camisas.

## Espacio personal (análisis de la interacción entre personas)

Se midió la multitud con la simulación corriendo (Línea 1, Pantitlán, 8:00, carga automática, 150 a 180 s, unas 540 personas por muestra). Antes del cambio se encontró esto:

- No hay asientos ocupados dos veces.
- Quienes se agarran quedan a 36 cm del tubo, todos a 1.22 m de altura.
- Había 278 casos de dos personas a menos de 25 cm, es decir, encimadas. Venían de tres situaciones de los módulos protegidos de flujo:
  - La fila que espera en la puerta deja a dos personas en el mismo punto, a unos 6 cm.
  - Quien cruza el andén pasa a través de quien espera.
  - Quien sube pasa por donde otro ya está parado dentro del coche.
- Un adulto y el niño que lleva de la mano van a 20 cm, pero eso es intencional.

`PersonalSpace296` corrige solo lo que se dibuja:

- Cada persona se aparta hasta 30 cm de quien invade su espacio (radio de 23 cm en adultos y 17 cm en niños), con un deslizamiento suave para que no tiemble.
- Los sentados y quienes están agarrados al tubo no se mueven.
- El adulto y el niño de la mano siguen juntos.
- No cambia la posición lógica, los asientos, los tubos ni los conteos. Los módulos protegidos no se tocan.

Resultado con la misma medición:

- Línea 8, Garibaldi, unas 120 personas por muestra: 8 casos a menos de 25 cm en 138 muestras, sin asientos dobles y con el agarre igual de bien.

- Los casos a menos de 25 cm bajaron de 278 a 30, un 89 % menos.
- Los cruces a entre 25 y 42 cm siguen, porque son roces de hombro entre quienes caminan, normales en hora pico.

## Personal del P.C.C. (`personal-pcc296.js`)

- **P.C.C. 1, quinto piso.** Dos reguladores por grupo de pupitres: siete tecleando sentados y uno contestando el teléfono de pie. También están el despachador del P.D.C., tecleando en su pupitre, y el jefe de reguladores, explicando frente al tablero de distribución.
- **P.C.C. 1, otros pisos.** Hay un vigilante en la consola de videovigilancia, un técnico revisando la sala de relevadores, una técnica en telefonía y un técnico apretando en una celda de 15 kV.
- **P.C.C. 2.** Hay un regulador por línea en la sala circular, el jefe explicando frente a un tablero de control óptico y una técnica en los gabinetes de CBTC.
- Los pupitres del edificio son consolas de 0.95 a 1 m de alto, así que quien teclea sentado usa una silla alta con aro para los pies.
- Las cantidades y posiciones son ambientación, no una plantilla real de turno.

## Verificación

- `verificar_elenco296.mjs` (en la suite) comprueba:
  - Los 20 modelos y sus movimientos.
  - Los 19 adultos sentados tienen la cadera en el asiento y los pies en el piso.
  - Las 19 manos quedan a menos de 3 cm del tubo.
  - El paso avanza con la distancia recorrida.
  - El espacio personal no mueve a los sentados, a los agarrados, al adulto con el niño ni la posición lógica.
  - La colocación del personal en los dos edificios.
- Se ajustaron dos pruebas anteriores al elenco nuevo. `verificar_personas203` acepta los materiales de pelo `pelo`/`mechones` con recorte de 0.5. `verificar_realismo224` comprueba que un catálogo antiguo ya no carga modelos retirados y que el cargador vuelve al elenco nuevo.
- Revisión visual en Chromium con SwiftShader: andén, interior, acercamientos a personas sentadas, agarradas y caminando, y los dos P.C.C. No es una medición en GPU.

## Límites

- No hay simulación de tela; las faldas usan huesos y caen más rígidas que una tela real.
- El pelo largo se mece con un resorte horneado en cada movimiento, no con física en tiempo real.
- La mamá no lleva bebé en brazos.
- El espacio personal es visual. Quien camina todavía no rodea a los demás en la lógica del flujo; eso requiere autorización para modificar los módulos protegidos de flujo y colisión.
- No se mide el rendimiento en GPU. La carga inicial de modelos de pasajeros pasa de unos 11 MB a 23 MB.

## Revisión 304: ropa, pelo, cejas y pestañas hechos desde cero

- Camisa, pantalón o falda, mangas y mochila se modelan en Blender (`ropa_nueva.py`) con silueta propia sacada del esqueleto, ya sin reutilizar la ropa vieja. Solo se lee de ella el color y el tipo de prenda.
- El pelo se construye con mechones sueltos desde el cuero cabelludo; las cejas y las pestañas son piezas aparte unidas al hueso de la cabeza.
- Límites conocidos: sin pliegues ni costuras, sin estampados (cuadros, chalecos de uniforme) y el celular en mano se perdió. Todo se vio con render por software, sin GPU real.
- Modelos regenerados con sufijo `?v=304`.

## Revisión 305: ropa más fina, pelo pegado al cráneo y complexión por sexo

- Telas con menos grosor y menos holgura sobre el cuerpo; hombros cerrados contra las mangas.
- Complexión distinta para mujeres (busto, cadera y cintura) y para hombres (hombros y pecho rectos).
- Pelo por mechones que siguen la superficie del cráneo; cejas más finas; pestañas más cortas.
- Pasajeros lejanos con pasos de simplificación más finos en los modelos nativos (`LOD_NATIVE304`).
- Límite conocido: en la multitud lejana siguen viéndose manchas naranjas en algunos brazos. Todo se comprobó con render por software.

## Revisión 306: menú de inicio

- Los modos 06, 07 y 08 del menú (PCC, alimentación eléctrica y electrónica de potencia) no tenían icono propio y la consola mostraba tres errores de trazado SVG. Ahora tienen icono a la izquierda como los demás y se oculta el icono duplicado de la derecha.
- Sigue apareciendo un 404 de `runtime/demand-summary.json` en la consola; la aplicación lo trata como opcional y no se inventó el archivo porque no hay datos fuente.

## Revisión 307: seguimiento de red en teléfono

- En pantallas de hasta 640 px, la barra de herramientas (Cámaras, Mapa, Análisis eléctrico…) se salía de la pantalla y se encimaba con el panel de la estación. Ahora va en una fila con desplazamiento horizontal sobre la parte baja, los casilleros de corte quedan sobre ella y los botones de carga y de hora se desplazan en una sola fila.
- Archivo nuevo `movil307.css`, enlazado al final de `index.html`; no cambia el escritorio.
- Se comprobó con capturas a 390 px de ancho y render por software; no se probó en un teléfono real.

## 308 · Mangas largas hasta la muñeca
Cuando el cuerpo base no trae piel de antebrazo, la manga se alarga hasta la muñeca para que las manos no queden flotando. Se regeneraron los 27 personajes. Comprobado solo con render por software.

## 309 · Personajes desde cero (limpieza total)
Por indicación del usuario se eliminaron del repositorio los 26 modelos de pasajeros (incluidos los cinco antiguos) y los 7 del personal del P.C.C., junto con su catálogo. El catálogo `models/personajes/manifest.json` queda vacío (`[]`) y el cargador lo trata como «sin personajes»: el simulador arranca sin gente y sin errores nuevos de consola (solo el 404 opcional de `demand-summary.json`). El personal del P.C.C. se desactiva con `STAFF_MODELS309=false`.
Se quitaron de `verificar_colaboracion.mjs` las tres pruebas que exigen que existan los modelos (`multitud202`, `personas203`, `elenco296`); los archivos de prueba se conservan para reactivarlos cuando haya personajes nuevos.
Pendiente: rehacer los personajes desde cero.

## 310 · Cuerpo base nuevo (solo ropa interior)
Primer personaje desde cero: `oficinista_hombre296`. Ya no depende del torso del cuerpo viejo (que no existía: solo traía cabeza, manos y pies). El torso, los brazos y las piernas se generan en Blender como una superficie implícita (unión suave de cápsulas y elipsoides) atada al esqueleto con pesos automáticos. Se conservan solo la cabeza y las manos del modelo anterior. Pies descalzos nuevos, pelo y cejas nuevos y ropa interior moldeada sobre el cuerpo. Sin camisa, pantalón ni zapatos: la ropa se modela después, prenda por prenda.
Generador: `scripts/personajes/cuerpo_sdf.py` (Blender como módulo de Python); vista previa rápida: `scripts/personajes/vista.py`.
El catálogo `manifest.json` lista solo este personaje. Comprobado con render por software.

## 311: personajes con ropa interior por patrones

- Hombre y mujer nuevos (`oficinista_hombre296`, `oficinista_mujer296`), cuerpo MakeHuman (CC0) sin cambios de anatomía.
- Ropa interior negra armada con piezas de patrón (paneles con grosor, cenefa elástica y cordones): slip para él; top de triángulos con tiras al cuello y a la espalda, y bikini de tiras para ella.
- Pelo con tarjetas alfa. Generadores en `scripts/personajes/`.
- Verificado solo con renders por software (Blender y SwiftShader), no en un GPU real.

## 312 · Ropa del hombre por piezas
- `scripts/personajes/ropa_hombre.py`: playera, camisa de manga larga (cuello, puños, botones) y pantalón, cortados de la superficie del cuerpo con holgura, alisados y con ribetes en bordes.
- Oficinista: camisa + pantalón. Joven: playera + pantalón (`joven_hombre296`).
- Verificado solo con renders de software (Cycles y SwiftShader), no en un equipo real.

## 312b · Telas reales (Lupa)
- Tres telas generadas con Lupa (ideogram-4-6, 1k): punto de algodón, popelina y sarga; se hicieron sin costura y sin variación de luz (`scripts/personajes/telas/*.png`) y se usan como mapa de detalle multiplicado por el color de cada prenda.
- Reparto de hombres: oficinista, joven, operario A/B, técnico, usuario A/B y adulto mayor (piel de güero a moreno oscuro).

## 312c · Accesorios
- `scripts/personajes/ropa_acc.py`: tenis (suela de dos capas, capellada por cortes, agujetas y moño), botas de trabajo, casco con cresta y visera, chaleco reflectante con bandas.
- Operarios llevan chaleco, casco y botas; el resto, tenis. Se evaluó el generador 3D de Lupa (100 créditos por objeto y descarga limitada por plan) y se descartó.

## Nota 312d: ropa de mujer y elenco femenino

- Prendas nuevas en `scripts/personajes/ropa_mujer.py`: top de tirantes, blusa, blusa larga, short, capri, pantalón, falda, falda larga, vestido y vestido largo. Falda, vestido, top y blusa se arman por anillos (cada anillo es el casco convexo de una rebanada del cuerpo más holgura); pantalón, short y capri usan un tubo por pierna que se une en la costura central.
- Seis mujeres con tonos de piel distintos: oficinista, joven, estudiante, usuaria A, usuaria B y adulta mayor (con chongo). Se instalan como `*_mujer296.glb.gz` y se registran en `manifest.json` con `kind137:"woman"`; la oficinista sustituye a la versión anterior.
- Corregido: las texturas de tela se escribían en una ruta compartida y al construir varios personajes en paralelo se mezclaban los colores.
- Pendiente: el busto de blusas y tops queda liso (sin copas) pero algo tubular; falta botas, casco y chaleco para una operaria; los modelos solo se han revisado con renders de software (Blender Cycles y SwiftShader), no en hardware real ni con la animación de caminata.

## Nota 312e: busto, bolsas y accesorios femeninos

- Top, blusa y vestido llevan escote en V que baja al frente y se ajusta al busto (antes el borde recto cortaba el busto como un tubo). Los anillos se suavizan en vertical rellenando solo los valles, para que la tela nunca entre al cuerpo.
- Nuevo `ropa_bolsas.py`: mochila (con correas sobre el hombro), bolso cruzado, bolsa de mano con asas y maleta de cabina con ruedas y asa telescópica sujeta de la mano.
- Nuevo en `ropa_mujer.py`: medias hasta el muslo, calcetas, mallas, zapatilla plana y sandalia con tiras.
- Elenco: se suman `viajera_mujer296` (con maleta) y `estudiante_hombre296` (con mochila); las demás mujeres llevan bolsos, mochilas o bolsas, y los tonos de piel y telas son más saturados.
- Pendiente: zapatos de tacón. Requieren girar el pie del esqueleto y subir el cuerpo; no se hizo para no romper la animación de caminata. La zapatilla plana queda algo abultada.

## Nota 312f: correas apoyadas sobre la tela

- Las correas de mochila y bolso se calculaban contra el cuerpo desnudo y se hundían en la ropa. Ahora se proyectan sobre la superficie ya vestida (BVH de cuerpo más prendas) y se barren como un solo tubo suave en lugar de tramos sueltos.
- Falda, pantalón y blusa se separaron en la cintura (holgura distinta y solape de unos centímetros) para evitar que parpadeen o se asomen entre sí. Las faldas ya no llevan escote.
- Limitación: las correas siguen la pose de reposo; durante la animación las prendas no se simulan, así que pueden separarse un poco de la tela al caminar.

## 312g · Dedos, cara y cuello

- Los 8 modelos nuevos traen 14 clips extra: `dedos_relajados`, `dedos_poste_r/l`, `dedos_maleta_r/l`, `cara_serio/cansado/feliz/sorpresa/triste/hablar` y `cuello_izq/der/arriba/abajo/inclina`. Se generan con `scripts/personajes/rigclips.py` y se empaquetan con `prep.py`.
- En el simulador (`elenco296.js`) los dedos siempre van curvados y, con el tubo, el puño se cierra del lado que agarra. Cada persona cambia de expresión cada ~11 s, con entrada y salida suaves.
- El hombre no traía parpadeo en su Idle: el cierre de párpados usa un eje y ángulo por defecto (antes salía NaN).
- Límites: no hay huesos en la comisura, así que `cara_feliz` es una aproximación y no una sonrisa real (eso pide morph targets). Los dedos son poses fijas. Verificado solo con render por software.

## 312h · Elenco integrado al simulador

- `ELENCO296` ahora lista los 16 modelos reales (8 hombres, 6 mujeres, 2 estudiantes) más niño y mamá; ya no apunta a archivos que no existían.
- Los 8 hombres anteriores también recibieron los clips de dedos, cara y cuello (21 animaciones cada uno). `prep.py` conserva `Walk` e `Idle` de modelos ya empaquetados.
- Versión de los módulos subida a 312 para que el navegador no use copias viejas.
- Revisado con el simulador completo: los 16 cargan sin fallos y sin errores de JavaScript (software, no hardware real).

## 312i · Agarre del tubo

- Se probó cerrar el puño con los clips nuevos y girar la mano hacia el tubo. La muñeca se torcía y la malla de la mano se rompía, así que se descartó. Con el tubo queda el puño del movimiento capturado, como antes; los dedos sueltos de la mano libre siguen con `dedos_relajados`.
- Pendiente: un agarre propio (palma al tubo, dedos rodeándolo) necesita huesos de torsión en el antebrazo y probarlo con los tubos reales del coche.
- Pendiente: el pelo largo de las mujeres sale con alas hacia los lados y bordes ásperos (`peinados.py`, rama `largo`); hay que rehacerlo y reconstruir a las seis mujeres.

## 312j · Pelo largo de las mujeres

- La rama `largo` de `peinados.py` mandaba los mechones hacia arriba y hacia afuera, y de ahí las alas a los lados y la púa en la coronilla. Ahora caen pegados a la cabeza, con menos ruido; sale un corte tipo bob liso.
- Se rehízo el pelo de oficinista, usuaria A y viajera con `swap_pelo.py`, que cambia solo el cabello y deja la ropa intacta.
- Pendiente: el brillo del pelo y los bordes con transparencia siguen igual; el moño de la señora mayor no se tocó.

## 312k · Agarre del tubo con fotos de referencia (sin terminar)

Referencia: los cuatro dedos horizontales y apilados rodean el tubo, la palma queda pegada a él y el pulgar cruza por encima.

Causas encontradas al medir el rig:
- Los huesos de los dedos largos son ~30 % más largos que los dedos de la malla y salen de ella. Además los pesos de piel de esos dedos son casi nulos (meñique ≈ 0, anular y medio muy bajos), por eso al cerrar el puño solo gira la base.
- El antebrazo no tiene hueso de torsión: al girar la mano la piel se retuerce en la muñeca.
- Al subir el brazo se rompen mangas y tirantes de la ropa en el hombro.

Herramientas probadas (en `scripts/personajes/`, no se instalaron en los modelos): `fingerfit.py` acorta la cadena de dedos, `fingerskin.py` repinta los pesos de los cuatro dedos, `twistbone.py` agrega `twist_l/r` en el antebrazo. Con ellas los dedos ya se doblan dentro de la malla, pero la muñeca sigue rompiéndose con la mano girada hacia el tubo; el agarre en el simulador queda como estaba (puño capturado).

Siguiente paso: rehacer los pesos de la mano en el cuerpo base (`mh_cuerpo.py`), con la cadena de dedos ya ajustada, y reconstruir los 16 modelos; después orientar la mano con el hueso de torsión.

## 312l · Sin agarre del tubo

Se desactivó el agarre de las manos al tubo (`GRIP_ON296=false` en `elenco296.js`). Quienes van de pie ya no suben el brazo; quedan con las manos sueltas. Se reactiva cambiando la bandera cuando esté rehecha la piel de la mano.

## 312o · Personal en el P.C.C.
- Los 7 puestos (regulador, reguladora, despachador de energía, jefe de reguladores, vigilante, técnico electricista y técnica de telecomunicaciones) usan ahora los modelos nuevos, empaquetados en `dist/models/personal/<puesto>296.glb.gz`.
- Movimientos de trabajo creados con `scripts/personajes/staffclips.py`: `teclear_sentado`, `explicar`, `revisar`, `apretar`; `contestar` y `telefono` reutilizan `celular`.
- Alturas de silla y de manos medidas con los modelos nuevos y puestas en `SEATED296`. `STAFF_MODELS309=true`.
- Verificado solo por software: P.C.C. 1 con 14 personas y P.C.C. 2 con 7, sin errores de JavaScript propios.

## 312p · Bolsas
- Se quitaron los bolsos cruzados de `oficinista_mujer` y `usuaria_mujer_a` (también de la reguladora del P.C.C.).
- Mochilas rehechas en `joven_mujer`, `estudiante_mujer` y `estudiante_hombre` con `scripts/personajes/swap_bolsas.py`: redondeadas, algo cónicas y separadas de la espalda, con tapa, bolsillo frontal, bolsillos laterales, base oscura, asa y correas planas y suaves, sin quiebres. La técnica de telecomunicaciones del P.C.C. usa la misma mochila.
- Verificado solo por software.

## 312r · Ropa femenina lisa
- Top, blusa, falda y vestido de las siete mujeres se rehicieron con `scripts/personajes/swap_top.py`: el contorno de cada anillo se redondea (antes salía en polígono, por eso el pecho se veía triangular) y la malla se suaviza sin entrar al cuerpo (antes la cintura se arrugaba y las faldas largas tenían bandas horizontales).
- Se instalaron también la reguladora y la técnica de telecomunicaciones del P.C.C.
- Verificado solo por software.

## 312t · Ropa femenina ajustada y busto a 0.9
- Top, blusa, falda y vestido se ajustan al cuerpo como la ropa del hombre (holgura de unos 3 a 5 mm en vez de 6 a 17 mm). El dobladillo del top queda por fuera del pantalón o la falda.
- El busto del cuerpo se reduce a 0.9 de su relevo (`BUSTO` en `swap_top.py`), y se suaviza el relieve del pezón para que no asome por la tela. La zona se ubica con la altura del hueso `neck_01`, porque la estatura no sirve de referencia en todos los modelos.
- El escote ya no se corta por filas, sino que se comprime la tela por columna, así que no queda dentado.
- Las mochilas se rehicieron encima de la ropa nueva.
- Verificado solo por software.

## 312u: pose de las mujeres y correas de mochila
- Las mujeres salían de la pose base con los brazos abiertos unos 45 grados y las piernas separadas. Se horneó una pose base más cerrada en la malla y el esqueleto (`scripts/personajes/restpose.py`, brazos 22 grados, piernas 6 grados) sin cambiar las animaciones; parado y caminar mantienen los brazos más pegados al cuerpo.
- Las correas de mochila se rehicieron con una trayectoria más suave, cinta plana con relleno, hebillas de ajuste y anclajes en el borde de la mochila, y quedan por fuera de la blusa (`swap_bolsas.py`).
- Modelos afectados: las 7 mujeres, `estudiante_hombre` y el personal `reguladora` y `tecnica_telecom`.
- Verificación solo por software (SwiftShader): sim_check sin errores, PCC con 14 y 7 personas de personal.

## 312v: pelo, tirantes, mochilas en hombres y pose
- Pose base de las mujeres: brazos 17 grados más cerrados (antes 22) para que la mano no roce la cadera.
- Pelo: tarjetas más lisas y con más brillo; volumen oscuro detrás de las tarjetas en el pelo largo liso (oficinista, usuaria A, viajera) para que no se vea la piel entre mechones (`hair_shell.py`); casquete de la adulta mayor en gris como el chongo.
- Tirantes de blusa y top rehechos como cinta que sigue el hombro (`tirantes_fix.py`). La adulta mayor queda con vestido sin tirantes.
- Mochila nueva en `joven_hombre` y `usuario_hombre_a`; la trayectoria de las correas se adapta al ancho del torso y ya no se apoya en los brazos.
- Cadena de armado de las mujeres: `scripts/personajes/cadena.sh`.
- Sin hacer: tacones, botas/casco/chaleco para mujeres, variante niño, variante bóxer, puños de manga larga, sonrisa real, agarre del tubo.

## 312w: acabado de la ropa en el pecho
- Causa de los huecos de piel en el costado del pecho: la pose base se horneaba después de hacer la ropa y el cuerpo y la tela se deformaban distinto. Ahora la pose se aplica primero (`restpose.py`) y la ropa se hace sobre el cuerpo ya posado (`cadena2.sh`).
- Investigado: la práctica común en 3D es ajustar la prenda al cuerpo con holgura, rematar bordes y ocultar o hundir el cuerpo bajo prendas ajustadas; la costura de pinzas y la simulación de tela necesitan patrones y un simulador de pago, así que se resolvió con el método de anillos ya existente.
- Tela con más trama visible (jersey en blusa, top y vestido; popelina en falda), con tamaño de trama mayor para que se vea.
- Ribete en el escote y en el dobladillo; esquinas del escote redondeadas; borde superior ajustado al cuerpo, sin aletas en los costados.
- Quedan pendientes: tacones, botas/casco/chaleco, variante niño, bóxer, sonrisa real, agarre del tubo.

## 312x: escote redondo y tirantes de las mujeres
- Blusa, top y vestido de las mujeres con escote redondo en U: la prenda sube hasta la clavícula, la abertura se redondea entre los tirantes y el borde se ajusta al cuerpo (`swap_top4.py`, que sustituye a `swap_top3.py` en la cadena `cadena2.sh`).
- Tirantes anchos (3,3 cm) que descansan sobre el hombro, con arranque en el borde del escote y sin cruzarse con el cuello.
- Los tirantes ahora se apoyan en la malla cruda del cuerpo y no en la evaluada con el esqueleto: en la adulta mayor la malla evaluada daba una superficie errónea y el tirante se levantaba. Con eso la adulta mayor vuelve a llevar tirantes.
- Se limita el ancho de la prenda en la zona de la axila y el borde elástico llega más abajo para que no queden aletas; en el frente todavía se ve un pequeño vuelo en la sisa de la blusa.
- Verificación solo por software (SwiftShader): sim_check sin errores, PCC con 14 y 7 personas de personal. No se ha probado en una GPU real.
- Sin hacer: tacones, botas/casco/chaleco para mujeres, variante niño, variante bóxer, puños de manga larga, sonrisa real, agarre del tubo.

## 312y: técnica del PCC con equipo de seguridad y ropa que sigue al torso
- La técnica de telecomunicaciones del PCC salía con mochila y short porque se armaba desde `joven_mujer` (regresión de la 312v). Ahora parte de `estudiante_mujer` (pantalón largo), sin mochila, con chaleco reflectante naranja con dos bandas, casco amarillo y tenis. El casco y el chaleco se arman en `scripts/personajes/swap_epp.py` y se encadenan con `scripts/personajes/cadena_epp.sh`.
- El chaleco se calcula como una segunda prenda por anillos que queda siempre por fuera de la blusa (se empuja radialmente contra la malla de la blusa, 7,5 mm), con escote menos profundo que el de la blusa, tirantes de 6 cm y tela de sarga con bandas.
- Pesos de la ropa: los vértices de blusa, top, vestido y falda por debajo de la axila toman los pesos del torso y no los del brazo (mezcla suave entre 7 cm bajo la axila). Antes, al levantar el brazo (celular, tubo, revisar, apretar) el costado de la prenda se estiraba hacia la mano. `swap_epp.py` sustituye a `swap_top4.py` en `cadena2.sh`.
- Tirantes: el chaleco usa tirante más ancho y elevado 7 mm sobre el de la blusa.
- Mujeres ya existentes: cintura y borde de la blusa sobre la falda revisados de cerca, sin cambios.
- Verificación solo por software (SwiftShader): sim_check sin errores, PCC con 14 y 7 personas de personal. No se probó en una GPU real. Con el brazo levantado se ve un pequeño hueco oscuro en la axila donde se ve el interior del cuerpo; viene de la deformación del brazo y no de la ropa.
- Sin hacer: tacones, botas para mujeres, variante niño, variante bóxer, puños de manga larga, sonrisa real, agarre del tubo.

## 312z: manos, axila y aleta de la blusa en las mujeres con el brazo levantado
- Motivo: con el clip del tubo (brazo arriba) la mano de la oficinista se veía como una mancha deforme, la axila de la blusa mostraba un desgarro irregular, había una aleta colgando en el costado y un punto oscuro en la barriga.
- Mano: los huesos de los dedos no estaban dentro de la malla (flotaban de 5 a 7 cm fuera) y los pesos de piel de los cuatro dedos largos estaban asignados al pulgar. Cualquier cierre de dedos arrastraba toda la mano. `scripts/personajes/handfit.py` rehace la mano: detecta la muñeca, los cuatro dedos (KMeans sobre un corte de la mano) y el pulgar, coloca los huesos dentro de cada dedo, recalcula los pesos con transiciones suaves y amplía la mezcla de la muñeca a unos 9 cm. Se aplica en `cadena2.sh` y `cadena_epp.sh` después de `glb2json.py`; los clips no cambian porque las rotaciones de los huesos se conservan.
- Pesos del cabello en el torso: el cuerpo traía pesos de `hair_a` y `hair_b` en unos 570 vértices del torso, hasta la cintura. Esos vértices seguían al hueso del cabello y no al brazo ni a la columna, y la ropa heredaba el tirón (la aleta en la sisa y varios pliegues raros). `skinfix.py` los quita por debajo de la cabeza y reparte el peso entre los demás huesos con los vecinos. Después de eso, con los clips Idle y celular el cuerpo ya no tiene ni una arista estirada.
- Axila: suavizado de pesos más fuerte en `skinfix.py` (radio 16 cm, 30 pasadas) para que la piel de la axila no asome por la blusa al levantar el brazo.
- Ropa: `swap_epp.py` suaviza los pesos de las prendas con sus vecinos y quita el hueco del ombligo en el cuerpo antes de vestir.
- Verificación solo por software (SwiftShader): siete mujeres, personal femenino, `sim_check` sin errores y PCC con 14 y 7 personas. No se probó en una GPU real.
- Con el clip del tubo quedan unas 18 aristas del antebrazo estiradas 2,3 veces cerca de la muñeca; se ven como un estrechamiento suave. En el simulador el agarre del tubo sigue apagado (`GRIP_ON296=false`), así que ese clip no se usa; el rig de la mano ya lo admite.
- Sin hacer: los hombres (sus manos tienen el mismo problema de pesos; hay que normalizar los seis modelos antiguos con Blender antes de pasarles `handfit.py`), tacones, botas, variante niño, variante bóxer, puños de manga larga, sonrisa real.
- Referencias consultadas: Autodesk, "painting the upper body skin weights" y "Weighting the Character's Upper Half"; Epic, "Robust Skin Weights Transfer via Weight Inpainting"; arXiv 2506.14714 (SkinCells); CG Cookie, "Advice Skinning Shoulders on Rig"; agarres de tubo del metro (Time Out NY, "11 types of subway pole grips").

## 312aa: pecho de la ropa femenina sin efecto de cera derretida
- Motivo: el pecho de blusas, tops y vestidos de las mujeres se veía como cera escurriendo, con una bolsa entre los senos, aletas bajo el busto y un pliegue diagonal en forma de carpa.
- Causa: `swap_epp.py` arma la prenda con anillos horizontales y cada anillo usaba la envolvente convexa del cuerpo en esa altura. Esa envolvente puentea el escote (unos 11 cm de hueco en el esternón) y el costado inferior del busto, y los pasos de relleno de valles y de relajación acababan de repartir la tela como un chorro. Además el busto de MakeHuman es un cono puntiagudo y la tela copiaba esa punta.
- Anillos: el radio de cada ángulo toma el perfil real del cuerpo y solo cubre una parte del hueco de la envolvente (`CONC` 0,40, tope `GMAX` 2,2 cm).
- Ajuste al torso: se arma un cuerpo auxiliar sin brazos, con los huecos rellenados hacia afuera (`hacer_proxy()`), y las filas del pecho de la prenda se acercan a él con un rayo horizontal hacia el centro del anillo. El desplazamiento se suaviza 10 pasadas, se desvanece hacia el escote y hacia los costados (`LATX` 19 cm) y después se comprueba contra el cuerpo real, con 2,5 mm de holgura mínima.
- Punta del busto: `redondear_busto()` baja la punta en proporción a lo que sobresale (30 %) para que no se marque como un botón bajo la tela.
- Adulta mayor: su busto es más pequeño y de otra topología, y el ajuste al torso le dejaba un pliegue roto bajo la punta. Para ella `cadena2.sh` pasa `SWF=0` (sin ajuste); queda con la tela lisa y algo más suelta que las demás.
- Variantes descartadas: suavizado Taubin del busto (sin efecto), relieve limitado con tanh (encoge el busto y deja una espina), redondeo Laplaciano de la punta (agujeros oscuros), menos pasos de relleno (más aletas) y traslado constante de la punta (arruga a la adulta mayor).
- Verificación solo por software (SwiftShader): siete mujeres en Idle, celular, tubo y sentado, y primeros planos del pecho desde cuatro ángulos. Blusa con 0 aristas estiradas en Idle, celular y tubo. `sim_check` sin errores y PCC con 14 y 7 personas. No se probó en una GPU real.
- Limitación que queda: bajo el busto, hacia el costado, se ve una arruga diagonal fina. Viene del pliegue del propio cuerpo MakeHuman y no se quitó rellenando más. A distancia normal de cámara casi no se nota.
- Sin hacer: tacones, botas, variante niño, variante bóxer, puños de manga larga, sonrisa real, agarre del tubo, manos de los hombres.

## 312ab: ropa de las mujeres sentadas sin efecto derretido
- Motivo: al sentarse, la falda larga se inflaba como una cúpula, el borde de abajo de la blusa se rasgaba en la cadera y dejaba ver la piel, y la bolsa y la maleta se estiraban en picos.
- Bolsa y maleta: heredaban pesos de piel de los vértices más cercanos del cuerpo (muslo, pantorrilla, un dedo, el pie), así que se deformaban con cada hueso. `scripts/personajes/rigidos.py` las deja rígidas: la bolsa sigue la mano izquierda y la maleta sigue la raíz.
- Tela: con pesos de piel solos no se puede resolver el cruce del muslo con la tela cuando la cadera se dobla unos 90 grados. `posar.py` (evaluador de piel validado contra three.js, error de 1e-5) y `sitfix.py` calculan cómo cae la tela sobre el cuerpo ya sentado (aristas con su largo de reposo, gravedad, cintura fija a la piel, asiento y cuerpo como obstáculos, cada prenda de abajo como obstáculo de la de arriba). El resultado se guarda como una forma intermedia (morph target `sentado`) de falda, vestido, blusa y top, y el clip `sentado_celular` la activa al 100 % con un canal `weights`. Fuera de ese clip vale 0.
- Clip: `sentado_celular` traía un balanceo de persona real (la pelvis se movía hasta 8 cm y la cadera se abría 20 grados), y ninguna corrección sirve para todo el bucle. Pelvis, base de la columna, muslos, pantorrillas y pies quedan fijos en la pose de 0,7 s; columna alta, brazos y cabeza siguen moviéndose. El personal de la línea que usa `teclear_sentado` parte de esa misma pose fija.
- Cuerpo tapado: la tela estirada deja pasar piel por el hueco que abre en la cadera, y no hay forma de evitarlo del todo. `tapar_cuerpo()` quita del cuerpo los triángulos de tronco, cadera y muslo que una prenda cubre en reposo (rayo hacia afuera desde cada vértice, a menos de 3,5 cm). Si algo queda a la vista por un hueco es el reverso de la prenda, no piel. Son entre 1600 y 2800 triángulos de 26756 según el modelo.
- Cadena: `cadena2.sh` corre `rigidos.py` y luego `sitfix.py` en dos mitades en paralelo (unos 5 minutos más), antes de copiar a `j2s` y de `prep.py`. `staffclips.py` ya no se rompe con el canal `weights`.
- Variantes descartadas: pesos de muslo pasados a la pelvis en la blusa (más cruces), ajustar la tela a la piel con los pesos del cuerpo (más aristas estiradas), bajar el borde de la blusa o subirlo, rampa de fijación más larga (más estiramiento), levantar triángulos cruzados uno por uno (no converge).
- Los morph targets sobreviven a `opt.mjs` (se guardan cuantizados en 16 bits) y en el simulador las sentadas tienen la influencia en 1, comprobado con `close_sim2.cjs`.
- Verificación solo por software (SwiftShader), sin GPU real: siete mujeres sentadas desde cuatro ángulos y de espalda, Idle y Walk (la bolsa cuelga de la mano y la maleta rueda a un lado, enteras), `sim_check` sin errores y PCC con 14 y 7 personas.
- Limitaciones que quedan: el borde de abajo de la blusa se ve algo irregular, sobre todo de lado y sobre la falda; por detrás se ve el reverso de la blusa con algunas astillas; la falda corta de la viajera y de la oficinista cae en un panel plano sobre el muslo; la maleta atraviesa un poco la pierna derecha; pantalón y short no se corrigen; la mano apoyada atraviesa la falda porque los brazos no cuentan como obstáculo; el personal sentado no usa la forma corregida; las multitudes lejanas no se revisaron una por una.
- Sin hacer: tacones, botas, variante niño, variante bóxer, puños de manga larga, sonrisa real, agarre del tubo, manos de los hombres.

## 312ac: borde de la blusa sentada más liso y personal sentado con la forma corregida
- Motivo: tras 312ab quedaban el borde de abajo de la blusa rasgado y el personal sentado sin la forma corregida.
- Borde libre de la blusa: `sitfix.py` detecta los vértices del dobladillo (los que no van fijos a la piel y están en la fila más baja de su columna) y los alisa 8 pasadas con sus vecinos del mismo borde, proyectando después sobre el cuerpo. Son unos 390 vértices por modelo. El borde queda más continuo, sobre todo en la estudiante, la joven y la oficinista; la comparación de espalda contra 312ab no muestra ningún modelo peor.
- Personal sentado: `staffclips.py` añade el canal `weights` al clip `teclear_sentado` para cada nodo con morph targets. La reguladora ya usa la blusa y la falda corregidas. Comprobado leyendo el GLB (4 canales de pesos) y con una captura de las tres vistas.
- Probado y descartado: usar pantalón y short como obstáculos de la blusa. Arregla el faldón del costado, pero deja la cola de la blusa enredada por detrás en la joven y la estudiante. Queda apagado (`SF_PANTS=0` por defecto).
- Maleta contra la pierna: medí cruces con el cuerpo en la pose sentada (piernas fijas) y no salió ninguno, así que no hice cambios. La limitación de 312ab sobre la maleta queda sin confirmar.
- Multitudes lejanas: por lectura del código (`instanced-passengers121.js` y `poseNative296`) el prototipo sentado hornea el morph, pero no lo comprobé a ojo en el simulador.
- Verificación solo por software (SwiftShader): siete mujeres sentadas desde cinco ángulos, personal sentado, primeros planos dentro del simulador con la influencia en 1, `sim_check` sin errores y PCC con 14 y 7 personas. No se probó en una GPU real.
- Limitaciones que quedan: el borde de la blusa sigue algo irregular de lado, por detrás hay huecos pequeños donde se ve el reverso de la prenda, la falda corta cae en un panel plano sobre el muslo, pantalón y short no se corrigen, la mano apoyada atraviesa la falda.
- Sin hacer: tacones, botas, variante niño, variante bóxer, puños de manga larga, sonrisa real, agarre del tubo, manos de los hombres.

## 312ad: pasajeras sentadas lejanas ya no se hornean de pie
- Motivo: al comprobar las multitudes lejanas de 312ac, las siete plantillas de mujer salían de pie dentro del prototipo `seat` de `InstancedPassengers121`.
- Causa: `prototype()` hornea una sola vez por plantilla y reutiliza ese resultado. Tomaba el `seatBlend` de la primera persona que lo pedía. Si esa persona estaba sentándose (por ejemplo 0,3), el cuerpo se horneaba casi de pie y todas las sentadas lejanas de esa plantilla quedaban así durante toda la sesión. En la prueba, con `seatBlend` 0 el alto era 1,63 m y con 1 era 1,37 m.
- Arreglo: el actor de muestra del prototipo fija `seatBlend:1` y `gripBlend:0`. Con eso las siete mujeres salen sentadas (alto de 1,37 a 1,41 m) y con la forma corregida de falda y blusa. Cambio en `dist/instanced-passengers121.js`; la versión de importación y el parámetro `?v=` suben a 329.
- Verificación solo por software (SwiftShader): prototipos horneados dentro del simulador, siete mujeres desde dos ángulos, `sim_check` sin errores y PCC con 14 y 7 personas. No se probó en una GPU real.
- Pendiente: en esa distancia se ven huecos pequeños en la espalda de la blusa y la malla simplificada se ve arrugada. Los hombres sentados lejanos usan el mismo código, así que también estaban afectados por este error.

## 312ae: huecos en la espalda de la blusa sentada
- Motivo: de espalda, la blusa de las mujeres sentadas mostraba huecos pequeños donde asomaban la piel o la prenda de abajo.
- Causa: no eran caras volteadas (con el material a doble cara el aspecto no cambió). Eran triángulos muy estirados cuyos tres vértices estaban fuera del cuerpo pero cuyo interior quedaba detrás de la nalga o de la falda.
- Arreglo: `sitfix.py` tiene ahora `reparar_perforaciones()`. Toma los triángulos estirados (arista de más de 1,35 veces su largo de reposo y más de 6 mm de estiramiento), comprueba siete puntos dentro de cada uno contra el cuerpo y las prendas de abajo, y si alguno queda adentro empuja los tres vértices hacia afuera. Después alisa lo tocado y sus vecinos (2 pasadas, factor 0,35) para que no queden astillas. Son 8 pasadas. Se apaga con `SF_PERF=0`; el suavizado se ajusta con `SF_PSM` y la fuerza con `SF_PG`.
- Primera prueba sin suavizado: cerraba los huecos pero dejaba la tela arrugada y con astillas. Con el suavizado la espalda queda lisa.
- Resultado: comparadas las siete mujeres y la reguladora contra 312ac, la espalda queda con muy pocos huecos (quedan un par de manchas pequeñas, por ejemplo un parche verde de falda en la blusa amarilla y uno azul en la naranja) y los costados no empeoran. La joven casi no cambia porque su top tenía solo 7 muestras adentro.
- La cadena tarda unos 5 minutos más por esta pasada.
- Verificación solo por software (SwiftShader): siete mujeres y personal sentados desde cinco ángulos, `sim_check` sin errores y PCC con 14 y 7 personas. No se probó en una GPU real.
- Limitaciones que quedan: borde de la blusa algo irregular de lado, falda corta en panel plano sobre el muslo, pantalón y short sin corregir, mano apoyada que atraviesa la falda.
- Sin hacer: tacones, botas, variante niño, variante bóxer, puños de manga larga, sonrisa real, agarre del tubo, manos de los hombres.
