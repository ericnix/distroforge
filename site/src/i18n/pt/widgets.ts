/** Chaves dos widgets interativos — simulador do instalador, configurador e 404. */
export const widgets = {
  /* ---------- Página 404 ---------- */
  'notfound.title': '404 — página não encontrada',
  'notfound.heading': 'Essa página não existe.',
  'notfound.body':
    'O link pode estar quebrado ou a página foi movida. Volte para o início e monte sua ' +
    'distro.',
  'notfound.cta': 'Voltar ao início',

  /* ---------- Simulador do instalador (InstallerMock.svelte) ---------- */
  'mock.preview.eyebrow': 'Prévia',
  'mock.preview.title': 'O que o usuário final vê.',
  'mock.preview.description':
    'Uma simulação navegável das telas do Calamares. Os dados são de exemplo — mas a ' +
    'ordem dos passos é a real: disco, usuário, desktop e programas, tudo antes de ' +
    'baixar qualquer pacote.',
  'mock.window.title': 'MinhaDistro 1.0 — Instalação · Calamares',
  'mock.window.badge': 'simulação',
  'mock.nav.aria': 'Passos da simulação',
  'mock.screen.welcome': 'Boas-vindas',
  'mock.screen.locale': 'Idioma',
  'mock.screen.disk': 'Disco',
  'mock.screen.user': 'Usuário',
  'mock.screen.desktop': 'Desktop',
  'mock.screen.programs': 'Programas',
  'mock.screen.install': 'Instalar',
  'mock.screen.done': 'Concluído',
  'mock.welcome.title': 'Bem-vindo ao MinhaDistro 1.0',
  'mock.welcome.body':
    'Este assistente vai instalar o sistema no seu computador. Você escolhe o disco, o ' +
    'usuário, o ambiente gráfico e os programas — o resto é baixado do ' +
    'repositório oficial da base.',
  'mock.welcome.k.base': 'Base',
  'mock.welcome.k.desktop': 'Desktop',
  'mock.welcome.k.download': 'Download',
  'mock.welcome.time':
    'A instalação leva de 8 a 20 minutos com internet estável.',
  'mock.locale.title': 'Idioma e teclado',
  'mock.locale.k.lang': 'Idioma',
  'mock.locale.k.keyboard': 'Teclado',
  'mock.locale.k.timezone': 'Fuso horário',
  'mock.locale.langValue': 'Português (Brasil)',
  'mock.disk.title': 'Particionamento',
  'mock.disk.hint': 'Escolha onde instalar. O disco inteiro será apagado.',
  'mock.disk.root': 'raiz (ext4)',
  'mock.disk.erase': 'Apagar disco e instalar',
  'mock.disk.manual': 'Particionamento manual',
  'mock.user.title': 'Sua conta',
  'mock.user.avatar': 'U',
  'mock.user.avatarNote': 'Avatar gerado automaticamente',
  'mock.user.k.fullName': 'Nome completo',
  'mock.user.k.username': 'Nome de usuário',
  'mock.user.k.password': 'Senha',
  'mock.user.v.fullName': 'Usuário Exemplo',
  'mock.user.v.username': 'usuario',
  'mock.user.autoLogin': 'Entrar automaticamente sem senha',
  'mock.desktop.title': 'Ambiente gráfico',
  'mock.desktop.hint': 'Você pode instalar outro depois pelos repositórios.',
  'mock.desktop.selected': 'selecionado',
  'mock.desktop.choose': 'clique para escolher',
  'mock.apps.title': 'Programas',
  'mock.apps.hint': 'Baixados do repositório oficial durante a instalação.',
  'mock.apps.selectedLine': '{count} selecionados · cerca de 830 MB de download',
  'mock.progress.title': 'Instalando…',
  'mock.progress.downloading': 'Baixando pacotes',
  'mock.log.partition': 'particionando /dev/nvme0n1',
  'mock.log.extract': 'extraindo sistema base',
  'mock.log.kernel': 'instalando kernel e initramfs',
  'mock.log.plasma': 'baixando plasma-meta (412/607)',
  'mock.log.network': 'aguardando configuração de rede…',
  'mock.done.title': 'Instalação concluída',
  'mock.done.body':
    'Remova a mídia de instalação e reinicie. O sistema vai atualizar direto dos ' +
    'repositórios oficiais da base escolhida.',
  'mock.done.restart': 'Reiniciar simulação',
  'mock.action.back': 'Voltar',
  'mock.action.restart': 'Recomeçar',
  'mock.action.install': 'Instalar',
  'mock.action.next': 'Avançar',
  'mock.footer.note':
    'Simulação visual. No projeto real, estas telas são o Calamares (Debian, Ubuntu ' +
    'e Arch), o Anaconda via kickstart (Fedora) ou o Agama com perfil JSON (openSUSE).',

  /* ---------- Configurador (Configurator.svelte) ---------- */
  'config.step.base': 'Base',
  'config.step.desktop': 'Desktop',
  'config.step.programs': 'Programas',
  'config.step.generate': 'Gerar',
  'config.step.aria': 'Passo {n}: {step}',
  'config.header.eyebrow': 'Configurador',
  'config.header.title': 'Monte a sua, agora.',
  'config.header.description':
    'Escolha a base, o desktop e os programas. Os números são estimativas reais do ' +
    'catálogo — e tudo roda no seu navegador, nada é enviado.',
  'config.header.offline': 'demo offline · sem servidor',
  'config.name.label': 'Nome da distro',
  'config.base.legend': 'Base do sistema',
  'config.base.soon': 'em breve',
  'config.base.note':
    'Fedora e openSUSE entram com instaladores próprios (Anaconda e Agama) em ' +
    'fases posteriores.',
  'config.desktop.legend': 'Ambiente gráfico completo',
  'config.wm.legend': 'Window managers (você monta o resto)',
  'config.wm.note':
    'Alguns window managers não são empacotados em {base}; a lista mostra apenas os ' +
    'disponíveis para essa base.',
  'config.apps.selectedSuffix': 'selecionados ·',
  'config.apps.downloadSuffix': 'de download',
  'config.apps.recommended': 'Recomendados',
  'config.apps.clear': 'Limpar',
  'config.apps.extraRepoTitle': 'Requer repositório de terceiros',
  'config.apps.extraRepo': 'repo extra',
  'config.generate.isoSub': 'live + instalador',
  'config.generate.downloadSub': 'durante a instalação',
  'config.generate.diskSub': 'instalado, aprox.',
  'config.generate.netNote':
    'A instalação exige internet (Wi-Fi ou cabo) para baixar o desktop e os programas ' +
    'do repositório da base. Sem rede, a ISO ainda entrega um sistema mínimo funcional.',
  'config.label.onDisk': 'No disco',
  'config.profile.comment': '# Perfil do DistroForge — revise antes de gerar a ISO',
  'config.profile.copied': 'Copiado',
  'config.profile.copy': 'Copiar',
  'config.profile.download': 'Baixar',
  'config.summary.title': 'Resumo',
  'config.summary.note':
    'Estimativa baseada no catálogo: pacotes comprimidos no download, expandidos no ' +
    'disco. Tempo típico de instalação: 8–20 min.',
  'config.action.back': 'Voltar',
  'config.footer.stepOf': 'passo {step} de {total}',
  'config.footer.download': 'Baixar profile.yaml',
  'config.footer.continue': 'Continuar',
  'config.generate.downloadTitle': 'Baixar',
  'config.summary.hostname': 'hostname {hostname}',
  'config.legend.desktop': 'desktop',
  'config.legend.apps': 'apps',
  'config.summary.iso': 'ISO',
  'config.summary.download': 'Download',
  'config.summary.base': 'Base',
  'config.summary.desktop': 'Desktop',
  'config.name.default': 'MinhaDistro',
} as const;
