# Ventanas de costado más anchas (revisión 356)

Las ventanas entre puertas de los trenes con la carrocería del NM-83A medían 1.02 x 1.06 m dentro de un hueco de pared de 2.0 m, con 4 m entre centros de puerta. Se veían cortas y con mucha pared alrededor.

`scripts/ensanchar-ventanas-356.py` lee en cada coche y lado el nodo `wall{Pos,Neg}__Ventanas <tren>`, toma de él los tres centros (x = -3.8, 0.2 y 4.2) y el semiancho del hueco de la pintura, y lo arma de nuevo con la misma geometría (relleno de pintura, marco, rebaje y vidrio tintado) pero de 1.84 m de ancho por 1.09 m de alto (z de 2.08 a 3.17; el hueco llega de 2.05 a 3.22), esquinas de 0.085 m. Conserva los materiales del nodo anterior, así que cada tren mantiene su color.

- Trenes: NM-83A, NE-92, NM-73, MP-68, NM-16, NC-82, FE-07, FM-86, FM-95A y FE-10, cabina e intermedio.
- Los pilares centrales de NM-73, NC-82, FE-07, FM-86, FM-95A y FE-10 no se tocan: quedan en el centro y dividen el vidrio en dos hojas de unos 0.8 m.
- NM-22, NM-79 y MP-82 ya traían ventanas anchas; el NM-02 usa su propio diseño. No se modificaron.
- Las ventanas de la hoja de cada puerta (0.24 x 0.82 m) no cambian.

Prueba: `scripts/verificar_ventanas_356.mjs` (estática, lee los GLB). Los GLB pasan a `?v=356` en `dist/depot86.js` y los módulos a `?v=372`.

Límites: verificado con render por software (SwiftShader), sin GPU. Las medidas salen de la proporción de las puertas y del hueco que ya tenía la carrocería, no de un plano.
