# NM-16 en el patio y el taller (revisión 341)

El NM-16 es el tren de rodadura neumática que CAF entregó al Metro de la Ciudad de México y que entró en servicio en la Línea 1 el 15 de marzo de 2019 (diez trenes). Ahora ocupa el noveno carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás.

## De dónde sale

Diez capturas de pantalla que mandó el usuario, de búsquedas de imágenes: cinco exteriores (unidades 674, 676, 679, 686 y 690, más la 672 y la 673 con grafiti), tres del interior del salón y dos de la cabina de conducción. Las capturas no están en el repositorio. No se buscaron planos ni fichas técnicas: las medidas salen del modelo del NM-79 y de lo que se ve en las fotos.

Los archivos propios son `dist/models/NM16_cabina.glb.gz` y `dist/models/NM16_intermedio.glb.gz`. Se generan, desde `MetroLab_CDMX` y sin Blender, con:

    python3 scripts/build-nm16-taller341.py
    python3 scripts/build-ventiladores-338.py NM16

El primer script carga la cadena de constructores del MP-68 (`build-mp68-frente335.py` y los que ella carga) y sustituye colores, frente, costados y luces. El segundo pone en el cielo el mismo ventilador que los demás trenes. Ninguno lee ni modifica el NM-79, el MP-68 ni los demás modelos.

## Qué sale de las fotos

- Carrocería plateada con una franja naranja bajo las ventanas, techo gris muy claro, ventanas con marco oscuro y puertas gris plateado.
- Frente redondeado en planta (superelipse de exponente 2.7, unos 0.83 m por delante del costado plano), con el parabrisas inclinado unos 9° y la visera que se curva hasta el techo.
- Cara de "toro" (así le dicen al NM-16 por este frente; corregido en la revisión 342): una banda naranja gruesa en U que sube por los dos lados como cuernos y envuelve el mentón. Dentro de la U hay una máscara negra con el parabrisas, cuyo borde inferior hace una sonrisa (más bajo al centro, más alto a los lados), una cara blanca en V que termina en la placa y dos bolsas negras en las esquinas de abajo con las luces. La pintura va en una textura proyectada de frente; los dos cuernos blancos que cierran el hueco del parabrisas por debajo de la sonrisa son un parche aparte con la misma textura.
- Parabrisas grande con hueco real en la piel (se ve la cabina), burlete negro, limpiaparabrisas, pantalla de destino ámbar ("01 PANTITLAN", como en la unidad 676) y el número de la unidad en blanco sobre el vidrio.
- Placa blanca con el número 674 en el centro de la cara blanca, en cada bolsa un faro redondo con luz roja, un piloto pequeño oscuro y un arco de diez luces LED blancas pegado al borde exterior, rejillas negras de lamas en las esquinas del mentón y cubierta blanca del enganche con dos círculos negros.
- Interior: paredes y cielo blancos con luminarias, asientos naranja con el respaldo blanco por detrás, piso gris oscuro, postes y arcos de acero.

## Qué se agregó

- Un noveno carril en el patio con etiqueta rosa (Línea 1). El patio mide 110 m de ancho con centro en x = 33, la cámara se aleja un poco y la distancia máxima del control orbital sube de 195 a 210. La niebla va de 160 a 360.
- `dist/nm83a-taller315.js`: el NM-16 usa el ajuste de asientos del NM-79, va sin cerraduras de testero y tiene su descripción y su aviso. `TRAIN_LINES315.NM16 = [1]`.
- `dist/workshop-core.js`: entrada `NM16` en el catálogo. `dist/depot86.js`: carril nuevo y versión de activos `?v=342`. `dist/compressed-assets89.js` acepta los nombres nuevos.
- `dist/maintenance179.css`: la fila de etiquetas pasa a nueve columnas y el NM-16 tiene su color.
- Módulos con sufijo `?v=359` (`scripts/sync-runtime359.py`).
- `scripts/build-ventiladores-338.py` conoce el `NM16` con el mismo ventilador negro de los demás trenes.

## Lo que todavía no hay

- La Línea 1 ya está en la red del simulador, pero con el NM-22. El NM-16 solo se puede revisar en el taller: "Conducir" y "Observar la red" avisan y el taller sigue abierto.
- La cabina por dentro es la del NM-79 (pupitre, asiento y tablero). Las dos capturas de la cabina del NM-16 (pupitre gris oscuro con pantalla central, velocímetro, palancas y botones) no se tradujeron todavía a geometría propia.
- El difusor redondo del cielo es el negro de los demás trenes, como pidió el usuario. En las capturas del NM-16 se ve claro, casi blanco; si se quiere, se puede dar un tema claro en `build-ventiladores-338.py`.
- Las pantallas de información colgadas del cielo, los letreros del interior y la rotulación de la Línea 1 no están modelados. Tampoco las unidades con vinilos (672 y 673 llevan grafiti en las capturas).
- Bogies, motores, equipo bajo caja y testero son los del NM-79. Las cotas son aproximadas, no un plano de fabricante; el ancho del frente y la altura del mentón salen de fotos de frente y de tres cuartos sin escala.
- El plan del STC de pasar diez NM-16 a la Línea 7 (Excélsior, 16 de diciembre de 2026) sigue sin fecha; por eso el título dice solo "Línea 1".

## Pruebas

`scripts/verificar_nm16_taller341.cjs` (navegador, sin dibujar): nueve trenes en el patio con el NM-16 al final y su línea, grupos de piezas, piezas y materiales propios, ningún nombre de otro tren en el modelo, colores (carrocería plateada, franja y asientos naranja, paredes blancas, piso gris), hueco del parabrisas sin triángulos de piel, avance del frente, despiece, coche intermedio sin cabina con 28 respaldos, aviso al conducir y al observar, y cambio entre modelos. Se ajustaron `verificar_acabados329.cjs` (nueve trenes), `verificar_mp68_taller332.cjs` (lista de carriles) y `verificar_lineas339.mjs` (título del NM-16). Comprobado con render por software (SwiftShader), sin GPU ni medición de cuadros por segundo.
