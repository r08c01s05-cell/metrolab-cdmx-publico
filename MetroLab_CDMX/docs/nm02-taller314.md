# NM-02 en el patio y el taller (revisión 314)

El tren de la Línea 2 aparece ahora junto a los otros tres en la pantalla "Elige un tren". Al seleccionarlo se abre el taller con su despiece propio, el mismo que sirvió para construir el modelo en Blender.

## Qué se agregó

- Un cuarto carril en el patio con el NM-02 (etiqueta azul, Línea 2). El patio se amplió a la derecha; la vista inicial y las de los otros trenes no cambian.
- Dos archivos de coche, `models/NM02_cabina.glb.gz` (coche con cabina Mc) y `models/NM02_intermedio.glb.gz` (coche motriz M). Los coches R y PR solo cambian el equipo bajo caja y en el simulador usan la geometría del M, como ya se hacía con los otros modelos.
- `scripts/build-nm02-taller314.py` los genera a partir de `assets-source/nm02_linea2/NM02_{Mc,M}.glb` y de los GLB de despiece. Cada malla recibe `familia_visual` (para que el taller la agrupe), el nombre y la descripción de su pieza y el desplazamiento del despiece.
- `dist/nm02-taller314.js` reúne lo propio del NM-02: textos de cada conjunto, la lista de conjuntos que no existen y la conversión del desplazamiento a una ruta del despiece.
- `dist/explosion172.js` reconoce esas rutas (`pieza|id|x|y|z`) y mueve cada pieza completa, sin partirla en paneles. El coche con cabina separa 23 piezas y el intermedio 22.
- La cabina del NM-02 está del lado +X, igual que el MP-82. Las cámaras del taller, el giro del despiece y el montaje de nueve coches del mantenimiento usan el mismo conjunto `CAB_PLUS_X`.
- Las prácticas de mantenimiento funcionan con el NM-02. El tren se monta alineado con la puerta 2 (a 2.00 m del centro del coche; el NM-22 usa 1.80 y el MP-82 1.92).
- "Observar la red" desde el taller del NM-02 abre la Línea 2.

## Lo que todavía no hay

- El modelo no tiene motores, captadores, cofre de tracción ni cerraduras. Esos cuatro botones del taller quedan desactivados con una nota. No se inventaron piezas para llenarlos.
- No hay cabina de conducción. "Conducir" muestra un aviso y deja abierto el taller.
- La página de información de trenes (`train-info136.js`) no incluye el NM-02.
- El NM-02 sigue sin dibujarse en la escena de andén de la Línea 2.
- Las descripciones de las piezas salen de fotografías, no de un plano de fabricante.

## Verificación

- `scripts/verificar_nm02_taller314.cjs`: patio con cuatro trenes, grupos del taller, 23 y 22 piezas con sus desplazamientos exactos, triángulos sin cambios al separar, aviso al conducir, cambio de modelo con botones que se activan y desactivan, y salto a la Línea 2. Se corre contra un servidor local, igual que las demás pruebas de navegador.
- `scripts/verificar_exploracion195.cjs` ahora espera cinco elementos (cuatro trenes y el título).
- Todo se revisó con render por software (SwiftShader). No hay medición de GPU ni de cuadros por segundo, y los colores y brillos no se compararon con una pantalla real.
- Las pruebas `verificar_vista_taller194`, `verificar_taller199` y `verificar_geometria174` fallan igual sin estos cambios en el entorno donde se corrieron (tiempo agotado las dos primeras, ruta de git la tercera).

## Peso

Los dos GLB pesan 2.68 MB (cabina) y 2.42 MB (intermedio), con unos 200 mil triángulos por coche, en el rango de los otros modelos. Se cargan solo al abrir el patio o el taller.
