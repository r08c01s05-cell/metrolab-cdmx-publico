# Línea 2: paquete público preliminar

Archivo: `dist/lineas/L2/datos_L2.json`. Se genera con `python3 -I scripts/preparar_linea2.py` desde la raíz del proyecto. La etapa 1 de la integración (motor, mapa esquemático y lista de estaciones) lo carga en tiempo de ejecución sin cambiar `datos.json`; ver `docs/linea2-integracion313.md`.

## Qué contiene

- 24 estaciones con los mismos campos que las de L1 y L8, más `estaciones_vinculadas`, `cambios_2026` y `apertura`. Orden, nivel (14 subterráneas y 10 superficiales), transbordos y alcaldía salen de Wikipedia (en), copia del 21 de diciembre de 2026.
- 23 interestaciones con la distancia publicada en km con un decimal (resolución de 100 m). Suman 20.8 km frente a los 20.713 km de longitud de servicio, por redondeo.
- Afluencia de referencia de julio de 2026 por estación, calculada del CSV diario que entregó el usuario, con el mismo formato que L1 y L8. Se añade el promedio de julio de 2025 para comparar.
- Datos de línea: NM-02 de nueve coches con su ficha pública (longitud, medidas, composición, capacidad con las tres cifras que circulan), taller Tasqueña, tracción de 750 V cc por barra guía, operación, señalización y datos de la rehabilitación de 2026 (versión `borrador-L2-2`).
- Por estación, hallado en la red el 24 de diciembre de 2026: coordenadas aproximadas, tipo y número de andenes con sus vías, tipo de construcción, accesibilidad, accesos donde la ficha los cuenta, si la prensa la cuenta entre las 16 intervenidas, cierres confirmados por prensa y cambios visibles de la remodelación. Cada dato lleva fuente y confianza (media o baja).
- Cinco interestaciones traen además la distancia exacta de la ficha de la estación. Todas llevan la distancia en línea recta calculada con las coordenadas y una marca de coherencia: en ocho casos la recta sale mayor que la distancia publicada, así que las coordenadas son aproximadas o alguna distancia está mal. No se resolvió cuál.

## Cuidados

- Ninguna estación tiene geometría. Cotas, anchos y largos de andén, lado de apertura, curvas, pendientes y posición de subestaciones siguen vacíos porque no se encontró fuente pública.
- Los datos nuevos salen de fichas de Wikipedia y de prensa, no del Metro ni de SEMOVI. Sirven para ubicar y dimensionar, no para topografía. Donde la ficha mezcla líneas (Tacuba, Hidalgo, Pino Suárez, Chabacano, Ermita) el tipo de andén de L2 quedó marcado con confianza baja o en blanco.
- La rehabilitación de 2026 cambió el aspecto de varias estaciones. Cuatro se reinauguraron el 22 de junio (Tasqueña, General Anaya, Ermita y Portales). Otras cinco muestran días en cero en la afluencia desde el 9 de febrero, lo que apunta a cierre por obras pero no está confirmado. Al recibir videos hay que anotar su fecha.
- Julio de 2026 no tiene días en cero en ninguna estación, pero la suma de promedios diarios es cerca de 8 % menor que en julio de 2025. No se ha investigado el motivo.
- Pino Suárez, Bellas Artes y Chabacano ya tienen andén de L1 o L8 modelado. El de L2 es otro andén y hay que modelarlo aparte.

## Referencias de fotos

Archivo: `dist/lineas/L2/referencias_fotos_L2.json`. Es un índice de las categorías de Wikimedia Commons de cada estación y del NM-02, con el conteo de archivos y los pocos archivos que salieron con metadatos en la búsqueda. No contiene imágenes. Se hizo con búsqueda web porque el espacio de trabajo no tiene permiso de red para commons.wikimedia.org, así que ninguna página se abrió directamente y falta revisar la licencia de cada archivo antes de usarlo. Casi todo es anterior a la remodelación de 2026.

## Pendiente

Ver `pendientes_publicos` y `pendientes_del_usuario` dentro del JSON.
