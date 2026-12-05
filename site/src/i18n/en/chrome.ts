/** Chaves de chrome — header, rodapé e seletor de tema. */
export const chrome = {
  // ── Header ────────────────────────────────────────────────────────────────
  'header.brand.home': '{name} — home',
  'header.nav.sections': 'Sections',
  'header.nav.build': 'Build',
  'header.nav.installer': 'Installer',
  'header.nav.howItWorks': 'How it works',
  'header.nav.catalog': 'Catalog',
  'header.nav.roadmap': 'Roadmap',

  // ── ThemeToggle ───────────────────────────────────────────────────────────
  'theme.group.label': 'Page theme',
  'theme.mode.light': 'Light theme',
  'theme.mode.dark': 'Dark theme',
  'theme.mode.system': 'Follow system theme',

  // ── Footer ────────────────────────────────────────────────────────────────
  'footer.about.description':
    'Linux distro builder: choose the base, the desktop and the apps, and ' +
    'generate a netinstall ISO with an installer. The installed system ' +
    "updates from the base's own repositories.",
  'footer.about.disclaimer':
    'Not affiliated with Debian, Ubuntu, Arch, Fedora or openSUSE. Names ' +
    'and trademarks belong to their respective owners.',
  'footer.nav.heading': 'Navigate',
  'footer.nav.build': 'Build a distro',
  'footer.nav.installer': 'Installer preview',
  'footer.nav.howItWorks': 'How it works',
  'footer.nav.catalog': 'Catalog',
  'footer.nav.roadmap': 'Roadmap',
  'footer.nav.faq': 'FAQ',
  'footer.project.heading': 'Project',
  'footer.project.repo': 'Repository',
  'footer.project.docs': 'Documentation',
  'footer.project.issues': 'Issues',
  'footer.project.license': 'GPL-3.0 license',
  'footer.legal.copyright': '© {year} {name} — free software under {license}.',
  'footer.legal.builtWith': 'built with Astro + Svelte + Tailwind',
  'header.lang.label': 'Language',
  'header.lang.current': 'Language: {name}',
} as const;
