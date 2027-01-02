# FE-10 en el patio y el taller (revisión 350)

El FE-10 es el tren de rodadura férrea que CAF suministró a la Línea 12, de ruedas de acero y pantógrafo. Ocupa el decimocuarto carril de la pantalla "Elige un tren" y se abre en el taller con cabina, despiece y coches intermedios, igual que los demás. La Línea 12 todavía no está en la red del simulador, así que conducir u observar con este tren muestra un aviso y deja abierto el taller. Su título muestra "Línea 12".

## De dónde sale

- Ocho capturas de pantalla que el usuario mandó el 1 de enero de 2027 con fotos públicas del FE-10 (unidades 01, 03, 12, 17 y 43): frentes, costados en nave y en estación, y el interior. Se usaron como referencia visual; no se descargó ni se copió ninguna imagen.
- No se buscaron planos, fichas técnicas ni cifras del FE-10, y ninguna cifra técnica se aplicó al modelo.

Los archivos propios son `dist/models/FE10_cabina.glb.gz` y `dist/models/FE10_intermedio.glb.gz`. Se generan, desde `MetroLab_CDMX` y sin Blender, con:

    python3 scripts/build-fe10-taller350.py
    python3 scripts/build-ventiladores-338.py FE10

El primer script carga la cadena del FE-07 (que es del mismo fabricante y comparte el frente casi plano con el parabrisas negro) y cambia colores, franjas, faros y rejillas. Ninguno lee ni modifica los demás modelos.

## Qué sale de las fotos

- Carrocería naranja rojizo con una banda verde limón a la altura del umbral, más ancha que la del FE-07, y una tira verde limón curva junto a la puerta de cabina que sube hacia el techo.
- Frente: parabrisas negro grande con el 17 abajo a la derecha y un rótulo de destino ámbar arriba; dos detalles verde limón en las esquinas altas; faros redondos con aro negro y lente blanca; una caja negra con rejilla en cada esquina baja; cabeza del acoplador a la vista en el centro; caja de ventilación naranja sobre el techo del frente.
- Pantógrafo plegado sobre los coches intermedios, copiado del FE-07. En las fotos del FE-10 no se ve uno con claridad, así que es la parte menos respaldada.
- Acabado más limpio que el de otros trenes (perfil de desgaste ligero), porque las fotos muestran un tren nuevo y limpio.

No se dibujó el águila dorada del frente ni el logotipo del Metro del costado.

## Qué no está respaldado por fotos

Las cotas salen de las fotos y del modelo del NM-79, no de un plano. La tira verde curva es una aproximación recta por tramos de la curva real, que en las fotos envuelve la esquina de la cabina. El interior, las puertas, las ventanas, la cabina por dentro, el testero y el equipo bajo caja son los del NM-73 y el NM-79; las fotos muestran asientos amarillos con estructura azul grisácea; en la revisión 358 los asientos pasaron a amarillo (`scripts/build-asientos-fe10-358.py`) y la estructura quedó como estaba. Los bogies son el dibujo sencillo de ruedas de acero del FE-07. Solo se comprobó con render por software.

## Prueba

`scripts/verificar_fe10_taller350.cjs` comprueba el patio (14 trenes, FE-10 al final con "Línea 12"), las piezas propias de la cabina, los materiales naranja y verde limón, que el coche de cabina no lleva pantógrafo y el intermedio sí, el despiece, el aviso al conducir u observar y que los demás trenes no reciben piezas del FE-10.
