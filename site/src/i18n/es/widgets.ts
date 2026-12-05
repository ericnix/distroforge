/** Chaves dos widgets interativos — simulador do instalador, configurador e 404 — ES. */
export const widgets = {
  /* ---------- Página 404 ---------- */
  'notfound.title': '404 — Página no encontrada',
  'notfound.heading': 'Esta página no existe.',
  'notfound.body':
    'Puede que el enlace esté roto o que la página se haya movido. Vuelve al inicio y monta tu ' +
    'distro.',
  'notfound.cta': 'Volver al inicio',

  /* ---------- Simulador do instalador (InstallerMock.svelte) ---------- */
  'mock.preview.eyebrow': 'Vista previa',
  'mock.preview.title': 'Lo que ve el usuario final.',
  'mock.preview.description':
    'Una simulación navegable de las pantallas de Calamares. Los datos son de ejemplo — pero el ' +
    'orden de los pasos es el real: disco, usuario, desktop y programas, todo antes de ' +
    'descargar ningún paquete.',
  'mock.window.title': 'MinhaDistro 1.0 — Instalación · Calamares',
  'mock.window.badge': 'simulación',
  'mock.nav.aria': 'Pasos de la simulación',
  'mock.screen.welcome': 'Bienvenido',
  'mock.screen.locale': 'Idioma',
  'mock.screen.disk': 'Disco',
  'mock.screen.user': 'Usuario',
  'mock.screen.desktop': 'Desktop',
  'mock.screen.programs': 'Programas',
  'mock.screen.install': 'Instalar',
  'mock.screen.done': 'Listo',
  'mock.welcome.title': 'Bienvenido a MinhaDistro 1.0',
  'mock.welcome.body':
    'Este asistente instalará el sistema en tu ordenador. Tú eliges el disco, el usuario, ' +
    'el entorno gráfico y los programas — el resto se descarga del repositorio oficial de la ' +
    'base.',
  'mock.welcome.k.base': 'Base',
  'mock.welcome.k.desktop': 'Desktop',
  'mock.welcome.k.download': 'Descarga',
  'mock.welcome.time':
    'La instalación tarda de 8 a 20 minutos con una conexión a internet estable.',
  'mock.locale.title': 'Idioma y teclado',
  'mock.locale.k.lang': 'Idioma',
  'mock.locale.k.keyboard': 'Teclado',
  'mock.locale.k.timezone': 'Zona horaria',
  'mock.locale.langValue': 'Portugués (Brasil)',
  'mock.disk.title': 'Particionado',
  'mock.disk.hint': 'Elige dónde instalar. Se borrará todo el disco.',
  'mock.disk.root': 'root (ext4)',
  'mock.disk.erase': 'Borrar el disco e instalar',
  'mock.disk.manual': 'Particionado manual',
  'mock.user.title': 'Tu cuenta',
  'mock.user.avatar': 'U',
  'mock.user.avatarNote': 'Avatar generado automáticamente',
  'mock.user.k.fullName': 'Nombre completo',
  'mock.user.k.username': 'Nombre de usuario',
  'mock.user.k.password': 'Contraseña',
  'mock.user.v.fullName': 'Usuario de ejemplo',
  'mock.user.v.username': 'user',
  'mock.user.autoLogin': 'Iniciar sesión automáticamente sin contraseña',
  'mock.desktop.title': 'Entorno gráfico',
  'mock.desktop.hint': 'Puedes instalar otro más adelante desde los repositorios.',
  'mock.desktop.selected': 'seleccionado',
  'mock.desktop.choose': 'clic para elegir',
  'mock.apps.title': 'Programas',
  'mock.apps.hint': 'Se descargan del repositorio oficial durante la instalación.',
  'mock.apps.selectedLine': '{count} seleccionados · unos 830 MB de descarga',
  'mock.progress.title': 'Instalando…',
  'mock.progress.downloading': 'Descargando paquetes',
  'mock.log.partition': 'particionando /dev/nvme0n1',
  'mock.log.extract': 'extrayendo el sistema base',
  'mock.log.kernel': 'instalando el kernel y el initramfs',
  'mock.log.plasma': 'descargando plasma-meta (412/607)',
  'mock.log.network': 'esperando la configuración de red…',
  'mock.done.title': 'Instalación completada',
  'mock.done.body':
    'Retira el medio de instalación y reinicia. El sistema se actualizará directamente desde ' +
    'los repositorios oficiales de la base elegida.',
  'mock.done.restart': 'Reiniciar la simulación',
  'mock.action.back': 'Atrás',
  'mock.action.restart': 'Reiniciar',
  'mock.action.install': 'Instalar',
  'mock.action.next': 'Siguiente',
  'mock.footer.note':
    'Simulación visual. En el proyecto real, estas pantallas son Calamares (Debian, Ubuntu ' +
    'y Arch), Anaconda vía kickstart (Fedora) o Agama con perfil JSON (openSUSE).',

  /* ---------- Configurador (Configurator.svelte) ---------- */
  'config.step.base': 'Base',
  'config.step.desktop': 'Desktop',
  'config.step.programs': 'Programas',
  'config.step.generate': 'Generar',
  'config.step.aria': 'Paso {n}: {step}',
  'config.header.eyebrow': 'Configurador',
  'config.header.title': 'Monta el tuyo ahora.',
  'config.header.description':
    'Elige la base, el desktop y los programas. Las cifras son estimaciones reales del ' +
    'catálogo — y todo corre en tu navegador, no se envía nada.',
  'config.header.offline': 'demo sin conexión · sin servidor',
  'config.name.label': 'Nombre de la distro',
  'config.base.legend': 'Base del sistema',
  'config.base.soon': 'próximamente',
  'config.base.note':
    'Fedora y openSUSE llegarán con sus propios instaladores (Anaconda y Agama) en las ' +
    'fases posteriores.',
  'config.desktop.legend': 'Entornos de escritorio completos',
  'config.wm.legend': 'Gestores de ventanas (el resto lo montas tú)',
  'config.wm.note':
    'Algunos gestores de ventanas no están empaquetados en {base}; la lista solo muestra los ' +
    'disponibles para esa base.',
  'config.apps.selectedSuffix': 'seleccionados ·',
  'config.apps.downloadSuffix': 'para descargar',
  'config.apps.recommended': 'Recomendados',
  'config.apps.clear': 'Limpiar',
  'config.apps.extraRepoTitle': 'Requiere repositorio de terceros',
  'config.apps.extraRepo': 'repo extra',
  'config.generate.isoSub': 'live + instalador',
  'config.generate.downloadSub': 'durante la instalación',
  'config.generate.diskSub': 'instalado, aprox.',
  'config.generate.netNote':
    'La instalación requiere internet (Wi-Fi o cable) para descargar el desktop y los ' +
    'programas desde el repositorio de la base. Sin red, la ISO igual entrega un sistema ' +
    'mínimo funcional.',
  'config.label.onDisk': 'En disco',
  'config.profile.comment': '# Perfil de DistroForge — revísalo antes de construir',
  'config.profile.copied': 'Copiado',
  'config.profile.copy': 'Copiar',
  'config.profile.download': 'Descargar',
  'config.summary.title': 'Resumen',
  'config.summary.note':
    'Estimación basada en el catálogo: paquetes comprimidos para la descarga, expandidos en ' +
    'disco. Tiempo típico de instalación: 8–20 min.',
  'config.action.back': 'Atrás',
  'config.footer.stepOf': 'paso {step} de {total}',
  'config.footer.download': 'Descargar profile.yaml',
  'config.footer.continue': 'Continuar',
  'config.generate.downloadTitle': 'Descargar',
  'config.summary.hostname': 'hostname {hostname}',
  'config.legend.desktop': 'desktop',
  'config.legend.apps': 'apps',
  'config.summary.iso': 'ISO',
  'config.summary.download': 'Descargar',
  'config.summary.base': 'Base',
  'config.summary.desktop': 'Desktop',
  'config.name.default': 'MiDistro',
} as const;
