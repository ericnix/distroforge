"""Textos em espanhol."""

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
    "cli.row.arch": "arqu",
    "cli.row.desktop": "escritorio",
    "cli.row.apps": "apps",
    "cli.row.packages": "paquetes",
    "cli.row.iso": "iso",
    "cli.row.download": "descarga",
    "cli.row.disk": "en disco",
    "cli.row.files": "archivos",
    "cli.row.overlay": "overlay",
    "cli.row.log": "log",

    # plano
    "cli.plan.apps_selected": "{count} seleccionadas",
    "cli.plan.none": "ninguna",

    # distroforge init
    "cli.init.desktop_unavailable": "escritorio '{desktop}' no disponible en {base} (disponibles: {available})",
    "cli.init.exists": "{path} ya existe; usa --force para sobrescribir",
    "cli.init.created": "perfil creado en {path}",
    "cli.init.next_step": "\n  siguiente paso: distroforge plan {path}",
    "cli.init.default_name": "MyDistro",

    # distroforge validate
    "cli.validate.valid": "perfil válido: {name}",

    # distroforge generate
    "cli.generate.tree": "árbol de compilación en {path}",

    # distroforge build
    "cli.build.dry_run": "dry-run: no se inició ningún contenedor",
    "cli.build.iso_done": "ISO generada: {path}",

    # distroforge gui
    "cli.gui.no_pyside6": "error: PySide6 no está instalado; usa pip install 'distroforge[gui]'",

    # distroforge catalog
    "cli.catalog.title": "Catálogo",
    "cli.catalog.iso_size": "ISO ~{size}",
    "cli.catalog.desktops": "escritorios y gestores de ventanas",
    "cli.catalog.apps_available": "{count} apps disponibles",

    # parser / ajuda dos comandos
    "cli.parser.description": "Creador de distros Linux: perfil neutral, builders e installers.",
    "cli.cmd.init.help": "crea un profile.yaml a partir del catálogo",
    "cli.cmd.init.desktop_help": "id de escritorio o gestor de ventanas",
    "cli.cmd.init.apps_help": "lista separada por comas (por defecto: recomendadas)",
    "cli.cmd.init.variant_help": "nombre en clave de la base (por defecto: del catálogo)",
    "cli.cmd.validate.help": "valida un perfil",
    "cli.cmd.plan.help": "muestra lo que se va a compilar",
    "cli.cmd.generate.help": "escribe el árbol de compilación sin generar la ISO",
    "cli.cmd.build.help": "genera el árbol y compila la ISO",
    "cli.cmd.build.dry_run_help": "solo muestra el comando",
    "cli.cmd.gui.help": "abre la interfaz gráfica",
    "cli.cmd.catalog.help": "lista bases, escritorios y apps",
    "cli.cmd.catalog.base_help": "detalla una base",

    # erros do main()
    "cli.error_prefix": "error:",
    "cli.fail_prefix": "fallo:",
    "cli.interrupted": "\ninterrumpido",

    # ------------------------------------------------------------------- gui
    # passos do assistente (nome + descrição do cabeçalho)
    "gui.steps.base": "Base",
    "gui.steps.base.desc": "De dónde la distro hereda paquetes y actualizaciones.",
    "gui.steps.desktop": "Escritorio",
    "gui.steps.desktop.desc": "El entorno gráfico que ve el usuario final.",
    "gui.steps.programs": "Programas",
    "gui.steps.programs.desc": "Apps que se descargan del repositorio durante la instalación.",
    "gui.steps.customize": "Personalizar",
    "gui.steps.customize.desc": "Nombre, versión y color de tu distro.",
    "gui.steps.build": "Compilar",
    "gui.steps.build.desc": "Resumen, compilación en contenedor y prueba en QEMU.",

    # barra lateral
    "gui.sidebar.subtitle": "creador de distros",
    "gui.sidebar.phase": "Fase 2 · GUI",

    # navegação
    "gui.nav.back": "Atrás",
    "gui.nav.next": "Siguiente",
    "gui.nav.go_to_build": "Ir a compilar",

    # estado padrão
    "gui.state.default_name": "Mi Distro",
    "gui.state.fallback_name": "MyDistro",

    # caixas de diálogo
    "gui.dialog.invalid_profile": "Perfil no válido",
    "gui.dialog.build_failed": "La compilación falló",

    # página da base
    "gui.base.hint": "La base define los paquetes, el builder y el installer que se usan en la ISO.",
    "gui.base.soon": "próximamente",
    "gui.base.meta": "{release} · {manager} · ISO ≈ {iso}",

    # página de desktop
    "gui.desktop.hint": "Entornos completos o gestores de ventanas — la lista cambia según la base.",
    "gui.desktop.group_full": "Entorno gráfico completo",
    "gui.desktop.group_wm": "Gestores de ventanas (el resto lo armas tú)",

    # página de apps
    "gui.apps.recommended": "Recomendadas",
    "gui.apps.clear": "Limpiar",
    "gui.apps.count": "{count} seleccionadas",

    # página de personalização
    "gui.details.name": "Nombre de la distro",
    "gui.details.version": "Versión",
    "gui.details.color": "Color de acento",
    "gui.details.preview": "hostname: {hostname}\nISO: {iso}",

    # painel de resumo
    "gui.summary.title": "RESUMEN",
    "gui.summary.iso": "ISO",
    "gui.summary.download": "Descarga",
    "gui.summary.disk": "En disco",
    "gui.summary.base": "Base",
    "gui.summary.desktop": "Escritorio",
    "gui.summary.apps": "Apps",
    "gui.summary.hostname": "hostname: {hostname}",

    # página de build
    "gui.build.ready": "Listo para compilar",
    "gui.build.review_hint": "Revisa el resumen y pulsa Compilar ISO.",
    "gui.build.log_placeholder": "El log de compilación aparece aquí.",
    "gui.build.button": "Compilar ISO",
    "gui.build.qemu_button": "Probar en QEMU",
    "gui.build.open_button": "Abrir carpeta",
    "gui.build.running_title": "Compilando…",
    "gui.build.running_status": "La compilación se ejecuta en un contenedor. Tarda unos minutos.",
    "gui.build.done_title": "ISO lista",
    "gui.build.failed_title": "La compilación falló",

    # unidades (fmt_mb da GUI)
    "gui.units.gb": "{value} GB",
    "gui.units.mb": "{value} MB",

    # ----------------------------------------------------------------- build
    "build.worker.no_iso": "la compilación terminó sin generar una ISO",

    # ------------------------------------------------------------------ qemu
    "qemu.not_found": "{binary} no encontrado; instala QEMU",

    # ------------------------------------------------------------ orchestrator
    # builder/instalador pedido pelo catálogo e ainda sem adapter
    "orchestrator.error.unimplemented": (
        "{base}: {missing} aún no implementado. "
        "Builders: {builders}. Installers: {installers}"
    ),
    "orchestrator.missing.builder": "builder '{name}'",
    "orchestrator.missing.installer": "installer '{name}'",
    "orchestrator.missing.join": " y ",

    # avisos do plano (Plan.warnings)
    "orchestrator.warn.unstable": "'{base}' todavía no es estable en el catálogo",
    "orchestrator.warn.offline": "install_mode=offline aún no implementado; la compilación generada es netinstall",
    "orchestrator.warn.arch_untested": "arquitectura '{arch}' no validada (solo amd64)",
    "orchestrator.warn.ubuntu_poc": "compilación de Ubuntu desde un contenedor de Debian aún no validada en la PoC",
    "orchestrator.warn.opensuse_offline_iso": "openSUSE: offline_fallback=minimal usa la ISO offline de Tumbleweed (~4,5 GiB); sin red solo se pueden instalar los paquetes incluidos en el cache del medio",
    "orchestrator.warn.wm": "'{desktop}' es un gestor de ventanas; la sesión live aún inicia solo openbox para el installer",
    "orchestrator.warn.external_apps": "apps que requieren un repositorio de terceros: {apps}",
    "orchestrator.warn.no_apps": "no hay apps seleccionadas además del escritorio",

    # falhas de generate/build
    "orchestrator.error.workdir_exists": "{path} ya existe; usa --force para reemplazarlo",
    "orchestrator.error.build_failed": "la compilación falló con el código {code}; consulta el log en {log}",
    "orchestrator.error.no_iso": "la compilación terminó sin generar una ISO; consulta el log en {log}",

    # ---------------------------------------------------------------- profile
    "profile.error.invalid_base": "base '{value}' no válida (usa: {options})",
    "profile.error.invalid_arch": "arch '{value}' no válida (usa: {options})",
    "profile.error.invalid_install_mode": "install_mode '{value}' no válido (usa: {options})",
    "profile.error.invalid_fallback": "offline_fallback '{value}' no válido (usa: {options})",
    "profile.error.invalid_color": "color de branding '{value}' no válido (se espera #rrggbb)",
    "profile.error.invalid_hostname": "hostname '{value}' no válido",
    "profile.error.empty_desktop": "desktop no puede estar vacío",
    "profile.error.not_a_map": "el perfil debe ser un mapa YAML",
    "profile.error.meta_branding_maps": "'meta' y 'branding' deben ser mapas",
    "profile.error.apps_not_a_list": "'apps_default' debe ser una lista",
    "profile.error.not_found": "perfil no encontrado: {file}",
    "profile.error.invalid_yaml": "YAML no válido en {file}: {error}",
    "profile.error.empty": "perfil vacío: {file}",
    # nome/hostname de fallback viram identificador localizado (slug)
    "profile.default_name": "MyDistro",
    "profile.slug_fallback": "mydistro",

    # ---------------------------------------------------------------- catalog
    "catalog.error.env_no_bases": "DISTROFORGE_CATALOG no contiene bases.yaml: {root}",
    "catalog.error.not_found": "catálogo no encontrado (se buscó catalog/bases.yaml); ejecútalo dentro del repositorio o define DISTROFORGE_CATALOG",
    "catalog.error.missing_file": "falta el archivo del catálogo: {path}",
    "catalog.error.invalid_yaml": "YAML no válido en {path}: {error}",
    "catalog.error.not_a_map": "{path} debería contener un mapa YAML",
    "catalog.error.base_missing_field": "falta un campo obligatorio en la base: {error}",
    "catalog.error.item_missing_id": "{kind} no tiene 'id' en el catálogo",
    "catalog.error.unknown_base": "la base '{base}' no existe en el catálogo (disponibles: {available})",
    "catalog.error.desktop_unavailable": "'{desktop}' no está disponible en {base} (disponibles: {available})",
    "catalog.error.unknown_apps": "apps desconocidas: {apps}",
    "catalog.error.unavailable_apps": "apps no disponibles en {base}: {apps}",
    "catalog.error.list_required": "{filename}: '{key}' debe ser una lista",
    # validação do catálogo carregado (Catalog._validate)
    "catalog.validate.invalid": "catálogo no válido:\n  - {problems}",
    "catalog.validate.unknown_base": "{kind}/{id}: base desconocida '{base}'",
    "catalog.validate.no_packages": "{kind}/{id}: sin paquetes para ninguna base",
    "catalog.validate.unknown_category": "app/{id}: categoría desconocida '{category}'",
    "catalog.validate.duplicate_id": "id duplicado en el catálogo: '{id}'",
    # rótulo de lista vazia nas mensagens de erro
    "catalog.none": "ninguno",

    # --------------------------------------------------------------- container
    "container.error.no_runtime": "no se encontró podman (o docker); instala uno de ellos para ejecutar la compilación",
    "container.error.remove_denied": "sin permisos para eliminar {path} y podman/docker no está disponible",
    "container.error.remove_failed": "no se pudo eliminar {path}: {stderr}",
    "container.error.exec_failed": "no se pudo ejecutar {command}: {error}",

    # ------------------------------------------------------------------ gui
    "gui.lang.tooltip": "Idioma",

    # --------------------------------------------------------------- builders
    "builders.kiwi.missing_autoinst": "el installer de openSUSE no escribió {name} en el overlay",
    "builders.lorax.missing_kickstart": "el installer de Anaconda no escribió {name} en el overlay",
    "builders.lorax.missing_addon": "el addon {name} no está en el árbol de fuentes",
}
