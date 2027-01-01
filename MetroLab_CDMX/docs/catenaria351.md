# Catenaria sobre las vías de los trenes con pantógrafo (revisión 351)

En el patio de "Elige un tren", los trenes de ruedas de acero y pantógrafo (FE-07, FM-86 y FM-95A de la Línea A, y FE-10 de la Línea 12) tienen ahora catenaria flexible sobre su vía. Los demás trenes no la llevan, como en la vida real: el Metro aclara que la catenaria solo opera en las líneas férreas (12 y A).

El código está en `dist/catenaria351.js` y lo llama `dist/depot86.js`. La prueba es `scripts/verificar_catenaria351.cjs`.

## Qué sale de fuentes públicas

- La catenaria solo opera en las líneas férreas, la 12 y la A (comunicado del Metro citado por El Universal sobre el poste de catenaria del viaducto de la Línea 12).
- La Línea 12 se alimenta a 1,500 V cc por catenaria, con pantógrafo de zapata de carbón; el rango de trabajo del pantógrafo es de 4.07 a 4.48 m sobre la superficie de rodadura (tesis de maestría de la UNAM sobre la Línea 12, pp. 37 a 41).
- La catenaria de la Línea A lleva dos hilos de contacto (aviso del Metro sobre el empalme de "los dos hilos de contacto").

## Qué se modeló

- Hilo de contacto a 4.20 m sobre el riel, dentro del rango anterior y a la altura de la pletina de carbón del pantógrafo plegado del modelo. Dos hilos en la Línea A; uno en la Línea 12.
- Sustentador parabólico arriba, péndolas verticales entre los dos y descentramiento en zigzag del hilo de contacto en cada poste.
- Postes de acero en I cada 30 m, alternados a uno y otro lado de la vía, con ménsula, tirante, aislador del sustentador y brazo de atirantado con su aislador.
- Los hilos corren a lo largo de todo el convoy.

## Qué no está respaldado por fuentes

No se encontraron datos del STC sobre el vano entre postes, la altura del sistema (sustentador a hilo de contacto), el descentramiento, la forma de los postes y las ménsulas, el tipo de aisladores ni la flecha. Todo eso es una aproximación de catenaria flexible simple, con cifras típicas, no un plano de una línea real. El número de hilos de la Línea 12 (uno) es un supuesto: no se encontró el dato. Los hilos están engrosados para que se vean desde la cámara del patio. No se modeló la catenaria rígida de los tramos subterráneos, los seccionamientos ni los tensores.

La catenaria solo está en el patio. En la vista del taller (un coche a la vez, con el tren que gira) no se dibujó, porque al girar el pantógrafo se saldría del hilo.

## Corrección de los rieles del patio

Al revisar el patio se vio que, desde el FE-07 (revisión 345), los rieles quedaron corridos respecto a los trenes: la nave se centraba en `originX` pero los ejes de vía seguían calculándose con 44. Cada tren agregado movió los rieles 5.5 m, así que los trenes quedaban entre las vías. Ahora los ejes se calculan con el mismo origen de la nave (60.5) y la prueba comprueba que cada tren tiene su par de rieles centrado debajo.
