/** Chaves da seção Hero (topo da página). */
export const hero = {
  'hero.highlight.netinstall':
    'Netinstall: only downloads the desktop and the apps you pick',
  'hero.highlight.installer':
    'Calamares on Debian/Ubuntu/Arch and Agama on openSUSE, with its own catalog',
  'hero.highlight.updates':
    'The installed system updates from the base’s own repositories',
  // Title in three pieces because the middle one is a gradient highlight and
  // the <br>s are layout — each language can reorder the sentence freely.
  'hero.title.pre': 'Build your',
  'hero.title.accent': 'Linux distro',
  'hero.title.post': 'in minutes.',
  'hero.description':
    'A GUI builder: pick the base, the desktop and the programs, and get an ' +
    'installer ISO. The end user can still change anything at install time.',
  'hero.cta.build': 'Start building',
  'hero.cta.installer': 'See the installer',
  'hero.cta.download': 'Download GUI',
  'hero.cta.download.title':
    'A 5-step assistant that builds the ISO in a container — no Python and ' +
    'no need to clone the repository',
  'hero.download.badge': 'Final ISO',
  'hero.stat.bases': 'supported bases',
  'hero.stat.apps': 'apps in the catalog',
  'hero.stat.perIso': 'per ISO',
  'hero.stat.license': 'license',
  // Terminal illustration lines that are prose, not command.
  'hero.terminal.profileCreated': '✓ profile created · base debian 13 (trixie)',
  'hero.terminal.squashfs': '→ generating squashfs…',
} as const;
