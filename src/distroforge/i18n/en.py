"""Textos em inglês — idioma principal e fonte das demais traduções."""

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
    "cli.row.packages": "packages",
    "cli.row.iso": "iso",
    "cli.row.download": "download",
    "cli.row.disk": "on disk",
    "cli.row.files": "files",
    "cli.row.overlay": "overlay",
    "cli.row.log": "log",

    # plano
    "cli.plan.apps_selected": "{count} selected",
    "cli.plan.none": "none",

    # distroforge init
    "cli.init.desktop_unavailable": "desktop '{desktop}' unavailable on {base} (available: {available})",
    "cli.init.exists": "{path} already exists; use --force to overwrite",
    "cli.init.created": "profile created at {path}",
    "cli.init.next_step": "\n  next step: distroforge plan {path}",
    "cli.init.default_name": "MyDistro",

    # distroforge validate
    "cli.validate.valid": "profile valid: {name}",

    # distroforge generate
    "cli.generate.tree": "build tree at {path}",

    # distroforge build
    "cli.build.dry_run": "dry-run: no container was started",
    "cli.build.iso_done": "ISO generated: {path}",

    # distroforge gui
    "cli.gui.no_pyside6": "error: PySide6 not installed; use pip install 'distroforge[gui]'",

    # distroforge catalog
    "cli.catalog.title": "Catalog",
    "cli.catalog.iso_size": "ISO ~{size}",
    "cli.catalog.desktops": "desktops and WMs",
    "cli.catalog.apps_available": "{count} apps available",

    # parser / ajuda dos comandos
    "cli.parser.description": "Linux distro builder: neutral profile, builders and installers.",
    "cli.cmd.init.help": "creates a profile.yaml from the catalog",
    "cli.cmd.init.desktop_help": "desktop or window manager id",
    "cli.cmd.init.apps_help": "comma-separated list (default: recommended)",
    "cli.cmd.init.variant_help": "base codename (default: from the catalog)",
    "cli.cmd.validate.help": "validates a profile",
    "cli.cmd.plan.help": "shows what will be built",
    "cli.cmd.generate.help": "writes the build tree without compiling the ISO",
    "cli.cmd.build.help": "generates the tree and builds the ISO",
    "cli.cmd.build.dry_run_help": "only shows the command",
    "cli.cmd.gui.help": "opens the graphical interface",
    "cli.cmd.catalog.help": "lists bases, desktops and apps",
    "cli.cmd.catalog.base_help": "details one base",

    # erros do main()
    "cli.error_prefix": "error:",
    "cli.fail_prefix": "failed:",
    "cli.interrupted": "\ninterrupted",

    # ------------------------------------------------------------------- gui
    # passos do assistente (nome + descrição do cabeçalho)
    "gui.steps.base": "Base",
    "gui.steps.base.desc": "Where the distro inherits packages and updates from.",
    "gui.steps.desktop": "Desktop",
    "gui.steps.desktop.desc": "The graphical environment the end user sees.",
    "gui.steps.programs": "Programs",
    "gui.steps.programs.desc": "Apps downloaded from the repository during installation.",
    "gui.steps.customize": "Customize",
    "gui.steps.customize.desc": "Name, version and color of your distro.",
    "gui.steps.build": "Build",
    "gui.steps.build.desc": "Summary, container build and QEMU test.",

    # barra lateral
    "gui.sidebar.subtitle": "distro builder",
    "gui.sidebar.phase": "Phase 2 · GUI",

    # navegação
    "gui.nav.back": "Back",
    "gui.nav.next": "Next",
    "gui.nav.go_to_build": "Go to build",

    # estado padrão
    "gui.state.default_name": "My Distro",
    "gui.state.fallback_name": "MyDistro",

    # caixas de diálogo
    "gui.dialog.invalid_profile": "Invalid profile",
    "gui.dialog.build_failed": "Build failed",

    # página da base
    "gui.base.hint": "The base defines the packages, builder and installer used in the ISO.",
    "gui.base.soon": "coming soon",
    "gui.base.meta": "{release} · {manager} · ISO ≈ {iso}",

    # página de desktop
    "gui.desktop.hint": "Full environments or window managers — the list changes depending on the base.",
    "gui.desktop.group_full": "Full graphical environment",
    "gui.desktop.group_wm": "Window managers (you assemble the rest)",

    # página de apps
    "gui.apps.recommended": "Recommended",
    "gui.apps.clear": "Clear",
    "gui.apps.count": "{count} selected",

    # página de personalização
    "gui.details.name": "Distro name",
    "gui.details.version": "Version",
    "gui.details.color": "Accent color",
    "gui.details.preview": "hostname: {hostname}\nISO: {iso}",

    # painel de resumo
    "gui.summary.title": "SUMMARY",
    "gui.summary.iso": "ISO",
    "gui.summary.download": "Download",
    "gui.summary.disk": "On disk",
    "gui.summary.base": "Base",
    "gui.summary.desktop": "Desktop",
    "gui.summary.apps": "Apps",
    "gui.summary.hostname": "hostname: {hostname}",

    # página de build
    "gui.build.ready": "Ready to build",
    "gui.build.review_hint": "Review the summary and click Build ISO.",
    "gui.build.log_placeholder": "The build log appears here.",
    "gui.build.button": "Build ISO",
    "gui.build.qemu_button": "Test in QEMU",
    "gui.build.open_button": "Open folder",
    "gui.build.running_title": "Building…",
    "gui.build.running_status": "The build runs in a container. This takes a few minutes.",
    "gui.build.done_title": "ISO ready",
    "gui.build.failed_title": "Build failed",

    # unidades (fmt_mb da GUI)
    "gui.units.gb": "{value} GB",
    "gui.units.mb": "{value} MB",

    # ----------------------------------------------------------------- build
    "build.worker.no_iso": "the build finished without generating an ISO",

    # ------------------------------------------------------------------ qemu
    "qemu.not_found": "{binary} not found; install QEMU",

    # ------------------------------------------------------------ orchestrator
    # builder/instalador pedido pelo catálogo e ainda sem adapter
    "orchestrator.error.unimplemented": (
        "{base}: {missing} not implemented yet. "
        "Builders: {builders}. Installers: {installers}"
    ),
    "orchestrator.missing.builder": "builder '{name}'",
    "orchestrator.missing.installer": "installer '{name}'",
    "orchestrator.missing.join": " and ",

    # avisos do plano (Plan.warnings)
    "orchestrator.warn.unstable": "'{base}' is not stable in the catalog yet",
    "orchestrator.warn.offline": "install_mode=offline not implemented yet; the generated build is netinstall",
    "orchestrator.warn.arch_untested": "architecture '{arch}' not validated (amd64 only)",
    "orchestrator.warn.ubuntu_poc": "Ubuntu build from a Debian container not validated in the PoC yet",
    "orchestrator.warn.opensuse_offline_iso": "openSUSE: offline_fallback=minimal uses the Tumbleweed offline installer ISO (~4.5 GiB); without network only the packages cached on the medium can be installed",
    "orchestrator.warn.wm": "'{desktop}' is a window manager; the live session still starts openbox only for the installer",
    "orchestrator.warn.external_apps": "apps that require a third-party repository: {apps}",
    "orchestrator.warn.no_apps": "no apps selected beyond the desktop",

    # falhas de generate/build
    "orchestrator.error.workdir_exists": "{path} already exists; use --force to replace it",
    "orchestrator.error.build_failed": "build failed with code {code}; see the log at {log}",
    "orchestrator.error.no_iso": "the build finished without generating an ISO; see the log at {log}",

    # ---------------------------------------------------------------- profile
    "profile.error.invalid_base": "invalid base '{value}' (use: {options})",
    "profile.error.invalid_arch": "invalid arch '{value}' (use: {options})",
    "profile.error.invalid_install_mode": "invalid install_mode '{value}' (use: {options})",
    "profile.error.invalid_fallback": "invalid offline_fallback '{value}' (use: {options})",
    "profile.error.invalid_color": "invalid branding color '{value}' (expected #rrggbb)",
    "profile.error.invalid_hostname": "invalid hostname '{value}'",
    "profile.error.empty_desktop": "desktop cannot be empty",
    "profile.error.not_a_map": "profile must be a YAML map",
    "profile.error.meta_branding_maps": "'meta' and 'branding' must be maps",
    "profile.error.apps_not_a_list": "'apps_default' must be a list",
    "profile.error.not_found": "profile not found: {file}",
    "profile.error.invalid_yaml": "invalid YAML in {file}: {error}",
    "profile.error.empty": "empty profile: {file}",
    # nome/hostname de fallback viram identificador localizado (slug)
    "profile.default_name": "MyDistro",
    "profile.slug_fallback": "mydistro",

    # ---------------------------------------------------------------- catalog
    "catalog.error.env_no_bases": "DISTROFORGE_CATALOG does not contain bases.yaml: {root}",
    "catalog.error.not_found": "catalog not found (looked for catalog/bases.yaml); run inside the repository or set DISTROFORGE_CATALOG",
    "catalog.error.missing_file": "missing catalog file: {path}",
    "catalog.error.invalid_yaml": "invalid YAML in {path}: {error}",
    "catalog.error.not_a_map": "{path} should contain a YAML map",
    "catalog.error.base_missing_field": "base missing required field: {error}",
    "catalog.error.item_missing_id": "{kind} has no 'id' in the catalog",
    "catalog.error.unknown_base": "base '{base}' does not exist in the catalog (available: {available})",
    "catalog.error.desktop_unavailable": "'{desktop}' is not available on {base} (available: {available})",
    "catalog.error.unknown_apps": "unknown apps: {apps}",
    "catalog.error.unavailable_apps": "apps unavailable on {base}: {apps}",
    "catalog.error.list_required": "{filename}: '{key}' must be a list",
    # validação do catálogo carregado (Catalog._validate)
    "catalog.validate.invalid": "invalid catalog:\n  - {problems}",
    "catalog.validate.unknown_base": "{kind}/{id}: unknown base '{base}'",
    "catalog.validate.no_packages": "{kind}/{id}: no packages for any base",
    "catalog.validate.unknown_category": "app/{id}: unknown category '{category}'",
    "catalog.validate.duplicate_id": "duplicate id in the catalog: '{id}'",
    # rótulo de lista vazia nas mensagens de erro
    "catalog.none": "none",

    # --------------------------------------------------------------- container
    "container.error.no_runtime": "podman (or docker) not found; install one of them to run the build",
    "container.error.remove_denied": "no permission to remove {path} and podman/docker is not available",
    "container.error.remove_failed": "could not remove {path}: {stderr}",
    "container.error.exec_failed": "could not execute {command}: {error}",

    # ------------------------------------------------------------------ gui
    "gui.lang.tooltip": "Language",

    # --------------------------------------------------------------- builders
    "builders.kiwi.missing_autoinst": "the openSUSE installer did not write {name} to the overlay",
    "builders.lorax.missing_kickstart": "the Anaconda installer did not write {name} to the overlay",
    "builders.lorax.missing_addon": "addon {name} is missing from the source tree",
}
