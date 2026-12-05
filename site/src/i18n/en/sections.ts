/**
 * Chaves das seções do corpo da página inicial.
 *
 * Extraídas dos componentes que estavam em PT-BR hardcoded e traduzidas para
 * EN (idioma principal). Os demais idiomas são `Partial<typeof en>`, então
 * uma chave que ainda não exista em outro idioma cai no inglês.
 */
export const sections = {
  // ── HowItWorks.astro ──────────────────────────────────────────────
  'how.eyebrow': 'Architecture',
  'how.title': 'Two independent dimensions.',
  'how.description':
    'Building the ISO and presenting the installation options are separate ' +
    'problems. Mixing them is what makes projects like this unmanageable — ' +
    'here, adding a base is just one builder and one adapter.',
  'how.step.1.title': 'Choose',
  'how.step.1.text':
    'Base, desktop or WM, programs and branding. The catalog knows the ' +
    'name of every package on every distro.',
  'how.step.2.title': 'Generate the profile',
  'how.step.2.text':
    'A neutral profile.yaml. It is the only contract between the interface ' +
    'and the build backends.',
  'how.step.3.title': 'Build the ISO',
  'how.step.3.text':
    'The build runs in a podman container of the chosen base. Nothing ' +
    'pollutes your system.',
  'how.diagram.profile': 'Neutral profile',
  'how.diagram.builder.title': 'Base builder',
  'how.diagram.builder.caption': 'assembles the live ISO',
  'how.diagram.installer.title': 'Installer adapter',
  'how.diagram.installer.caption': 'translates the profile into the installation',
  // Rótulos da coluna de installers: só o do Agama tinha PT-BR
  // ("perfil JSON"); os builders ficaram literais por serem nomes puros.
  'how.installer.calamares': 'Calamares',
  'how.installer.anaconda': 'Anaconda + kickstart',
  'how.installer.agama': 'Agama (JSON profile)',
  'how.cli.title': 'build without the GUI',

  // ── BackendMatrix.astro ───────────────────────────────────────────
  'matrix.eyebrow': 'Backends',
  'matrix.title': 'Each base in its habitat.',
  // Contém <code class="kbd">, por isso o template aplica via set:html
  // em vez de interpolá-la direto.
  'matrix.description':
    'The build runs inside a container of the base itself. Debian and ' +
    'Ubuntu share <code class="kbd">live-build</code>; Arch uses ' +
    '<code class="kbd">archiso</code>.',
  'matrix.chip': '3 of 5 in the MVP',
  'matrix.th.base': 'Base',
  'matrix.th.builder': 'Builder',
  'matrix.th.installer': 'Installer',
  'matrix.th.netinstall': 'Netinstall',
  'matrix.th.status': 'Status',
  // Valores derivados do catálogo: a coluna Netinstall era "perfil JSON
  // (Agama)" em PT-BR; os outros dois já eram técnicos, mas passaram a ser
  // chave também para o array guardar só referências.
  'matrix.netinstall.calamares': 'packagechooser + netinstall',
  'matrix.netinstall.anaconda': 'kickstart %packages',
  'matrix.netinstall.agama': 'JSON profile (Agama)',
  'matrix.status.planned': 'planned',
  'matrix.footnote':
    'Fedora and openSUSE do not use Calamares: they come with Anaconda ' +
    '(partial kickstart) and Agama (JSON profile), in later phases.',

  // ── CatalogTable.astro ────────────────────────────────────────────
  'catalog.eyebrow': 'Catalog',
  'catalog.title': 'The same desktop, five names.',
  'catalog.description':
    'The catalog maps every capability to the right package on each ' +
    'distro. It is the most valuable asset of the project — and the single ' +
    'data source for the app and this site.',
  'catalog.heading.desktops': 'Complete desktops',
  'catalog.heading.wms': 'Window managers',
  // Interpolação do total de apps, que vem do catalog.json.
  'catalog.heading.apps': 'Applications ({count})',
  'catalog.th.desktop': 'Desktop',
  'catalog.th.download': 'Download · Debian',
  'catalog.badge.extraRepo': 'extra repo',
  // Contém <code class="kbd">, por isso o template aplica via set:html.
  'catalog.footer':
    'Packages per base and sizes live in ' +
    '<code class="kbd">catalog/desktops.yaml</code>, ' +
    '<code class="kbd">wms.yaml</code> and ' +
    '<code class="kbd">apps.yaml</code>.',

  // ── Roadmap.astro ─────────────────────────────────────────────────
  'roadmap.eyebrow': 'Roadmap',
  'roadmap.title': 'From PoC to ISO in ~6 weeks.',
  'roadmap.description':
    'Four bases with real netinstall: Debian, Ubuntu, Arch and openSUSE. ' +
    'Fedora is the remaining one — it comes in with its own installer.',
  'roadmap.chip': 'effort estimates',
  // Rótulo com interpolação do número da fase.
  'roadmap.phase.label': 'phase {n}',
  // Rótulos visíveis dos status. As chaves de status dentro do componente
  // (usadas em statusStyle e nas comparações) continuam como estavam.
  'roadmap.status.next': 'next',
  'roadmap.status.inProgress': 'in progress',
  'roadmap.status.done': 'done',
  'roadmap.status.planned': 'planned',
  'roadmap.p0.title': 'Proof of concept',
  'roadmap.p0.text':
    'Minimal Debian + Calamares + netinstall installing KDE in a VM. This ' +
    'is blocking: if it does not land, nothing else exists.',
  'roadmap.p0.effort': '3–5 days',
  'roadmap.p1.title': 'Core + CLI',
  'roadmap.p1.text':
    'Pydantic profile, catalog and orchestrator. distroforge build ' +
    'profile.yaml generates the ISO.',
  'roadmap.p1.effort': '1 week',
  'roadmap.p2.title': 'PySide6 interface',
  'roadmap.p2.text':
    '4-step wizard, live build log and a button to test the ISO in QEMU.',
  'roadmap.p2.effort': '1–2 weeks',
  'roadmap.p3.title': 'Arch + Ubuntu',
  'roadmap.p3.text':
    'archiso builder and Arch adapter. Ubuntu comes for free with ' +
    'live-build.',
  'roadmap.p3.effort': '1–2 weeks',
  'roadmap.p4.title': 'Rich catalog',
  'roadmap.p4.text':
    '6 desktops, 5 WMs, ~40 apps, a Wi-Fi step in the live session and a ' +
    'minimal offline fallback.',
  'roadmap.p4.effort': '1–2 weeks',
  'roadmap.p5.title': 'openSUSE',
  'roadmap.p5.text':
    'kiwi builder and Agama adapter: the profile becomes JSON, without ' +
    'touching the installer.',
  'roadmap.p5.effort': '2–3 weeks',
  'roadmap.p6.title': 'Fedora',
  'roadmap.p6.text':
    'lorax builder, interactive kickstart and, only if indispensable, an ' +
    'Anaconda addon.',
  'roadmap.p6.effort': '3–4 weeks',

  // ── Faq.astro ─────────────────────────────────────────────────────
  'faq.eyebrow': 'FAQ',
  'faq.title': 'Direct questions.',
  'faq.item1.q': 'Does this create a real Linux distro?',
  'faq.item1.a':
    'It creates a remaster with an installer: the installed system uses ' +
    "the base's repositories (Debian, Ubuntu, Arch or openSUSE) for " +
    'updates. Having your own repository, GPG key and package pipeline is ' +
    'a separate, months-long project.',
  'faq.item2.q': 'Do I need internet to install?',
  'faq.item2.a':
    'Yes, in the netinstall model: the ISO carries only the minimal base ' +
    'and the installer, and downloads the desktop and programs during ' +
    'installation (1.5–3 GB). Without a network, the ISO still delivers a ' +
    'minimal working system thanks to the offline fallback.',
  'faq.item3.q': 'How much disk and RAM to build?',
  'faq.item3.a':
    'About 15–25 GB of disk per build and 4–8 GB of RAM. The build runs ' +
    'in a privileged podman container, because it needs loop devices and ' +
    'mounts.',
  'faq.item4.q': 'Does it work with Secure Boot enabled?',
  'faq.item4.a':
    'Debian and Ubuntu use a signed shim, so the ISO boots with Secure ' +
    'Boot enabled. On Arch you need to disable Secure Boot or set up ' +
    'sbctl — it is documented in the plan.',
  'faq.item5.q': 'Why Calamares on Debian, Ubuntu and Arch?',
  'faq.item5.a':
    'Because it is the installer those bases already use on live images ' +
    '(Debian live, Ubuntu flavors, EndeavourOS/Manjaro). Fedora uses ' +
    'Anaconda and openSUSE uses Agama: forcing Calamares there would mean ' +
    'rewriting their installers.',
  'faq.item6.q': 'Can I use Ubuntu as a base and call the distro Ubuntu?',
  'faq.item6.a':
    "No. Ubuntu's brand policy is strict and forbids using the name and " +
    'logo. Debian is more permissive, but still requires a distinct name ' +
    "and credit. DistroForge's branding already ships with its own name.",
  'faq.item7.q': 'What is the license?',
  'faq.item7.a':
    'GPL-3.0-or-later for the code and this site. The generated distros ' +
    'follow the licenses of the bases and the packages you install.',
} as const;
