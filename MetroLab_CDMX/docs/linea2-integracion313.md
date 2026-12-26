# Línea 2 en el simulador: etapa 1 (red y motor)

Hasta ahora la línea 2 tenía su paquete de datos (`dist/lineas/L2/datos_L2.json`) y el modelo del NM-02 en Blender, pero el simulador solo conocía L1 y L8. Esta etapa conecta los datos y el motor de circulación. El tren NM-02 y los andenes de L2 siguen sin modelo 3D en el simulador.

## Qué se puede hacer ahora

- Entrar por "Observar la red" y elegir la Línea 2 en el selector, o cambiar a ella con el botón de línea dentro de la simulación.
- Ver las 24 estaciones en la lista y en un mapa esquemático, con los trenes en movimiento, las personas en espera y las correspondencias.
- Circular cuatro trenes (la flota ajustable del simulador) con las distancias publicadas entre estaciones, parada en cada estación, demanda de julio de 2026 por estación y límite de velocidad con lluvia en el tramo superficial (de San Antonio Abad a Tasqueña).
- Mirar la escena 3D de cada estación con un andén genérico: dos andenes laterales de 150 m con franja amarilla, el mismo de respaldo que ya existía. No hay tren 3D.

## Cómo está hecho

- `dist/linea2-313.js` es un script clásico que se carga entre `engine.js` y `app.js`. Extiende `MetroEngine` con una subclase que añade la línea 2, así que `engine.js` (archivo protegido) no se toca. Si los datos de L2 no cargan, el motor queda como antes y el botón se oculta.
- `cargar(data)` trae `lineas/L2/datos_L2.json` y suma las estaciones y las interestaciones a `data`, que ya tienen los mismos campos que las de L1 y L8. Si se llama dos veces no duplica nada.
- `app.js`: botón y mapa de L2, lista, panel eléctrico, tabla de reglas, clic en el mapa y el selector mensual de demanda (que antes ponía en cero las estaciones sin dato de ese mes).
- `game86.js`: la Línea 2 aparece en el selector de "Observar la red". En "Tomar los mandos" no se ofrece, porque no hay cabina del NM-02.
- `station-scene.js` y `train-assets.js`: las estaciones de L2 sin GLB cuentan como cargadas (antes fallaban con "No se pudo cargar el andén"), la escena no descarga trenes de otras líneas para L2 y avisa en el estado del modelo que L2 no tiene tren ni andenes modelados. Sin esto, la escena habría dibujado NM-79 sobre L2.
- Sufijo de caché 332 con `scripts/sync-runtime332.py`. `linea2-313.js` queda en `?v=313`.

## Valores provisionales

- Velocidad máxima de 70 km/h: es la velocidad máxima publicada del tren NM-02, de baja confianza y no un límite de la línea.
- Aceleración de 1 m/s² y frenado de 1.2 m/s²: se heredan de L8 porque no hay datos propios.
- Capacidad de 1 460 pasajeros por tren: la menor de las tres cifras publicadas (1 460, 1 530 y 2 000).
- Tiempo de parada de 30 s: el mismo del resto de la red.
- Color de la línea `#0057B8`: un azul de referencia, no tomado del manual del Metro.
- El panel eléctrico de L2 solo trae lo que hay en el paquete: 750 V CC por barra guía y los trabajos de 2026 según prensa. No hay subestaciones, sectores ni potencias.

## El mapa es un esquema

L2 no tiene plano CAD en el proyecto. Las estaciones se reparten sobre un trazado esquemático (tramo este-oeste, diagonal a 45° y tramo sur) en proporción a las distancias publicadas. La forma real de la línea no está medida, y el mapa lo dice en su pie de página y con la etiqueta ESQUEMA. Cuando haya un plano o coordenadas oficiales, `esquema()` en `linea2-313.js` es lo que se reemplaza.

## Qué falta

1. Modelo 3D del NM-02 dentro de la escena: llevar los GLB de `assets-source/nm02_linea2` al formato de los trenes del simulador (cabina e intermedio, nodos de puertas y techo, roles de motor), y ajustarlos al presupuesto de triángulos del navegador. El Mc y el M pesan mucho por los bogies.
2. Andenes de L2: hacen falta fotos o video de las estaciones con su fecha, antes o después de la remodelación de 2026. Sin eso solo hay andenes genéricos.
3. Conducción manual en L2: cabina del NM-02 y su ficha de mandos.
4. Subestaciones, PCC y zonas de tracción de L2: no hay datos públicos encontrados.
5. Intervalos, tiempos de recorrido y perfil de la línea, que siguen en `pendientes_publicos`.
6. Demanda mensual de L2 para otros meses (el archivo mensual del simulador no la trae; el selector conserva julio de 2026).

## Qué se comprobó

Todo por software, sin GPU y sin medir cuadros por segundo.

- `scripts/verificar_linea2_313.cjs`: las 24 estaciones se suman una sola vez, las distancias del motor coinciden con las publicadas más 150 m por parada, L1 y L8 dan exactamente lo mismo que con el motor original tras 3 000 s de simulación, los trenes de L2 paran y no pasan de 70 km/h, la lluvia solo limita el tramo superficial, el esquema no junta estaciones y la página carga el script en el orden correcto.
- `scripts/verificar_linea2_313_nav.cjs` (Chrome con SwiftShader): entrada por "Observar la red", L2 en la simulación con tren NM-02 y 24 filas, escena sin errores de andén, mapa cuadrado con etiqueta ESQUEMA, y cambio entre L1, L2 y L8 con 20, 24 y 19 estaciones.
- Recorridos completos de la portada con L1 y con L8 en el mismo navegador después del cambio: entran, dibujan su mapa CAD y su tren 3D, y el único aviso de consola es el 404 de `runtime/demand-summary.json`, un archivo que el código ya pedía antes y que no está en `dist/`. No se repitió el recorrido en una copia sin los cambios, así que la comparación es contra lo esperado y no contra una captura previa.
- Pasan: imports122, referencias213 (archivos protegidos intactos), realismo205, controles181, anden181, tren_montado156, conduccion177, fluidez202, fluidez222, efectos312, materiales185, edificio_pcc265, alimentacion216, energia249, fallos217, superficie209 y afluencia210.
- `verificar_integracion60` y `verificar_operador60` fallan igual sin estos cambios (el arnés no carga `fixed-clock170`).
