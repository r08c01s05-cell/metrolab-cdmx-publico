# Revisión 290: diseño y detalle de los Puestos Centrales de Control

Rama `mejora/diseno-pcc290`. Módulo nuevo `pcc-design290.js`, llamado al final de `buildPcc1()` y `buildPcc2()`. No mueve ni quita ninguna pieza documentada en 265 y 267.

Todo lo que agrega es ambientación genérica de edificios de este tipo: las diapositivas dicen qué equipo hay en cada piso, no cómo están acabados. La nota `NOTE290` lo dice en el panel lateral.

## P.C.C. 1, exterior

- Franja de ventanal en cada uno de los seis pisos altos y en las cuatro caras, detrás de la celosía oscura. De día es vidrio reflejante; de noche muestra oficinas encendidas (el quinto piso con luz fría).
- Vestíbulo con muro cortina y parteluces sobre las puertas, luces en el plafón de la marquesina y letrero «PUESTO CENTRAL DE CONTROL 1».
- Plaza de acceso con jardineras, arbustos, bolardos y un tótem con las líneas 1 a 6 en sus colores.
- Azotea: diez pararrayos, mástil de comunicaciones con dos antenas de microondas, tres de panel y baliza roja, dos tinacos y tragaluz con nervios sobre el domo blanco.
- De noche: reflectores al pie que bañan la fachada.

## P.C.C. 1, pisos

- Acabado de piso por nivel (`FINISH290`): epóxico en sótano, planta baja, segundo, tercero y cuarto; loseta en el primero; piso técnico elevado en el cuarto y el quinto; alfombra en el sexto.
- En todos: luminarias de techo (planos que solo se ven desde abajo, para no tapar la vista desde arriba), tres extintores con su señal y letreros de salida.
- En los pisos técnicos: franjas amarillas de circulación. En sótano, planta baja, segundo y cuarto piso: charola perimetral con cables.
- Señales de peligro por alta tensión en sótano, planta baja y segundo piso.
- Planta baja: fosa de aceite con grava y bordillo amarillo y negro bajo cada transformador, y un muro cortafuego entre los dos transformadores de cada lado.
- Segundo piso: tapete aislante frente a cada una de las ocho filas de interruptores de 15 kV.
- Quinto piso: videomuro frente a los pupitres con un esquema propio de las líneas 1, 2 y 3, marcado como ilustrativo.

## P.C.C. 2

- Sala de regulación: alfombra circular y luz perimetral en el plafón.
- Cuarto técnico: piso técnico elevado con pasillo frío de losetas perforadas entre las dos filas de gabinetes, dos equipos de aire de precisión y tres cilindros de supresión de incendio.
- Subestación de alumbrado y fuerza: piso epóxico, zona marcada bajo cada transformador de 500 kVA con su señal de peligro y tapetes aislantes frente a las cabinas «N» y «P».

## Modo de noche

Botón «Ver de noche» en la barra del visor. Cambia cielo, niebla y luces de la escena, enciende los ventanales, el vestíbulo, el letrero, las luminarias de la calle, los faros de los autos y las ventanas de los edificios vecinos. Se conserva al cambiar de edificio.

## Pruebas

- `scripts/verificar_diseno_pcc290.mjs`: piezas por piso y por área, cantidades (24 franjas de ventanal, 8 tapetes, 5 fosas, 2 muros cortafuego), que las piezas documentadas conservan nombre y posición, que el modo de noche cambia y restaura los materiales, que pisos y luminarias no proyectan sombra, y las texturas con un contexto falso.
- Revisión visual en Chromium sin GPU (SwiftShader): fachada de día y de noche, azotea, planta baja, segundo y quinto piso, y las tres áreas del P.C.C. 2. El edificio completo dibuja unas 290 llamadas por cuadro y un piso suelto unas 90. No se midió en una GPU real.
