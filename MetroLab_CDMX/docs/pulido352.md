# Pulido de metal y vidrio (revisión 352)

Hasta la revisión 351 el acero de los 14 trenes tenía una rugosidad uniforme y reflejaba igual en toda la pieza, lo que le daba aspecto de plástico gris. `dist/pulido352.js` agrega, solo sobre los materiales que `dist/acabados329.js` ya clasificó como metal:

- Vetas de cepillado finas en el acero cepillado, el inoxidable y el satinado; casi ninguna en el cromo y en los pasamanos pulidos.
- Manchas anchas de rugosidad y un leve oscurecimiento donde el metal se opaca (fundición, bogies, enganches).
- Un piso de luminosidad, para que el acero oscuro conserve reflejo y no se vea negro.
- En el vidrio, una segunda capa de brillo (capa transparente casi lisa) y una película de polvo muy tenue.

El patrón se calcula en el shader con la posición local del vértice: queda fijo sobre la pieza aunque el tren gire o se abra en despiece, y se desvanece con la distancia para que no parpadee.

Categorías con perfil propio: `brushed`, `steel`, `authored-metal`, `chrome`, `trim`, `cast`, `copper` y el vidrio (`glass`). La pintura, los asientos y el caucho no cambian. Dónde vive: `metalPolish352` y `glassPolish352` en `dist/pulido352.js`; `trainFinish329` en `dist/acabados329.js` las llama después de clasificar el material.

Prueba: `scripts/verificar_pulido352.cjs` (parámetros en los 14 trenes y un dibujo real de dos trenes para detectar errores de compilación del shader). La prueba anterior `verificar_acabados329.cjs` sigue pasando.

Límites: se comprobó con render por software (SwiftShader). No se midió cómo se ve en una GPU real ni la fluidez. Los valores de los perfiles están ajustados a ojo.
