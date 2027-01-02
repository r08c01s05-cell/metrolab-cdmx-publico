# Detalles de costado en los 10 trenes que faltaban (revisión 355)

Tercera tanda del pulido de geometría; con esta, los 14 trenes llevan el mismo conjunto de detalles de costado que el NM-83A (`docs/detalles-nm83a-353.md`): viseras de acero sobre las puertas, umbrales, cantos de goma al cierre de las hojas y canaleta del techo.

- `scripts/build-detalles-costados-355.py`: NE-92, NM-73, MP-68, NM-22, NM-79, NM-16, FM-86, FM-95A y FE-10. Se midieron las cajas de sus puertas y todos comparten las cotas del NM-83A (puertas en x = -5.8, -1.8, 2.2 y 6.2, hojas de z 1.21 a 3.29).
- `scripts/build-detalles-mp82-355.py`: MP-82. Su GLB no tiene nodo raíz 'Coche'; el script le agrega uno vacío. Puertas en x = -5.65, -1.92, 1.81 y 5.54 (abertura de 1.44 m), hojas de z 1.22 a 3.19, costado a |y| = 1.27. Lleva visera, umbral y cantos de goma; sin canaleta porque no se conoce bien la altura de su caja. Usa sus materiales (`Acero puertas cepillado`, `Goma negra`, `Bastidor gris`).

Prueba: `scripts/verificar_detalles_355.mjs` (estática, lee los GLB de los 10 trenes). Los GLB pasan a `?v=355` en `dist/depot86.js`.

Límites: render por software; formas genéricas, sin fotos ni plano que respalden cada detalle. En el NM-16 el umbral queda un poco por debajo del borde de su franja naranja. No se corrió `verificar_mp82_201.mjs` porque en este entorno falla antes por no encontrar el paquete `three` (sin relación con este cambio).
