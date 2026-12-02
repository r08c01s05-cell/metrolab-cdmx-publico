const visor3d = document.querySelector('[data-visor]');
const carga3d = visor3d.querySelector('[data-carga-3d]');

function informarError3d(mensaje) {
  carga3d.textContent = mensaje;
  visor3d.setAttribute('aria-busy','false');
  document.querySelector('[data-system]').disabled = false;
}

if (location.protocol === 'file:') {
  informarError3d('Abre esta página desde el servidor local para cargar la maqueta 3D.');
} else {
  import('./visor-3d.js?v=295').catch(error => {
    console.error(error);
    informarError3d('No se pudo abrir la maqueta 3D. Comprueba que WebGL esté disponible y vuelve a abrirla.');
  });
}
