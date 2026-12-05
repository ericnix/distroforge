/**
 * Chaves das seções do corpo da página inicial — ES.
 *
 * Extraídas dos componentes que estavam em PT-BR hardcoded e traduzidas para
 * EN (idioma principal); este é o espanhol.
 */
export const sections = {
  // ── HowItWorks.astro ──────────────────────────────────────────────
  'how.eyebrow': 'Arquitectura',
  'how.title': 'Dos dimensiones independientes.',
  'how.description':
    'Construir la ISO y presentar las opciones de instalación son problemas ' +
    'separados. Mezclarlos es lo que vuelve inmanejables a proyectos como ' +
    'este — aquí, añadir una base es solo un constructor y un adaptador.',
  'how.step.1.title': 'Elige',
  'how.step.1.text':
    'Base, desktop o WM, programas y marca. El catálogo conoce el nombre ' +
    'de cada paquete en cada distro.',
  'how.step.2.title': 'Genera el perfil',
  'how.step.2.text':
    'Un profile.yaml neutral. Es el único contrato entre la interfaz y los ' +
    'backends de build.',
  'how.step.3.title': 'Construye la ISO',
  'how.step.3.text':
    'El build corre en un contenedor de podman de la base elegida. Nada ' +
    'contamina tu sistema.',
  'how.diagram.profile': 'Perfil neutral',
  'how.diagram.builder.title': 'Constructor de la base',
  'how.diagram.builder.caption': 'ensambla la ISO live',
  'how.diagram.installer.title': 'Adaptador de instalador',
  'how.diagram.installer.caption': 'traduce el perfil a la instalación',
  // Rótulos da coluna de installers: só o do Agama tinha PT-BR
  // ("perfil JSON"); os builders ficaram literais por serem nomes puros.
  'how.installer.calamares': 'Calamares',
  'how.installer.anaconda': 'Anaconda + kickstart',
  'how.installer.agama': 'Agama (perfil JSON)',
  'how.cli.title': 'build sin la GUI',

  // ── BackendMatrix.astro ───────────────────────────────────────────
  'matrix.eyebrow': 'Backends',
  'matrix.title': 'Cada base en su hábitat.',
  // Contém <code class="kbd">, por isso o template aplica via set:html
  // em vez de interpolá-la direto.
  'matrix.description':
    'El build corre dentro de un contenedor de la propia base. Debian y ' +
    'Ubuntu comparten <code class="kbd">live-build</code>; Arch usa ' +
    '<code class="kbd">archiso</code>.',
  'matrix.chip': '3 de 5 en el MVP',
  'matrix.th.base': 'Base',
  'matrix.th.builder': 'Constructor',
  'matrix.th.installer': 'Instalador',
  'matrix.th.netinstall': 'Netinstall',
  'matrix.th.status': 'Estado',
  // Valores derivados do catálogo: a coluna Netinstall era "perfil JSON
  // (Agama)" em PT-BR; os outros dois já eram técnicos, mas passaram a ser
  // chave também para o array guardar só referências.
  'matrix.netinstall.calamares': 'packagechooser + netinstall',
  'matrix.netinstall.anaconda': 'kickstart %packages',
  'matrix.netinstall.agama': 'Perfil JSON (Agama)',
  'matrix.status.planned': 'planificado',
  'matrix.footnote':
    'Fedora y openSUSE no usan Calamares: vienen con Anaconda (kickstart ' +
    'parcial) y Agama (perfil JSON), en fases posteriores.',

  // ── CatalogTable.astro ────────────────────────────────────────────
  'catalog.eyebrow': 'Catálogo',
  'catalog.title': 'El mismo desktop, cinco nombres.',
  'catalog.description':
    'El catálogo mapea cada capacidad al paquete correcto en cada distro. ' +
    'Es el activo más valioso del proyecto — y la única fuente de datos ' +
    'para la app y este sitio.',
  'catalog.heading.desktops': 'Desktops completos',
  'catalog.heading.wms': 'Gestores de ventanas',
  // Interpolação do total de apps, que vem do catalog.json.
  'catalog.heading.apps': 'Aplicaciones ({count})',
  'catalog.th.desktop': 'Desktop',
  'catalog.th.download': 'Descarga · Debian',
  'catalog.badge.extraRepo': 'repo extra',
  // Contém <code class="kbd">, por isso o template aplica via set:html.
  'catalog.footer':
    'Los paquetes por base y los tamaños viven en ' +
    '<code class="kbd">catalog/desktops.yaml</code>, ' +
    '<code class="kbd">wms.yaml</code> y ' +
    '<code class="kbd">apps.yaml</code>.',

  // ── Roadmap.astro ─────────────────────────────────────────────────
  'roadmap.eyebrow': 'Roadmap',
  'roadmap.title': 'De PoC a la ISO en ~6 semanas.',
  'roadmap.description':
    'Cuatro bases con netinstall real: Debian, Ubuntu, Arch y openSUSE. ' +
    'Fedora es la que falta — entra con su propio instalador.',
  'roadmap.chip': 'estimación de esfuerzo',
  // Rótulo com interpolação do número da fase.
  'roadmap.phase.label': 'fase {n}',
  // Rótulos visíveis dos status. As chaves de status dentro do componente
  // (usadas em statusStyle e nas comparações) continuam como estavam.
  'roadmap.status.next': 'siguiente',
  'roadmap.status.inProgress': 'en curso',
  'roadmap.status.done': 'hecho',
  'roadmap.status.planned': 'planificado',
  'roadmap.p0.title': 'Prueba de concepto',
  'roadmap.p0.text':
    'Debian mínimo + Calamares + netinstall que instala KDE en una VM. ' +
    'Esto es bloqueante: si no se consigue, no existe nada más.',
  'roadmap.p0.effort': '3–5 días',
  'roadmap.p1.title': 'Núcleo + CLI',
  'roadmap.p1.text':
    'Perfil Pydantic, catálogo y orquestador. distroforge build ' +
    'profile.yaml genera la ISO.',
  'roadmap.p1.effort': '1 semana',
  'roadmap.p2.title': 'Interfaz PySide6',
  'roadmap.p2.text':
    'Asistente de 4 pasos, log de build en vivo y un botón para probar la ' +
    'ISO en QEMU.',
  'roadmap.p2.effort': '1–2 semanas',
  'roadmap.p3.title': 'Arch + Ubuntu',
  'roadmap.p3.text':
    'El constructor archiso y el adaptador de Arch. Ubuntu llega gratis ' +
    'gracias a live-build.',
  'roadmap.p3.effort': '1–2 semanas',
  'roadmap.p4.title': 'Catálogo completo',
  'roadmap.p4.text':
    '6 desktops, 5 WM, ~40 apps, un paso de Wi-Fi en la sesión live y un ' +
    'respaldo mínimo sin conexión.',
  'roadmap.p4.effort': '1–2 semanas',
  'roadmap.p5.title': 'openSUSE',
  'roadmap.p5.text':
    'El constructor kiwi y el adaptador de Agama: el perfil pasa a JSON, ' +
    'sin tocar el instalador.',
  'roadmap.p5.effort': '2–3 semanas',
  'roadmap.p6.title': 'Fedora',
  'roadmap.p6.text':
    'El constructor lorax, kickstart interactivo y, solo si es ' +
    'imprescindible, un addon de Anaconda.',
  'roadmap.p6.effort': '3–4 semanas',

  // ── Faq.astro ─────────────────────────────────────────────────────
  'faq.eyebrow': 'FAQ',
  'faq.title': 'Preguntas directas.',
  'faq.item1.q': '¿Esto crea una distro Linux de verdad?',
  'faq.item1.a':
    'Crea un remaster con instalador: el sistema instalado usa los ' +
    'repositorios de la base (Debian, Ubuntu, Arch u openSUSE) para las ' +
    'actualizaciones. Tener tu propio repositorio, clave GPG y flujo de ' +
    'paquetes es un proyecto aparte de meses.',
  'faq.item2.q': '¿Necesito internet para instalar?',
  'faq.item2.a':
    'Sí, en el modelo netinstall: la ISO solo trae la base mínima y el ' +
    'instalador, y descarga el desktop y los programas durante la ' +
    'instalación (1.5–3 GB). Sin red, la ISO igual entrega un sistema ' +
    'mínimo funcional gracias al respaldo sin conexión.',
  'faq.item3.q': '¿Cuánto disco y RAM para construir?',
  'faq.item3.a':
    'Unos 15–25 GB de disco por build y 4–8 GB de RAM. El build corre en ' +
    'un contenedor de podman privilegiado, porque necesita dispositivos ' +
    'loop y montajes.',
  'faq.item4.q': '¿Funciona con Secure Boot activado?',
  'faq.item4.a':
    'Debian y Ubuntu usan un shim firmado, así que la ISO arranca con ' +
    'Secure Boot activado. En Arch hay que desactivar Secure Boot o ' +
    'configurar sbctl — está documentado en el plan.',
  'faq.item5.q': '¿Por qué Calamares en Debian, Ubuntu y Arch?',
  'faq.item5.a':
    'Porque es el instalador que esas bases ya usan en sus imágenes live ' +
    '(Debian live, sabores de Ubuntu, EndeavourOS/Manjaro). Fedora usa ' +
    'Anaconda y openSUSE usa Agama: forzar Calamares ahí significaría ' +
    'reescribir sus instaladores.',
  'faq.item6.q': '¿Puedo usar Ubuntu como base y llamar a la distro Ubuntu?',
  'faq.item6.a':
    'No. La política de marca de Ubuntu es estricta y prohíbe usar el ' +
    'nombre y el logotipo. Debian es más permisiva, pero aún exige un ' +
    'nombre distinto y el reconocimiento. El branding de DistroForge ya ' +
    'viene con su propio nombre.',
  'faq.item7.q': '¿Cuál es la licencia?',
  'faq.item7.a':
    'GPL-3.0-or-later para el código y este sitio. Las distros generadas ' +
    'siguen las licencias de las bases y de los paquetes que instales.',
} as const;
