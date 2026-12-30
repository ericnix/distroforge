/**
 * Chaves das seções do corpo da página inicial (pt-BR).
 *
 * Tradução de `en/sections.ts`; o texto PT-BR original dos componentes
 * (antes da migração) serviu de referência de tom.
 */
export const sections = {
  // ── HowItWorks.astro ──────────────────────────────────────────────
  'how.eyebrow': 'Arquitetura',
  'how.title': 'Duas dimensões independentes.',
  'how.description':
    'Montar a ISO e apresentar as opções de instalação são problemas ' +
    'separados. Misturá-los é o que torna projetos assim ingovernáveis — ' +
    'aqui, adicionar uma base é só um builder e um adapter.',
  'how.step.1.title': 'Escolha',
  'how.step.1.text':
    'Base, desktop ou WM, programas e branding. O catálogo sabe o ' +
    'nome de cada pacote em cada distro.',
  'how.step.2.title': 'Gere o perfil',
  'how.step.2.text':
    'Um profile.yaml neutro. É o único contrato entre a interface ' +
    'e os backends de build.',
  'how.step.3.title': 'Construa a ISO',
  'how.step.3.text':
    'O build roda em um container podman da base escolhida. Nada ' +
    'suja o seu sistema.',
  'how.diagram.profile': 'Perfil neutro',
  'how.diagram.builder.title': 'Construtor da base',
  'how.diagram.builder.caption': 'monta a ISO live',
  'how.diagram.installer.title': 'Adaptador do instalador',
  'how.diagram.installer.caption': 'traduz o perfil na instalação',
  // Rótulos da coluna de installers: só o do Agama tinha PT-BR
  // ("perfil JSON"); os builders ficaram literais por serem nomes puros.
  'how.installer.calamares': 'Calamares',
  'how.installer.anaconda': 'Anaconda + kickstart',
  'how.installer.agama': 'Agama (perfil JSON)',
  'how.cli.title': 'construir sem a GUI',

  // ── BackendMatrix.astro ───────────────────────────────────────────
  'matrix.eyebrow': 'Backends',
  'matrix.title': 'Cada base no seu habitat.',
  // Contém <code class="kbd">, por isso o template aplica via set:html
  // em vez de interpolá-la direto.
  'matrix.description':
    'O build roda dentro de um container da própria base. Debian e ' +
    'Ubuntu compartilham o <code class="kbd">live-build</code>; Arch usa ' +
    '<code class="kbd">archiso</code>.',
  'matrix.chip': '3 de 5 no MVP',
  'matrix.th.base': 'Base',
  'matrix.th.builder': 'Builder',
  'matrix.th.installer': 'Instalador',
  'matrix.th.netinstall': 'Netinstall',
  'matrix.th.status': 'Status',
  // Valores derivados do catálogo: a coluna Netinstall era "perfil JSON
  // (Agama)" em PT-BR; os outros dois já eram técnicos, mas passaram a ser
  // chave também para o array guardar só referências.
  'matrix.netinstall.calamares': 'packagechooser + netinstall',
  'matrix.netinstall.anaconda': 'kickstart %packages',
  'matrix.netinstall.agama': 'perfil JSON (Agama)',
  'matrix.status.planned': 'planejado',
  'matrix.footnote':
    'Fedora e openSUSE não usam Calamares: entram com Anaconda ' +
    '(kickstart parcial) e Agama (perfil JSON).',

  // ── CatalogTable.astro ────────────────────────────────────────────
  'catalog.eyebrow': 'Catálogo',
  'catalog.title': 'O mesmo desktop, cinco nomes.',
  'catalog.description':
    'O catálogo mapeia cada capacidade para o pacote certo em cada ' +
    'distro. É o ativo mais valioso do projeto — e a única fonte de ' +
    'dados do app e deste site.',
  'catalog.heading.desktops': 'Desktops completos',
  'catalog.heading.wms': 'Window managers',
  // Interpolação do total de apps, que vem do catalog.json.
  'catalog.heading.apps': 'Aplicativos ({count})',
  'catalog.th.desktop': 'Desktop',
  'catalog.th.download': 'Download · Debian',
  'catalog.badge.extraRepo': 'repo extra',
  // Contém <code class="kbd">, por isso o template aplica via set:html.
  'catalog.footer':
    'Pacotes por base e tamanhos ficam em ' +
    '<code class="kbd">catalog/desktops.yaml</code>, ' +
    '<code class="kbd">wms.yaml</code> e ' +
    '<code class="kbd">apps.yaml</code>.',

  // ── Roadmap.astro ─────────────────────────────────────────────────
  'roadmap.eyebrow': 'Roadmap',
  'roadmap.title': 'Do PoC à ISO em ~6 semanas.',
  'roadmap.description':
    'Cinco bases com netinstall real: Debian, Ubuntu, Arch, Fedora e ' +
    'openSUSE — cada uma com o instalador que já distribui.',
  'roadmap.chip': 'estimativas de esforço',
  // Rótulo com interpolação do número da fase.
  'roadmap.phase.label': 'fase {n}',
  // Rótulos visíveis dos status. As chaves de status dentro do componente
  // (usadas em statusStyle e nas comparações) continuam como estavam.
  'roadmap.status.next': 'próximo',
  'roadmap.status.inProgress': 'em andamento',
  'roadmap.status.done': 'concluído',
  'roadmap.status.planned': 'planejado',
  'roadmap.p0.title': 'Prova de conceito',
  'roadmap.p0.text':
    'Debian mínimo + Calamares + netinstall instalando KDE em VM. É ' +
    'bloqueante: se não fechar, o resto não existe.',
  'roadmap.p0.effort': '3–5 dias',
  'roadmap.p1.title': 'Núcleo + CLI',
  'roadmap.p1.text':
    'Perfil pydantic, catálogo e orquestrador. distroforge build ' +
    'profile.yaml gera a ISO.',
  'roadmap.p1.effort': '1 semana',
  'roadmap.p2.title': 'Interface PySide6',
  'roadmap.p2.text':
    'Assistente de 4 passos, log do build ao vivo e botão para testar a ISO no QEMU.',
  'roadmap.p2.effort': '1–2 semanas',
  'roadmap.p3.title': 'Arch + Ubuntu',
  'roadmap.p3.text':
    'Builder archiso e adapter Arch. Ubuntu entra de graça no ' +
    'live-build.',
  'roadmap.p3.effort': '1–2 semanas',
  'roadmap.p4.title': 'Catálogo rico',
  'roadmap.p4.text':
    '6 desktops, 5 WMs, ~40 apps, passo de Wi-Fi no live e fallback ' +
    'offline mínimo.',
  'roadmap.p4.effort': '1–2 semanas',
  'roadmap.p5.title': 'openSUSE',
  'roadmap.p5.text':
    'Builder kiwi e adapter Agama: o perfil vira JSON, sem tocar ' +
    'no instalador.',
  'roadmap.p5.effort': '2–3 semanas',
  'roadmap.p6.title': 'Fedora',
  'roadmap.p6.text':
    'Builder lorax, kickstart parcial e um addon do Anaconda que deixa ' +
    'o usuário escolher os apps na hora de instalar.',
  'roadmap.p6.effort': '3–4 semanas',

  // ── Faq.astro ─────────────────────────────────────────────────────
  'faq.eyebrow': 'FAQ',
  'faq.title': 'Perguntas diretas.',
  'faq.item1.q': 'Isso cria uma distro Linux de verdade?',
  'faq.item1.a':
    'Cria um remaster com instalador: o sistema instalado usa ' +
    'os repositórios da base (Debian, Ubuntu, Arch ou openSUSE) para ' +
    'atualizações. Ter repositório próprio, chave GPG e pipeline de ' +
    'pacotes é um projeto separado, de meses.',
  'faq.item2.q': 'Preciso de internet para instalar?',
  'faq.item2.a':
    'Sim, no modelo netinstall: a ISO tem só a base mínima ' +
    'e o instalador, e baixa o desktop e os programas durante ' +
    'a instalação (1,5–3 GB). Sem rede, a ISO ainda entrega um ' +
    'sistema mínimo funcional graças ao fallback offline.',
  'faq.item3.q': 'Quanto de disco e RAM para construir?',
  'faq.item3.a':
    'Cerca de 15–25 GB de disco por build e 4–8 GB de RAM. O build ' +
    'roda em um container podman privilegiado, porque precisa de loop ' +
    'devices e mounts.',
  'faq.item4.q': 'Funciona com Secure Boot ligado?',
  'faq.item4.a':
    'Debian e Ubuntu usam shim assinado, então a ISO boota com Secure ' +
    'Boot ativo. No Arch é preciso desligar o Secure Boot ou configurar ' +
    'sbctl — está documentado no plano.',
  'faq.item5.q': 'Por que Calamares no Debian, Ubuntu e Arch?',
  'faq.item5.a':
    'Porque é o instalador que essas bases já usam em lives ' +
    '(Debian live, sabores do Ubuntu, EndeavourOS/Manjaro). Fedora usa ' +
    'Anaconda e openSUSE usa Agama: forçar Calamares ali seria ' +
    'reescrever o instalador delas.',
  'faq.item6.q': 'Posso usar Ubuntu como base e chamar a distro de Ubuntu?',
  'faq.item6.a':
    'Não. A política de marca do Ubuntu é rígida e proíbe usar nome ' +
    'e logo. Debian é mais permissivo, mas ainda exige nome próprio ' +
    'e crédito. O branding do DistroForge já nasce com nome próprio.',
  'faq.item7.q': 'Qual a licença?',
  'faq.item7.a':
    'GPL-3.0-or-later para o código e este site. As distros geradas ' +
    'seguem as licenças das bases e dos pacotes que você instalar.',
} as const;
