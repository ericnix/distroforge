/** Chaves de chrome — header, rodapé e seletor de tema — ES. */
export const chrome = {
  // ── Header ────────────────────────────────────────────────────────────────
  'header.brand.home': '{name} — inicio',
  'header.nav.sections': 'Secciones',
  'header.nav.build': 'Montar',
  'header.nav.installer': 'Instalador',
  'header.nav.howItWorks': 'Cómo funciona',
  'header.nav.catalog': 'Catálogo',
  'header.nav.roadmap': 'Roadmap',

  // ── ThemeToggle ───────────────────────────────────────────────────────────
  'theme.group.label': 'Tema de la página',
  'theme.mode.light': 'Tema claro',
  'theme.mode.dark': 'Tema oscuro',
  'theme.mode.system': 'Seguir el tema del sistema',

  // ── Footer ────────────────────────────────────────────────────────────────
  'footer.about.description':
    'Constructor de distros Linux: elige la base, el desktop y las apps, y ' +
    'genera una ISO netinstall con instalador. El sistema instalado se ' +
    'actualiza desde los repositorios de la propia base.',
  'footer.about.disclaimer':
    'Sin relación con Debian, Ubuntu, Arch, Fedora ni openSUSE. Los ' +
    'nombres y las marcas pertenecen a sus respectivos propietarios.',
  'footer.nav.heading': 'Navegación',
  'footer.nav.build': 'Montar una distro',
  'footer.nav.installer': 'Vista previa del instalador',
  'footer.nav.howItWorks': 'Cómo funciona',
  'footer.nav.catalog': 'Catálogo',
  'footer.nav.roadmap': 'Roadmap',
  'footer.nav.faq': 'FAQ',
  'footer.project.heading': 'Proyecto',
  'footer.project.repo': 'Repositorio',
  'footer.project.docs': 'Documentación',
  'footer.project.issues': 'Incidencias',
  'footer.project.license': 'Licencia GPL-3.0',
  'footer.legal.copyright': '© {year} {name} — software libre bajo {license}.',
  'footer.legal.builtWith': 'hecho con Astro + Svelte + Tailwind',
  'header.lang.label': 'Idioma',
  'header.lang.current': 'Idioma: {name}',
} as const;
