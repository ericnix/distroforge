/** Chaves dos widgets interativos — simulador do instalador, configurador e 404. */
export const widgets = {
  /* ---------- Página 404 ---------- */
  'notfound.title': '404 — Page not found',
  'notfound.heading': 'This page does not exist.',
  'notfound.body':
    'The link may be broken or the page has moved. Go back to the start and build your ' +
    'distro.',
  'notfound.cta': 'Back to home',

  /* ---------- Simulador do instalador (InstallerMock.svelte) ---------- */
  'mock.preview.eyebrow': 'Preview',
  'mock.preview.title': 'What the end user sees.',
  'mock.preview.description':
    'A navigable simulation of the Calamares screens. The data is sample data — but the ' +
    'order of steps is the real one: disk, user, desktop and programs, all before ' +
    'downloading any package.',
  'mock.window.title': 'MinhaDistro 1.0 — Installation · Calamares',
  'mock.window.badge': 'simulation',
  'mock.nav.aria': 'Simulation steps',
  'mock.screen.welcome': 'Welcome',
  'mock.screen.locale': 'Language',
  'mock.screen.disk': 'Disk',
  'mock.screen.user': 'User',
  'mock.screen.desktop': 'Desktop',
  'mock.screen.programs': 'Programs',
  'mock.screen.install': 'Install',
  'mock.screen.done': 'Done',
  'mock.welcome.title': 'Welcome to MinhaDistro 1.0',
  'mock.welcome.body':
    'This wizard will install the system on your computer. You choose the disk, the user, ' +
    'the graphical environment and the programs — the rest is downloaded from the ' +
    'official repository of the base.',
  'mock.welcome.k.base': 'Base',
  'mock.welcome.k.desktop': 'Desktop',
  'mock.welcome.k.download': 'Download',
  'mock.welcome.time':
    'Installation takes 8 to 20 minutes with a stable internet connection.',
  'mock.locale.title': 'Language and keyboard',
  'mock.locale.k.lang': 'Language',
  'mock.locale.k.keyboard': 'Keyboard',
  'mock.locale.k.timezone': 'Time zone',
  'mock.locale.langValue': 'Portuguese (Brazil)',
  'mock.disk.title': 'Partitioning',
  'mock.disk.hint': 'Choose where to install. The entire disk will be erased.',
  'mock.disk.root': 'root (ext4)',
  'mock.disk.erase': 'Erase disk and install',
  'mock.disk.manual': 'Manual partitioning',
  'mock.user.title': 'Your account',
  'mock.user.avatar': 'E',
  'mock.user.avatarNote': 'Avatar generated automatically',
  'mock.user.k.fullName': 'Full name',
  'mock.user.k.username': 'Username',
  'mock.user.k.password': 'Password',
  'mock.user.v.fullName': 'Example User',
  'mock.user.v.username': 'user',
  'mock.user.autoLogin': 'Log in automatically without password',
  'mock.desktop.title': 'Graphical environment',
  'mock.desktop.hint': 'You can install another one later from the repositories.',
  'mock.desktop.selected': 'selected',
  'mock.desktop.choose': 'click to choose',
  'mock.apps.title': 'Programs',
  'mock.apps.hint': 'Downloaded from the official repository during installation.',
  'mock.apps.selectedLine': '{count} selected · about 830 MB download',
  'mock.progress.title': 'Installing…',
  'mock.progress.downloading': 'Downloading packages',
  'mock.log.partition': 'partitioning /dev/nvme0n1',
  'mock.log.extract': 'extracting base system',
  'mock.log.kernel': 'installing kernel and initramfs',
  'mock.log.plasma': 'downloading plasma-meta (412/607)',
  'mock.log.network': 'waiting for network configuration…',
  'mock.done.title': 'Installation complete',
  'mock.done.body':
    'Remove the installation media and reboot. The system will update straight from the ' +
    'official repositories of the chosen base.',
  'mock.done.restart': 'Restart simulation',
  'mock.action.back': 'Back',
  'mock.action.restart': 'Restart',
  'mock.action.install': 'Install',
  'mock.action.next': 'Next',
  'mock.footer.note':
    'Visual simulation. In the real project, these screens are Calamares (Debian, Ubuntu ' +
    'and Arch), Anaconda via kickstart (Fedora), or Agama with a JSON profile (openSUSE).',

  /* ---------- Configurador (Configurator.svelte) ---------- */
  'config.step.base': 'Base',
  'config.step.desktop': 'Desktop',
  'config.step.programs': 'Programs',
  'config.step.generate': 'Generate',
  'config.step.aria': 'Step {n}: {step}',
  'config.header.eyebrow': 'Configurator',
  'config.header.title': 'Build yours now.',
  'config.header.description':
    'Choose the base, the desktop and the programs. The numbers are real estimates from ' +
    'the catalog — and everything runs in your browser, nothing is sent.',
  'config.header.offline': 'offline demo · no server',
  'config.name.label': 'Distro name',
  'config.base.legend': 'System base',
  'config.base.soon': 'coming soon',
  'config.base.note':
    'Fedora and openSUSE will arrive with their own installers (Anaconda and Agama) in ' +
    'later phases.',
  'config.desktop.legend': 'Full desktop environments',
  'config.wm.legend': 'Window managers (you build the rest)',
  'config.wm.note':
    'Some window managers are not packaged in {base}; the list shows only those available ' +
    'for that base.',
  'config.apps.selectedSuffix': 'selected ·',
  'config.apps.downloadSuffix': 'to download',
  'config.apps.recommended': 'Recommended',
  'config.apps.clear': 'Clear',
  'config.apps.extraRepoTitle': 'Requires third-party repository',
  'config.apps.extraRepo': 'extra repo',
  'config.generate.isoSub': 'live + installer',
  'config.generate.downloadSub': 'during installation',
  'config.generate.diskSub': 'installed, approx.',
  'config.generate.netNote':
    'Installation requires internet (Wi-Fi or cable) to download the desktop and programs ' +
    'from the base repository. Without a network, the ISO still delivers a minimal working ' +
    'system.',
  'config.label.onDisk': 'On disk',
  'config.profile.comment': '# DistroForge profile — review before building',
  'config.profile.copied': 'Copied',
  'config.profile.copy': 'Copy',
  'config.profile.download': 'Download',
  'config.summary.title': 'Summary',
  'config.summary.note':
    'Estimate based on the catalog: packages compressed for download, expanded on disk. ' +
    'Typical installation time: 8–20 min.',
  'config.action.back': 'Back',
  'config.footer.stepOf': 'step {step} of {total}',
  'config.footer.download': 'Download profile.yaml',
  'config.footer.continue': 'Continue',
  // Rótulos que ficaram fora da migração e apareceriam em inglês nas
  // rotas /es/, /pt/ e /zh/.
  'config.generate.downloadTitle': 'Download',
  'config.summary.hostname': 'hostname {hostname}',
  'config.legend.desktop': 'desktop',
  'config.legend.apps': 'apps',
  'config.summary.iso': 'ISO',
  'config.summary.download': 'Download',
  'config.summary.base': 'Base',
  'config.summary.desktop': 'Desktop',
  'config.name.default': 'MyDistro',
} as const;
