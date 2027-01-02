# Cielo interior de NM-22, NM-02 y MP-82 (revisión 359)

En el render del interior, el techo de estos tres trenes salía negro. Los demás ya tenían el cielo con brillo propio (NM-83A y NM-79 desde la revisión 357).

La causa era el material del cielo. En NM-22 y NM-02 el cielo compartía con las paredes el material 'Panel interior marfil' y en MP-82 usaba 'Panel cielo marfil fotografias141' sin brillo propio. Su cara inferior no recibe luz directa y se veía oscura.

Qué cambia:
- `scripts/build-cielos-359.py` crea una copia del material con `emissiveFactor` 0.30, 0.31, 0.29 y la asigna sólo al nodo del cielo de cada coche (cabina e intermedio). Las paredes conservan su material.
- `scripts/verificar_cielos_359.mjs` comprueba los seis coches: material del cielo, brillo y que ningún otro nodo lo use.
- GLB con `?v=359` en `dist/depot86.js`; módulos con `?v=375`.

Verificación: estática más render en el navegador del taller con renderizado por software (SwiftShader). No se ha comprobado con GPU real ni con FPS.
