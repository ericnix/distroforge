/** Chaves de chrome — header, rodapé e seletor de tema. */
export const chrome = {
  // ── Header ────────────────────────────────────────────────────────────────
  'header.brand.home': '{name} — início',
  'header.nav.sections': 'Seções',
  'header.nav.build': 'Montar',
  'header.nav.installer': 'Instalador',
  'header.nav.howItWorks': 'Como funciona',
  'header.nav.catalog': 'Catálogo',
  'header.nav.roadmap': 'Roadmap',

  // ── ThemeToggle ───────────────────────────────────────────────────────────
  'theme.group.label': 'Tema da página',
  'theme.mode.light': 'Tema claro',
  'theme.mode.dark': 'Tema escuro',
  'theme.mode.system': 'Seguir o tema do sistema',

  // ── Footer ────────────────────────────────────────────────────────────────
  'footer.about.description':
    'Construtor de distros Linux: escolha a base, o desktop e os programas, ' +
    'e gere uma ISO netinstall com instalador. O sistema instalado ' +
    'atualiza dos repositórios da própria base.',
  'footer.about.disclaimer':
    'Não afiliado a Debian, Ubuntu, Arch, Fedora ou openSUSE. Nomes ' +
    'e marcas pertencem aos seus respectivos donos.',
  'footer.nav.heading': 'Navegar',
  'footer.nav.build': 'Montar distro',
  'footer.nav.installer': 'Prévia do instalador',
  'footer.nav.howItWorks': 'Como funciona',
  'footer.nav.catalog': 'Catálogo',
  'footer.nav.roadmap': 'Roadmap',
  'footer.nav.faq': 'FAQ',
  'footer.project.heading': 'Projeto',
  'footer.project.repo': 'Repositório',
  'footer.project.docs': 'Documentação',
  'footer.project.issues': 'Issues',
  'footer.project.license': 'Licença GPL-3.0',
  'footer.legal.copyright': '© {year} {name} — software livre sob {license}.',
  'footer.legal.builtWith': 'feito com Astro + Svelte + Tailwind',
  'header.lang.label': 'Idioma',
  'header.lang.current': 'Idioma: {name}',
} as const;
