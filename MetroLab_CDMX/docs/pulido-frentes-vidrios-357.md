# Frentes, reflejos de ventana, cielo y botones del depósito (revisión 357)

Cuarta tanda del pulido pedido para los 14 trenes.

Frentes (`scripts/build-frentes-357.py`): en las cabinas de NM-83A, NE-92, NM-73, MP-68, NM-22, NM-79, NM-16, NC-82, FE-07, FM-86, FM-95A y FE-10 se agregan cuatro mallas.
- Junta de goma negra alrededor del parabrisas. Se traza un rayo contra la geometría exterior en cada punto del contorno y la banda queda sobre la superficie real del frente, también donde curva.
- Visera de lluvia de acero sobre el parabrisas, con la misma técnica.
- Manguera de freno y de aire con su conexión de acero, dos juegos a cada lado del enganche.
En el NM-83A y el FE-07 se revisó con render de frente y de abajo; en el NM-22 de frente. No se tocan el NM-02 ni el MP-82: su cabina está en el extremo contrario y su frente ya trae mangueras y juntas propias.

Reflejos de ventana (`scripts/build-reflejos-ventanas-357.py`): dos bandas diagonales translúcidas (alfa 0.18) sobre el vidrio de cada ventana entre puertas de los 10 trenes con la carrocería del NM-83A. Es un efecto discreto; a distancia apenas se nota.

Cielo (`scripts/build-cielo-nm83a-357.py`): el NM-83A y el NM-79 tenían el cielo casi negro en el render porque su material no tenía brillo propio; los otros 12 trenes ya traían 0.27 a 0.37. Se les puso 0.30, 0.31, 0.29.

Botones del depósito (`dist/maintenance179.css`): entre 1101 px y más, las 14 etiquetas pasan a dos filas de siete; con 14 columnas el texto quedaba cortado.

Tabla de `docs/lineas-por-tren339.md`: ya no queda ningún tren fuera del simulador (FM-86 y FM-95A se modelaron en las revisiones 347 y 349).

Pruebas: `scripts/verificar_frentes_357.mjs` (estática, lee los GLB). Los GLB pasan a `?v=357` y los módulos a `?v=373`.

Límites: todo se verificó con render por software (SwiftShader), sin GPU. Las formas del frente son genéricas, sin plano del fabricante. La catenaria sigue sin dibujarse en la vista del taller (solo en el patio). El extremo que parecía abierto en el NM-02 es su fuelle de conexión, que ya estaba modelado así.
