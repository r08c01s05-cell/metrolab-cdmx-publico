# Curvas de los trenes de conducción (revisión 330)

Los coches NM-22, NM-79 y MP-82 (los que ruedan en las líneas 1 y 8) tenían el techo y, en el NM-22, el frente hechos de pocas facetas con normales planas. En el visor el techo se veía a bandas claras y oscuras y las esquinas del frente a cortes rectos. Los trenes de taller (NM-83A, NE-92, NM-73) ya lo resolvían con normales suavizadas; esta revisión aplica la misma idea a los tres modelos de conducción.

## Qué cambia

`scripts/build-curvas330.py` reescribe `dist/models/{NM22,NM79,MP82}_{cabina,intermedio}.glb.gz`:

- NM-22 (cabina e intermedio): techo naranja, carcasa naranja del frente y máscara blanca del frente.
- NM-79 (cabina e intermedio): techo naranja.
- MP-82 (cabina e intermedio): techo de esmalte naranja.

Las mallas elegidas se desindexan y cada esquina de cada cara recibe una normal promediada solo con las caras vecinas que forman menos que un ángulo de arista viva (45° a 55° según la pieza). Las aristas rectas del frente y del techo siguen siendo rectas y las superficies curvas dejan de verse a bandas.

No se mueve ninguna posición, UV, nodo ni nombre. Cámaras, bogies, pasajeros, colisiones y asientos no cambian.

## Qué no cambia

La silueta. El frente del NM-22 es angular a propósito (máscara blanca y faros angulosos, como en el tren real), y las cabezas del NM-79, MP-82, NM-02 y NM-83A son cajas. Cambiar la silueta sin fotos de referencia sería inventar la forma, así que no se tocó. Si se aportan fotos de frente, de tres cuartos y de perfil de un modelo, se puede rehacer su contorno.

## Caché

La versión de los modelos de conducción sube a 330 en `dist/depot86.js` (`trainAsset`), `dist/station-scene.js` y `dist/recorrido-escenas275.js`. `scripts/sync-runtime349.py` actualiza los sufijos de los módulos que importan los archivos tocados.

## Verificación

`python3 scripts/verificar_curvas330.py` (sin navegador): en los seis GLB comprueba que las normales son unitarias y apuntan hacia afuera, que el techo ya no lleva normales planas y que las posiciones, UV y demás atributos de cada esquina son idénticos a los de `HEAD`.

Se revisó además con renders de software (SwiftShader, sin GPU): el techo de los tres modelos y el frente del NM-22 se ven sin bandas. No sustituye una prueba en pantalla real con GPU.

## Revisión 331: cierre lateral de la cabina del MP-82

En `MP82_cabina.glb.gz` el frente está inclinado hacia atrás (de x = 8.30 abajo a x = 8.03 arriba) y las paredes laterales terminan en la puerta de cabina (x = 7.895; x = 7.70 en la banda superior). Entre las dos quedaba un hueco triangular a cada lado, por el que se veía el interior de la cabina, y el filo del frente asomaba como una astilla.

`scripts/build-cabinas331.py` agrega dos nodos (`Cierre lateral de cabina MP82 -1` y `+1`) con el mismo material `Naranja esmalte` de las paredes. Cada panel va del borde de la pared (z = ±1.264) al borde del frente (z = ±1.220); su última franja de 4.4 cm es un cuarto de círculo con normales suavizadas, de modo que la esquina vertical queda redondeada. No se mueve ni se borra ninguna pieza existente.

Se revisó con renders de software (SwiftShader, sin GPU): el hueco ya no se ve y la esquina muestra un reflejo de borde redondeado. `python3 scripts/verificar_cabinas331.py` comprueba material, normales, caja, empalmes y que las piezas que ya estaban conserven su geometría respecto de `HEAD`. La versión de caché de los modelos de conducción sube a 331 (`depot86.js`, `station-scene.js`) y `scripts/sync-runtime350.py` actualiza los sufijos de importación.

Lo que se revisó y no se tocó: el NM-79 tiene la puerta de cabina abierta con su marco, tal como se había armado a partir de las fotos; el techo del NM-02 ya es curvo y el del NM-83A ya llevaba normales suavizadas desde la revisión 315.
