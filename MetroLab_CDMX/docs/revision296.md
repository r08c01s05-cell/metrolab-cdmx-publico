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
