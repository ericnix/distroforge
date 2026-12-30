"""Textos em português do Brasil."""

from __future__ import annotations

STRINGS: dict[str, str] = {
    # ------------------------------------------------------------------- cli
    # unidades (fmt_mb)
    "cli.units.gb": "{value} GB",
    "cli.units.mb": "{value} MB",

    # rótulos da coluna esquerda (plan, init, validate, generate, build)
    "cli.row.base": "base",
    "cli.row.builder": "builder",
    "cli.row.installer": "installer",
    "cli.row.distro": "distro",
    "cli.row.arch": "arch",
    "cli.row.desktop": "desktop",
    "cli.row.apps": "apps",
    "cli.row.packages": "pacotes",
    "cli.row.iso": "iso",
    "cli.row.download": "download",
    "cli.row.disk": "no disco",
    "cli.row.files": "arquivos",
    "cli.row.overlay": "overlay",
    "cli.row.log": "log",

    # plano
    "cli.plan.apps_selected": "{count} selecionados",
    "cli.plan.none": "nenhum",

    # distroforge init
    "cli.init.desktop_unavailable": "desktop '{desktop}' indisponível em {base} (disponíveis: {available})",
    "cli.init.exists": "{path} já existe; use --force para sobrescrever",
    "cli.init.created": "perfil criado em {path}",
    "cli.init.next_step": "\n  próximo passo: distroforge plan {path}",
    "cli.init.default_name": "MinhaDistro",

    # distroforge validate
    "cli.validate.valid": "perfil válido: {name}",

    # distroforge generate
    "cli.generate.tree": "árvore de build em {path}",

    # distroforge build
    "cli.build.dry_run": "dry-run: nenhum container foi iniciado",
    "cli.build.iso_done": "ISO gerada: {path}",

    # distroforge gui
    "cli.gui.no_pyside6": "erro: PySide6 não instalado; use pip install 'distroforge[gui]'",

    # distroforge catalog
    "cli.catalog.title": "Catálogo",
    "cli.catalog.iso_size": "ISO ~{size}",
    "cli.catalog.desktops": "desktops e WMs",
    "cli.catalog.apps_available": "{count} apps disponíveis",

    # parser / ajuda dos comandos
    "cli.parser.description": "Construtor de distros Linux: perfil neutro, builders e instaladores.",
    "cli.cmd.init.help": "cria um profile.yaml a partir do catálogo",
    "cli.cmd.init.desktop_help": "id do desktop ou window manager",
    "cli.cmd.init.apps_help": "lista separada por vírgula (padrão: recomendados)",
    "cli.cmd.init.variant_help": "codinome da base (padrão: do catálogo)",
    "cli.cmd.validate.help": "valida um perfil",
    "cli.cmd.plan.help": "mostra o que será construído",
    "cli.cmd.generate.help": "escreve a árvore de build sem compilar a ISO",
    "cli.cmd.build.help": "gera a árvore e constrói a ISO",
    "cli.cmd.build.dry_run_help": "só mostra o comando",
    "cli.cmd.gui.help": "abre a interface gráfica",
    "cli.cmd.catalog.help": "lista bases, desktops e apps",
    "cli.cmd.catalog.base_help": "detalha uma base",

    # erros do main()
    "cli.error_prefix": "erro:",
    "cli.fail_prefix": "falhou:",
    "cli.interrupted": "\ninterrompido",

    # ------------------------------------------------------------------- gui
    # passos do assistente (nome + descrição do cabeçalho)
    "gui.steps.base": "Base",
    "gui.steps.base.desc": "De onde a distro herda pacotes e atualizações.",
    "gui.steps.desktop": "Desktop",
    "gui.steps.desktop.desc": "O ambiente gráfico que o usuário final vê.",
    "gui.steps.programs": "Programas",
    "gui.steps.programs.desc": "Apps baixados do repositório na instalação.",
    "gui.steps.customize": "Personalizar",
    "gui.steps.customize.desc": "Nome, versão e cor da sua distro.",
    "gui.steps.build": "Construir",
    "gui.steps.build.desc": "Resumo, build em container e teste no QEMU.",

    # barra lateral
    "gui.sidebar.subtitle": "construtor de distros",
    "gui.sidebar.phase": "Fase 2 · GUI",

    # navegação
    "gui.nav.back": "Voltar",
    "gui.nav.next": "Continuar",
    "gui.nav.go_to_build": "Ir para o build",

    # estado padrão
    "gui.state.default_name": "Minha Distro",
    "gui.state.fallback_name": "MinhaDistro",

    # caixas de diálogo
    "gui.dialog.invalid_profile": "Perfil inválido",
    "gui.dialog.build_failed": "Build falhou",

    # página da base
    "gui.base.hint": "A base define os pacotes, o builder e o instalador usados na ISO.",
    "gui.base.soon": "em breve",
    "gui.base.meta": "{release} · {manager} · ISO ≈ {iso}",

    # página de desktop
    "gui.desktop.hint": "Ambientes completos ou window managers — a lista muda conforme a base.",
    "gui.desktop.group_full": "Ambiente gráfico completo",
    "gui.desktop.group_wm": "Window managers (você monta o resto)",

    # página de apps
    "gui.apps.recommended": "Recomendados",
    "gui.apps.clear": "Limpar",
    "gui.apps.count": "{count} selecionados",

    # página de personalização
    "gui.details.name": "Nome da distro",
    "gui.details.version": "Versão",
    "gui.details.color": "Cor de destaque",
    "gui.details.preview": "hostname: {hostname}\nISO: {iso}",

    # painel de resumo
    "gui.summary.title": "RESUMO",
    "gui.summary.iso": "ISO",
    "gui.summary.download": "Download",
    "gui.summary.disk": "No disco",
    "gui.summary.base": "Base",
    "gui.summary.desktop": "Desktop",
    "gui.summary.apps": "Apps",
    "gui.summary.hostname": "hostname: {hostname}",

    # página de build
    "gui.build.ready": "Pronto para construir",
    "gui.build.review_hint": "Revise o resumo e clique em Construir ISO.",
    "gui.build.log_placeholder": "O log do build aparece aqui.",
    "gui.build.button": "Construir ISO",
    "gui.build.qemu_button": "Testar no QEMU",
    "gui.build.open_button": "Abrir pasta",
    "gui.build.running_title": "Construindo…",
    "gui.build.running_status": "O build roda em container. Isso leva alguns minutos.",
    "gui.build.done_title": "ISO pronta",
    "gui.build.failed_title": "Build falhou",

    # unidades (fmt_mb da GUI)
    "gui.units.gb": "{value} GB",
    "gui.units.mb": "{value} MB",

    # ----------------------------------------------------------------- build
    "build.worker.no_iso": "o build terminou sem gerar ISO",

    # ------------------------------------------------------------------ qemu
    "qemu.not_found": "{binary} não encontrado; instale o QEMU",

    # ------------------------------------------------------------ orchestrator
    # builder/instalador pedido pelo catálogo e ainda sem adapter
    "orchestrator.error.unimplemented": (
        "{base}: {missing} ainda não implementado(s). "
        "Builders: {builders}. Instaladores: {installers}"
    ),
    "orchestrator.missing.builder": "builder '{name}'",
    "orchestrator.missing.installer": "instalador '{name}'",
    "orchestrator.missing.join": " e ",

    # avisos do plano (Plan.warnings)
    "orchestrator.warn.unstable": "'{base}' ainda não está estável no catálogo",
    "orchestrator.warn.offline": "install_mode=offline ainda não implementado; o build gerado é netinstall",
    "orchestrator.warn.arch_untested": "arquitetura '{arch}' não foi validada (só amd64)",
    "orchestrator.warn.ubuntu_poc": "build de Ubuntu a partir de container Debian ainda não validado no PoC",
    "orchestrator.warn.opensuse_offline_iso": "openSUSE: offline_fallback=minimal usa a ISO offline do Tumbleweed (~4,5 GiB); sem rede só instalam os pacotes embutidos no cache do medium",
    "orchestrator.warn.wm": "'{desktop}' é window manager; a sessão live ainda sobe openbox apenas para o instalador",
    "orchestrator.warn.external_apps": "apps que exigem repositório de terceiros: {apps}",
    "orchestrator.warn.no_apps": "nenhum app selecionado além do desktop",

    # falhas de generate/build
    "orchestrator.error.workdir_exists": "{path} já existe; use --force para substituir",
    "orchestrator.error.build_failed": "build falhou com código {code}; veja o log em {log}",
    "orchestrator.error.no_iso": "o build terminou sem gerar ISO; veja o log em {log}",

    # ---------------------------------------------------------------- profile
    "profile.error.invalid_base": "base '{value}' inválida (use: {options})",
    "profile.error.invalid_arch": "arch '{value}' inválida (use: {options})",
    "profile.error.invalid_install_mode": "install_mode '{value}' inválido (use: {options})",
    "profile.error.invalid_fallback": "offline_fallback '{value}' inválido (use: {options})",
    "profile.error.invalid_color": "cor de branding '{value}' inválida (esperado #rrggbb)",
    "profile.error.invalid_hostname": "hostname '{value}' inválido",
    "profile.error.empty_desktop": "desktop não pode ser vazio",
    "profile.error.not_a_map": "o perfil precisa ser um mapa YAML",
    "profile.error.meta_branding_maps": "'meta' e 'branding' precisam ser mapas",
    "profile.error.apps_not_a_list": "'apps_default' precisa ser uma lista",
    "profile.error.not_found": "perfil não encontrado: {file}",
    "profile.error.invalid_yaml": "YAML inválido em {file}: {error}",
    "profile.error.empty": "perfil vazio: {file}",
    # nome/hostname de fallback viram identificador localizado (slug)
    "profile.default_name": "MinhaDistro",
    "profile.slug_fallback": "minhadistro",

    # ---------------------------------------------------------------- catalog
    "catalog.error.env_no_bases": "DISTROFORGE_CATALOG não contém bases.yaml: {root}",
    "catalog.error.not_found": "catálogo não encontrado (procurei por catalog/bases.yaml); rode dentro do repositório ou defina DISTROFORGE_CATALOG",
    "catalog.error.missing_file": "arquivo do catálogo ausente: {path}",
    "catalog.error.invalid_yaml": "YAML inválido em {path}: {error}",
    "catalog.error.not_a_map": "{path} deveria conter um mapa YAML",
    "catalog.error.base_missing_field": "base sem campo obrigatório: {error}",
    "catalog.error.item_missing_id": "{kind} sem 'id' no catálogo",
    "catalog.error.unknown_base": "base '{base}' não existe no catálogo (disponíveis: {available})",
    "catalog.error.desktop_unavailable": "'{desktop}' não está disponível em {base} (disponíveis: {available})",
    "catalog.error.unknown_apps": "apps desconhecidos: {apps}",
    "catalog.error.unavailable_apps": "apps indisponíveis em {base}: {apps}",
    "catalog.error.list_required": "{filename}: '{key}' precisa ser uma lista",
    # validação do catálogo carregado (Catalog._validate)
    "catalog.validate.invalid": "catálogo inválido:\n  - {problems}",
    "catalog.validate.unknown_base": "{kind}/{id}: base desconhecida '{base}'",
    "catalog.validate.no_packages": "{kind}/{id}: sem pacotes para base alguma",
    "catalog.validate.unknown_category": "app/{id}: categoria desconhecida '{category}'",
    "catalog.validate.duplicate_id": "id duplicado no catálogo: '{id}'",
    # rótulo de lista vazia nas mensagens de erro
    "catalog.none": "nenhum",

    # --------------------------------------------------------------- container
    "container.error.no_runtime": "podman (ou docker) não encontrado; instale um deles para rodar o build",
    "container.error.remove_denied": "sem permissão para remover {path} e podman/docker não está disponível",
    "container.error.remove_failed": "não foi possível remover {path}: {stderr}",
    "container.error.exec_failed": "não foi possível executar {command}: {error}",

    # ------------------------------------------------------------------ gui
    "gui.lang.tooltip": "Idioma",

    # --------------------------------------------------------------- builders
    "builders.kiwi.missing_autoinst": "o instalador do openSUSE não escreveu {name} no overlay",
    "builders.lorax.missing_kickstart": "o instalador do Anaconda não escreveu {name} no overlay",
    "builders.lorax.missing_addon": "o addon {name} não está na árvore de código",
}
