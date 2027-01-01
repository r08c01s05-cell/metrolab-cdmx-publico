# NM-02, NC-82 y FE-07: detalles finos de costado (revisión 354)

Segunda tanda del pulido de geometría. `scripts/build-detalles-nm02-nc82-fe07-354.py` agrega el mismo conjunto que el NM-83A (`docs/detalles-nm83a-353.md`), con las cotas de cada tren:

- NC-82 y FE-07: comparten las cotas del NM-83A (puertas en x = -5.8, -1.8, 2.2 y 6.2, hojas de z 1.21 a 3.29). Llevan visera, umbral, cantos de goma y canaleta del techo.
- NM-02: cabina con puertas en x = -3.395, 0.605 y 4.605, intermedio en -6, -2, 2 y 6, hojas de z 1.21 a 3.11. Lleva visera, umbral y cantos de goma. La canaleta queda fuera hasta conocer bien la altura de su techo.

En el NM-02 cada pieza del despiece es un costado, así que los detalles de cada lado se adjuntan a la pieza de su pared y se mueven con ella. El despiece sigue teniendo 23 piezas en la cabina y 22 en el intermedio.

Pruebas: `scripts/verificar_detalles_354.mjs` (estática) y las de cada tren (`verificar_nc82_taller343.cjs`, `verificar_fe07_taller345.cjs` pasan; `verificar_nm02_taller314.cjs` pasa hasta el cambio de tren y luego el navegador de este entorno se queda sin memoria en el último paso, también con los GLB originales). El GLB pasa a `?v=354`.

Límites: render por software; formas genéricas, no hay fotos ni plano que respalden cada detalle. El extremo sin cabina del NM-02 se ve abierto en el taller; no se tocó.
